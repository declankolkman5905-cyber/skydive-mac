import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "Sources" / "FreefallClient" / "UI"
BLUEPRINT = UI / "HoloBlueprint.swift"
ENGINE = UI / "HoloEngine.swift"
GREMLIN = UI / "HoloGremlin.swift"
GREMLIN_VIEW = UI / "HoloGremlinDriveView.swift"
SWIFT_TESTS = ROOT / "app" / "Tests" / "FreefallClientTests" / "HoloGremlinTests.swift"
DOCS = ROOT / "docs" / "JARVIS_HOLOGRAM.md"

NEW_SWIFT = [GREMLIN, GREMLIN_VIEW, SWIFT_TESTS]


class GremlinDriveUpgradeTests(unittest.TestCase):
    def test_upgrade_files_exist(self):
        for path in NEW_SWIFT:
            self.assertTrue(path.is_file(), f"missing {path}")
            self.assertGreater(path.stat().st_size, 300, f"empty {path}")

    def test_upgrade_stays_offline(self):
        banned = [
            "http://",
            "https://",
            "URLSession",
            "NWConnection",
            "WebSocket",
            "analytics",
            "Telemetry",
            "posthog",
            "sentry",
            "api_key",
            "apiKey",
        ]
        for path in NEW_SWIFT:
            text = path.read_text(encoding="utf-8")
            for token in banned:
                self.assertNotIn(token, text, f"{token} in {path.name}")
            self.assertIsNone(re.search(r"@State\b", text), f"bare @State in {path.name}")

    def test_intent_triggers_cover_chase_words(self):
        blueprint = BLUEPRINT.read_text(encoding="utf-8")
        for token in [
            '"chasing"',
            '"zoom"',
            '"dash"',
            '"shopping"',
            '"cart"',
            '"getaway"',
            '"runaway"',
            'lower.contains("mogwai")',
        ]:
            self.assertIn(token, blueprint, f"intent missing {token}")
        engine = ENGINE.read_text(encoding="utf-8")
        for token in [
            'words.contains("chasing")',
            'words.contains("getaway")',
            'words.contains("shopping")',
            'words.contains("kart")',
        ]:
            self.assertIn(token, engine, f"engine missing {token}")

    def test_builder_has_upgraded_parts(self):
        gremlin = GREMLIN.read_text(encoding="utf-8")
        for token in [
            'dr.begin("Aisle"',
            'dr.begin("Shelves"',
            'dr.begin("Signs"',
            'dr.begin("Lights"',
            'dr.begin("Car"',
            'dr.begin("Wheels"',
            'dr.begin("Gizmo"',
            'dr.begin("Goods"',
            "HoloShape.cone(",
            "Aisle signs",
            "Chase lights",
            "Big ears",
            "Exhaust puffs",
            "Shopping cart",
        ]:
            self.assertIn(token, gremlin, f"builder missing {token}")

    def test_canvas_has_upgraded_motion(self):
        canvas = GREMLIN_VIEW.read_text(encoding="utf-8")
        for token in [
            "HoloGremlinPalette.neon",
            '"TOYS"',
            "SPEED",
            "FULL SPEED",
            "signNames",
            "mouthOpen",
            "puffs",
            "gaugeFill",
            "reduceMotion",
        ]:
            self.assertIn(token, canvas, f"canvas missing {token}")

    def test_swift_tests_cover_upgrades(self):
        tests = SWIFT_TESTS.read_text(encoding="utf-8")
        for token in [
            "shopping cart race through a department store",
            "Gremlin chasing through the aisles at full speed",
            "Shopping cart race through a department store",
            "Aisle signs",
            "Shopping cart",
            "Goods",
            "HoloShape.cone(",
        ]:
            self.assertIn(token, tests, f"swift tests missing {token}")

    def test_docs_cover_upgrades(self):
        docs = " ".join(DOCS.read_text(encoding="utf-8").lower().split())
        for phrase in [
            "gremlin drive",
            "aisle signs",
            "speed gauge",
            "product boxes",
            "reduce motion",
            "offline",
        ]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")


if __name__ == "__main__":
    unittest.main()
