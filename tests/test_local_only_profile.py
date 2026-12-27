"""Strict local-only profile: provider routing stays on the Mac, no silent cloud fallback."""

import asyncio
import os

import pytest

from freefall import config as config_mod
from freefall.config import Config, ConfigError, load_config
from freefall.safety import egress
from freefall.server.session import LiveStartError
from test_firstrun import _session

LOCAL_PLANNER = "ollama:qwen3.5:2b-q4_K_M"
HOSTED_PLANNER = "openrouter:anthropic/claude-haiku-5.5"
HOSTED_STT = "openai:gpt-4o-mini-transcribe"
HOSTED_LIVE = "gemini-live:gemini-live-1"


@pytest.fixture
def isolated_config(monkeypatch, tmp_path):
    for name in list(os.environ):
        if name.startswith("FREEFALL_"):
            monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(config_mod, "CONFIG_PATHS", [tmp_path / "missing.toml"])
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_fresh_default_is_free_local_only_and_has_no_cloud_support_lanes(isolated_config):
    cfg = load_config()

    assert cfg.provider == LOCAL_PLANNER
    assert cfg.local_only is True
    assert cfg.decider == "local"
    assert cfg.stt == "off"
    assert cfg.live_provider == ""
    assert cfg.grounder == ""
    assert egress.screen_stays_local(cfg)


def test_local_only_selects_offline_support_lanes_and_keeps_one_local_planner(isolated_config):
    cfg = load_config(overrides={"provider": LOCAL_PLANNER, "local_only": True})

    assert cfg.provider == LOCAL_PLANNER
    assert cfg.local_only is True
    assert cfg.decider == "local"
    assert cfg.stt == "off"
    assert cfg.grounder == ""
    assert egress.screen_stays_local(cfg)
    assert any("grounder" in note for note in cfg.kept_local)


def test_local_only_refuses_a_hosted_planner_instead_of_substituting_one(isolated_config):
    with pytest.raises(ConfigError, match="requires a planner running on this Mac"):
        load_config(overrides={"provider": HOSTED_PLANNER, "local_only": True})


def test_local_only_disables_explicit_remote_speech_and_grounding(isolated_config):
    cfg = load_config(
        overrides={
            "provider": LOCAL_PLANNER,
            "stt": HOSTED_STT,
            "grounder": "gemini-computer-use:gemini-3.5-flash-lite",
            "local_only": True,
        }
    )

    assert cfg.stt == "off"
    assert cfg.grounder == ""
    assert any("speech-to-text" in note for note in cfg.kept_local)
    assert any("grounder" in note for note in cfg.kept_local)


def test_local_only_beats_a_wildcard_provider_allowlist():
    cfg = Config(
        provider=LOCAL_PLANNER,
        decider="local",
        local_only=True,
        allowed_providers=["*"],
        allowed_deciders=["*"],
    )

    with pytest.raises(ValueError, match="local-only mode"):
        egress.check("provider", HOSTED_PLANNER, cfg)
    with pytest.raises(ValueError, match="local-only mode"):
        egress.check("decider", "openai:gpt-6-luna", cfg)
    with pytest.raises(ValueError, match="local-only mode"):
        egress.check("live provider", HOSTED_LIVE, cfg)
    assert egress.check("provider", LOCAL_PLANNER, cfg) == LOCAL_PLANNER


def test_owner_cannot_override_local_only_with_a_hosted_planner():
    async def run():
        cfg = Config(provider=LOCAL_PLANNER, decider="local", stt="off", local_only=True)
        async with _session(cfg, "dry-run") as (_, session):
            session.owner = True
            with pytest.raises(ValueError, match="local-only mode"):
                await session.start("open Notes", provider=HOSTED_PLANNER)

    asyncio.run(run())


def test_owner_cannot_start_cloud_live_in_local_only_mode():
    async def run():
        cfg = Config(provider=LOCAL_PLANNER, decider="local", stt="off", local_only=True)
        async with _session(cfg, "dry-run") as (_, session):
            session.owner = True
            with pytest.raises(LiveStartError, match="local-only mode"):
                await session.live_start(HOSTED_LIVE)
            assert session.live is None

    asyncio.run(run())


def test_working_directory_config_cannot_turn_local_only_off(isolated_config, monkeypatch):
    user_config = isolated_config / "user.toml"
    working_config = isolated_config / "freefall.toml"
    user_config.write_text(f'local_only = true\nprovider = "{LOCAL_PLANNER}"\n')
    working_config.write_text("local_only = false\n")
    monkeypatch.setattr(config_mod, "CONFIG_PATHS", [user_config, config_mod.CWD_CONFIG])

    cfg = load_config()

    assert cfg.local_only is True
    assert cfg.provider == LOCAL_PLANNER
