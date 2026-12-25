"""Watch me once: turn a few clicks into a named routine.

The routine uses the existing safe routine format (`Routine`, `Step`): a click
is saved as the Accessibility role and label it landed on, never a raw secret
or typed text. A click on something without a usable label becomes a `plan`
step, so replay asks the planner instead of guessing coordinates.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Any

from ..elements import ACTIONABLE
from ..tasks.routines import MAX_STEPS, Routine, RoutineError

FILE_NAME = "routines.json"
MAX_ROUTINES = 32
MAX_NAME = 80


class WatchError(ValueError):
    """A recording or routine this build cannot save."""


def _clean_name(name: str) -> str:
    clean = " ".join(str(name).split())
    if not clean or not clean.isprintable() or len(clean) > MAX_NAME:
        raise WatchError(f"a routine name must be printable text of 1-{MAX_NAME} characters")
    return clean


def _key(name: str) -> str:
    return _clean_name(name).casefold()


def store_path(data_dir: str | Path) -> Path:
    return Path(data_dir).expanduser() / FILE_NAME


def routine_from_events(
    events: list[dict[str, Any]],
    name: str,
    request: str = "",
    target: str = "",
) -> Routine:
    """Build and validate a replayable routine from recorded click events."""
    clean = _clean_name(name)
    req = " ".join((request or f"run my {clean} routine").split())
    tgt = " ".join((target or "this app").split())
    if not events:
        raise WatchError("nothing was recorded; click a few controls first")
    if len(events) > MAX_STEPS:
        raise WatchError(f"a routine holds at most {MAX_STEPS} steps; this recording has {len(events)}")
    steps: list[dict[str, Any]] = []
    for n, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise WatchError(f"event {n}: expected an object")
        action = str(event.get("action") or "click").strip().casefold()
        if action in ("press", "click"):
            role = str(event.get("role") or "").strip()
            label = str(event.get("label") or "").strip()
            if role in ACTIONABLE and label:
                steps.append({"action": "press", "role": role, "label": label[:200]})
            else:
                steps.append({"action": "plan"})
        elif action == "focus":
            role = str(event.get("role") or "").strip()
            label = str(event.get("label") or "").strip()
            if role in ACTIONABLE and label:
                steps.append({"action": "focus", "role": role, "label": label[:200]})
            else:
                steps.append({"action": "plan"})
        elif action == "plan":
            steps.append({"action": "plan"})
        else:
            raise WatchError(f"event {n}: unknown action {action!r}")
    try:
        return Routine.read({"request": req, "target": tgt, "steps": steps})
    except RoutineError as exc:
        raise WatchError(str(exc)) from None


def one_app(events: list[dict[str, Any]], teacher: str = "") -> tuple[list[dict[str, Any]], str]:
    """The clicks in the app that got most of them, and that app's name.

    A routine replays in one app only. Clicks on `teacher`, the terminal that
    started the recording, count only when nothing else was clicked.
    """
    apps = Counter(str(e["app"]) for e in events if e.get("app"))
    target = next((app for app, _ in apps.most_common() if app != teacher), teacher if apps[teacher] else "")
    return ([e for e in events if e.get("app") == target], target) if target else (events, "")


def _read(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as exc:
        raise WatchError(f"routines file is unreadable: {exc}") from None
    rows = data.get("routines") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise WatchError("routines file is not valid")
    return rows


def _write(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"version": 1, "routines": rows}, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def load_all(data_dir: str | Path) -> dict[str, tuple[str, Routine]]:
    """Saved routines by normalized name: {key: (display name, Routine)}."""
    path = store_path(data_dir)
    out: dict[str, tuple[str, Routine]] = {}
    for n, row in enumerate(_read(path), 1):
        if not isinstance(row, dict) or set(row) != {"name", "plan"}:
            raise WatchError(f"routine {n}: expected exactly name and plan")
        name = _clean_name(row["name"])
        try:
            out[_key(name)] = (name, Routine.read(row["plan"], where=f"routine {n} ({name!r})"))
        except RoutineError as exc:
            raise WatchError(str(exc)) from None
    return out


def save(data_dir: str | Path, name: str, routine: Routine) -> str:
    """Add or replace one named routine and return its stored name."""
    clean = _clean_name(name)
    path = store_path(data_dir)
    rows = _read(path)
    result: list[dict[str, Any]] = []
    replaced = False
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get("name"), str) and _key(row["name"]) == _key(clean):
            if not replaced:
                result.append({"name": clean, "plan": routine.payload()})
                replaced = True
        else:
            result.append(row)
    if not replaced:
        if len(result) >= MAX_ROUTINES:
            raise WatchError(f"at most {MAX_ROUTINES} routines can be saved; delete one first")
        result.append({"name": clean, "plan": routine.payload()})
    _write(path, result)
    return clean


def delete(data_dir: str | Path, name: str) -> str | None:
    """Remove a routine by name; returns the stored name, or None when absent."""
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


def record(duration_s: float = 20.0) -> tuple[list[dict[str, Any]], str]:
    """Watch clicks for a few seconds on this Mac; returns (events, app clicked in).

    Needs Accessibility (or Input Monitoring). Only the element's app, role and
    label are read; its value (typed text) is never recorded.
    """
    if duration_s <= 0 or duration_s > 600:
        raise WatchError("recording time must be between 1 and 600 seconds")
    try:
        import CoreFoundation
        import Quartz
        from ApplicationServices import (
            AXUIElementCopyAttributeValue,
            AXUIElementCopyElementAtPosition,
            AXUIElementCreateSystemWide,
            AXUIElementGetPid,
        )
    except Exception:
        raise WatchError("watching clicks needs macOS with PyObjC installed") from None

    events: list[dict[str, Any]] = []
    teacher = ""  # the app in front now is the terminal this was typed in
    try:
        from AppKit import NSWorkspace

        app = NSWorkspace.sharedWorkspace().frontmostApplication()
        teacher = str(app.localizedName() or "") if app is not None else ""
    except Exception:
        pass

    def owner(element: Any) -> str:
        """Name of the app a control belongs to."""
        try:
            from AppKit import NSRunningApplication

            err, pid = AXUIElementGetPid(element, None)
            app = NSRunningApplication.runningApplicationWithProcessIdentifier_(pid) if err == 0 else None
            return str(app.localizedName() or "") if app is not None else ""
        except Exception:
            return ""

    def attr(element: Any, name: str) -> Any:
        try:
            err, value = AXUIElementCopyAttributeValue(element, name, None)
            return value if err == 0 else None
        except Exception:
            return None

    def on_click(_proxy: Any, _kind: Any, event: Any, _ref: Any) -> Any:
        try:
            point = Quartz.CGEventGetLocation(event)
            system = AXUIElementCreateSystemWide()
            err, element = AXUIElementCopyElementAtPosition(system, float(point.x), float(point.y), None)
            if err != 0 or element is None:
                events.append({"action": "plan"})
                return event
            app = owner(element)
            role = str(attr(element, "AXRole") or "")
            title = attr(element, "AXTitle")
            desc = attr(element, "AXDescription")
            label = title if isinstance(title, str) and title.strip() else desc if isinstance(desc, str) else ""
            label = " ".join(label.split())[:200]
            if role in ACTIONABLE and label:
                events.append({"action": "press", "role": role, "label": label, "app": app})
            else:
                events.append({"action": "plan", "app": app})
        except Exception:
            events.append({"action": "plan"})
        return event

    tap = Quartz.CGEventTapCreate(
        Quartz.kCGSessionEventTap,
        Quartz.kCGHeadInsertEventTap,
        Quartz.kCGEventTapOptionListenOnly,
        Quartz.CGEventMaskBit(Quartz.kCGEventLeftMouseDown),
        on_click,
        None,
    )
    if not tap:
        raise WatchError("cannot listen for clicks; grant Accessibility or Input Monitoring to Terminal")
    source = CoreFoundation.CFMachPortCreateRunLoopSource(None, tap, 0)
    CoreFoundation.CFRunLoopAddSource(
        CoreFoundation.CFRunLoopGetCurrent(), source, CoreFoundation.kCFRunLoopCommonModes
    )
    Quartz.CGEventTapEnable(tap, True)
    deadline = time.monotonic() + duration_s
    try:
        while time.monotonic() < deadline:
            CoreFoundation.CFRunLoopRunInMode(CoreFoundation.kCFRunLoopDefaultMode, 0.1, False)
    finally:
        try:
            CoreFoundation.CFMachPortInvalidate(tap)
        except Exception:
            pass
    return one_app(events, teacher)
