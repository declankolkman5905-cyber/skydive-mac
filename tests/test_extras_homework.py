"""Homework critic loop uses local Ollama only and saves teacher's notes."""

from datetime import datetime

import pytest

from freefall.extras import homework, ollama


def _transport(replies, calls):
    def transport(method, url, payload):
        calls.append((method, url, payload))
        if url.endswith("/api/tags"):
            return {"models": [{"name": "llama3.2:latest"}]}
        return {"message": {"role": "assistant", "content": replies[len(calls) - 2]}}

    return transport


def test_four_steps_run_in_order_and_save_teacher_notes(tmp_path):
    calls = []
    replies = ["OUTLINE", "DRAFT", "NOTES", "FINAL"]
    result = homework.run(
        "Explain fractions",
        out_dir=tmp_path,
        transport=_transport(replies, calls),
        now=datetime(2026, 12, 25, 9, 30, 0),
    )
    assert result.final == "FINAL"
    assert result.notes == "NOTES"
    assert result.draft == "DRAFT" and result.outline == "OUTLINE"
    prompts = [payload["messages"][-1]["content"] for method, url, payload in calls if url.endswith("/api/chat")]
    assert len(prompts) == 4
    assert "outline" in prompts[0]
    assert "OUTLINE" in prompts[1] and "draft" in prompts[1]
    assert "DRAFT" in prompts[2] and "strict" in prompts[2]
    assert "DRAFT" in prompts[3] and "NOTES" in prompts[3]
    assert all(url.startswith("http://127.0.0.1:11434") for method, url, payload in calls)
    saved = result.path.read_text(encoding="utf-8")
    assert saved.startswith("# Explain fractions")
    assert "FINAL" in saved
    assert "## Teacher's notes" in saved and "NOTES" in saved
    assert result.path.name.startswith("explain-fractions-20261225-093000")
    assert result.summary()["steps"] == ["outline", "draft", "critique", "revise"]


def test_second_file_does_not_overwrite_the_first(tmp_path):
    when = datetime(2026, 12, 25, 9, 30, 0)
    first = homework.run("Fractions", out_dir=tmp_path, transport=_transport(["a", "b", "c", "d"], []), now=when)
    second = homework.run("Fractions", out_dir=tmp_path, transport=_transport(["a", "b", "c", "d"], []), now=when)
    assert first.path != second.path and first.path.exists() and second.path.exists()


def test_remote_server_and_empty_topic_are_refused(tmp_path):
    with pytest.raises(ValueError):
        homework.run("   ", out_dir=tmp_path)
    with pytest.raises(ollama.OllamaError, match="localhost"):
        homework.run("Fractions", out_dir=tmp_path, base_url="https://api.openai.com/v1")
    with pytest.raises(ValueError):
        homework.run("x" * 201, out_dir=tmp_path)
    with pytest.raises(ValueError):
        homework.run("two\nlines", out_dir=tmp_path)
