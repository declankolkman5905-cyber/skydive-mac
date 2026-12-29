"""Spoken and typed routes to the free local extras.

Small exact phrases reach a mode switch, local memory search or a call brief
without a model, key or paid service. Anything else returns None and goes to
the planner as before.
"""

from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import callmode, memory, modes, ollama, workflows

_POLITE = re.compile(r"^(?:please\s+|hey\s+freefall[,\s]+|freefall[,\s]+)+", re.I)
_MEMORY = (
    re.compile(r"(?:search|look up|find|check)(?: in)?(?: my)? memory(?: for)?\s+(.+)", re.I),
    re.compile(r"memory search\s+(.+)", re.I),
    re.compile(r"(?:what was|what's) (?:that|the) (?:file|note|email|message|document|page) about\s+(.+)", re.I),
    re.compile(r"what do you remember about\s+(.+)", re.I),
    re.compile(r"what did you save about\s+(.+)", re.I),
)
_BRIEF = re.compile(
    r"(?:brief me (?:on|about)|give me a brief (?:on|about)|call brief (?:for|on)|"
    r"prepare a brief (?:on|about)|what do you know about)\s+(.+)",
    re.I,
)
_CALL = re.compile(r"(?:call|phone|ring|facetime)\s+(.+)", re.I)
_TRAILING = re.compile(r"(?:[,\s]+(?:please|right now|now))+$", re.I)
_EMERGENCY = frozenset({"911", "112", "999", "000", "110", "111", "119"})
# Reject phrases that are clearly requests to the planner, not contact names.
_NOT_A_NAME = frozenset(
    "a an and as at back because by cases for from function if in it later me my now off on or our out please "
    "right soon that the them these this those to today tomorrow tonight up us when with you your".split()
)
_WORKFLOW_SAVE = re.compile(r"save workflow\s+(\S+)\s+(.+)", re.I)
_WORKFLOW_RUN = re.compile(r"run workflow\s+(\S+?)(?:\s+with\s+(.+))?", re.I)
_WORKFLOW_DELETE = re.compile(r"delete workflow\s+(\S+)", re.I)
_WORKFLOW_LIST = re.compile(r"list workflows", re.I)

NO_INDEX = "No local memory index yet. Run 'freefall-extras memory index' on this Mac."
NO_OLLAMA = "Local memory search needs Ollama running on this Mac."
NO_BRIEF = "No local notes about {name} yet."


@dataclass(frozen=True)
class Request:
    kind: str  # mode | memory | brief | call | workflow
    text: str
    mode: modes.Mode | None = None
    query: str = ""
    name: str = ""
    op: str = ""
    value: str = ""
    steps: tuple[str, ...] = ()


def _clean(text: str) -> str:
    s = " ".join(str(text).strip().split())
    s = _POLITE.sub("", s)
    return s.strip(" .!?;:")


def _query(value: str) -> str:
    return " ".join(value.strip().strip(" .!?;:\"'“”").split())[:300]


def _person(value: str) -> str | None:
    """A plausible contact name or contact address; otherwise use the planner."""
    try:
        name = callmode.clean_name(_TRAILING.sub("", value))
    except ValueError:
        return None
    if name in _EMERGENCY:
        return name  # call_reply refuses it explicitly; never open FaceTime for it
    words = name.split()
    if callmode.normalize_target(name) is not None and (any(c.isdigit() for c in name) or "@" in name):
        return name
    if len(words) > 3 or not all(any(c.isalpha() for c in word) for word in words):
        return None
    return None if any(word.casefold().split("'")[0].strip(",") in _NOT_A_NAME for word in words) else name


_WORKFLOW_PREFIX = "workflow~"


def _pack(request: Request) -> Request:
    """A workflow request as the kind the session already sends to `call_reply`.

    The brain's session.py has one hook that returns a spoken line plus safe
    command lines without a model: `call_reply` for "brief" and "call"
    requests. A workflow request rides it as a brief, with the workflow's op,
    name, value and steps packed into `name` and unpacked at the top of
    `call_reply`. A spoken "call ..." name is only unpacked if it holds valid
    JSON under the prefix; any other name is treated as an ordinary call.
    """
    body = {"op": request.op, "name": request.name, "value": request.value, "steps": list(request.steps)}
    raw = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    packed = _WORKFLOW_PREFIX + base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    return Request("brief", request.text, name=packed, op=request.op)


def _unpack(name: str) -> Request | None:
    """The workflow request packed into a brief's `name`, or None for a real name."""
    if not name.startswith(_WORKFLOW_PREFIX):
        return None
    try:
        raw = base64.urlsafe_b64decode(name[len(_WORKFLOW_PREFIX) :] + "==")
        body = json.loads(raw.decode("utf-8"))
        steps = tuple(str(step) for step in body["steps"])
        return Request(
            "workflow", "", name=str(body["name"]), op=str(body["op"]), value=str(body.get("value", "")), steps=steps
        )
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def match(text: str) -> Request | None:
    """The local extra a short phrase asks for, or None for the planner."""
    if not isinstance(text, str):
        return None
    raw = " ".join(text.strip().split())
    if not raw:
        return None
    clean = _clean(raw)
    if not clean:
        return None
    mode = modes.match(clean)
    if mode is not None:
        return Request("mode", raw, mode=mode)
    for pattern in _MEMORY:
        found = pattern.fullmatch(clean)
        if found:
            query = _query(found.group(1))
            if query and query.casefold() not in {"for", "about", "on"}:
                return Request("memory", raw, query=query)
            return None
    for kind, pattern in (("brief", _BRIEF), ("call", _CALL)):
        found = pattern.fullmatch(clean)
        if found:
            name = _person(found.group(1))
            return Request(kind, raw, name=name) if name else None
    if _WORKFLOW_LIST.fullmatch(clean):
        return _pack(Request("workflow", raw, op="list"))
    found = _WORKFLOW_SAVE.fullmatch(clean)
    if found:
        try:
            name = workflows.clean_name(found.group(1))
            steps = workflows.parse_steps(found.group(2))
        except workflows.WorkflowError:
            return None
        return _pack(Request("workflow", raw, name=name, op="save", steps=steps))
    found = _WORKFLOW_DELETE.fullmatch(clean)
    if found:
        try:
            name = workflows.clean_name(found.group(1))
        except workflows.WorkflowError:
            return None
        return _pack(Request("workflow", raw, name=name, op="delete"))
    found = _WORKFLOW_RUN.fullmatch(clean)
    if found:
        try:
            name = workflows.clean_name(found.group(1))
        except workflows.WorkflowError:
            return None
        return _pack(Request("workflow", raw, name=name, op="run", value=_query(found.group(2) or "")))
    return None


def answer_memory(
    query: str,
    data_dir: str | Path,
    *,
    load_index: Callable[[str | Path], dict] = memory.load_index,
    search: Callable[..., list[memory.Hit]] = memory.search,
) -> str:
    """A short answer from the local memory index, or a plain reason it cannot."""
    clean = " ".join(str(query).split())
    if not clean:
        return NO_INDEX
    try:
        index = load_index(data_dir)
    except ValueError:
        return NO_INDEX
    except ollama.OllamaError:
        return NO_OLLAMA
    try:
        hits = search(index, clean, k=3)
    except (ValueError, ollama.OllamaError):
        return NO_OLLAMA
    if not hits:
        return f'No local memory matches for "{clean}".'
    parts = []
    for hit in hits:
        snippet = " ".join(hit.text.split())
        if len(snippet) > 160:
            snippet = snippet[:157].rstrip() + "..."
        parts.append(f"{hit.title} ({hit.source}): {snippet}")
    return (f'Local memory for "{clean}": ' + " | ".join(parts))[:900]


def _flat(card: str) -> str:
    return " ".join(line.lstrip("- ").strip() for line in card.splitlines() if line.strip())


def call_reply(
    name: str,
    data_dir: str | Path,
    *,
    dial: bool = True,
    brief_fn: Callable[[str, str | Path], str] = callmode.brief,
) -> tuple[str, tuple[str, ...]]:
    """What to say and the one safe command line for a call brief.

    Opening FaceTime uses the ordinary `open` line for the app itself, so it
    needs no new URL scheme or paid calling service.
    """
    if (workflow := _unpack(name)) is not None:
        return workflow_reply(workflow, data_dir)
    clean = callmode.clean_name(name)
    if dial and clean in _EMERGENCY:
        return f"I cannot make emergency calls. Call {clean} on a phone now.", ()
    card = _flat(brief_fn(clean, data_dir))
    if not dial:
        say = card if card else NO_BRIEF.format(name=clean)
        return say[:900], ()
    if card:
        say = f"Opening FaceTime for {clean}. Here is your brief. {card}"
    else:
        say = f"Opening FaceTime for {clean}. No local notes yet."
    return say[:900], ('open "FaceTime"',)


def workflow_reply(request: Request, data_dir: str | Path) -> tuple[str, tuple[str, ...]]:
    """What to say and the command lines to run for a spoken workflow request.

    Saved workflows hold only ordinary lines (`open`, `type`, `press`, `say`,
    `wait`, `note`). Running one fills `{value}` with text escaped for the
    double-quoted argument it sits in, so a spoken value can never add a
    command; the lines then go through the usual parser and safety gate.
    """
    try:
        if request.op == "save":
            wf = workflows.save(data_dir, request.name, request.steps)
            plural = "" if len(wf.steps) == 1 else "s"
            uses = " It takes a value: put {value} inside double quotes to use it." if wf.uses_value else ""
            return f"Saved workflow {wf.name} with {len(wf.steps)} step{plural}.{uses}", ()
        if request.op == "delete":
            removed = workflows.delete(data_dir, request.name)
            if removed is None:
                return f"No workflow named {request.name}.", ()
            return f"Deleted workflow {removed}.", ()
        if request.op == "list":
            saved = workflows.names(data_dir)
            if not saved:
                return 'No workflows saved yet. Say: save workflow NAME ["command", ...].', ()
            return "Saved workflows: " + ", ".join(saved) + ".", ()
        if request.op == "run":
            wf = workflows.get(data_dir, request.name)
            if wf is None:
                return f"No workflow named {request.name}.", ()
            return f"Running workflow {wf.name}.", workflows.render(wf, request.value)
    except workflows.WorkflowError as exc:
        return str(exc), ()
    return "Unknown workflow request.", ()


def mode_actions(mode: modes.Mode) -> tuple[str, ...]:
    """The mode's app actions; its speech line is sent separately once."""
    return tuple(line for line in modes.plan(mode)["actions"] if not line.startswith("say "))
