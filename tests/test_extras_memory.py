"""Local memory search: collectors, chunks, embeddings and ranking."""

import json
import plistlib
import sqlite3
from email.message import EmailMessage

import pytest

from freefall.extras import memory, ollama
from freefall.extras.__main__ import main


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


def test_collect_obsidian_reads_only_visible_markdown_notes(tmp_path):
    vault = tmp_path / "Declan Vault"
    (vault / "Projects").mkdir(parents=True)
    (vault / ".obsidian" / "plugins").mkdir(parents=True)
    (vault / ".trash").mkdir()
    (vault / "Projects" / "Website security.md").write_text(
        "---\ntags: [security, learning]\n---\n# Website security\nStudy DNS and HTTPS.\n",
        encoding="utf-8",
    )
    (vault / "Projects" / "diagram.png").write_bytes(b"not markdown")
    (vault / ".obsidian" / "plugins" / "settings.md").write_text("plugin config", encoding="utf-8")
    (vault / ".trash" / "deleted.md").write_text("deleted note", encoding="utf-8")
    (vault / ".hidden.md").write_text("hidden note", encoding="utf-8")
    outside = tmp_path / "outside.md"
    outside.write_text("outside vault", encoding="utf-8")
    try:
        (vault / "linked.md").symlink_to(outside)
    except (OSError, NotImplementedError):
        pass

    docs = memory.collect_obsidian(vault)
    assert len(docs) == 1
    note = docs[0]
    assert note.source == "obsidian"
    assert note.title == "Website security"
    assert note.text.startswith("Vault note: Projects/Website security.md")
    assert "Study DNS and HTTPS." in note.text
    assert str(tmp_path) not in note.text


def test_collect_obsidian_is_opt_in_and_explicit(tmp_path):
    vault = tmp_path / "Vault"
    vault.mkdir()
    (vault / "note.md").write_text("# Local note\nPrivate knowledge.", encoding="utf-8")

    assert memory.collect(include=("obsidian",)) == []
    docs = memory.collect(include=("obsidian",), obsidian_vault=vault)
    assert [doc.title for doc in docs] == ["Local note"]
    assert memory.collect(include=("documents",), obsidian_vault=vault) == []


def test_memory_index_cli_passes_the_explicit_obsidian_vault(tmp_path, monkeypatch, capsys):
    calls = []
    vault = tmp_path / "My vault"

    def collect(include, docs_root=None, obsidian_vault=None):
        calls.append((include, docs_root, obsidian_vault))
        return [memory.Document("obsidian", "DNS", "DNS notes")]

    def build_index(documents, model, base_url, data_dir):
        assert documents[0].source == "obsidian"
        return {"items": [{"source": "obsidian"}], "count": 1}

    monkeypatch.setattr(memory, "collect", collect)
    monkeypatch.setattr(memory, "build_index", build_index)
    result = main(
        [
            "memory",
            "--data-dir",
            str(tmp_path),
            "index",
            "--include",
            "obsidian",
            "--obsidian-vault",
            str(vault),
        ]
    )
    assert result == 0
    assert calls == [(("obsidian",), None, str(vault))]
    assert "obsidian: 1" in capsys.readouterr().out


def test_collect_notes_keeps_every_line_of_a_note(monkeypatch):
    # What Notes returns: one HTML <div> per line, with line breaks between them.
    body = "<div><b>Ideas | plans</b></div>\n<div>Buy milk &amp; eggs</div>\n<div><br></div>\n<div>Call Sam</div>\n"
    out = f"Ideas | plans\x1f{body}\x1eTrip\x1f<div>Pack the tent</div>\x1eEmpty\x1f<div><br></div>\x1e\n"
    monkeypatch.setattr(memory, "_run_quiet", lambda args, timeout: out)
    docs = memory.collect_notes()
    assert [(d.title, d.text) for d in docs] == [
        ("Ideas | plans", "Ideas | plans Buy milk & eggs Call Sam"),
        ("Trip", "Pack the tent"),
    ]


def _emlx(path, message: bytes):
    # Mail's format: the size of the message, the message, then Mail's own property list.
    path.write_bytes(b"%d\n" % len(message) + message + b'<?xml version="1.0"?><plist><dict/></plist>\n')


def test_collect_mail_decodes_real_messages(tmp_path):
    plain = EmailMessage()
    plain["Subject"], plain["From"] = "Café à midi", "Zoë <zoe@example.com>"
    plain.set_content("See you at the café 😀\n", cte="base64")
    plain.add_alternative("<p>See you at the <b>café</b></p>", subtype="html")
    _emlx(tmp_path / "1.emlx", plain.as_bytes())
    markup = EmailMessage()
    markup["Subject"], markup["From"] = "Hello there", "Sam <sam@example.com>"
    markup.set_content("<style>p{}</style><p>Hi <b>friend</b> &amp; all</p>", subtype="html")
    _emlx(tmp_path / "2.emlx", markup.as_bytes())
    (tmp_path / "3.emlx").write_bytes(b"30\nContent-Type: text/plain; charset=nonsense\n\n\xff\xfe")
    docs = {d.title: d for d in memory.collect_mail(tmp_path)}
    assert "See you at the café 😀" in docs["Café à midi"].text  # not base64, not =?utf-8?...
    assert docs["Café à midi"].text.startswith("From: Zoë <zoe@example.com>\n")
    assert docs["Hello there"].text.endswith("\nHi friend & all")
    assert all("plist" not in d.text for d in docs.values()) and docs["Hello there"].source == "mail"


def test_collect_safari_bookmarks_and_cloud_tabs(tmp_path):
    def leaf(title, url, **more):
        return {"WebBookmarkType": "WebBookmarkTypeLeaf", "URLString": url, "URIDictionary": {"title": title}, **more}

    def folder(title, *children):
        return {"WebBookmarkType": "WebBookmarkTypeList", "Title": title, "Children": list(children)}

    # Safari's own layout: the file is the root folder, and Reading List is a folder in it.
    bookmarks = folder(
        "",
        {"WebBookmarkType": "WebBookmarkTypeProxy", "Title": "History", "WebBookmarkIdentifier": "History"},
        folder("BookmarksBar", leaf("Tax page", "https://example.com/tax"), leaf("Bad", "javascript:alert(1)")),
        folder("BookmarksMenu", folder("Work", leaf("Work page", "https://example.org/a"))),
        folder(
            "com.apple.ReadingList",
            leaf("Long read", "https://example.net/r", ReadingList={"PreviewText": "How tents are made"}),
        ),
    )
    plist = tmp_path / "Bookmarks.plist"
    plist.write_bytes(plistlib.dumps(bookmarks))
    tabs = tmp_path / "CloudTabs.db"
    with sqlite3.connect(tabs) as db:
        db.execute("CREATE TABLE cloud_tabs (title TEXT, url TEXT)")
        db.execute("INSERT INTO cloud_tabs VALUES ('Cloud page', 'https://cloud.example/x')")
    docs = memory.collect_safari(bookmarks=plist, cloud_tabs=tabs)
    titles = {d.title for d in docs}
    assert titles == {"Tax page", "Work page", "Long read", "Cloud page"}
    assert next(d for d in docs if d.title == "Long read").text.endswith("How tents are made")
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
