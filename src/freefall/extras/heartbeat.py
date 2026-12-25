"""Proactive heartbeat: speak only when something is worth interrupting for.

It looks at a few local facts (frontmost app, battery, next calendar event)
and returns at most one short line. Quiet hours, an allow-list and a cooldown
keep it from becoming noise. All checks run on this Mac; nothing is sent to
a model or a paid service.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

FILE_NAME = "heartbeat.json"
CATEGORIES = frozenset({"meetings", "battery", "mail"})
MAX_REMEMBERED = 200


@dataclass(frozen=True)
class Snapshot:
    """What the heartbeat knows right now. Every field is optional."""

    frontmost_app: str = ""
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
    only: tuple[str, ...] = ("meetings", "battery", "mail")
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
        path = Path(self.state_path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    json.dump({"version": 1, "sent": self._sent}, fh)
                os.replace(tmp, path)
            except BaseException:
                Path(tmp).unlink(missing_ok=True)
                raise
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


def frontmost_app() -> str:
    """Name of the app in front, or empty when macOS will not say."""
    script = 'tell application "System Events" to get name of first application process whose frontmost is true'
    return _run_quiet(["osascript", "-e", script], timeout=3.0).strip()[:120]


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
    """Soonest calendar event in the next day: (title, minutes from now, start key)."""
    now = now or datetime.now()
    script = """
set nowDate to current date
set soonest to missing value
set outText to ""
tell application "Calendar"
  repeat with cal in calendars
    try
      set evs to (every event of cal whose start date is greater than or equal to nowDate)
      repeat with ev in evs
        set sd to start date of ev
        if sd is less than or equal to (nowDate + 1 * days) then
          if soonest is missing value then
            set soonest to sd
            set outText to (summary of ev) & "|" & (round ((sd - nowDate) / 60)) & "|" & (sd as string)
          else if sd is less than soonest then
            set soonest to sd
            set outText to (summary of ev) & "|" & (round ((sd - nowDate) / 60)) & "|" & (sd as string)
          end if
        end if
      end repeat
    end try
  end repeat
end tell
return outText
"""
    out = _run_quiet(["osascript", "-e", script], timeout=8.0).strip()
    if not out:
        return "", None, ""
    parts = out.split("|")
    if len(parts) != 3:
        return "", None, ""
    title = parts[0].strip()[:120]
    try:
        minutes = max(0, int(float(parts[1].strip())))
    except ValueError:
        minutes = None
    # The AppleScript date text is stable per event; include the day so a
    # meeting tomorrow is a new key.
    start_key = parts[2].strip()[:120]
    if not title or minutes is None:
        return "", None, ""
    return title, minutes, f"{start_key or now.date().isoformat()}"


def collect() -> Snapshot:
    """Read the facts the heartbeat uses; unreadable parts stay empty."""
    title, minutes, start = next_event()
    percent, charging = battery()
    return Snapshot(
        frontmost_app=frontmost_app(),
        battery_percent=percent,
        charging=charging,
        next_event_title=title,
        next_event_minutes=minutes,
        next_event_start=start,
    )


def next_check(snapshot: Snapshot, now: datetime) -> datetime:
    """When the next check is useful: soon events sooner, otherwise a minute."""
    return now + timedelta(seconds=60)
