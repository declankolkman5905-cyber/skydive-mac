"""Safe local drafts for email replies and calendar events.

Writes reviewable Markdown email drafts and RFC 5545 `.ics` calendar invites
under `<data_dir>/drafts/`. Never sends mail or edits existing events.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

_EMAIL_RE = re.compile(r"^[^\s@\r\n]+@[^\s@\r\n]+\.[^\s@\r\n]+$")
_SLUG_RE = re.compile(r"[^a-z0-9]+")


class CommsError(ValueError):
    """Invalid email or calendar draft input."""


@dataclass(frozen=True)
class DraftResult:
    kind: str  # email | event
    path: Path
    title: str
    summary: str

    def as_dict(self) -> dict[str, str]:
        return {
            "kind": self.kind,
            "path": str(self.path),
            "title": self.title,
            "summary": self.summary,
        }


def _strip_header(value: str, label: str) -> str:
    if "\r" in value or "\n" in value:
        raise CommsError(f"{label} cannot contain line breaks.")
    cleaned = " ".join(str(value or "").strip().split())
    if not cleaned:
        raise CommsError(f"{label} cannot be empty.")
    return cleaned


def _slug(text: str, fallback: str) -> str:
    s = _SLUG_RE.sub("-", text.casefold()).strip("-")[:40]
    return s or fallback


def _ics_escape(value: str) -> str:
    return (
        str(value or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "\\n")
    )


def draft_email(
    to: str,
    subject: str,
    body: str,
    *,
    data_dir: str | Path,
    now: datetime | None = None,
) -> DraftResult:
    recipient = _strip_header(to, "Recipient")
    if not _EMAIL_RE.fullmatch(recipient):
        raise CommsError(f"Invalid email address {recipient!r}.")
    clean_subject = _strip_header(subject, "Subject")[:160]
    clean_body = str(body or "").strip()
    if not clean_body:
        raise CommsError("Email body cannot be empty.")
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%d-%H%M%S")
    out_dir = Path(data_dir) / "drafts" / "email"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{stamp}-{_slug(clean_subject, 'email')}.md"
    content = (
        f"---\n"
        f"to: {recipient}\n"
        f"subject: {clean_subject}\n"
        f"status: draft (not sent)\n"
        f"---\n\n"
        f"{clean_body}\n"
    )
    path.write_text(content, encoding="utf-8")
    return DraftResult(
        kind="email",
        path=path,
        title=clean_subject,
        summary=f"Drafted email to {recipient}: {clean_subject}",
    )


def draft_event(
    title: str,
    start_iso: str,
    *,
    duration_minutes: int = 30,
    location: str = "",
    notes: str = "",
    data_dir: str | Path,
    now: datetime | None = None,
) -> DraftResult:
    clean_title = _strip_header(title, "Event title")[:120]
    if duration_minutes < 5 or duration_minutes > 720:
        raise CommsError("Duration must be between 5 and 720 minutes.")
    try:
        start = datetime.fromisoformat(str(start_iso).strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise CommsError(f"Invalid start time {start_iso!r}; use ISO format like 2026-12-26T14:00:00Z.") from exc
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    start_utc = start.astimezone(timezone.utc)
    end_utc = start_utc + timedelta(minutes=duration_minutes)
    created = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    fmt = "%Y%m%dT%H%M%SZ"
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//skydive-mac//freefall-extras//EN",
        "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@freefall.local",
        f"DTSTAMP:{created.strftime(fmt)}",
        f"DTSTART:{start_utc.strftime(fmt)}",
        f"DTEND:{end_utc.strftime(fmt)}",
        f"SUMMARY:{_ics_escape(clean_title)}",
    ]
    if location.strip():
        lines.append(f"LOCATION:{_ics_escape(_strip_header(location, 'Location')[:160])}")
    if notes.strip():
        lines.append(f"DESCRIPTION:{_ics_escape(notes.strip()[:1000])}")
    lines.extend(["END:VEVENT", "END:VCALENDAR", ""])
    out_dir = Path(data_dir) / "drafts" / "events"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = start_utc.strftime("%Y%m%d-%H%M")
    path = out_dir / f"{stamp}-{_slug(clean_title, 'event')}.ics"
    path.write_text("\r\n".join(lines), encoding="utf-8")
    return DraftResult(
        kind="event",
        path=path,
        title=clean_title,
        summary=f"Drafted event '{clean_title}' on {start_utc.strftime('%Y-%m-%d %H:%M UTC')} ({duration_minutes} min)",
    )


def list_drafts(data_dir: str | Path) -> list[dict[str, str]]:
    base = Path(data_dir) / "drafts"
    items: list[dict[str, str]] = []
    for kind, subdir, pattern in (("email", "email", "*.md"), ("event", "events", "*.ics")):
        folder = base / subdir
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob(pattern)):
            items.append({"kind": kind, "name": path.name, "path": str(path)})
    return items
