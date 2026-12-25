"""Spoken and typed routes to the free local extras.

Small exact phrases reach a mode switch, local memory search or a call brief
without a model, key or paid service. Anything else returns None and goes to
the planner as before.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import callmode, memory, modes, ollama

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

NO_INDEX = "No local memory index yet. Run 'freefall-extras memory index' on this Mac."
NO_OLLAMA = "Local memory search needs Ollama running on this Mac."
NO_BRIEF = "No local notes about {name} yet."


@dataclass(frozen=True)
class Request:
    kind: str  # mode | memory | brief | call
    text: str
    mode: modes.Mode | None = None
    query: str = ""
    name: str = ""


def _clean(text: str) -> str:
    s = " ".join(str(text).strip().split())
    s = _POLITE.sub("", s)
    return s.strip(" .!?;:")


def _query(value: str) -> str:
    return " ".join(value.strip().strip(" .!?;:\"'“”").split())[:300]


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
    found = _BRIEF.fullmatch(clean)
    if found:
        try:
            name = callmode.clean_name(found.group(1))
        except ValueError:
            return None
        return Request("brief", raw, name=name)
    found = _CALL.fullmatch(clean)
    if found:
        try:
            name = callmode.clean_name(found.group(1))
        except ValueError:
            return None
        return Request("call", raw, name=name)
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
    clean = callmode.clean_name(name)
    card = _flat(brief_fn(clean, data_dir))
    if not dial:
        say = card if card else NO_BRIEF.format(name=clean)
        return say[:900], ()
    if card:
        say = f"Calling {clean}. Here is your brief. {card}"
    else:
        say = f"Calling {clean}. No local notes yet."
    return say[:900], ('open "FaceTime"',)


def mode_actions(mode: modes.Mode) -> tuple[str, ...]:
    """The mode's app actions; its speech line is sent separately once."""
    return tuple(line for line in modes.plan(mode)["actions"] if not line.startswith("say "))
