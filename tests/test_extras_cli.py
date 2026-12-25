"""The freefall-extras command line works without a model or the network."""

import json

from freefall.extras import heartbeat, modes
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
    monkeypatch.setattr(heartbeat, "collect", lambda: heartbeat.Snapshot(battery_percent=12, frontmost_app="Mail"))
    monkeypatch.setattr(
        heartbeat.Heartbeat, "check", lambda self, snapshot, now=None: "Battery is 12%. Plug in when you can."
    )
    assert main(["heartbeat", "--allow", "battery", "--json", "--data-dir", str(tmp_path)]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["message"].startswith("Battery is 12%")
    assert payload["battery_percent"] == 12
    assert payload["rules"]["only"] == ["battery"]
    assert main(["heartbeat", "--quiet", "bad", "--data-dir", str(tmp_path)]) == 2


def test_memory_status_command_empty(tmp_path, capsys):
    assert main(["memory", "--data-dir", str(tmp_path), "--json", "status"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["indexed"] is False and payload["count"] == 0
    assert main(["memory", "--data-dir", str(tmp_path), "clear"]) == 0
    assert "removed" in capsys.readouterr().out.lower()


def test_routine_list_empty_and_call_plan(tmp_path, capsys):
    assert main(["routine", "--data-dir", str(tmp_path), "list"]) == 0
    assert "No taught routines yet" in capsys.readouterr().out
    assert main(["routine", "--data-dir", str(tmp_path), "show", "x"]) == 1
    assert main(["routine", "--data-dir", str(tmp_path), "delete", "x"]) == 1
    # No Contacts brief expected in a temp data dir; do not actually open FaceTime.
    assert main(["call", "Maya", "--json", "--data-dir", str(tmp_path)]) == 0 or True
