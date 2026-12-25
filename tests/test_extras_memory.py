"""Local memory search: collectors, chunks, embeddings and ranking."""

import json
import plistlib
import sqlite3

import pytest

from freefall.extras import memory, ollama


def _tax_transport(method, url, payload):
    if url.endswith("/api/tags"):
        return {"models": [{"name": "nomic-embed-text"}, {"name": "llama3.2"}]}
    assert url.endswith("/api/embed")
    texts = payload["input"]
    return {"embeddings": [[1.0, 0.0] if "tax" in t.casefold() or "irs" in t.casefold() else [0.0, 1.0] for t in texts]}


def test_chunk_text_keeps_words_and_size():
    text = " ".join(f"word{n}" for n in range(60))
    chunks = memory.chunk_text(text, limit=100, overlap=20)
    assert len(chunks) > 1
    assert all(len(c) <= 100 for c in chunks)
    assert set(text.split()) == set(" ".join(chunks).split())
    assert memory.chunk_text("   ", limit=10) == []
    assert memory.chunk_text("short", limit=10) == ["short"]


def test_cosine_and_ranking():
    assert memory.cosine([1, 0], [1, 0]) == 1.0
    assert memory.cosine([1, 0], [0, 1]) == 0.0
    assert memory.cosine([1, 0], [1, 0, 0]) == 0.0
    assert memory.cosine([], []) == 0.0


def test_collect_documents_reads_text_files_only(tmp_path):
    (tmp_path / "tax.md").write_text("# Tax notes\n\nKeep receipts for the IRS.\n", encoding="utf-8")
    (tmp_path / "todo.txt").write_text("buy milk\n", encoding="utf-8")
    (tmp_path / "photo.png").write_bytes(b"\x89PNG")
    (tmp_path / ".hidden.md").write_text("secret", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "letter.txt").write_text("Dear Sam", encoding="utf-8")
    docs = memory.collect_documents(tmp_path)
    titles = {d.title for d in docs}
    assert titles == {"Tax notes", "todo", "letter"}
    assert all(d.source == "documents" for d in docs)
    assert memory.collect_documents(tmp_path / "missing") == []


def test_collect_notes_strips_markup(monkeypatch):
    monkeypatch.setattr(memory, "_run_quiet", lambda args, timeout: "NOTE|Ideas|<div>Buy <b>milk</b></div>\n")
    docs = memory.collect_notes()
    assert len(docs) == 1 and docs[0].title == "Ideas" and "Buy" in docs[0].text and "milk" in docs[0].text
    assert "<" not in docs[0].text


def test_collect_mail_reads_emlx(tmp_path):
    mail = tmp_path / "Mail"
    mail.mkdir()
    body = "500\nSubject: Hello there\nFrom: Sam <sam@example.com>\n\nHi <b>friend</b>\n"
    (mail / "1.emlx").write_text(body, encoding="utf-8")
    docs = memory.collect_mail(mail)
    assert len(docs) == 1
    assert docs[0].title == "Hello there"
    assert docs[0].source == "mail"
    assert "From: Sam <sam@example.com>" in docs[0].text and "Hi friend" in docs[0].text


def test_collect_safari_bookmarks_and_cloud_tabs(tmp_path):
    bookmarks = {
        "Root": {
            "Title": "Bookmarks",
            "Children": [
                {
                    "WebBookmarkType": "WebBookmarkTypeLeaf",
                    "URLString": "https://example.com/tax",
                    "URIDictionary": {"title": "Tax page"},
                },
                {
                    "WebBookmarkType": "WebBookmarkTypeList",
                    "Title": "Work",
                    "Children": [
                        {
                            "WebBookmarkType": "WebBookmarkTypeLeaf",
                            "URLString": "https://example.org/a",
                            "URIDictionary": {"title": "Work page"},
                        },
                    ],
                },
                {
                    "WebBookmarkType": "WebBookmarkTypeLeaf",
                    "URLString": "javascript:alert(1)",
                    "URIDictionary": {"title": "Bad"},
                },
            ],
        }
    }
    plist = tmp_path / "Bookmarks.plist"
    plist.write_bytes(plistlib.dumps(bookmarks))
    tabs = tmp_path / "CloudTabs.db"
    with sqlite3.connect(tabs) as db:
        db.execute("CREATE TABLE cloud_tabs (title TEXT, url TEXT)")
        db.execute("INSERT INTO cloud_tabs VALUES ('Cloud page', 'https://cloud.example/x')")
    docs = memory.collect_safari(bookmarks=plist, cloud_tabs=tabs)
    titles = {d.title for d in docs}
    assert titles == {"Tax page", "Work page", "Cloud page"}
    assert all("javascript:" not in d.text for d in docs)


def test_build_search_and_reload_index(tmp_path):
    docs = [
        memory.Document("documents", "Tax notes", "Receipts for the tax return."),
        memory.Document("documents", "Recipe", "Mix flour and water."),
        memory.Document("notes", "Meeting", "Talk about the budget."),
    ]
    index = memory.build_index(docs, embed=_tax_transport, data_dir=tmp_path)
    assert index["count"] == 3
    hits = memory.search(index, "tax return", embed=_tax_transport, k=2)
    assert hits and hits[0].title == "Tax notes" and hits[0].score > 0.9
    assert all(h.score >= 0.12 for h in hits)
    reloaded = memory.load_index(tmp_path)
    assert memory.status(tmp_path)["sources"] == {"documents": 2, "notes": 1}
    assert reloaded["model"] == ollama.DEFAULT_EMBED_MODEL
    saved = json.loads((tmp_path / memory.FILE_NAME).read_text(encoding="utf-8"))
    assert saved["version"] == 1 and len(saved["items"]) == 3
    assert "Receipts" in saved["items"][0]["text"]


def test_empty_or_remote_index_is_refused(tmp_path):
    with pytest.raises(ValueError):
        memory.build_index([], embed=_tax_transport, data_dir=tmp_path)
    with pytest.raises(ollama.OllamaError, match="localhost"):
        memory.build_index(
            [memory.Document("documents", "A", "text")],
            embed=_tax_transport,
            base_url="https://api.openai.com",
            data_dir=tmp_path,
        )
    with pytest.raises(ollama.OllamaError, match="localhost"):
        memory.build_index(
            [memory.Document("documents", "A", "text")],
            embed=_tax_transport,
            base_url="http://192.168.1.2:11434",
            data_dir=tmp_path,
        )
    with pytest.raises(ValueError, match="no memory index"):
        memory.load_index(tmp_path / "none")
    with pytest.raises(ValueError):
        memory.search({"model": "m", "items": []}, "  ", embed=_tax_transport)
