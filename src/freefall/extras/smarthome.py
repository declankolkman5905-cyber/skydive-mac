"""Allowlisted smart-home bridge via macOS Shortcuts / HomeKit.

Only shortcuts explicitly registered in `<data_dir>/smarthome.json` can be
planned or executed. Runs in dry-run mode by default; passing `confirm=True`
invokes `/usr/bin/shortcuts run <name>` on macOS only.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

FILE_NAME = "smarthome.json"
_SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _\-]{0,63}$")


class SmartHomeError(ValueError):
    """Invalid or non-allowlisted smart-home request."""


@dataclass(frozen=True)
class ShortcutAction:
    alias: str
    shortcut: str
    description: str = ""

    def as_dict(self) -> dict[str, str]:
        return {
            "alias": self.alias,
            "shortcut": self.shortcut,
            "description": self.description,
        }


def clean_alias(alias: str) -> str:
    cleaned = " ".join(str(alias or "").strip().split()).casefold()
    if not cleaned or not _SAFE_NAME.fullmatch(cleaned):
        raise SmartHomeError(f"Invalid alias {alias!r}. Use 1-64 letters, numbers, spaces, hyphens or underscores.")
    return cleaned


def clean_shortcut_name(name: str) -> str:
    cleaned = " ".join(str(name or "").strip().split())
    if not cleaned or len(cleaned) > 80 or any(ch in cleaned for ch in ("\r", "\n", "\x00")):
        raise SmartHomeError(f"Invalid shortcut name {name!r}.")
    return cleaned


def _load_raw(data_dir: str | Path) -> dict[str, ShortcutAction]:
    path = Path(data_dir) / FILE_NAME
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(raw, dict):
        return {}
    actions: dict[str, ShortcutAction] = {}
    for key, entry in raw.items():
        if not isinstance(entry, dict):
            continue
        try:
            alias = clean_alias(key)
            shortcut = clean_shortcut_name(str(entry.get("shortcut", "")))
        except SmartHomeError:
            continue
        desc = " ".join(str(entry.get("description", "")).strip().split())[:160]
        actions[alias] = ShortcutAction(alias=alias, shortcut=shortcut, description=desc)
    return actions


def _save_raw(data_dir: str | Path, actions: dict[str, ShortcutAction]) -> None:
    folder = Path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    payload = {k: actions[k].as_dict() for k in sorted(actions)}
    (folder / FILE_NAME).write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def register(data_dir: str | Path, alias: str, shortcut: str, description: str = "") -> ShortcutAction:
    a = clean_alias(alias)
    s = clean_shortcut_name(shortcut)
    d = " ".join(str(description or "").strip().split())[:160]
    actions = _load_raw(data_dir)
    item = ShortcutAction(alias=a, shortcut=s, description=d)
    actions[a] = item
    _save_raw(data_dir, actions)
    return item


def remove(data_dir: str | Path, alias: str) -> ShortcutAction | None:
    a = clean_alias(alias)
    actions = _load_raw(data_dir)
    removed = actions.pop(a, None)
    if removed is not None:
        _save_raw(data_dir, actions)
    return removed


def list_actions(data_dir: str | Path) -> list[ShortcutAction]:
    actions = _load_raw(data_dir)
    return [actions[k] for k in sorted(actions)]


def run_action(
    data_dir: str | Path,
    alias: str,
    *,
    value: str = "",
    confirm: bool = False,
    runner: Callable[..., object] | None = None,
) -> dict[str, object]:
    """Plan or run an allowlisted smart-home shortcut (dry-run by default)."""
    a = clean_alias(alias)
    actions = _load_raw(data_dir)
    action = actions.get(a)
    if action is None:
        raise SmartHomeError(f"No allowlisted smart-home action named {a!r}.")
    cmd = ["shortcuts", "run", action.shortcut]
    clean_value = str(value or "").strip()
    executed = False
    exit_code: int | None = None
    error: str | None = None
    if confirm:
        fn = runner
        if fn is None and sys.platform == "darwin":
            fn = subprocess.run
        if fn is not None:
            try:
                completed = fn(cmd, input=clean_value or None, text=True, check=False)
                exit_code = getattr(completed, "returncode", None)
                executed = exit_code in (0, None)
                if not executed:
                    error = f"shortcuts exited {exit_code}"
            except OSError as exc:
                error = str(exc)
        else:
            error = "shortcuts runner unavailable on this platform"
    result: dict[str, object] = {
        "alias": action.alias,
        "shortcut": action.shortcut,
        "description": action.description,
        "command": cmd,
        "executed": executed,
        "dry_run": not executed,
        "exit_code": exit_code,
    }
    if error:
        result["error"] = error
    return result
