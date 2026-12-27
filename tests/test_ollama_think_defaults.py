"""Keep local reasoning enabled for Qwen3.5 without slowing every Ollama model."""


from freefall.config import Config
from freefall.providers.base import Message
from freefall.providers.openai_compatible import OpenAICompatibleProvider


def test_qwen35_reasoning_is_on_by_default():
    cfg = Config()
    assert cfg.ollama_think("qwen3.5:2b-q4_K_M") is True
    assert cfg.ollama_think("Qwen3.5:4b") is True


def test_other_ollama_models_keep_the_fast_default():
    cfg = Config()
    assert cfg.ollama_think("qwen3-vl:2b-instruct") is False
    assert cfg.ollama_think("llama3.2:3b") is False


def test_explicit_think_false_overrides_qwen35_default():
    cfg = Config(ollama={"think": False})
    assert cfg.ollama_think("qwen3.5:2b-q4_K_M") is False


def test_explicit_think_true_enables_any_ollama_model():
    cfg = Config(ollama={"think": True})
    assert cfg.ollama_think("qwen3-vl:2b-instruct") is True


def test_model_list_scopes_thinking():
    cfg = Config(ollama={"think": ["qwen3.5:2b-q4_K_M"]})
    assert cfg.ollama_think("qwen3.5:2b-q4_K_M") is True
    assert cfg.ollama_think("qwen3-vl:2b-instruct") is False


def test_provider_keeps_qwen35_native_thinking_enabled():
    model = "qwen3.5:2b-q4_K_M"
    cfg = Config()
    provider = OpenAICompatibleProvider(
        model,
        api_key=None,
        base_url="http://localhost:11434/v1",
        vendor="ollama",
        think_off=not cfg.ollama_think(model),
    )
    payload = provider.payload(
        [Message("system", "You are a computer-use planner."), Message("user", "Inspect the screen.")],
        [],
        1024,
    )

    assert payload["max_tokens"] == 1024
    assert "think" not in payload
    assert "reasoning_effort" not in payload
