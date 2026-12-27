import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "Sources" / "FreefallClient" / "UI"
BLUEPRINT = UI / "HoloBlueprint.swift"
ENGINE = UI / "HoloEngine.swift"
VIEW = UI / "HoloBlueprintView.swift"
GREMLIN = UI / "HoloGremlin.swift"
GREMLIN_VIEW = UI / "HoloGremlinDriveView.swift"
SWIFT_TESTS = ROOT / "app" / "Tests" / "FreefallClientTests" / "HoloGremlinTests.swift"
DOCS = ROOT / "docs" / "JARVIS_HOLOGRAM.md"

NEW_SWIFT = [GREMLIN, GREMLIN_VIEW, SWIFT_TESTS]


class GremlinDriveTests(unittest.TestCase):
    def test_gremlin_files_exist(self):
        for path in NEW_SWIFT:
            self.assertTrue(path.is_file(), f"missing {path}")
            self.assertGreater(path.stat().st_size, 300, f"empty {path}")

    def test_offline_only(self):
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

    def test_intent_and_engine_wiring(self):
        blueprint = BLUEPRINT.read_text(encoding="utf-8")
        for token in ["case .gremlin", '"gremlin"', '"gizmo"', '"driving"']:
            self.assertIn(token, blueprint, f"intent missing {token}")
        engine = ENGINE.read_text(encoding="utf-8")
        for token in [
            "return .gremlin",
            "case .gremlin: return (",
            ".gremlin: buildGremlin(spec",
            "if kind == .gremlin",
            "GREMLIN DRIVE",
            "case .gremlin: preferred =",
        ]:
            self.assertIn(token, engine, f"engine missing {token}")
        gremlin = GREMLIN.read_text(encoding="utf-8")
        for token in [
            "static func buildGremlin(",
            'dr.begin("Car"',
            'dr.begin("Gizmo"',
            'dr.begin("Wheels"',
            'dr.begin("Shelves"',
        ]:
            self.assertIn(token, gremlin, f"builder missing {token}")

    def test_view_hooks_animated_canvas(self):
        view = VIEW.read_text(encoding="utf-8")
        self.assertIn("if blueprint.kind == .gremlin", view)
        self.assertIn("HoloGremlinDriveCanvas(blueprint: blueprint", view)
        self.assertIn("reduceMotion: reduceMotion)", view)
        canvas = GREMLIN_VIEW.read_text(encoding="utf-8")
        for token in [
            "struct HoloGremlinDriveCanvas: View",
            "Canvas { context, size in",
            "reduceMotion",
            "HoloTimeline.assembleStart",
            "HoloGremlinPalette.amber",
        ]:
            self.assertIn(token, canvas, f"gremlin view missing {token}")

    def test_swift_tests_cover_gremlin(self):
        tests = SWIFT_TESTS.read_text(encoding="utf-8")
        for token in [
            "@Suite(",
            "Gremlin driving",
            ".gremlin",
            "GIZMO DRIVE",
            "GREMLIN DRIVE",
            "buildGremlin",
        ]:
            self.assertIn(token, tests, f"gremlin tests missing {token}")

    def test_docs_cover_gremlin_drive(self):
        docs = " ".join(DOCS.read_text(encoding="utf-8").lower().split())
        for phrase in [
            "gremlin drive",
            "gizmo",
            "department store",
            "reduce motion",
            "offline",
        ]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")


if __name__ == "__main__":
    unittest.main()
