"""The fork docs stay honest, point only to files that exist, and keep the type ratchet."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC_FILES = (
    "README.md",
    "SKYDIVE_MAC.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "docs/RECOMMENDATIONS.md",
    "docs/QUALITY.md",
)
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def test_readme_identifies_the_fork_and_points_to_the_fork_guide() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "This is the `skydive-mac` fork of Freefall." in text
    assert "[SKYDIVE_MAC.md](SKYDIVE_MAC.md)" in text
    assert "[docs/QUALITY.md](docs/QUALITY.md)" in text
    assert "kept from upstream for reference" in text
    assert "https://github.com/declankolkman5905-cyber/skydive-mac/actions/workflows/ci.yml" in text
    assert text.count("git clone https://github.com/declankolkman5905-cyber/skydive-mac") >= 2


def test_guides_do_not_claim_the_fork_was_never_compiled() -> None:
    for name in ("SKYDIVE_MAC.md", "docs/RECOMMENDATIONS.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "not been compiled" not in text, name
        assert "QUALITY.md" in text, name


def test_quality_doc_states_the_limits() -> None:
    text = (ROOT / "docs" / "QUALITY.md").read_text(encoding="utf-8")
    assert "8.5 / 10" in text
    assert "not an independent audit" in text
    assert "or a claim of 10/10" in text
    assert "What keeps it from 10/10" in text


def test_relative_markdown_links_resolve() -> None:
    missing: list[str] = []
    for name in DOC_FILES:
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        for match in LINK.finditer(text):
            target = match.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#", "/")) or "{{" in target:
                continue
            clean = target.split("#", 1)[0]
            if not clean:
                continue
            if not (path.parent / clean).resolve().exists():
                missing.append(f"{name}: {target}")
    assert not missing, "\n".join(missing)


def test_mypy_ratchet_is_enforced_and_documented() -> None:
    makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
    baseline = re.search(r"^MYPY_MAX_ERRORS := (\d+)$", makefile, re.MULTILINE)
    assert baseline, "Makefile is missing MYPY_MAX_ERRORS"
    assert int(baseline.group(1)) > 0
    assert 'if [ "$$n" -gt "$(MYPY_MAX_ERRORS)" ]' in makefile
    assert "mypy error ratchet failed" in makefile
    assert "report only, not a gate yet" not in makefile

    contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "ratchet" in contributing
    assert baseline.group(1) in contributing

    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "mypy error-count ratchet" in workflow
