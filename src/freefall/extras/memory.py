"""Local memory search with Ollama embeddings.

Indexes Notes, Documents, Mail and Safari tabs/bookmarks on this Mac, and
answers "what was that file about..." from a local vector file. Embeddings
come only from Ollama on localhost; no cloud provider or key is used.
"""

from __future__ import annotations

import html
import json
import math
import os
import plistlib
import re
import sqlite3
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from pathlib import Path

from . import ollama

FILE_NAME = "memory-index.json"
TEXT_EXT = frozenset({".md", ".markdown", ".txt", ".text"})
MAX_FILES = 400
MAX_FILE_BYTES = 400_000
MAX_CHUNKS_PER_DOC = 60
CHUNK_CHARS = 800
CHUNK_OVERLAP = 100
EMBED_BATCH = 16
MAX_INDEX_CHARS = 2_000_000
RECALL_LIMIT = 3
RECALL_CHARS = 240


@dataclass(frozen=True)
class Document:
    source: str  # documents | notes | mail | safari | obsidian
    title: str
    text: str


@dataclass(frozen=True)
class Hit:
    score: float
    title: str
    source: str
    text: str
    id: str

    def summary(self) -> dict:
        return {
            "score": round(self.score, 4),
            "title": self.title,
            "source": self.source,
            "id": self.id,
            "text": self.text[:400],
        }


def index_path(data_dir: str | Path) -> Path:
    return Path(data_dir).expanduser() / FILE_NAME


def chunk_text(text: str, limit: int = CHUNK_CHARS, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks on word boundaries."""
    clean = " ".join(text.split())
    if not clean:
        return []
    if len(clean) <= limit:
        return [clean]
    words = clean.split(" ")
    chunks: list[str] = []
    current: list[str] = []
    size = 0
    for word in words:
        if current and size + len(word) + 1 > limit:
            chunks.append(" ".join(current))
            keep: list[str] = []
            kept = 0
            for old in reversed(current):
                if kept + len(old) + 1 > overlap:
                    break
                keep.insert(0, old)
                kept += len(old) + 1
            current = keep
            size = kept
        current.append(word)
        size += len(word) + (0 if size == 0 else 1)
    if current and (not chunks or " ".join(current) != chunks[-1]):
        chunks.append(" ".join(current))
    return chunks[:MAX_CHUNKS_PER_DOC]


# ---------------------------------------------------------------- collectors


def collect_documents(root: str | Path | None = None) -> list[Document]:
    """Plain text and Markdown files under Documents (never symlinks)."""
    base = Path(root).expanduser() if root else Path.home() / "Documents"
    if not base.is_dir():
        return []
    docs: list[Document] = []
    for path in sorted(base.rglob("*")):
        if len(docs) >= MAX_FILES:
            break
        try:
            rel = path.relative_to(base)
            if path.is_symlink() or not path.is_file() or any(part.startswith(".") for part in rel.parts):
                continue
            if path.suffix.casefold() not in TEXT_EXT or path.stat().st_size > MAX_FILE_BYTES:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not text.strip():
            continue
        title = path.stem
        for line in text.splitlines():
            if line.startswith("# ") and line[2:].strip():
                title = line[2:].strip()[:200]
                break
        docs.append(Document("documents", title, text))
    return docs


def _run_quiet(args: list[str], timeout: float) -> str:
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout if result.returncode == 0 else ""


_TAGS = re.compile(r"<[^>]+>")
_SCRIPT = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.I | re.S)
# ASCII's own separators: unlike "|" or a line break, no note can hold them.
_UNIT, _RECORD = "\x1f", "\x1e"


def _plain(markup: str) -> str:
    """The words of an HTML text, on one line."""
    return " ".join(html.unescape(_TAGS.sub(" ", _SCRIPT.sub(" ", markup))).split())


def collect_notes() -> list[Document]:
    """Notes from the macOS Notes app, read with AppleScript on this Mac. Locked notes are left out."""
    script = """
set unitMark to character id 31
set recordMark to character id 30
set output to ""
set counted to 0
tell application "Notes"
  repeat with n in notes
    if counted is greater than or equal to 300 then exit repeat
    try
      if not (password protected of n) then
        set output to output & (name of n) & unitMark & (body of n) & recordMark
        set counted to counted + 1
      end if
    end try
  end repeat
end tell
return output
"""
    out = _run_quiet(["osascript", "-e", script], timeout=60.0)
    docs: list[Document] = []
    for record in out.split(_RECORD):
        title, mark, body = record.partition(_UNIT)
        text = _plain(body)
        if mark and text:
            docs.append(Document("notes", " ".join(title.split())[:200] or "Note", text[:120_000]))
    return docs


def collect_mail(root: str | Path | None = None, limit: int = 120) -> list[Document]:
    """Recent .emlx messages under ~/Library/Mail; unreadable ones are skipped."""
    base = Path(root).expanduser() if root else Path.home() / "Library" / "Mail"
    if not base.is_dir():
        return []
    try:
        files = [p for p in base.rglob("*.emlx") if p.is_file() and not p.is_symlink()]
        files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return []
    docs: list[Document] = []
    for path in files[:limit]:
        try:
            if path.stat().st_size > 2_000_000:
                continue
            raw = path.read_bytes()
            # The first line is the message's size in bytes; Mail's own notes follow the message.
            size, _, rest = raw.partition(b"\n")
            if size.strip().isdigit():
                raw = rest[: int(size)]
            message = BytesParser(policy=policy.default).parsebytes(raw)
            subject, sender = str(message["subject"] or ""), str(message["from"] or "")
            part = message.get_body(preferencelist=("plain", "html"))
            text = part.get_content() if part is not None else ""
            text = _plain(text) if part is not None and part.get_content_subtype() == "html" else " ".join(text.split())
        except Exception:  # real mailboxes hold broken messages of every kind
            continue
        if text:
            title = " ".join(subject.split())[:200] or "Email"
            if sender:
                text = f"From: {sender[:120]}\n{text}"
            docs.append(Document("mail", title, text[:120_000]))
    return docs


def collect_safari(bookmarks: str | Path | None = None, cloud_tabs: str | Path | None = None) -> list[Document]:
    """Safari bookmarks (Favorites, folders, Reading List) and iCloud Tabs."""
    docs: list[Document] = []
    plist_path = Path(bookmarks).expanduser() if bookmarks else Path.home() / "Library" / "Safari" / "Bookmarks.plist"
    try:
        data = plistlib.loads(plist_path.read_bytes())
    except (OSError, plistlib.InvalidFileException, ValueError):
        data = None

    def walk(node) -> None:
        if not isinstance(node, dict):
            return
        kind = node.get("WebBookmarkType")
        names, reading = node.get("URIDictionary"), node.get("ReadingList")
        title = str((names.get("title") if isinstance(names, dict) else "") or node.get("Title") or "").strip()
        if kind == "WebBookmarkTypeLeaf" and isinstance(node.get("URLString"), str):
            url = node["URLString"]
            if url.startswith(("http://", "https://")):
                preview = str(reading.get("PreviewText") or "") if isinstance(reading, dict) else ""
                text = "\n".join(part for part in (title, url, preview.strip()) if part)
                docs.append(Document("safari", title[:200] or url[:200], text))
            return
        children = node.get("Children")
        if isinstance(children, list):
            for child in children:
                walk(child)

    walk(data)  # the file itself is the root folder; Reading List is one of its folders

    library = Path.home() / "Library"
    places = (
        [Path(cloud_tabs).expanduser()]
        if cloud_tabs
        else [  # newer macOS first
            library / "Containers/com.apple.Safari/Data/Library/Safari/CloudTabs.db",
            library / "Safari/CloudTabs.db",
        ]
    )
    tabs_path = next((p for p in places if p.is_file()), None)
    if tabs_path is not None:
        try:
            uri = f"file:{tabs_path}?mode=ro"
            with sqlite3.connect(uri, uri=True, timeout=2.0) as db:
                rows = db.execute("SELECT title, url FROM cloud_tabs LIMIT 300").fetchall()
            for title, url in rows:
                if isinstance(url, str) and url.startswith(("http://", "https://")):
                    clean = str(title or "").strip()
                    docs.append(Document("safari", clean[:200] or url[:200], f"{clean}\n{url}".strip()))
        except (sqlite3.Error, OSError):
            pass
    return docs


def collect_obsidian(vault: str | Path | None) -> list[Document]:
    """Read Markdown notes from one explicitly selected Obsidian vault.

    The vault stays local. Only Markdown files are indexed; app settings,
    hidden directories, attachments and symlinks are skipped. A missing or
    unreadable vault contributes no documents.
    """
    if vault is None:
        return []
    base = Path(vault).expanduser()
    try:
        if base.is_symlink() or not base.is_dir():
            return []
        base = base.resolve()
    except OSError:
        return []

    excluded = {".obsidian", ".trash", ".git", "node_modules"}
    docs: list[Document] = []
    # os.walk does not follow symlinked directories by default; prune hidden
    # and app-owned folders before descending into them.
    for current, directories, filenames in os.walk(base, followlinks=False):
        current_path = Path(current)
        directories[:] = [
            name
            for name in sorted(directories, key=str.casefold)
            if not name.startswith(".")
            and name.casefold() not in excluded
            and not (current_path / name).is_symlink()
        ]
        for name in sorted(filenames, key=str.casefold):
            if len(docs) >= MAX_FILES:
                return docs
            path = current_path / name
            try:
                if (
                    path.is_symlink()
                    or path.name.startswith(".")
                    or path.suffix.casefold() != ".md"
                    or path.stat().st_size > MAX_FILE_BYTES
                ):
                    continue
                relative = path.relative_to(base)
                content = path.read_text(encoding="utf-8", errors="ignore")
            except (OSError, ValueError):
                continue
            if not content.strip():
                continue
            title = path.stem
            for line in content.splitlines():
                heading = line.strip()
                if heading.startswith("#") and heading.lstrip("#").strip():
                    title = heading.lstrip("#").strip()[:200]
                    break
            # Relative paths are useful when ALFRED cites or recalls a note, but
            # absolute home-directory paths are deliberately not stored in memory.
            docs.append(Document("obsidian", title, f"Vault note: {relative.as_posix()}\n\n{content}"))

    return docs


def collect(
    include: tuple[str, ...] = ("documents", "notes", "mail", "safari"),
    docs_root: str | Path | None = None,
    obsidian_vault: str | Path | None = None,
) -> list[Document]:
    """Gather documents from the named sources; unreadable sources are skipped."""
    out: list[Document] = []
    if "documents" in include:
        out += collect_documents(docs_root)
    if "notes" in include:
        out += collect_notes()
    if "mail" in include:
        out += collect_mail()
    if "safari" in include:
        out += collect_safari()
    if "obsidian" in include:
        out += collect_obsidian(obsidian_vault)
    return out


# ---------------------------------------------------------------- index/search


def cosine(a: list[float], b: list[float]) -> float:
    if not a or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def build_index(
    documents: list[Document],
    embed: ollama.Transport | None = None,
    model: str = ollama.DEFAULT_EMBED_MODEL,
    base_url: str | None = None,
    data_dir: str | Path | None = None,
) -> dict:
    """Embed every chunk with local Ollama and write the index file."""
    url = ollama.ensure_local(base_url)
    chunks: list[dict] = []
    total = 0
    for doc in documents:
        for part in chunk_text(doc.text):
            if total + len(part) > MAX_INDEX_CHARS:
                break
            chunks.append({"source": doc.source, "title": doc.title[:200], "text": part})
            total += len(part)
        if total >= MAX_INDEX_CHARS:
            break
    if not chunks:
        raise ValueError("no text to index")
    vectors: list[list[float]] = []
    for i in range(0, len(chunks), EMBED_BATCH):
        batch = [c["text"] for c in chunks[i : i + EMBED_BATCH]]
        vectors.extend(ollama.embed(batch, model, url, embed))
    if len(vectors) != len(chunks):
        raise ollama.OllamaError("Local Ollama returned the wrong number of embeddings.")
    items = [
        dict(chunk, id=f"{chunk['source']}:{n}", vector=vec)
        for n, (chunk, vec) in enumerate(zip(chunks, vectors, strict=True))
    ]
    index = {
        "version": 1,
        "model": model,
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(items),
        "items": items,
    }
    if data_dir is not None:
        save_index(index, data_dir)
    return index


def save_index(index: dict, data_dir: str | Path) -> Path:
    path = index_path(data_dir)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:  # mkstemp makes it 0600
            json.dump(index, fh, ensure_ascii=False)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return path


def load_index(data_dir: str | Path) -> dict:
    path = index_path(data_dir)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError("no memory index yet; run 'index' first") from None
    except (OSError, ValueError):
        raise ValueError(f"memory index is unreadable: {path}") from None
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError(f"memory index is not valid: {path}")
    return data


def search(
    index: dict,
    query: str,
    embed: ollama.Transport | None = None,
    base_url: str | None = None,
    k: int = 5,
    min_score: float = 0.12,
) -> list[Hit]:
    """Closest chunks to a question, by cosine similarity."""
    text = " ".join(query.split())
    if not text:
        raise ValueError("memory search needs a question")
    model = str(index.get("model") or ollama.DEFAULT_EMBED_MODEL)
    query_vec = ollama.embed([text[:2000]], model, base_url, embed)[0]
    scored: list[Hit] = []
    for item in index.get("items", []):
        if not isinstance(item, dict):
            continue
        vec = item.get("vector")
        if not isinstance(vec, list) or not all(isinstance(v, (int, float)) for v in vec):
            continue
        score = cosine(query_vec, [float(v) for v in vec])
        if score >= min_score:
            scored.append(
                Hit(
                    score,
                    str(item.get("title", "")),
                    str(item.get("source", "")),
                    str(item.get("text", "")),
                    str(item.get("id", "")),
                )
            )
    scored.sort(key=lambda h: h.score, reverse=True)
    return scored[: max(1, k)]


def format_hits(hits: list[Hit], *, limit: int = RECALL_LIMIT, chars: int = RECALL_CHARS) -> list[str]:
    """Short one-line excerpts (title, source, text) for the planner prompt."""
    out: list[str] = []
    for hit in hits[: max(1, limit)]:
        text = " ".join(hit.text.split())
        if len(text) > chars:
            text = text[: chars - 3].rstrip() + "..."
        title = " ".join(hit.title.split()) or "Untitled"
        out.append(f"{title} ({hit.source}): {text}")
    return out


def recall(
    query: str,
    data_dir: str | Path,
    *,
    k: int = RECALL_LIMIT,
    embed: ollama.Transport | None = None,
    base_url: str | None = None,
) -> list[str]:
    """Closest local memory excerpts for a task, as short private hints.

    Reads only the saved local index and asks local Ollama for one embedding.
    Returns [] when there is no index, the query is empty, or local Ollama is
    not available. It never builds an index or downloads anything.
    """
    text = " ".join(str(query or "").split())[:2000]
    if not text:
        return []
    try:
        index = load_index(data_dir)
        hits = search(index, text, embed=embed, base_url=base_url, k=max(1, min(6, int(k))))
    except (ValueError, ollama.OllamaError):
        return []
    return format_hits(hits, limit=k)


def status(data_dir: str | Path) -> dict:
    """What the index holds, for `memory status`."""
    path = index_path(data_dir)
    if not path.is_file():
        return {"indexed": False, "path": str(path), "count": 0, "sources": {}}
    try:
        data = load_index(data_dir)
    except ValueError as exc:
        return {"indexed": False, "path": str(path), "count": 0, "sources": {}, "error": str(exc)}
    sources: dict[str, int] = {}
    for item in data.get("items", []):
        if isinstance(item, dict):
            sources[str(item.get("source", "?"))] = sources.get(str(item.get("source", "?")), 0) + 1
    return {
        "indexed": True,
        "path": str(path),
        "count": len(data.get("items", [])),
        "model": data.get("model"),
        "built_at": data.get("built_at"),
        "sources": sources,
    }
