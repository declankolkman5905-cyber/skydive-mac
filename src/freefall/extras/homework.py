"""Homework with a critic loop, using only a local Ollama model.

Four steps run in the background on this Mac: outline, draft, self-critique,
then a revision that uses the critique. The saved Markdown file ends with a
"Teacher's notes" section. No cloud model, key or paid service is used.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import ollama

MAX_TOPIC = 200
OUTLINE_WORDS = 400
DRAFT_WORDS = 900
NOTES_WORDS = 500


@dataclass(frozen=True)
class HomeworkResult:
    topic: str
    model: str
    outline: str
    draft: str
    notes: str
    final: str
    path: Path

    def summary(self) -> dict:
        return {
            "topic": self.topic,
            "model": self.model,
            "path": str(self.path),
            "steps": ["outline", "draft", "critique", "revise"],
            "words": len(self.final.split()),
        }


def _slug(topic: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", topic.casefold()).strip("-")
    return (text or "homework")[:48]


def _path_for(folder: Path, topic: str, now: datetime) -> Path:
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    base = f"{_slug(topic)}-{now.strftime('%Y%m%d-%H%M%S')}"
    path = folder / f"{base}.md"
    n = 2
    while path.exists():
        path = folder / f"{base}-{n}.md"
        n += 1
    return path


def prompts(topic: str) -> list[tuple[str, str]]:
    """The four requests, in order: outline, draft, critique, revise."""
    tutor = (
        "You are a patient, careful tutor. Answer in plain English. "
        "If the task is schoolwork, help the student understand and show the steps; "
        "never invent facts or sources."
    )
    return [
        (
            "outline",
            f"{tutor}\n\nTask: {topic}\n\nWrite a short outline for the answer (at most {OUTLINE_WORDS} words). "
            "List the main points in order.",
        ),
        (
            "draft",
            f"{tutor}\n\nTask: {topic}\n\nUse this outline to write a complete first draft "
            f"(at most {DRAFT_WORDS} words):\n\n{{outline}}",
        ),
        (
            "critique",
            f"You are a strict but fair teacher reviewing a student's draft for the task: {topic}\n\n"
            f"Find mistakes, missing steps, unclear parts and unsupported claims. List specific fixes "
            f"(at most {NOTES_WORDS} words). Do not rewrite the draft.",
        ),
        (
            "revise",
            f"{tutor}\n\nTask: {topic}\n\nRevise the draft using the teacher's notes. "
            "Output only the corrected final answer, ready to hand in.",
        ),
    ]


def run(
    topic: str,
    model: str = "",
    base_url: str | None = None,
    out_dir: str | Path | None = None,
    transport: ollama.Transport | None = None,
    now: datetime | None = None,
) -> HomeworkResult:
    """Run outline -> draft -> critique -> revise and save one Markdown file."""
    raw = topic if isinstance(topic, str) else ""
    clean = " ".join(raw.split())
    if not clean:
        raise ValueError("homework needs a topic")
    if len(clean) > MAX_TOPIC or not raw.isprintable():
        raise ValueError(f"homework topic must be one line of at most {MAX_TOPIC} characters")
    url = ollama.ensure_local(base_url)  # refuse a paid server before any work
    chosen = (model or "").strip() or ollama.pick_chat_model(url, transport)
    system = {"role": "system", "content": "You help with homework in plain English."}

    def ask(prompt: str) -> str:
        return ollama.chat([system, {"role": "user", "content": prompt}], chosen, url, transport)

    (_, outline_prompt), (_, draft_prompt), (_, critique_prompt), (_, revise_prompt) = prompts(clean)
    outline = ask(outline_prompt)
    draft = ask(draft_prompt.replace("{outline}", outline))
    notes = ask(f"{critique_prompt}\n\nDraft:\n{draft}")
    final = ask(f"{revise_prompt}\n\nDraft:\n{draft}\n\nTeacher's notes:\n{notes}")
    folder = Path(out_dir).expanduser() if out_dir else Path.home() / ".freefall" / "homework"
    path = _path_for(folder, clean, now or datetime.now())
    body = f"# {clean}\n\n{final.strip()}\n\n## Teacher's notes\n\n{notes.strip()}\n"
    path.write_text(body, encoding="utf-8")
    path.chmod(0o600)
    return HomeworkResult(clean, chosen, outline, draft, notes, final, path)
