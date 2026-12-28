import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "Sources" / "FreefallClient" / "UI"
SESSION = ROOT / "app" / "Sources" / "FreefallClient" / "ClientSession.swift"
TESTS = ROOT / "app" / "Tests" / "FreefallClientTests" / "HoloBlueprintTests.swift"
DOCS = ROOT / "docs" / "JARVIS_HOLOGRAM.md"

HOLO_FILES = [
    "HoloBlueprint.swift",
    "HoloEngine.swift",
    "HoloEngineFurniture.swift",
    "HoloEngineRooms.swift",
    "HoloEngineFigures.swift",
    "HoloTimeline.swift",
    "HoloBlueprintView.swift",
    "HoloHud.swift",
    "HoloController.swift",
]


def read(path):
    return path.read_text(encoding="utf-8")


class HologramStaticTests(unittest.TestCase):
    def test_hologram_files_exist(self):
        for name in HOLO_FILES:
            path = UI / name
            self.assertTrue(path.is_file(), f"missing {path}")
            self.assertGreater(path.stat().st_size, 200, f"empty {path}")
        self.assertTrue(TESTS.is_file(), "missing Swift hologram tests")
        self.assertTrue(DOCS.is_file(), "missing hologram docs")

    def test_offline_no_network_symbols(self):
        banned = [
            "URLSession",
            "URLRequest",
            "NWConnection",
            "CFNetwork",
            "WebSocket",
            "http://",
            "https://",
            "api.openai",
        ]
        for name in HOLO_FILES:
            text = read(UI / name)
            for word in banned:
                self.assertNotIn(word, text, f"network symbol {word} in {name}")

    def test_no_paid_keys_or_telemetry(self):
        banned = [
            "OPENAI_API_KEY",
            "apiKey",
            "API_KEY",
            "sk-",
            "Bearer ",
            "analytics",
            "Telemetry",
            "posthog",
            "sentry",
            "mixpanel",
        ]
        for name in HOLO_FILES:
            text = read(UI / name)
            for word in banned:
                self.assertNotIn(word, text, f"banned token {word} in {name}")
            self.assertIsNone(
                re.search(r"\btelemetry\b", text, re.IGNORECASE),
                f"telemetry call in {name}",
            )

    def test_no_bare_state_in_new_swift(self):
        files = [UI / name for name in HOLO_FILES] + [TESTS]
        for path in files:
            text = read(path)
            self.assertIsNone(re.search(r"@State\b", text), f"bare @State in {path.name}")
            self.assertNotIn("@State(", text, f"bare @State( in {path.name}")

    def test_engine_builders_exist(self):
        engine = read(UI / "HoloEngine.swift")
        self.assertIn("static func make(from description: String) -> HoloBlueprint", engine)
        builders = [
            "buildDesk",
            "buildShelf",
            "buildChair",
            "buildCabinet",
            "buildBed",
            "buildRoom",
            "buildSuit",
            "buildRobot",
            "buildDrone",
            "buildLamp",
            "buildStand",
        ]
        others = [name for name in HOLO_FILES if name.startswith("HoloEngine")]
        other = "\n".join(read(UI / name) for name in others)
        for builder in builders:
            self.assertIn(f"static func {builder}(", other, f"missing {builder}")
            self.assertIn(f"{builder}(spec", engine, f"make() does not call {builder}")
        self.assertIn("buildBox(spec, &draft, &features, minimal: true)", engine)

    def test_timeline_phases_and_durations(self):
        timeline = read(UI / "HoloTimeline.swift")
        for line in [
            "static let link: Double = 0.7",
            "static let scan: Double = 3.1",
            "static let assemble: Double = 1.5",
            "static let ready: Double = 17.0",
            "static let release: Double = 1.2",
            "static var total: Double { link + scan + assemble + ready + release }",
        ]:
            self.assertIn(line, timeline)
        for phase in ["case link", "case scan", "case assemble", "case ready", "case release"]:
            self.assertIn(phase, timeline)
        self.assertIn("stage == .release", timeline, "callouts must fade in release")

    def test_controller_panel_is_click_through(self):
        controller = read(UI / "HoloController.swift")
        for token in [
            "styleMask: [.borderless, .nonactivatingPanel]",
            "ignoresMouseEvents = true",
            "sharingType = .none",
            "hidesOnDeactivate = false",
            "isReleasedWhenClosed = false",
            "NSWindow.Level.screenSaver.rawValue - 1",
            "override var canBecomeKey: Bool { false }",
            "Theme.Motion.reduce",
            "NSEvent.addGlobalMonitorForEvents",
            "NSEvent.addLocalMonitorForEvents",
            "event.keyCode == 53",
            "HoloTimeline.total",
            "HoloIntent.isDesignRequest",
            "HoloEngine.make(from: text)",
        ]:
            self.assertIn(token, controller, f"controller missing {token}")

    def test_session_hooks_are_wired(self):
        session = read(SESSION)
        for token in [
            "if !replay { HoloController.shared.handleRequest(text) }",
            "HoloController.shared.handleRequest(text)",
            "HoloController.shared.handleRequest(t.text)",
            "HoloController.shared.dismiss()",
            "if scope == .escape {",
            "escapePressed()",
            "EventType.liveTranscript",
            "func finishOnDevice(",
            "public func sendText(",
        ]:
            self.assertIn(token, session, f"session missing {token}")
        self.assertGreaterEqual(session.count("HoloController.shared.handleRequest("), 3)
        self.assertEqual(session.count("HoloController.shared.dismiss()"), 1)
        self.assertIn('if t.role == "user"', session)

    def test_existing_overlay_and_confirmation_untouched(self):
        session = read(SESSION)
        for token in ["case EventType.confirmRequest:", "ConfirmReply", "func userStop()", "halt(nack: .escape)"]:
            self.assertIn(token, session, f"session lost {token}")
        overlay = read(UI / "Overlay.swift")
        self.assertIn("ignoresMouseEvents", overlay)
        self.assertTrue((UI / "AlfredHologram.swift").is_file())
        self.assertTrue((UI / "AlfredHologramBadgeView.swift").is_file())

    def test_view_uses_canvas_and_timeline_view(self):
        view = read(UI / "HoloBlueprintView.swift")
        for token in ["TimelineView(", "Canvas {", "HoloTimeline.frame(", "HoloProjection.project(", "calloutsVisible"]:
            self.assertIn(token, view, f"view missing {token}")
        hud = read(UI / "HoloHud.swift")
        for token in [
            "BLUEPRINT SPEC",
            "OFFLINE BLUEPRINT",
            "AUTO-CLOSE",
            "REDUCE MOTION",
            "ESC × 2  OR  STOP  TO DISMISS",
        ]:
            self.assertIn(token, hud, f"hud missing {token}")

    def test_docs_cover_offline_and_mcp(self):
        docs = " ".join(read(DOCS).lower().split())
        for phrase in ["offline", "no network", "no api keys", "no cost", "mcp servers", "esc twice", "reduce motion"]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")

    def test_swift_tests_cover_key_behaviors(self):
        tests = read(TESTS)
        for token in [
            "@Suite(",
            "@Test(",
            "HoloIntent.isDesignRequest",
            "dimensionSpec",
            "HoloEngine.make(",
            "HoloTimeline.frame(",
            "HoloProjection.project(",
            "Reduce Motion",
            "HoloShape.box(",
        ]:
            self.assertIn(token, tests, f"Swift tests missing {token}")


if __name__ == "__main__":
    unittest.main()
