"""The freefall-extras command line works without a model or the network."""

import json

import pytest

from freefall.extras import callmode, heartbeat, modes
from freefall.extras.__main__ import main


def test_mode_command_saves_and_prints(tmp_path, capsys):
    assert main(["mode", "suit", "--data-dir", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Suit up" in out and "#E6B422" in out and 'open "Calendar"' in out
    assert modes.current(tmp_path).key == "suit"
    assert main(["mode", "--data-dir", str(tmp_path)]) == 0
    assert "current: Suit up" in capsys.readouterr().out
    assert main(["mode", "unknown", "--data-dir", str(tmp_path)]) == 2
    assert "no mode named" in capsys.readouterr().err


def test_heartbeat_command_json_with_fake_facts(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(heartbeat, "collect", lambda only: heartbeat.Snapshot(battery_percent=12))
    monkeypatch.setattr(
        heartbeat.Heartbeat, "check", lambda self, snapshot, now=None: "Battery is 12%. Plug in when you can."
    )
    assert main(["heartbeat", "--allow", "battery", "--json", "--data-dir", str(tmp_path)]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["message"].startswith("Battery is 12%")
    assert payload["battery_percent"] == 12
    assert payload["rules"]["only"] == ["battery"]
    assert main(["heartbeat", "--quiet", "bad", "--data-dir", str(tmp_path)]) == 2


def test_heartbeat_command_saves_what_the_app_may_say_and_turns_it_off(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(heartbeat, "collect", lambda only: heartbeat.Snapshot())
    folder = ["--data-dir", str(tmp_path)]
    assert main(["heartbeat", "--allow", "battery,meetings", "--quiet", "21:00-07:00", "--save", *folder]) == 0
    out = capsys.readouterr().out
    assert "battery, meetings (quiet 21:00 to 07:00)" in out and "macOS asks once" in out
    assert heartbeat.load_rules(tmp_path) == heartbeat.Rules("21:00", "07:00", ("battery", "meetings"))
    assert main(["heartbeat", "--json", *folder]) == 0  # a plain check uses the saved rules
    assert json.loads(capsys.readouterr().out)["rules"]["only"] == ["battery", "meetings"]
    assert main(["heartbeat", "--off", *folder]) == 0
    assert "Heartbeat is off" in capsys.readouterr().out and heartbeat.load_rules(tmp_path).only == ()
    assert main(["heartbeat", "--allow", "weather", "--save", *folder]) == 2


def test_memory_status_command_empty(tmp_path, capsys):
    assert main(["memory", "--data-dir", str(tmp_path), "--json", "status"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["indexed"] is False and payload["count"] == 0
    assert main(["memory", "--data-dir", str(tmp_path), "clear"]) == 0
    assert "removed" in capsys.readouterr().out.lower()


def test_routine_list_empty_and_call_plan(tmp_path, capsys, monkeypatch):
    assert main(["routine", "--data-dir", str(tmp_path), "list"]) == 0
    assert "No taught routines yet" in capsys.readouterr().out
    assert main(["routine", "--data-dir", str(tmp_path), "show", "x"]) == 1
    assert main(["routine", "--data-dir", str(tmp_path), "delete", "x"]) == 1
    capsys.readouterr()
    # Never ask the real Contacts app from a test: it would open on this Mac.
    monkeypatch.setattr(callmode, "contact_target", lambda name: "+15551234567")
    monkeypatch.setattr(callmode, "open_call", lambda url: pytest.fail("a plain call card must not open FaceTime"))
    assert main(["call", "Maya", "--json", "--data-dir", str(tmp_path)]) == 0
    card = json.loads(capsys.readouterr().out)
    assert (card["name"], card["url"], card["opened"]) == ("Maya", "facetime://+15551234567", False)
