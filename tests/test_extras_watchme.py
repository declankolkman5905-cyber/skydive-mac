"""Watch me once: recorded clicks become safe, named routines."""

import pytest

from freefall.extras import watchme
from freefall.tasks.routines import MAX_STEPS, RoutineError


def test_clicks_become_press_steps_and_unknown_controls_become_plan():
    routine = watchme.routine_from_events(
        [
            {"action": "click", "role": "AXButton", "label": "Save"},
            {"action": "focus", "role": "AXTextField", "label": "Name"},
            {"action": "click", "role": "AXButton", "label": ""},
            {"action": "click", "role": "AXButton", "label": "OK", "secret": "must not be saved"},
        ],
        "Invoices",
        request="run my invoices routine",
        target="Preview",
    )
    payload = routine.payload()
    assert payload["request"] == "run my invoices routine"
    assert payload["target"] == "Preview"
    assert payload["steps"] == [
        {"action": "press", "role": "AXButton", "label": "Save"},
        {"action": "focus", "role": "AXTextField", "label": "Name"},
        {"action": "plan"},
        {"action": "press", "role": "AXButton", "label": "OK"},
    ]
    assert "secret" not in payload["steps"][-1]
    assert routine.steps[0].action == "press" and routine.steps[0].label == "Save"


def test_the_routine_targets_the_app_that_was_clicked_not_the_terminal():
    def click(app, label="OK"):
        return {"action": "press", "role": "AXButton", "label": label, "app": app}

    events = [click("Terminal"), click("Preview", "Save"), click("Finder"), click("Preview", "Export")]
    kept, target = watchme.one_app(events, teacher="Terminal")
    assert target == "Preview" and [e["label"] for e in kept] == ["Save", "Export"]
    routine = watchme.routine_from_events(kept, "Invoices", target=target)
    assert routine.target == "Preview" and len(routine.steps) == 2
    assert watchme.one_app([click("Terminal")], teacher="Terminal")[1] == "Terminal"
    assert watchme.one_app([{"action": "plan"}], teacher="Terminal") == ([{"action": "plan"}], "")


def test_empty_or_too_long_recordings_and_bad_names_are_refused():
    with pytest.raises(watchme.WatchError, match="nothing was recorded"):
        watchme.routine_from_events([], "Empty")
    with pytest.raises(watchme.WatchError, match="at most"):
        watchme.routine_from_events([{"action": "plan"}] * (MAX_STEPS + 1), "Long")
    with pytest.raises(watchme.WatchError):
        watchme.routine_from_events([{"action": "plan"}], "x" * 81)
    with pytest.raises(watchme.WatchError):
        watchme.routine_from_events([{"action": "jump"}], "Bad")


def test_routine_cannot_hold_a_secret_or_control_characters():
    with pytest.raises(watchme.WatchError):
        watchme.routine_from_events([{"action": "click", "role": "AXButton", "label": "password=hunter2"}], "Secret")
    with pytest.raises(watchme.WatchError):
        watchme.routine_from_events([{"action": "click", "role": "AXButton", "label": "bad\nline"}], "Odd")
    with pytest.raises(RoutineError):
        from freefall.tasks.routines import Routine

        Routine.read({"request": "run", "target": "App", "steps": "nope"})


def test_save_load_replace_delete(tmp_path):
    first = watchme.routine_from_events([{"action": "click", "role": "AXButton", "label": "Save"}], "Invoices")
    second = watchme.routine_from_events([{"action": "click", "role": "AXButton", "label": "Print"}], "Invoices")
    assert watchme.save(tmp_path, "Invoices", first) == "Invoices"
    assert watchme.save(tmp_path, " invoices ", second) == "invoices"
    saved = watchme.load_all(tmp_path)
    assert list(saved) == ["invoices"]
    name, routine = saved["invoices"]
    assert name == "invoices" and routine.steps[0].label == "Print"
    assert watchme.delete(tmp_path, "INVOICES") in ("invoices", "Invoices")
    assert watchme.load_all(tmp_path) == {}
    assert watchme.delete(tmp_path, "missing") is None
    assert str(tmp_path / watchme.FILE_NAME) == str(watchme.store_path(tmp_path))


def test_routine_limit_and_unreadable_file(tmp_path):
    for n in range(watchme.MAX_ROUTINES):
        routine = watchme.routine_from_events([{"action": "plan"}], f"Routine {n}")
        watchme.save(tmp_path, f"Routine {n}", routine)
    extra = watchme.routine_from_events([{"action": "plan"}], "Extra")
    with pytest.raises(watchme.WatchError, match="at most"):
        watchme.save(tmp_path, "Extra", extra)
    (tmp_path / watchme.FILE_NAME).write_text("{bad", encoding="utf-8")
    with pytest.raises(watchme.WatchError, match="unreadable"):
        watchme.load_all(tmp_path)
