"""Failure replay: retry a missed piloted click once, using what worked before.

A stale or missed target already makes the brain ask for a newer frame and
replan. This module adds the memory behind that retry: which control label
and role worked last time for an app, so the second try can point at it.
It never retries a line that may have been posted; only an explicit refusal
or a stale target counts.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

FILE_NAME = "click-memory.json"
MAX_ENTRIES = 300
# Refusals where nothing was posted, so one retry is safe.
RETRY_ONCE_ERRORS = frozenset({"stale_target", "no_target_app", "target_changed"})


def retry_once(error: str | None, attempts: int) -> bool:
    """Whether a failure may be tried one more time (never after a possible post)."""
    return attempts == 0 and bool(error) and error in RETRY_ONCE_ERRORS


def _key(app: str, label: str) -> str:
    return f"{' '.join(app.split()).casefold()}|{' '.join(label.split()).casefold()}"


def _read(path: Path) -> dict[str, dict]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    rows = data.get("controls") if isinstance(data, dict) else None
    return {str(k): v for k, v in rows.items() if isinstance(v, dict)} if isinstance(rows, dict) else {}


def _write(path: Path, rows: dict[str, dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "controls": rows}, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


class ClickMemory:
    """Remember which control worked for a label in an app."""

    def __init__(self, data_dir: str | Path):
        self.path = Path(data_dir).expanduser() / FILE_NAME

    def controls(self) -> dict[str, dict]:
        return _read(self.path)

    def remember(self, app: str, label: str, role: str) -> None:
        if not app.strip() or not label.strip() or not role.strip():
            return
        rows = _read(self.path)
        key = _key(app, label)
        old = rows.get(key, {})
        wins = int(old.get("wins", 0)) + 1 if isinstance(old.get("wins"), int) else 1
        shown_app = str(old.get("app") or app.strip())[:80]
        shown_label = str(old.get("label") or label.strip())[:200]
        shown_role = str(old.get("role") or role.strip())[:60]
        rows[key] = {"app": shown_app, "label": shown_label, "role": shown_role, "wins": wins}
        if len(rows) > MAX_ENTRIES:
            for stale in sorted(rows, key=lambda k: int(rows[k].get("wins", 0)))[: len(rows) - MAX_ENTRIES]:
                rows.pop(stale, None)
        _write(self.path, rows)

    def suggest(self, app: str, label: str) -> dict | None:
        """The control recorded for this app and label, if any."""
        row = _read(self.path).get(_key(app, label))
        if not isinstance(row, dict) or not isinstance(row.get("role"), str) or not isinstance(row.get("label"), str):
            return None
        return {"role": row["role"], "label": row["label"], "wins": int(row.get("wins", 0))}

    def forget(self, app: str, label: str) -> bool:
        rows = _read(self.path)
        key = _key(app, label)
        if key not in rows:
            return False
        rows.pop(key)
        _write(self.path, rows)
        return True

    def replay_plan(self, app: str, label: str, error: str | None, attempts: int) -> dict:
        """What to do after a missed click: retry once, with the known control."""
        if not retry_once(error, attempts):
            return {"retry": False, "reason": "no safe retry left" if attempts else "error is not a safe refusal"}
        known = self.suggest(app, label)
        return {
            "retry": True,
            "reason": f"fresh screenshot and one retry for {error}",
            "control": known,
        }
