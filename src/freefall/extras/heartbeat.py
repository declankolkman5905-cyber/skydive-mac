"""Proactive heartbeat: speak only when something is worth interrupting for.

It looks at a few local facts (battery, next calendar event, unread mail) and
returns at most one short line. Quiet hours, an allow-list and a cooldown keep
it from becoming noise. All checks run on this Mac; nothing is sent to a model
or a paid service.

Only the battery is checked until you ask for more, because it is the one fact
macOS gives without a permission prompt. Turning on meetings or mail makes
macOS ask once if Freefall may control Calendar or Mail. Neither app is ever
opened for this: while it is closed, its part of the check is skipped.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

FILE_NAME = "heartbeat.json"
RULES_FILE = "heartbeat-rules.json"  # what you allowed; FILE_NAME is what was already said
CATEGORIES = frozenset({"meetings", "battery", "mail"})
DEFAULT_ONLY = ("battery",)
MAX_REMEMBERED = 200


@dataclass(frozen=True)
class Snapshot:
    """What the heartbeat knows right now. Every field is optional."""

    battery_percent: int | None = None
    charging: bool = False
    next_event_title: str = ""
    next_event_minutes: int | None = None
    next_event_start: str = ""
    unread_mail: int | None = None


@dataclass(frozen=True)
class Rules:
    """When and about what the heartbeat may speak."""

    quiet_start: str = "22:00"
    quiet_end: str = "08:00"
    only: tuple[str, ...] = DEFAULT_ONLY  # empty: never speak
    meeting_minutes: int = 10
    low_battery: int = 20
    cooldown_minutes: int = 45

    def __post_init__(self) -> None:
        _parse_hhmm(self.quiet_start)
        _parse_hhmm(self.quiet_end)
        bad = set(self.only) - CATEGORIES - {"all"}
        if bad:
            raise ValueError(f"unknown heartbeat category: {', '.join(sorted(bad))}")
        if self.meeting_minutes < 0 or self.cooldown_minutes < 0:
            raise ValueError("heartbeat minutes cannot be negative")


def _parse_hhmm(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d{1,2}):(\d{2})", value.strip())
    if not match:
        raise ValueError(f"time must look like HH:MM, got {value!r}")
    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        raise ValueError(f"time is not on a clock: {value!r}")
    return hour, minute


def in_quiet_hours(now: datetime, start: str, end: str) -> bool:
    """Whether `now` falls inside the quiet window; the window may cross midnight."""
    sh, sm = _parse_hhmm(start)
    eh, em = _parse_hhmm(end)
    here = now.hour * 60 + now.minute
    a, b = sh * 60 + sm, eh * 60 + em
    if a == b:
        return False
    if a < b:
        return a <= here < b
    return here >= a or here < b


def _allowed(rules: Rules, category: str) -> bool:
    return "all" in rules.only or category in rules.only


def _write_json(path: Path, data: dict) -> None:
    """Replace `path` in one step, readable by the owner only."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def save_rules(rules: Rules, data_dir: str | Path) -> Path:
    """Keep what the app's heartbeat may speak about; it reads this every check."""
    path = Path(data_dir).expanduser() / RULES_FILE
    _write_json(
        path, {"version": 1, "only": list(rules.only), "quiet_start": rules.quiet_start, "quiet_end": rules.quiet_end}
    )
    return path


def load_rules(data_dir: str | Path) -> Rules:
    """The saved rules, or the battery-only default when none are saved or usable."""
    try:
        data = json.loads((Path(data_dir).expanduser() / RULES_FILE).read_text(encoding="utf-8"))
        return Rules(
            quiet_start=data["quiet_start"], quiet_end=data["quiet_end"], only=tuple(str(c) for c in data["only"])
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return Rules()


@dataclass
class Heartbeat:
    """Decide one message and remember what was already said."""

    rules: Rules = field(default_factory=Rules)
    state_path: Path | None = None

    def __post_init__(self) -> None:
        if self.state_path is None:
            self.state_path = Path.home() / ".freefall" / FILE_NAME
        self._sent: dict[str, float] = self._load()

    def _load(self) -> dict[str, float]:
        try:
            data = json.loads(Path(self.state_path).read_text(encoding="utf-8"))
            sent = data.get("sent") if isinstance(data, dict) else None
        except (OSError, ValueError):
            return {}
        if not isinstance(sent, dict):
            return {}
        return {str(k): float(v) for k, v in sent.items() if isinstance(v, (int, float))}

    def _save(self) -> None:
        try:
            _write_json(Path(self.state_path), {"version": 1, "sent": self._sent})
        except OSError:
            pass  # a heartbeat that cannot save still answers; it just may repeat

    def _recently_said(self, key: str, now: datetime) -> bool:
        last = self._sent.get(key)
        if last is None:
            return False
        return now.timestamp() - last < self.rules.cooldown_minutes * 60

    def remember(self, key: str, now: datetime) -> None:
        self._sent[key] = now.timestamp()
        if len(self._sent) > MAX_REMEMBERED:
            for old in sorted(self._sent, key=self._sent.get)[: len(self._sent) - MAX_REMEMBERED]:
                self._sent.pop(old, None)
        self._save()

    def check(self, snapshot: Snapshot, now: datetime | None = None) -> str | None:
        """One message worth saying now, or None."""
        now = now or datetime.now()
        if in_quiet_hours(now, self.rules.quiet_start, self.rules.quiet_end):
            return None
        if _allowed(self.rules, "meetings") and snapshot.next_event_title:
            minutes = snapshot.next_event_minutes
            if isinstance(minutes, int) and 0 <= minutes <= self.rules.meeting_minutes:
                event_key = snapshot.next_event_start or f"{now.date().isoformat()}|{snapshot.next_event_title}"
                key = f"meeting|{snapshot.next_event_title}|{event_key}"
                if not self._recently_said(key, now):
                    self.remember(key, now)
                    when = "now" if minutes == 0 else f"in {minutes} min"
                    return f"Meeting {when}: {snapshot.next_event_title}"
        if _allowed(self.rules, "battery") and snapshot.battery_percent is not None:
            low = snapshot.battery_percent <= self.rules.low_battery
            key = "battery|low"
            if low and not snapshot.charging and not self._recently_said(key, now):
                self.remember(key, now)
                return f"Battery is {snapshot.battery_percent}%. Plug in when you can."
            if not low or snapshot.charging:
                self._sent.pop(key, None)  # charged or plugged in: the next low can speak again
        if _allowed(self.rules, "mail") and snapshot.unread_mail:
            key = "mail|unread"
            if snapshot.unread_mail > 0 and not self._recently_said(key, now):
                self.remember(key, now)
                many = "emails" if snapshot.unread_mail != 1 else "email"
                return f"{snapshot.unread_mail} unread {many}."
        return None


# ---------------------------------------------------------------- macOS facts


def _run_quiet(args: list[str], timeout: float = 4.0) -> str:
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout if result.returncode == 0 else ""


def _running(app: str) -> bool:
    """Whether an app is open. AppleScript would open a closed one to ask it."""
    return bool(_run_quiet(["pgrep", "-x", app]).strip())


def battery() -> tuple[int | None, bool]:
    """Battery percent and whether it is charging, from pmset."""
    out = _run_quiet(["pmset", "-g", "batt"])
    if not out:
        return None, False
    match = re.search(r"(\d{1,3})%", out)
    percent = int(match.group(1)) if match and int(match.group(1)) <= 100 else None
    lower = out.casefold()
    charging = bool(re.search(r"\b(?:charging|charged)\b", lower)) or "ac power" in lower
    return percent, charging


def next_event(now: datetime | None = None) -> tuple[str, int | None, str]:
    """Soonest event in the next day while Calendar is open: (title, minutes from now, start key)."""
    now = now or datetime.now()
    if not _running("Calendar"):
        return "", None, ""
    # The title comes last: it is the only part that can hold a "|".
    script = """
set nowDate to current date
set untilDate to nowDate + 1 * days
set soonest to missing value
set outText to ""
tell application "Calendar"
  repeat with cal in calendars
    try
      set evs to (every event of cal whose start date is greater than or equal to nowDate and start date is less than or equal to untilDate)
      repeat with ev in evs
        set sd to start date of ev
        if soonest is missing value or sd is less than soonest then
          set t to summary of ev
          if t is missing value then set t to "Untitled event"
          set outText to ((round ((sd - nowDate) / 60)) as string) & "|" & (sd as string) & "|" & t
          set soonest to sd
        end if
      end repeat
    end try
  end repeat
end tell
return outText
"""
    parts = _run_quiet(["osascript", "-e", script], timeout=8.0).strip().split("|", 2)
    if len(parts) != 3:
        return "", None, ""
    title = " ".join(parts[2].split())[:120]
    try:
        minutes = max(0, int(float(parts[0].strip())))
    except ValueError:
        return "", None, ""
    # The AppleScript date text is stable per event; include the day so a
    # meeting tomorrow is a new key.
    start_key = parts[1].strip()[:120]
    if not title:
        return "", None, ""
    return title, minutes, f"{start_key or now.date().isoformat()}"


def unread_mail() -> int | None:
    """Unread messages in the inbox while Mail is open, or None when macOS will not say."""
    if not _running("Mail"):
        return None
    out = _run_quiet(["osascript", "-e", 'tell application "Mail" to get unread count of inbox'], timeout=8.0).strip()
    return int(out) if out.isdigit() else None


def collect(only: tuple[str, ...] = DEFAULT_ONLY) -> Snapshot:
    """Read only the facts the rules allow; unreadable parts stay empty."""
    want = CATEGORIES if "all" in only else frozenset(only)
    percent, charging = battery() if "battery" in want else (None, False)
    title, minutes, start = next_event() if "meetings" in want else ("", None, "")
    return Snapshot(
        battery_percent=percent,
        charging=charging,
        next_event_title=title,
        next_event_minutes=minutes,
        next_event_start=start,
        unread_mail=unread_mail() if "mail" in want else None,
    )
