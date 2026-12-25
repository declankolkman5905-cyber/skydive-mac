"""Offline-first research dossier builder.

Synthesizes local notes, files, or user-supplied source snippets into a
structured Markdown dossier saved in `<data_dir>/research/`. Makes no
unapproved network calls.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

_STOPWORDS = frozenset(
    {
        "the",
        "and",
        "for",
        "that",
        "this",
        "with",
        "from",
        "are",
        "was",
        "were",
        "have",
        "has",
        "had",
        "not",
        "but",
        "you",
        "your",
        "our",
        "their",
        "they",
        "them",
        "can",
        "will",
        "would",
        "could",
        "should",
        "into",
        "about",
        "more",
        "some",
        "when",
        "what",
        "which",
        "who",
        "how",
        "all",
        "any",
        "also",
        "than",
        "then",
        "just",
        "only",
        "over",
        "such",
        "using",
        "used",
    }
)
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-]{2,}")
_SENT_RE = re.compile(r"(?<=[.!?])\s+")
_SLUG_RE = re.compile(r"[^a-z0-9]+")


class ResearchError(ValueError):
    """Invalid dossier request."""


@dataclass(frozen=True)
class Source:
    title: str
    content: str
    origin: str = "local"


@dataclass(frozen=True)
class Dossier:
    topic: str
    path: Path
    key_terms: tuple[str, ...]
    highlights: tuple[str, ...]
    source_count: int

    def as_dict(self) -> dict[str, object]:
        return {
            "topic": self.topic,
            "path": str(self.path),
            "key_terms": list(self.key_terms),
            "highlights": list(self.highlights),
            "source_count": self.source_count,
        }


def _slug(text: str) -> str:
    return _SLUG_RE.sub("-", text.casefold()).strip("-")[:48] or "dossier"


def _extract_terms(sources: list[Source], limit: int = 8) -> tuple[str, ...]:
    counts: Counter[str] = Counter()
    for src in sources:
        for word in _WORD_RE.findall(src.content):
            lower = word.casefold()
            if lower not in _STOPWORDS and len(lower) >= 4:
                counts[lower] += 1
    return tuple(word for word, _ in counts.most_common(limit))


def _extract_highlights(sources: list[Source], terms: set[str], limit: int = 5) -> tuple[str, ...]:
    scored: list[tuple[int, str, str]] = []
    seen: set[str] = set()
    for src in sources:
        flat = " ".join(src.content.split())
        if not flat:
            continue
        for sentence in _SENT_RE.split(flat):
            s = sentence.strip()
            if len(s) < 25:
                continue
            key = s.casefold()
            if key in seen:
                continue
            seen.add(key)
            words = {w.casefold() for w in _WORD_RE.findall(s)}
            score = len(words & terms)
            if score > 0 or not scored:
                scored.append((score, src.title, s[:260]))
    scored.sort(key=lambda item: item[0], reverse=True)
    return tuple(f"[{title}] {text}" for _, title, text in scored[:limit])


def load_file_sources(paths: list[str | Path]) -> list[Source]:
    sources: list[Source] = []
    for raw in paths:
        p = Path(raw).expanduser()
        if not p.is_file():
            raise ResearchError(f"Source file not found: {p}")
        text = p.read_text(encoding="utf-8", errors="replace")
        sources.append(Source(title=p.name, content=text, origin=str(p)))
    return sources


def build_dossier(
    topic: str,
    sources: list[Source],
    *,
    data_dir: str | Path,
    max_highlights: int = 5,
    now: datetime | None = None,
) -> Dossier:
    clean_topic = " ".join(str(topic or "").strip().split())
    if not clean_topic:
        raise ResearchError("Topic cannot be empty.")
    usable = [s for s in sources if s.content.strip()]
    if not usable:
        raise ResearchError("Provide at least one non-empty source.")
    terms = _extract_terms(usable)
    highlights = _extract_highlights(usable, set(terms), limit=max(1, min(20, max_highlights)))
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d")
    out_dir = Path(data_dir) / "research"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{stamp}-{_slug(clean_topic)}.md"

    lines = [
        f"# Research Dossier: {clean_topic}",
        "",
        f"_Generated {stamp} (offline local synthesis)_",
        "",
        "## Key Terms",
        ", ".join(terms) if terms else "(none detected)",
        "",
        "## Highlights",
    ]
    for item in highlights:
        lines.append(f"- {item}")
    lines.extend(["", "## Sources"])
    for idx, src in enumerate(usable, start=1):
        lines.append(f"{idx}. **{src.title}** (`{src.origin}`)")
    lines.extend(
        [
            "",
            "## Open Questions",
            f"- What gaps remain in our current sources about {clean_topic}?",
            "- Which findings need fresh verification before acting?",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return Dossier(
        topic=clean_topic,
        path=path,
        key_terms=terms,
        highlights=highlights,
        source_count=len(usable),
    )
