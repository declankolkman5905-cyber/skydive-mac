import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUD = ROOT / "app" / "Sources" / "FreefallClient" / "UI" / "HoloHud.swift"
DOCS = ROOT / "docs" / "JARVIS_HOLOGRAM.md"


class MiniGremlinBadgeTests(unittest.TestCase):
    def test_badge_is_in_the_hud(self):
        text = HUD.read_text(encoding="utf-8")
        for token in [
            "private struct MiniGremlinBadge: View {",
            "working: frame.stage == .scan || frame.stage == .assemble",
            "ON TASK",
            "IDLE",
            "Canvas {",
            "Theme.Motion.reduce",
        ]:
            self.assertIn(token, text, f"HUD missing {token}")

    def test_badge_stays_offline_and_static(self):
        text = HUD.read_text(encoding="utf-8")
        banned = [
            "http://",
            "https://",
            "URLSession",
            "URLRequest",
            "NWConnection",
            "WebSocket",
            "apiKey",
            "API_KEY",
            "analytics",
            "Telemetry",
            "posthog",
            "sentry",
        ]
        for token in banned:
            self.assertNotIn(token, text, f"{token} in HoloHud.swift")
        self.assertIsNone(re.search(r"@State", text), "bare @State in HoloHud.swift")

    def test_docs_cover_mini_gremlin(self):
        docs = " ".join(DOCS.read_text(encoding="utf-8").lower().split())
        for phrase in ["mini gremlin badge", "on task", "idle", "reduce motion", "offline"]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")


if __name__ == "__main__":
    unittest.main()
