"""Free extras talk only to local Ollama and refuse remote servers."""

import pytest

from freefall.extras import ollama


def test_remote_or_paid_server_is_refused_before_any_request():
    for bad in ("https://api.openai.com", "http://192.168.1.5:11434", "http://gpu-box.lan:11434", "https://ollama.com"):
        with pytest.raises(ollama.OllamaError, match="localhost"):
            ollama.ensure_local(bad)


def test_loopback_spellings_are_allowed():
    assert ollama.ensure_local("http://localhost:11434/") == "http://localhost:11434"
    assert ollama.ensure_local("http://127.0.0.1:11434") == "http://127.0.0.1:11434"
    assert ollama.ensure_local(None) == ollama.DEFAULT_BASE


def test_chat_uses_local_ollama_and_picks_a_pulled_model():
    calls = []

    def transport(method, url, payload):
        calls.append((method, url, payload))
        if url.endswith("/api/tags"):
            return {"models": [{"name": "nomic-embed-text:latest"}, {"name": "llama3.2:latest"}]}
        return {"message": {"role": "assistant", "content": "  hello  "}}

    out = ollama.chat([{"role": "user", "content": "hi"}], transport=transport)
    assert out == "hello"
    assert [c[1] for c in calls] == [
        f"{ollama.DEFAULT_BASE}/api/tags",
        f"{ollama.DEFAULT_BASE}/api/chat",
    ]
    assert calls[1][2]["model"] == "llama3.2:latest"
    assert calls[1][2]["stream"] is False


def test_chat_without_a_local_model_says_how_to_get_one():
    def transport(method, url, payload):
        return {"models": [{"name": "nomic-embed-text"}]}

    with pytest.raises(ollama.OllamaError, match="ollama pull"):
        ollama.chat([{"role": "user", "content": "hi"}], transport=transport)


def test_embed_returns_vectors_and_refuses_empty_text():
    def transport(method, url, payload):
        assert url.endswith("/api/embed")
        assert payload["model"] == "nomic-embed-text"
        return {"embeddings": [[1, 2], [3, 4]]}

    assert ollama.embed(["a", "b"], transport=transport) == [[1.0, 2.0], [3.0, 4.0]]
    assert ollama.embed([], transport=transport) == []
    with pytest.raises(ollama.OllamaError):
        ollama.embed(["ok", " "], transport=transport)
