import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "Sources" / "FreefallClient" / "UI"
HUD = UI / "HoloHud.swift"
BUDDY = UI / "BuddyViews.swift"
BLUEPRINT = UI / "HoloBlueprint.swift"
ENGINE = UI / "HoloEngine.swift"
VIEW = UI / "HoloBlueprintView.swift"
GUNTER = UI / "HoloGunter.swift"
GUNTER_VIEW = UI / "HoloGunterDriveView.swift"
SWIFT_TESTS = ROOT / "app" / "Tests" / "FreefallClientTests" / "HoloGunterTests.swift"
DOCS = ROOT / "docs" / "JARVIS_HOLOGRAM.md"
OLD_WORDS = ["gre" + "mlin", "giz" + "mo", "mog" + "wai"]
OLD_SCENE_FILES = [
    "Holo" + OLD_WORDS[0].capitalize() + ".swift",
    "Holo" + OLD_WORDS[0].capitalize() + "DriveView.swift",
]
OLD_TEST_FILES = [
    "test_jarvis_" + OLD_WORDS[0] + ".py",
    "test_jarvis_" + OLD_WORDS[0] + "_upgrade.py",
    "test_jarvis_mini_" + OLD_WORDS[0] + ".py",
]
NEW_SWIFT = [GUNTER, GUNTER_VIEW, SWIFT_TESTS]


class GunterDriveTests(unittest.TestCase):
    def test_gunter_files_exist(self):
        for path in NEW_SWIFT:
            self.assertTrue(path.is_file(), f"missing {path}")
            self.assertGreater(path.stat().st_size, 300, f"empty {path}")
        for name in OLD_SCENE_FILES:
            self.assertFalse((UI / name).exists(), f"old scene file still present: {name}")
        for name in OLD_TEST_FILES:
            self.assertFalse((ROOT / "tests" / name).exists(), f"old test file still present: {name}")

    def test_old_names_are_gone_from_repo_sources(self):
        checked = [
            *UI.glob("*.swift"),
            *SWIFT_TESTS.parent.glob("*.swift"),
            *DOCS.parent.glob("*.md"),
            *ROOT.glob("*.md"),
            *(ROOT / "tests").glob("*.py"),
        ]
        for path in checked:
            if path == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8").lower()
            for word in OLD_WORDS:
                self.assertNotIn(word, text, f"old name {word} in {path.relative_to(ROOT)}")

    def test_gunter_stays_offline_and_static(self):
        banned = [
            "http://",
            "https://",
            "URLSession",
            "URLRequest",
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
            self.assertNotIn("@State", text, f"bare @State in {path.name}")

    def test_orb_draws_gunter_penguin(self):
        orb = BUDDY.read_text(encoding="utf-8")
        for token in [
            "Gunter, the small penguin from Adventure Time",
            "struct GunterPenguin: View",
            "GunterPenguin(state: state)",
            "static let belly",
            "static let beak",
            "GunterPalette.black",
        ]:
            self.assertIn(token, orb, f"orb missing {token}")
        self.assertNotIn("DropShape().fill(", orb, "orb still draws the old water drop")

    def test_intent_and_engine_wiring(self):
        blueprint = BLUEPRINT.read_text(encoding="utf-8")
        for token in ["case .gunter", '"gunter"', '"penguin"', '"wenk"', '"driving"']:
            self.assertIn(token, blueprint, f"intent missing {token}")
        engine = ENGINE.read_text(encoding="utf-8")
        for token in [
            "return .gunter",
            "case .gunter: return (",
            ".gunter: buildGunter(spec",
            "if kind == .gunter",
            "GUNTER DRIVE",
            "case .gunter: preferred =",
        ]:
            self.assertIn(token, engine, f"engine missing {token}")
        gunter = GUNTER.read_text(encoding="utf-8")
        for token in [
            "static func buildGunter(",
            'dr.begin("Car"',
            'dr.begin("Gunter"',
            'dr.begin("Wheels"',
            'dr.begin("Shelves"',
            "Gunter the penguin driver",
            "Pointed beak",
            "Yellow feet",
        ]:
            self.assertIn(token, gunter, f"builder missing {token}")

    def test_view_hooks_animated_canvas(self):
        view = VIEW.read_text(encoding="utf-8")
        self.assertIn("if blueprint.kind == .gunter", view)
        self.assertIn("HoloGunterDriveCanvas(blueprint: blueprint", view)
        self.assertIn("reduceMotion: reduceMotion)", view)
        canvas = GUNTER_VIEW.read_text(encoding="utf-8")
        for token in [
            "struct HoloGunterDriveCanvas: View",
            "Canvas { context, size in",
            "reduceMotion",
            "HoloTimeline.assembleStart",
            "HoloGunterPalette.amber",
            "HoloGunterPalette.neon",
            '"TOYS"',
            "SPEED",
            "FULL SPEED",
            "signNames",
            "mouthOpen",
            "puffs",
            "gaugeFill",
            "speedLines",
        ]:
            self.assertIn(token, canvas, f"canvas missing {token}")

    def test_badge_is_gunter(self):
        hud = HUD.read_text(encoding="utf-8")
        for token in [
            "private struct MiniGunterBadge: View {",
            "MiniGunterBadge(working:",
            "ON TASK",
            "IDLE",
            "Canvas {",
            "Theme.Motion.reduce",
        ]:
            self.assertIn(token, hud, f"HUD missing {token}")
        self.assertNotIn("Mini" + OLD_WORDS[0].capitalize(), hud, "old badge name in HUD")
        banned = ["http://", "https://", "URLSession", "apiKey", "API_KEY", "analytics", "Telemetry"]
        for token in banned:
            self.assertNotIn(token, hud, f"{token} in HoloHud.swift")
        self.assertNotIn("@State", hud, "bare @State in HoloHud.swift")

    def test_swift_tests_cover_gunter(self):
        tests = SWIFT_TESTS.read_text(encoding="utf-8")
        for token in [
            "@Suite(",
            "Gunter drive hologram",
            ".gunter",
            "GUNTER DRIVE",
            "buildGunter",
            "Aisle signs",
            "Shopping cart",
            "Full speed",
        ]:
            self.assertIn(token, tests, f"gunter tests missing {token}")

    def test_docs_cover_gunter(self):
        docs = " ".join(DOCS.read_text(encoding="utf-8").lower().split())
        for phrase in [
            "gunter drive",
            "adventure time",
            "wenk",
            "black",
            "flat white belly",
            "pointed yellow beak",
            "yellow feet with three toes",
            "companion orb is gunter",
            "gunter badge",
            "reduce motion",
            "offline",
            "no network",
            "no api keys",
            "no cost",
        ]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")


if __name__ == "__main__":
    unittest.main()
