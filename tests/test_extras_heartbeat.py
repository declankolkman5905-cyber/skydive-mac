"""Proactive heartbeat: quiet hours, allow-list, cooldown and macOS parsing."""

from datetime import datetime

import pytest

from freefall.extras import heartbeat


def _at(hour, minute=0):
    return datetime(2026, 12, 25, hour, minute)


def test_quiet_hours_wrap_midnight():
    assert heartbeat.in_quiet_hours(_at(23), "22:00", "08:00")
    assert heartbeat.in_quiet_hours(_at(7, 30), "22:00", "08:00")
    assert not heartbeat.in_quiet_hours(_at(12), "22:00", "08:00")
    assert heartbeat.in_quiet_hours(_at(12), "12:00", "13:00")
    assert not heartbeat.in_quiet_hours(_at(12), "08:00", "08:00")


def test_bad_rules_and_times_are_rejected():
    with pytest.raises(ValueError):
        heartbeat.Rules(quiet_start="25:00")
    with pytest.raises(ValueError):
        heartbeat.Rules(only=("weather",))
    with pytest.raises(ValueError):
        heartbeat.Rules(meeting_minutes=-1)


def test_meeting_soon_speaks_once_per_event(tmp_path):
    rules = heartbeat.Rules(only=("meetings",), cooldown_minutes=30)
    beat = heartbeat.Heartbeat(rules, tmp_path / "hb.json")
    snap = heartbeat.Snapshot(next_event_title="Math", next_event_minutes=5, next_event_start="2026-12-25T12:05")
    assert beat.check(snap, _at(12)) == "Meeting in 5 min: Math"
    assert beat.check(snap, _at(12, 1)) is None
    later = beat.check(snap, _at(12, 45))
    assert later == "Meeting in 5 min: Math"
    other = heartbeat.Snapshot(next_event_title="Math", next_event_minutes=0, next_event_start="2026-12-26T12:05")
    assert beat.check(other, _at(12, 46)) == "Meeting now: Math"
    far = heartbeat.Snapshot(next_event_title="Math", next_event_minutes=30, next_event_start="2026-12-26T13:00")
    assert beat.check(far, _at(12, 47)) is None


def test_quiet_hours_silence_everything(tmp_path):
    beat = heartbeat.Heartbeat(heartbeat.Rules(), tmp_path / "hb.json")
    snap = heartbeat.Snapshot(battery_percent=5, next_event_title="Math", next_event_minutes=2, next_event_start="x")
    assert beat.check(snap, _at(23, 30)) is None
    assert beat.check(snap, _at(7)) is None


def test_low_battery_speaks_once_and_resets_when_charging(tmp_path):
    beat = heartbeat.Heartbeat(heartbeat.Rules(only=("battery",)), tmp_path / "hb.json")
    low = heartbeat.Snapshot(battery_percent=15)
    assert beat.check(low, _at(12)) == "Battery is 15%. Plug in when you can."
    assert beat.check(low, _at(12, 5)) is None
    assert beat.check(heartbeat.Snapshot(battery_percent=15, charging=True), _at(12, 6)) is None
    assert beat.check(low, _at(12, 7)) == "Battery is 15%. Plug in when you can."


def test_allow_list_limits_categories(tmp_path):
    only_meetings = heartbeat.Heartbeat(heartbeat.Rules(only=("meetings",)), tmp_path / "a.json")
    assert only_meetings.check(heartbeat.Snapshot(battery_percent=5), _at(12)) is None
    assert only_meetings.check(heartbeat.Snapshot(unread_mail=4), _at(12)) is None
    all_rules = heartbeat.Heartbeat(heartbeat.Rules(only=("all",)), tmp_path / "b.json")
    assert all_rules.check(heartbeat.Snapshot(unread_mail=4), _at(12)) == "4 unread emails."


def test_saved_state_stops_a_repeat_after_restart(tmp_path):
    path = tmp_path / "hb.json"
    snap = heartbeat.Snapshot(next_event_title="Dentist", next_event_minutes=4, next_event_start="2026-12-25T12:04")
    assert heartbeat.Heartbeat(heartbeat.Rules(), path).check(snap, _at(12)) == "Meeting in 4 min: Dentist"
    assert heartbeat.Heartbeat(heartbeat.Rules(), path).check(snap, _at(12, 10)) is None


def test_macos_battery_and_calendar_parsing(monkeypatch):
    pmset = (
        "Now drawing from 'Battery Power'\n -InternalBattery-0 (id=1) 14%; discharging; 3:20 remaining present: true\n"
    )
    monkeypatch.setattr(heartbeat, "_run_quiet", lambda args, timeout=4.0: pmset)
    assert heartbeat.battery() == (14, False)
    charging = "Now drawing from 'AC Power'\n -InternalBattery-0 (id=1) 80%; charging; 0:40 remaining present: true\n"
    monkeypatch.setattr(heartbeat, "_run_quiet", lambda args, timeout=4.0: charging)
    assert heartbeat.battery() == (80, True)
    monkeypatch.setattr(
        heartbeat, "_run_quiet", lambda args, timeout=4.0: "Essay|7|Friday, January 1, 2027 at 9:00:00 AM"
    )
    assert heartbeat.next_event(_at(12)) == ("Essay", 7, "Friday, January 1, 2027 at 9:00:00 AM")
    monkeypatch.setattr(heartbeat, "_run_quiet", lambda args, timeout=4.0: "")
    assert heartbeat.next_event(_at(12)) == ("", None, "")


def test_collect_combines_facts(monkeypatch):
    monkeypatch.setattr(heartbeat, "frontmost_app", lambda: "Safari")
    monkeypatch.setattr(heartbeat, "battery", lambda: (55, True))
    monkeypatch.setattr(heartbeat, "next_event", lambda now=None: ("", None, ""))
    snap = heartbeat.collect()
    assert snap.frontmost_app == "Safari" and snap.battery_percent == 55 and snap.charging is True
