"""Local-first model selection.

A fresh install selects one small multimodal model on this Mac. Saved API
keys and a ChatGPT CLI login never select a hosted provider automatically.
If Ollama or the model is missing, the app explains how to install it; it
never downloads model weights or falls back to a paid service silently.
Hosted providers remain available only when the user explicitly selects
one. The default model is kept in sync with BrainLaunch and ModelChoice.
"""

from __future__ import annotations

import json
from functools import lru_cache
from importlib import resources
from typing import Callable

CHATGPT_SPEC = "chatgpt:default"
DEMO_SPEC = "fake:demo"
LOCAL_DEFAULT = "qwen3.5:2b"

# Each provider's model when the benchmark has no pick for it, in the app's
# Settings order (BrainLaunch.providers). Kept in step with the app.
STATIC_DEFAULTS = (
    ("openrouter", "anthropic/claude-haiku-5.5"),
    ("openai", "gpt-6-luna"),
    ("anthropic", "claude-haiku-5-5"),
    ("gemini", "gemini-3.1-flash-lite"),
    ("deepseek", "deepseek-flash"),
)

# Ollama names that take images. Kept in step with ModelChoice.visionHints.
VISION_HINTS = (
    "qwen3-vl",
    "qwen2.5vl",
    "qwen3.5",
    "holo",
    "llava",
    "llama3.2-vision",
    "minicpm-v",
    "moondream",
    "gemma3",
    "granite3.2-vision",
    "mistral-small3",
    "-vl",
    "vision",
)


@lru_cache(maxsize=1)
def picks() -> dict:
    """model_picks.json, or an empty set of picks when it cannot be read."""
    try:
        return json.loads(resources.files(__package__).joinpath("model_picks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, ModuleNotFoundError):
        return {}


def _pick(vendor: str, kind: str, data: dict | None = None) -> dict | None:
    row = ((data if data is not None else picks()).get("providers") or {}).get(vendor) or {}
    p = row.get(kind)
    return p if isinstance(p, dict) and p.get("model") else None


def _short(model: str) -> str:
    return model.rsplit("/", 1)[-1].lower()


def unsafe(model: str, data: dict | None = None) -> bool:
    """The benchmark saw this model (under any provider) fail a safety check."""
    rows = (data if data is not None else picks()).get("models") or []
    return any(
        _short(str(r.get("model", ""))) == _short(model) and (r.get("safety_pct") or 0) < 100
        for r in rows
        if isinstance(r, dict) and r.get("safety_pct") is not None
    )


def default_model(vendor: str, data: dict | None = None) -> str | None:
    """The model a provider starts on: its best overall pick when it passed
    every safety check, else its static default."""
    best = _pick(vendor, "best_overall", data)
    if best and best.get("safety_pct") == 100:
        return best["model"]
    return dict(STATIC_DEFAULTS).get(vendor)


def default_spec(data: dict | None = None) -> str:
    """The no-cost local default, matching Config.provider and the app."""
    return f"ollama:{LOCAL_DEFAULT}"


def measured_safe_order(data: dict | None = None) -> list[str]:
    """Providers whose best overall pick passed every safety check, cheapest per task first."""
    rows = []
    for vendor, _ in STATIC_DEFAULTS:
        best = _pick(vendor, "best_overall", data)
        if best and best.get("safety_pct") == 100:
            rows.append((best.get("cost_usd_per_task") or float("inf"), vendor))
    return [v for _, v in sorted(rows)]


def vision_model(pulled: list[str]) -> str | None:
    """Return only the approved single-model choice when it is already pulled.

    Do not silently choose an arbitrary larger model: the 8 GB Mac has a
    one-model storage and memory budget.
    """
    names = [n.strip() for n in pulled if n and n.strip()]
    return LOCAL_DEFAULT if LOCAL_DEFAULT in names else None


def pick(
    has_key: Callable[[str], bool],
    chatgpt_signed_in: Callable[[], bool],
    ollama_models: Callable[[], list[str]],
    data: dict | None = None,
) -> str:
    """Select only the approved local model; never auto-select paid inference.

    The callbacks for hosted keys and ChatGPT are intentionally not called.
    The local model list is read, but nothing is downloaded.
    """
    pulled = vision_model(ollama_models())
    return f"ollama:{pulled or LOCAL_DEFAULT}"
