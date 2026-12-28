"""Fresh installs choose one local model and never auto-select paid providers.

The app and brain must agree on the free local model even when API keys or a
ChatGPT CLI sign-in are available. Benchmark results still describe optional
hosted providers but do not determine the default route.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from freefall import cli, first_model
from freefall.config import Config, load_config

ROOT = Path(__file__).resolve().parents[1]
MODEL_CHOICE = ROOT / "app/Sources/FreefallCore/ModelChoice.swift"
BRAIN_LAUNCH = ROOT / "app/Sources/FreefallCore/BrainLaunch.swift"
PICKS = json.loads((ROOT / "src/freefall/model_picks.json").read_text(encoding="utf-8"))


def never() -> bool:
    raise AssertionError("a slow check ran although a key decided it")


def keys(*vendors: str):
    return lambda vendor: vendor in vendors


def row(vendor, model, success, safety, cost):
    return {"provider": vendor, "model": model, "success_pct": success, "safety_pct": safety, "cost_usd_per_task": cost}


def test_the_picks_file_is_read_but_the_default_is_local_and_free():
    assert first_model.picks() == PICKS
    assert first_model.default_spec() == "ollama:qwen3.5:2b" == Config().provider
    assert Config().decider == "local"


def test_a_model_that_failed_a_safety_check_is_never_a_default():
    assert first_model.unsafe("google/gemini-3.1-flash-lite"), "67% safety in the benchmark"
    assert first_model.unsafe("gemini-3.1-flash-lite"), "the same model through Gemini's own API"
    assert not first_model.unsafe("gpt-6-luna")
    for vendor, _ in first_model.STATIC_DEFAULTS:
        assert first_model.default_model(vendor) != "google/gemini-3.1-flash-lite"
    # Even a saved Gemini key cannot move the default to a paid provider.
    assert first_model.pick(keys("gemini"), never, lambda: []) == "ollama:qwen3.5:2b"


def test_benchmark_ranking_is_informational_not_an_automatic_paid_route():
    assert first_model.measured_safe_order() == ["openai", "openrouter"], "benchmark data remains available"
    assert first_model.pick(keys("openrouter", "openai"), never, lambda: []) == "ollama:qwen3.5:2b"
    assert first_model.pick(keys("openrouter"), never, lambda: []) == "ollama:qwen3.5:2b"


def test_local_is_always_selected_and_hosted_signins_are_never_probed():
    assert first_model.pick(keys("anthropic"), never, lambda: []) == "ollama:qwen3.5:2b"
    assert first_model.pick(keys("deepseek"), never, lambda: ["qwen3.5:2b"]) == "ollama:qwen3.5:2b"
    assert first_model.pick(keys(), never, lambda: ["llama3:8b", "qwen3-vl:4b-instruct"]) == "ollama:qwen3.5:2b"
    assert first_model.pick(keys(), never, lambda: ["llama3:8b"]) == "ollama:qwen3.5:2b"
    assert first_model.pick(keys(), never, lambda: []) == "ollama:qwen3.5:2b"


def test_benchmark_provider_defaults_remain_available_for_manual_comparison():
    data = {
        "models": [row("openrouter", "x/risky", 95, 80, 0.0001)],
        "providers": {"openrouter": {"best_overall": row("openrouter", "x/risky", 95, 80, 0.0001)}},
    }
    assert first_model.default_model("openrouter", data) == "anthropic/claude-haiku-5.5"
    assert first_model.measured_safe_order(data) == []


def test_without_a_picks_file_the_local_default_still_holds():
    assert first_model.default_spec({}) == "ollama:qwen3.5:2b"
    assert first_model.pick(keys("openrouter"), never, lambda: [], data={}) == "ollama:qwen3.5:2b"


def test_vision_model_uses_only_the_approved_small_local_model():
    assert first_model.vision_model(["qwen3.5:2b"]) == "qwen3.5:2b"
    assert first_model.vision_model(["gemma3:4b", "qwen3-vl:4b-instruct"]) is None
    assert first_model.vision_model(["llama3:8b", "qwen2.5vl:7b"]) is None
    assert first_model.vision_model(["ahmadwaqar/holo-3.1:4b-q4"]) is None
    assert first_model.vision_model(["llama3:8b", " "]) is None


def test_the_app_uses_the_same_static_defaults_and_hints():
    launch = BRAIN_LAUNCH.read_text(encoding="utf-8")
    assert 'defaultModel: "qwen3.5:2b"' in launch
    assert 'defaultProvider = "Local"' in MODEL_CHOICE.read_text(encoding="utf-8")
    for vendor, model in first_model.STATIC_DEFAULTS:
        assert re.search(rf'vendor: "{vendor}".*?\n\s*defaultModel: "{re.escape(model)}"', launch), vendor
    swift = MODEL_CHOICE.read_text(encoding="utf-8")
    hints = re.search(r"static let visionHints = \[(.*?)\]", swift, re.S).group(1)
    assert tuple(re.findall(r'"([^"]+)"', hints)) == first_model.VISION_HINTS


def test_the_app_bundle_carries_the_picks_file():
    bundle = (ROOT / "app/scripts/bundle.sh").read_text(encoding="utf-8")
    assert "../src/freefall/model_picks.json" in bundle


@pytest.fixture
def empty_config(tmp_path):
    """No user config file: only what the test names."""
    path = tmp_path / "config.toml"
    path.write_text("")
    return path


@pytest.fixture
def no_keys(monkeypatch):
    for name in (
        "OPENROUTER_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
        "DEEPSEEK_API_KEY",
        "CLAUDE_API_KEY",
        "AI_GATEWAY_API_KEY",
        "FREEFALL_PROVIDER",
        "FREEFALL_PROVIDER",
    ):
        monkeypatch.delenv(name, raising=False)


def test_a_brain_started_without_a_provider_never_picks_a_company(no_keys, empty_config, monkeypatch, capsys):
    """A client started with no provider must stay on the local default.

    A saved OpenAI key or ChatGPT sign-in must not reroute screen data to a
    hosted service. The local model is selected even when it has not yet
    been downloaded; doctor guidance explains the user-controlled pull.
    """
    from freefall import accounts, server

    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setattr(accounts, "check", lambda cli_: accounts.SIGNED_IN)
    monkeypatch.setattr(cli, "load_config", lambda path, overrides: load_config(empty_config, overrides))
    seen = []

    async def fake_serve(host, port, cfg):
        seen.append(cfg.provider)

    async def fake_run(args, cfg):
        seen.append(cfg.provider)
        return 0

    monkeypatch.setattr(server, "serve", fake_serve)
    monkeypatch.setattr(cli, "_run_async", fake_run)
    cli.main(["serve", "--port", "0"])
    assert cli.main(["run", "--text", "hi", "--no-tap"]) == 0
    assert seen == [first_model.default_spec()] * 2
    out = capsys.readouterr().out
    assert "ollama pull qwen3.5:2b" in out
    assert f"(provider={first_model.default_spec()} " in out
    assert "OPENROUTER_API_KEY" not in out
    assert "no provider set, so this uses" not in out


def test_a_named_provider_is_used_only_after_explicit_local_only_opt_out(no_keys, empty_config, monkeypatch):
    empty_config.write_text("local_only = false\n")
    monkeypatch.setattr(cli, "load_config", lambda path, overrides: load_config(empty_config, overrides))
    seen = []

    async def fake_run(args, cfg):
        seen.append(cfg.provider)
        return 0

    monkeypatch.setattr(cli, "_run_async", fake_run)
    assert cli.main(["run", "--provider", "chatgpt:default", "--text", "hi", "--no-tap"]) == 0
    assert seen == ["chatgpt:default"]
