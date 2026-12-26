"""Local wake-word configuration, transcript matcher, and cooldown guard.

Everything runs offline on plain transcript strings (no cloud wake-word SDK
or always-on audio upload). Pair with local Whisper / Speech recognition.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path

FILE_NAME = "wakeword.json"
DEFAULT_PHRASES: tuple[str, ...] = ("jarvis", "alfred", "hey freefall")
MAX_PHRASES = 10
MAX_PHRASE_LEN = 40
_SAFE_PHRASE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 '\-]{0,39}$")
_LEADING_FILLER = re.compile(r"^(?:ok(?:ay)?|yo|hey|hi|hello|please)[,\s]+", re.I)


class WakeWordError(ValueError):
    """Invalid wake-word setting."""


@dataclass(frozen=True)
class WakeConfig:
    enabled: bool = True
    phrases: tuple[str, ...] = DEFAULT_PHRASES
    cooldown_seconds: float = 2.0

    def as_dict(self) -> dict[str, object]:
        return {
            "enabled": self.enabled,
            "phrases": list(self.phrases),
            "cooldown_seconds": self.cooldown_seconds,
        }


@dataclass(frozen=True)
class WakeHit:
    phrase: str
    command: str


def clean_phrase(phrase: str) -> str:
    cleaned = " ".join(str(phrase or "").strip().split()).casefold()
    if not cleaned:
        raise WakeWordError("Wake phrase cannot be empty.")
    if len(cleaned) > MAX_PHRASE_LEN or not _SAFE_PHRASE.fullmatch(cleaned):
        raise WakeWordError(
            f"Invalid wake phrase {phrase!r}. Use 1-40 letters, numbers, spaces, hyphens or apostrophes."
        )
    return cleaned


def validate_phrases(phrases: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in phrases:
        p = clean_phrase(raw)
        if p not in seen:
            seen.add(p)
            out.append(p)
    if not out:
        raise WakeWordError("At least one wake phrase is required.")
    if len(out) > MAX_PHRASES:
        raise WakeWordError(f"Too many wake phrases (max {MAX_PHRASES}).")
    return tuple(out)


def load_config(data_dir: str | Path) -> WakeConfig:
    path = Path(data_dir) / FILE_NAME
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return WakeConfig()
    if not isinstance(raw, dict):
        return WakeConfig()
    enabled = bool(raw.get("enabled", True))
    raw_phrases = raw.get("phrases", list(DEFAULT_PHRASES))
    try:
        phrases = validate_phrases(raw_phrases) if isinstance(raw_phrases, list) else DEFAULT_PHRASES
    except WakeWordError:
        phrases = DEFAULT_PHRASES
    try:
        cooldown = float(raw.get("cooldown_seconds", 2.0))
    except (TypeError, ValueError):
        cooldown = 2.0
    cooldown = max(0.0, min(30.0, cooldown))
    return WakeConfig(enabled=enabled, phrases=phrases, cooldown_seconds=cooldown)


def save_config(data_dir: str | Path, config: WakeConfig) -> WakeConfig:
    phrases = validate_phrases(config.phrases)
    cooldown = max(0.0, min(30.0, float(config.cooldown_seconds)))
    validated = WakeConfig(enabled=bool(config.enabled), phrases=phrases, cooldown_seconds=cooldown)
    folder = Path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / FILE_NAME).write_text(
        json.dumps(validated.as_dict(), indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )
    return validated


def match(transcript: str, phrases: tuple[str, ...] = DEFAULT_PHRASES) -> WakeHit | None:
    """Return a WakeHit if `transcript` starts with one of the wake phrases."""
    if not isinstance(transcript, str):
        return None
    cleaned = " ".join(transcript.strip().split())
    if not cleaned:
        return None
    # Check exact phrases first (longest first so 'hey freefall' beats 'hey').
    ordered = sorted((p.casefold() for p in phrases if p.strip()), key=len, reverse=True)
    candidates = [cleaned]
    stripped = _LEADING_FILLER.sub("", cleaned)
    if stripped and stripped != cleaned:
        candidates.append(stripped)
    for candidate in candidates:
        for phrase in ordered:
            pattern = re.compile(rf"^{re.escape(phrase)}(?:\b|[,:!?.\s])\s*(.*)$", re.I)
            found = pattern.fullmatch(candidate)
            if found:
                command = found.group(1).strip(" ,:!?.-")
                return WakeHit(phrase=phrase, command=command)
    return None


class Cooldown:
    """Prevents duplicate triggers from rapid partial transcripts."""

    def __init__(self, seconds: float = 2.0) -> None:
        self.seconds = max(0.0, float(seconds))
        self._last_trigger: float | None = None

    def allow(self, now: float | None = None) -> bool:
        t = time.monotonic() if now is None else float(now)
        if self._last_trigger is not None and (t - self._last_trigger) < self.seconds:
            return False
        self._last_trigger = t
        return True

    def reset(self) -> None:
        self._last_trigger = None
