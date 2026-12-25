"""Named workflows with a literal variable: save once, run by name.

A workflow is a short list of ordinary Freefall command lines saved under a
one-word name in the data folder (`workflows.json`). One placeholder,
`{value}`, may appear inside a double-quoted text argument; `run workflow NAME
with VALUE` fills it in. The value is escaped for that quoted string before it
is substituted, so it can never add a command, close the quote or start a new
line. Every step is parsed with the ordinary grammar before it is saved, and
when a workflow runs its lines go through the same parser and safety gate as
any other line. Nothing new can be posted.
"""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from ..commands import Command, parse_line

FILE_NAME = "workflows.json"
PLACEHOLDER = "{value}"
MAX_WORKFLOWS = 32
MAX_STEPS = 12  # same ceiling as MAX_ACT_LINES
MAX_NAME = 40
MAX_STEP_CHARS = 300
MAX_VALUE_CHARS = 200

# Only these verbs can be saved in a workflow. Clicking by coordinate, drawing
# and `done` belong in a live request, not in a saved list.
ALLOWED_VERBS = frozenset({"open", "type", "press", "say", "wait", "note"})


class WorkflowError(ValueError):
    """A workflow this build cannot save or run."""


@dataclass(frozen=True)
class Workflow:
    name: str
    steps: tuple[str, ...]

    @property
    def uses_value(self) -> bool:
        return any(PLACEHOLDER in step for step in self.steps)

    def as_dict(self) -> dict[str, Any]:
        return {"name": self.name, "steps": list(self.steps), "uses_value": self.uses_value}


def clean_name(name: str) -> str:
    """A workflow name is one word: letters, digits, dash or underscore."""
    clean = " ".join(str(name).split())
    if (
        not clean
        or len(clean) > MAX_NAME
        or not clean.isascii()
        or not all(c.isalnum() or c in "-_" for c in clean)
        or clean in {"-", "_"}
    ):
        raise WorkflowError(f"a workflow name must be one word of 1-{MAX_NAME} letters, digits, dashes or underscores")
    return clean


def _key(name: str) -> str:
    return clean_name(name).casefold()


def _placeholder_in_quotes(step: str) -> bool:
    """True when every `{value}` in the step sits inside double quotes."""
    in_quotes = False
    i = 0
    while i < len(step):
        ch = step[i]
        if ch == "\\" and in_quotes:
            i += 2  # an escaped character never closes the quote
            continue
        if ch == '"':
            in_quotes = not in_quotes
            i += 1
            continue
        if step.startswith(PLACEHOLDER, i):
            if not in_quotes:
                return False
            i += len(PLACEHOLDER)
            continue
        i += 1
    return not in_quotes


def clean_steps(steps: Iterable[str]) -> tuple[str, ...]:
    """Check and normalise the command lines of one workflow."""
    if isinstance(steps, str):
        raise WorkflowError("steps must be a list of command lines, not one string")
    rows = [s.strip() if isinstance(s, str) else "" for s in steps]
    if not rows or any(not s for s in rows):
        raise WorkflowError("a workflow needs at least one command line, and none may be empty")
    if len(rows) > MAX_STEPS:
        raise WorkflowError(f"a workflow holds at most {MAX_STEPS} steps; this one has {len(rows)}")
    for n, step in enumerate(rows, 1):
        if any(c in step for c in "\r\n\t") or not step.isprintable():
            raise WorkflowError(f"step {n}: a command line must be one printable line")
        if len(step) > MAX_STEP_CHARS:
            raise WorkflowError(f"step {n}: longer than {MAX_STEP_CHARS} characters")
        if PLACEHOLDER in step and not _placeholder_in_quotes(step):
            raise WorkflowError(
                f'step {n}: {PLACEHOLDER} must be inside double quotes, like "type \\"hi {PLACEHOLDER}\\""'
            )
        sample = step.replace(PLACEHOLDER, "value")
        parsed = parse_line(sample)
        if not isinstance(parsed, Command):
            reason = getattr(parsed, "reason", "not a command line")
            raise WorkflowError(f"step {n}: {reason}")
        if parsed.verb not in ALLOWED_VERBS:
            allowed = ", ".join(sorted(ALLOWED_VERBS))
            raise WorkflowError(f"step {n}: '{parsed.verb}' cannot be saved in a workflow (allowed: {allowed})")
    return tuple(rows)


def parse_steps(text: str) -> tuple[str, ...]:
    """Read the `["command", ...]` list typed after `save workflow NAME`."""
    try:
        data = json.loads(text)
    except ValueError:
        raise WorkflowError(
            'write the steps as a JSON list of strings, like ["open \\"Mail\\"", "type \\"hi {value}\\""]'
        ) from None
    if not isinstance(data, list) or not data or not all(isinstance(s, str) for s in data):
        raise WorkflowError(
            'write the steps as a JSON list of strings, like ["open \\"Mail\\"", "type \\"hi {value}\\""]'
        )
    return clean_steps(data)


def literal(value: str) -> str:
    """A value made safe to put inside a double-quoted command argument."""
    text = "".join(ch if ch.isprintable() else " " for ch in str(value or ""))
    text = " ".join(text.split())[:MAX_VALUE_CHARS]
    return text.replace("\\", "\\\\").replace('"', '\\"')


def render(workflow: Workflow, value: str = "") -> tuple[str, ...]:
    """The command lines a workflow runs with `value` filled into `{value}`.

    Raises WorkflowError when a workflow that uses `{value}` is given no value,
    or a workflow without `{value}` is given one.
    """
    given = " ".join(str(value or "").split())
    if workflow.uses_value and not given:
        raise WorkflowError(f"workflow {workflow.name} needs a value: run workflow {workflow.name} with ...")
    if not workflow.uses_value and given:
        raise WorkflowError(f"workflow {workflow.name} takes no value")
    fill = literal(given) if workflow.uses_value else ""
    return tuple(step.replace(PLACEHOLDER, fill) for step in workflow.steps)


def store_path(data_dir: str | Path) -> Path:
    return Path(data_dir).expanduser() / FILE_NAME


def _read(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as exc:
        raise WorkflowError(f"workflows file is unreadable: {exc}") from None
    rows = data.get("workflows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise WorkflowError("workflows file is not valid")
    return rows


def _write(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "workflows": rows}, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def load_all(data_dir: str | Path) -> dict[str, Workflow]:
    """Saved workflows by lower-case name: {key: Workflow}."""
    out: dict[str, Workflow] = {}
    for n, row in enumerate(_read(store_path(data_dir)), 1):
        if not isinstance(row, dict) or set(row) != {"name", "steps"}:
            raise WorkflowError(f"workflow {n}: expected exactly name and steps")
        try:
            name = clean_name(row["name"])
            steps = clean_steps(row["steps"])
        except WorkflowError as exc:
            raise WorkflowError(f"workflow {n}: {exc}") from None
        out[_key(name)] = Workflow(name, steps)
    return out


def names(data_dir: str | Path) -> list[str]:
    """Saved workflow names in the order they were saved."""
    return [wf.name for wf in load_all(data_dir).values()]


def get(data_dir: str | Path, name: str) -> Workflow | None:
    """One saved workflow by name (any case), or None."""
    return load_all(data_dir).get(_key(name))


def save(data_dir: str | Path, name: str, steps: Iterable[str]) -> Workflow:
    """Add or replace one named workflow and return it."""
    clean = clean_name(name)
    workflow = Workflow(clean, clean_steps(steps))
    path = store_path(data_dir)
    rows = _read(path)
    result: list[dict[str, Any]] = []
    replaced = False
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get("name"), str) and _key(row["name"]) == _key(clean):
            if not replaced:
                result.append({"name": clean, "steps": list(workflow.steps)})
                replaced = True
        else:
            result.append(row)
    if not replaced:
        if len(result) >= MAX_WORKFLOWS:
            raise WorkflowError(f"at most {MAX_WORKFLOWS} workflows can be saved; delete one first")
        result.append({"name": clean, "steps": list(workflow.steps)})
    _write(path, result)
    return workflow


def delete(data_dir: str | Path, name: str) -> str | None:
    """Remove a workflow by name; returns the stored name, or None when absent."""
    path = store_path(data_dir)
    rows = _read(path)
    want = _key(name)
    kept: list[dict[str, Any]] = []
    removed: str | None = None
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get("name"), str) and _key(row["name"]) == want:
            removed = row["name"]
        else:
            kept.append(row)
    if removed is not None:
        _write(path, kept)
    return removed
