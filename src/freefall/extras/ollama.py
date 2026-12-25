"""Talk only to Ollama on this Mac. No key, no cloud and no cost.

A base URL that is not loopback is refused before any request is made, so a
mistyped setting cannot send a request to a paid or remote service.
"""

from __future__ import annotations

from typing import Any, Callable
from urllib.parse import urlparse

import httpx

DEFAULT_BASE = "http://127.0.0.1:11434"
DEFAULT_EMBED_MODEL = "nomic-embed-text"
LOOPBACK = frozenset({"localhost", "127.0.0.1", "::1"})
Transport = Callable[[str, str, dict | None], dict]


class OllamaError(RuntimeError):
    """Ollama is not reachable, not on this Mac, or answered with an error."""


def ensure_local(base_url: str | None) -> str:
    """Return the clean base URL, or refuse a remote or paid server."""
    url = (base_url or DEFAULT_BASE).strip().rstrip("/")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or parsed.hostname not in LOOPBACK:
        raise OllamaError(
            "Free extras use only Ollama on this Mac (localhost). "
            "A remote or paid model server is refused so nothing can be charged."
        )
    return url


def _request(method: str, url: str, payload: dict | None, transport: Transport | None, timeout: float) -> dict:
    if transport is not None:
        try:
            out = transport(method, url, payload)
        except Exception as exc:  # tests' transport may raise anything
            raise OllamaError(f"Local Ollama request failed: {exc}") from None
        if not isinstance(out, dict):
            raise OllamaError("Local Ollama answered with something other than JSON.")
        return out
    try:
        with httpx.Client(timeout=timeout) as client:
            if method == "GET":
                response = client.get(url)
            else:
                response = client.post(url, json=payload or {})
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as exc:
        detail = ""
        try:
            body = exc.response.json()
            detail = str(body.get("error", ""))[:200] if isinstance(body, dict) else ""
        except ValueError:
            pass
        raise OllamaError(f"Local Ollama refused the request: {detail or exc}") from None
    except httpx.HTTPError as exc:
        raise OllamaError(f"Could not reach Ollama at {url}. Start it with 'ollama serve'. ({exc})") from None
    if not isinstance(data, dict):
        raise OllamaError("Local Ollama answered with something other than JSON.")
    return data


def list_models(base_url: str | None = None, transport: Transport | None = None) -> list[str]:
    """Names of the models pulled on this Mac."""
    url = ensure_local(base_url)
    data = _request("GET", f"{url}/api/tags", None, transport, 10.0)
    models = data.get("models", [])
    names: list[str] = []
    if isinstance(models, list):
        for item in models:
            if isinstance(item, dict) and isinstance(item.get("name"), str) and item["name"]:
                names.append(item["name"])
    return names


def pick_chat_model(base_url: str | None = None, transport: Transport | None = None) -> str:
    """A pulled model that can write text; refuses when no local model exists."""
    names = list_models(base_url, transport)
    text = [n for n in names if "embed" not in n.casefold()]
    if not text:
        raise OllamaError("No local Ollama model found. Run 'ollama pull llama3.2' once in Terminal (free).")
    return text[0]


def chat(
    messages: list[dict[str, str]],
    model: str = "",
    base_url: str | None = None,
    transport: Transport | None = None,
    timeout: float = 180.0,
) -> str:
    """One reply from a local Ollama model. No streaming and no tools."""
    url = ensure_local(base_url)
    if not messages or any(
        not isinstance(m, dict) or m.get("role") not in ("system", "user", "assistant") for m in messages
    ):
        raise OllamaError("A chat needs at least one system, user or assistant message.")
    chosen = (model or "").strip() or pick_chat_model(url, transport)
    payload = {
        "model": chosen,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0.3},
    }
    data = _request("POST", f"{url}/api/chat", payload, transport, timeout)
    message = data.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise OllamaError("Local Ollama returned an empty answer.")
    return content.strip()


def embed(
    texts: list[str],
    model: str = DEFAULT_EMBED_MODEL,
    base_url: str | None = None,
    transport: Transport | None = None,
    timeout: float = 120.0,
) -> list[list[float]]:
    """Vectors for text, from a local Ollama embedding model."""
    url = ensure_local(base_url)
    if not texts:
        return []
    if any(not isinstance(t, str) or not t.strip() for t in texts):
        raise OllamaError("Cannot embed empty text.")
    chosen = (model or DEFAULT_EMBED_MODEL).strip()
    payload: dict[str, Any] = {"model": chosen, "input": texts}
    data = _request("POST", f"{url}/api/embed", payload, transport, timeout)
    rows = data.get("embeddings")
    if not isinstance(rows, list) or len(rows) != len(texts):
        raise OllamaError(
            f"Local Ollama did not return embeddings for {chosen}. Run 'ollama pull {chosen}' once in Terminal (free)."
        )
    vectors: list[list[float]] = []
    for row in rows:
        if not isinstance(row, list) or not row or not all(isinstance(v, (int, float)) for v in row):
            raise OllamaError("Local Ollama returned an invalid embedding vector.")
        vectors.append([float(v) for v in row])
    return vectors
