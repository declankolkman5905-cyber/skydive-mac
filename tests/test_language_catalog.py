"""The 99-language catalogue from Opensky stays in sync across data, Python and the app."""

from __future__ import annotations

import json
import re
from pathlib import Path

from freefall.audio.stt import LANGUAGES, language_name, normalize_language

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "docs" / "languages-opensky.json").read_text(encoding="utf-8"))


def test_catalog_matches_python():
    assert len(CATALOG) == 99
    assert LANGUAGES == {entry["code"]: entry["name"] for entry in CATALOG}
    assert language_name("nl") == "Dutch" and language_name("uk") == "Ukrainian"
    assert normalize_language("pt-BR") == "pt" and language_name("pt-BR") == "Portuguese"


def test_swift_picker_offers_the_same_codes():
    swift = (ROOT / "app" / "Sources" / "FreefallCore" / "BrainLaunch.swift").read_text(encoding="utf-8")
    block = swift.split("public static let languages:", 1)[1].split("\n        ]", 1)[0]
    quoted = re.findall(r'"([^"]*)"', block)
    pairs = list(zip(quoted[0::2], quoted[1::2]))
    assert pairs[0] == ("", "Detect automatically")
    assert pairs[1:] == [(entry["code"], entry["name"]) for entry in CATALOG]
