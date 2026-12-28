"""Regression tests for Prompt 2 owned-extra fixes (hermetic, offline)."""

from __future__ import annotations
import json
from pathlib import Path
import pytest
from freefall.extras import __main__ as extras_main
from freefall.extras import diagnostics, smarthome


def run_main(argv, tmp):
    # capture via parsing exit code + stdout monkeypatch is messy; call main() with capsys instead
    return extras_main.main([*argv, "--data-dir", str(tmp)])


def test_trailing_json_and_data_dir_after_home_run(capsys, tmp_path):
    smarthome.register(tmp_path, "lights", "Living Room Lights")
    code = extras_main.main(["home", "run", "lights", "--json", "--data-dir", str(tmp_path)])
    assert code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["dry_run"] is True and data["executed"] is False


def test_trailing_json_after_draft_email(capsys, tmp_path):
    code = extras_main.main(
        ["draft", "email", "maya@example.com", "Hi", "Body text", "--json", "--data-dir", str(tmp_path)]
    )
    assert code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["kind"] == "email" and Path(data["path"]).is_file()


def test_trailing_json_after_wake_check(capsys, tmp_path):
    code = extras_main.main(["wake", "check", "jarvis", "open", "notes", "--json", "--data-dir", str(tmp_path)])
    assert code == 0
    data = json.loads(capsys.readouterr().out)
    assert data["matched"] is True


def test_diag_missing_path_is_clean_error(capsys, tmp_path):
    code = extras_main.main(["diag", "--path", str(tmp_path / "does-not-exist"), "--json"])
    assert code == 2
    err = capsys.readouterr().err
    assert "Traceback" not in err and "error:" in err


def test_diag_missing_path_library_raises_value_error(tmp_path):
    with pytest.raises(ValueError):
        diagnostics.collect(tmp_path / "does-not-exist")


def test_home_confirm_failure_is_not_executed(tmp_path):
    smarthome.register(tmp_path, "lights", "Living Room Lights")

    class Failed:
        returncode = 1

    result = smarthome.run_action(tmp_path, "lights", confirm=True, runner=lambda *a, **k: Failed())
    assert result["executed"] is False and result["dry_run"] is True
    assert result["exit_code"] == 1


def test_home_confirm_runner_exception_is_not_executed(tmp_path):
    smarthome.register(tmp_path, "lights", "Living Room Lights")

    def boom(*a, **k):
        raise OSError("shortcuts missing")

    result = smarthome.run_action(tmp_path, "lights", confirm=True, runner=boom)
    assert result["executed"] is False and result["dry_run"] is True
    assert "error" in result


def test_home_confirm_success_still_executed(tmp_path):
    smarthome.register(tmp_path, "lights", "Living Room Lights")

    class Ok:
        returncode = 0

    result = smarthome.run_action(tmp_path, "lights", confirm=True, runner=lambda *a, **k: Ok())
    assert result["executed"] is True and result["exit_code"] == 0
