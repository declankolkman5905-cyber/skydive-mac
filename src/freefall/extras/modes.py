"""Mode switches: Suit up, Study mode, Red alert and back to normal.

A mode is a small, fixed bundle of plain words, a HUD colour and existing
Freefall command lines (`say`, `open`). Nothing new can be posted: every line
uses the same grammar and safety gate as any other line. The current mode is
kept in the data folder so the app can show its colour next time.
"""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from ..commands import parse_line, quote
from ..redact import redact

FILE_NAME = "mode.json"


@dataclass(frozen=True)
class Mode:
    key: str
    title: str
    phrases: tuple[str, ...]
    say: str
    hud_color: str
    actions: tuple[str, ...] = ()
    quiet_hours: tuple[str, str] | None = None
    blocklist: tuple[str, ...] = ()


MODES: dict[str, Mode] = {
    "normal": Mode(
        key="normal",
        title="Normal",
        phrases=("normal mode", "normal", "stand down", "mode normal", "back to normal"),
        say="Back to normal.",
        hud_color="#3FA7A0",
        actions=(),
    ),
    "suit": Mode(
        key="suit",
        title="Suit up",
        phrases=("suit up", "suit mode", "morning mode", "start my day"),
        say="Suiting up. Here is your morning brief.",
        hud_color="#E6B422",
        actions=('say "Suiting up. Here is your morning brief."', 'open "Calendar"', 'open "Mail"'),
    ),
    "study": Mode(
        key="study",
        title="Study mode",
        phrases=("study mode", "start study mode", "focus mode", "study"),
        say="Study mode on. I will keep things quiet until your timer ends.",
        hud_color="#5B8DEF",
        actions=('say "Study mode on. I will keep things quiet."', 'open "Notes"'),
        quiet_hours=("08:00", "23:59"),
        blocklist=("Mail", "Messages", "Slack", "Discord"),
    ),
    "red_alert": Mode(
        key="red_alert",
        title="Red alert",
        phrases=("red alert", "red alert mode", "alert mode", "emergency mode"),
        say="Red alert. I will read urgent messages only.",
        hud_color="#FF3B30",
        actions=('say "Red alert. I will read urgent messages only."',),
    ),
}


def _clean(text: str) -> str:
    return " ".join(text.strip().casefold().split()).strip(" .,!?:;")


def match(text: str) -> Mode | None:
    """The mode a spoken or typed phrase names, or None."""
    phrase = _clean(text)
    if not phrase:
        return None
    for mode in MODES.values():
        if phrase in mode.phrases or phrase == mode.key or phrase == mode.key.replace("_", " "):
            return mode
    return None


def plan(mode: Mode) -> dict:
    """The plan the app can run: speech line, HUD colour, action lines and rules."""
    say_line = f"say {quote(mode.say)}"
    lines = [say_line, *[line for line in mode.actions if line != say_line]]
    for line in lines:
        if parse_line(line, width=1000, height=1000) is None:
            raise ValueError(f"mode {mode.key}: command line is not valid: {line!r}")
    if redact(mode.say) != mode.say or redact(mode.title) != mode.title:
        raise ValueError(f"mode {mode.key}: mode text must not hold secrets")
    out: dict = {
        "mode": mode.key,
        "title": mode.title,
        "say": mode.say,
        "hud_color": mode.hud_color,
        "actions": lines,
    }
    if mode.quiet_hours:
        out["quiet_hours"] = list(mode.quiet_hours)
    if mode.blocklist:
        out["blocklist"] = list(mode.blocklist)
    return out


def mode_path(data_dir: str | Path) -> Path:
    return Path(data_dir).expanduser() / FILE_NAME


def current(data_dir: str | Path) -> Mode:
    """The saved mode, or normal when none is saved or the file is unusable."""
    path = mode_path(data_dir)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        key = data.get("mode") if isinstance(data, dict) else None
    except (OSError, ValueError):
        key = None
    return MODES.get(key, MODES["normal"])


def save(mode: Mode, data_dir: str | Path) -> Path:
    """Save the current mode; owner-only file, written atomically."""
    path = mode_path(data_dir)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "mode": mode.key}, fh)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return path
