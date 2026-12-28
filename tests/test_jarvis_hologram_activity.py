import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "Sources" / "FreefallClient" / "UI"
SESSION = ROOT / "app" / "Sources" / "FreefallClient" / "ClientSession.swift"
SWIFT_TESTS = ROOT / "app" / "Tests" / "FreefallClientTests" / "HoloActivityTests.swift"
DOCS = ROOT / "docs" / "JARVIS_HOLOGRAM.md"

NEW_FILES = ["HoloEngineActions.swift", "HoloController.swift"]


class HologramActivityTests(unittest.TestCase):
    def test_activity_files_exist(self):
        for name in NEW_FILES:
            path = UI / name
            self.assertTrue(path.is_file(), f"missing {path}")
            self.assertGreater(path.stat().st_size, 200, f"empty {path}")
        self.assertTrue(SWIFT_TESTS.is_file(), "missing Swift activity tests")

    def test_on_demand_and_activity_api(self):
        blueprint = (UI / "HoloBlueprint.swift").read_text(encoding="utf-8")
        for token in [
            "isHologramRequest",
            "holoSubject",
            "isActivityQuery",
            "isMeaningfulActivity",
        ]:
            self.assertIn(token, blueprint, f"HoloIntent missing {token}")
        actions = (UI / "HoloEngineActions.swift").read_text(encoding="utf-8")
        for token in [
            "static func buildFolder(",
            "static func buildFile(",
            "static func buildWindow(",
            "static func makeActivity(from text: String)",
        ]:
            self.assertIn(token, actions, f"actions missing {token}")
        engine = (UI / "HoloEngine.swift").read_text(encoding="utf-8")
        for token in [
            ".folder: buildFolder(spec",
            ".file: buildFile(spec",
            ".window: buildWindow(spec",
            "case .folder: return (",
            "case .file: return (",
            "case .window: return (",
        ]:
            self.assertIn(token, engine, f"engine missing {token}")

    def test_controller_shows_any_activity(self):
        controller = (UI / "HoloController.swift").read_text(encoding="utf-8")
        for token in [
            "func noteActivity(",
            "HoloIntent.isHologramRequest",
            "HoloIntent.holoSubject",
            "HoloIntent.isActivityQuery",
            "HoloEngine.makeActivity(from:",
            "lastActivity",
            "lastShownActivity",
        ]:
            self.assertIn(token, controller, f"controller missing {token}")

    def test_session_reports_activity(self):
        session = SESSION.read_text(encoding="utf-8")
        for token in [
            'HoloController.shared.noteActivity(l.detail ?? "")',
            "HoloController.shared.noteActivity(first.line)",
            "HoloController.shared.noteActivity(s.text)",
            "HoloController.shared.noteActivity(t.text)",
            "HoloController.shared.noteActivity(t.title)",
        ]:
            self.assertIn(token, session, f"session missing {token}")
        self.assertGreaterEqual(session.count("HoloController.shared.noteActivity("), 5)

    def test_new_swift_has_no_bare_state(self):
        for path in [UI / "HoloEngineActions.swift", SWIFT_TESTS]:
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"@State\b", text), f"bare @State in {path.name}")

    def test_swift_activity_tests_cover_new_kinds(self):
        tests = SWIFT_TESTS.read_text(encoding="utf-8")
        for token in [
            "@Suite(",
            "isHologramRequest",
            "holoSubject",
            ".folder",
            ".file",
            ".window",
            "makeActivity",
        ]:
            self.assertIn(token, tests, f"Swift activity tests missing {token}")

    def test_docs_cover_on_demand_and_activity(self):
        docs = " ".join(DOCS.read_text(encoding="utf-8").lower().split())
        for phrase in [
            "on demand",
            "hologram of",
            "what are you doing",
            "new folder",
            "activity",
            "no network",
            "no api keys",
            "no cost",
        ]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")


if __name__ == "__main__":
    unittest.main()
