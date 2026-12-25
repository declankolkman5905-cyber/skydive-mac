"""Call mode: brief you on a person, then open FaceTime on this Mac.

The brief comes from the local memory index. The call itself is a FaceTime
link opened by `open`; there is no paid calling service.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Callable
from urllib.parse import quote

from . import memory, ollama

MAX_NAME = 80
_SAFE_TARGET = re.compile(r"^[+0-9A-Za-z@._-]{3,120}$")
_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def clean_name(name: str) -> str:
    raw = str(name)
    if not raw.isprintable():
        raise ValueError(f"a call name must be printable text of 1-{MAX_NAME} characters")
    clean = " ".join(raw.split())
    if not clean or len(clean) > MAX_NAME:
        raise ValueError(f"a call name must be printable text of 1-{MAX_NAME} characters")
    return clean


def normalize_target(target: str | None) -> str | None:
    """A phone number or email safe for a facetime:// link, or None."""
    if not isinstance(target, str) or not target.strip():
        return None
    raw = target.strip()
    if "@" in raw:
        return raw if _EMAIL.fullmatch(raw) else None
    digits = re.sub(r"[^0-9+]", "", raw)
    if digits.count("+") > 1 or ("+" in digits and not digits.startswith("+")):
        return None
    return digits if len(digits) >= 3 and _SAFE_TARGET.fullmatch(digits) else None


def facetime_url(target: str | None) -> str:
    """A FaceTime link to a phone number or email, or the FaceTime app."""
    safe = normalize_target(target)
    return "facetime://" + quote(safe, safe="+@.-_") if safe else "facetime://"


def contact_target(name: str, run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> str | None:
    """First phone number or email for `name` in Contacts, if macOS allows it."""
    # The name is an argument, never part of the script, so any alphabet works
    # and no name can add a command.
    script = """
on run argv
set wanted to item 1 of argv
tell application "Contacts"
  set matches to (every person whose name contains wanted)
  repeat with p in matches
    try
      set v to value of first phone of p
      if v is not missing value and v is not "" then return v
    end try
    try
      set v to value of first email of p
      if v is not missing value and v is not "" then return v
    end try
  end repeat
end tell
return ""
end run
"""
    args = ["osascript", "-e", script, "--", clean_name(name)]
    try:
        result = run(args, capture_output=True, text=True, timeout=6.0, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return normalize_target(str(result.stdout or ""))


def brief(
    name: str,
    data_dir: str | Path,
    search_fn: Callable[[str], list[str]] | None = None,
) -> str:
    """A short card from the local memory index about `name`, or an empty string."""
    if search_fn is not None:
        lines = [line.strip() for line in search_fn(name) if line.strip()]
        return "\n".join(f"- {line[:300]}" for line in lines[:3])
    try:
        index = memory.load_index(data_dir)
        hits = memory.search(index, name, k=3)
    except (ValueError, ollama.OllamaError):
        return ""
    lines = []
    for hit in hits:
        snippet = " ".join(hit.text.split())[:200]
        lines.append(f"- {hit.title} ({hit.source}): {snippet}")
    return "\n".join(lines)


def prepare(
    name: str,
    data_dir: str | Path,
    search_fn: Callable[[str], list[str]] | None = None,
    contact_fn: Callable[[str], str | None] | None = None,
) -> dict:
    """Everything a call card needs: brief, FaceTime link and plain-word plan."""
    clean = clean_name(name)
    card = brief(clean, data_dir, search_fn)
    target = (contact_fn or contact_target)(clean) if contact_fn is not None else contact_target(clean)
    url = facetime_url(target)
    say = f"Calling {clean}." + (" Here is your brief." if card else "")
    return {
        "name": clean,
        "target": target,
        "url": url,
        "brief": card,
        "say": say,
        "plan": [f'say "{say}"', f"open {url}"],
        "transcript": False,
    }


def open_call(url: str, run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> bool:
    """Open the FaceTime link. Only works on macOS; returns whether `open` worked."""
    if sys.platform != "darwin":
        return False
    try:
        result = run(["open", url], capture_output=True, text=True, timeout=8.0, check=False)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0
