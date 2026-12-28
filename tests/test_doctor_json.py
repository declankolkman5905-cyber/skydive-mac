"""`freefall doctor --json` prints one report with healthy, checks and fixes."""

import json

from freefall import cli
from freefall.cli import main

ALL_OK = [
    ("Screen Recording", "ok", ""),
    ("Input Monitoring", "ok", ""),
    ("Post events", "ok", ""),
    ("Accessibility", "ok", ""),
    ("Microphone", "ok", ""),
]

NOT_RUNNING = [
    ("ollama", "not running (http://127.0.0.1:11434)"),
    ("lmstudio", "not running (http://127.0.0.1:1234/v1)"),
    ("vllm", "not running (http://127.0.0.1:8000/v1)"),
]


def _doctor_json(monkeypatch, capsys, tmp_path, provider, key=None, perms=ALL_OK):
    for name in (
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
        "CLAUDE_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "OPENROUTER_API_KEY",
        "DEEPSEEK_API_KEY",
        "TYPESAFE_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    if key:
        monkeypatch.setenv("OPENAI_API_KEY", key)
    monkeypatch.chdir(tmp_path)
    toml = tmp_path / "freefall.toml"
    # Explicit local-only opt-out: doctor is asked about a hosted provider here.
    toml.write_text(f'local_only = false\nprovider = "{provider}"\ndecider = "local"\n')

    async def fake_local(cfg):
        return list(NOT_RUNNING)

    monkeypatch.setattr(cli, "_local_servers", fake_local)
    monkeypatch.setattr(cli, "_perm_checks", lambda: list(perms))
    monkeypatch.setattr(cli, "app_selection", lambda: (None, None))
    monkeypatch.setattr(
        cli.app_status,
        "check",
        lambda: (["Freefall.app: not found in /Applications or ~/Applications (CLI only)."], [], False),
    )
    monkeypatch.setattr(cli, "_port_open", lambda host, port: True)
    monkeypatch.setattr(cli, "pointer_check", lambda cfg: ("off (optional)", None))
    monkeypatch.setattr(cli, "voice_check", lambda cfg: ("fake: (scripted)", None))
    monkeypatch.setattr(cli, "chatgpt_plan_check", lambda cfg: ("not used", None))
    monkeypatch.setattr(cli, "agent_accounts_check", lambda: [])
    code = main(["doctor", "--config", str(toml), "--json"])
    out = capsys.readouterr().out
    return code, json.loads(out), out


def _named(payload):
    return {check["name"]: check for check in payload["checks"]}


def test_doctor_json_healthy_and_hides_keys(monkeypatch, capsys, tmp_path):
    secret = "sk-test-secret-value-1234567890"
    code, payload, out = _doctor_json(monkeypatch, capsys, tmp_path, "openai:gpt-x", key=secret)
    assert code == 0 and payload["healthy"] is True and payload["fixes"] == []
    checks = _named(payload)
    assert checks["model_key"]["status"] == "ok"
    assert "openai:gpt-x" in checks["model"]["text"]
    assert checks["screen_recording_permission"]["status"] == "ok"
    assert all(c["status"] in {"ok", "missing", "warn"} for c in payload["checks"])
    assert all({"name", "status", "text", "fix"} <= set(c) for c in payload["checks"])
    assert secret not in out


def test_doctor_json_missing_model_key_exits_1(monkeypatch, capsys, tmp_path):
    code, payload, out = _doctor_json(monkeypatch, capsys, tmp_path, "openai:gpt-x")
    assert code == 1 and payload["healthy"] is False
    checks = _named(payload)
    assert checks["model_key"]["status"] == "missing"
    assert "OPENAI_API_KEY" in checks["model_key"]["text"]
    assert checks["model_key"]["fix"]
    assert any(
        "No model is reachable" in fix or "The configured model openai:gpt-x needs OPENAI_API_KEY" in fix
        for fix in payload["fixes"]
    )
    assert "sk-" not in out


def test_doctor_json_missing_permission_has_a_fix(monkeypatch, capsys, tmp_path):
    perms = [("Screen Recording", "ok", ""), ("Accessibility", "MISSING", "")]
    code, payload, _out = _doctor_json(monkeypatch, capsys, tmp_path, "openai:gpt-x", key="x", perms=perms)
    assert code == 1 and payload["healthy"] is False
    check = _named(payload)["accessibility_permission"]
    assert check["status"] == "missing"
    assert "System Settings" in check["fix"]
    assert any("Accessibility is off" in fix for fix in payload["fixes"])


def test_doctor_json_ping_failure_is_reported(monkeypatch, capsys, tmp_path):
    async def fail(spec, cfg):
        return False, "FAIL no answer"

    monkeypatch.setattr(cli, "_ping", fail)
    code, payload, _out = _doctor_json(monkeypatch, capsys, tmp_path, "openai:gpt-x", key="x")
    assert code == 0  # no --ping passed yet
    monkeypatch.chdir(tmp_path)
    toml = tmp_path / "freefall.toml"
    code = main(["doctor", "--config", str(toml), "--json", "--ping", "--ping-spec", "openai:gpt-x"])
    payload = json.loads(capsys.readouterr().out)
    assert code == 1 and payload["healthy"] is False
    check = _named(payload)["model_reply"]
    assert check["status"] == "missing" and "FAIL no answer" in check["text"]
    assert any("Check the ping result" in fix for fix in payload["fixes"])
