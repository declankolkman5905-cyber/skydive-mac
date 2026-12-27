import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HUD = ROOT / "app/Sources/FreefallClient/UI/HoloHud.swift"
DOCS = ROOT / "docs/JARVIS_HOLOGRAM.md"
TEST = ROOT / "tests/test_jarvis_mini_gremlin.py"

BADGE = '''private struct MiniGremlinBadge: View {
    let working: Bool
    let time: Double

    var body: some View {
        let reduce = Theme.Motion.reduce
        let t = reduce ? 0 : time
        let bob: CGFloat = working && !reduce ? CGFloat(sin(t * 6.0)) * 1.8 : 0
        let blink = !working && !reduce && sin(t * 1.7) > 0.94
        VStack(spacing: 3) {
            Canvas { context, size in
                draw(context: &context, size: size, blink: blink)
            }
            .frame(width: 42, height: 38)
            .offset(y: -bob)
            Text(working ? "ON TASK" : "IDLE")
                .font(.system(size: 8, weight: .bold, design: .monospaced))
                .foregroundStyle((working ? HoloHudPalette.amber : HoloHudPalette.cyan).opacity(0.9))
        }
        .accessibilityHidden(true)
    }

    private func draw(context: inout GraphicsContext, size: CGSize, blink: Bool) {
        let w = size.width
        let h = size.height
        let cx = w * 0.5
        let cy = h * 0.54
        let r = min(w, h) * 0.29
        let lift: CGFloat = working ? 0.30 : 0.0

        var ears = Path()
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            ears.move(to: CGPoint(x: cx + s * r * 0.45, y: cy - r * 0.55))
            ears.addLine(to: CGPoint(x: cx + s * r * (1.7 + lift), y: cy - r * (2.1 + lift)))
            ears.addLine(to: CGPoint(x: cx + s * r * 0.95, y: cy - r * 0.10))
            ears.closeSubpath()
        }
        context.fill(ears, with: .color(HoloHudPalette.amber.opacity(0.18)))
        context.stroke(ears, with: .color(HoloHudPalette.amber.opacity(0.92)), lineWidth: 1.2)

        let head = Path(ellipseIn: CGRect(x: cx - r, y: cy - r, width: r * 2, height: r * 2))
        context.fill(head, with: .color(HoloHudPalette.deep.opacity(0.85)))
        context.stroke(head, with: .color(HoloHudPalette.ice.opacity(0.95)), lineWidth: 1.4)

        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let ex = cx + s * r * 0.38
            let ey = cy - r * 0.12
            if blink {
                var lid = Path()
                lid.move(to: CGPoint(x: ex - r * 0.16, y: ey))
                lid.addLine(to: CGPoint(x: ex + r * 0.16, y: ey))
                context.stroke(lid, with: .color(HoloHudPalette.ice.opacity(0.9)), lineWidth: 1.1)
            } else {
                let eyeR = r * (working ? 0.18 : 0.15)
                let eye = Path(ellipseIn: CGRect(x: ex - eyeR, y: ey - eyeR, width: eyeR * 2, height: eyeR * 2))
                context.fill(eye, with: .color(HoloHudPalette.ice.opacity(0.95)))
            }
        }

        if working {
            let mouth = Path(ellipseIn: CGRect(x: cx - r * 0.26, y: cy + r * 0.34, width: r * 0.52, height: r * 0.30))
            context.fill(mouth, with: .color(HoloHudPalette.amber.opacity(0.85)))
            var sparks = Path()
            for side in [-1.0, 1.0] {
                let s = CGFloat(side)
                sparks.move(to: CGPoint(x: cx + s * r * 2.15, y: cy - r * 0.95))
                sparks.addLine(to: CGPoint(x: cx + s * r * 2.55, y: cy - r * 1.35))
            }
            context.stroke(sparks, with: .color(HoloHudPalette.amber.opacity(0.9)), lineWidth: 1.2)
        } else {
            var mouth = Path()
            mouth.move(to: CGPoint(x: cx - r * 0.22, y: cy + r * 0.42))
            mouth.addQuadCurve(to: CGPoint(x: cx + r * 0.22, y: cy + r * 0.42), control: CGPoint(x: cx, y: cy + r * 0.62))
            context.stroke(mouth, with: .color(HoloHudPalette.cyan.opacity(0.9)), lineWidth: 1.2)
        }
    }
}

'''

TEST_SRC = '''import re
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
        self.assertIsNone(re.search(r"@State\b", text), "bare @State in HoloHud.swift")

    def test_docs_cover_mini_gremlin(self):
        docs = " ".join(DOCS.read_text(encoding="utf-8").lower().split())
        for phrase in ["mini gremlin badge", "on task", "idle", "reduce motion", "offline"]:
            self.assertIn(phrase, docs, f"docs missing {phrase}")


if __name__ == "__main__":
    unittest.main()
'''

DOC_TEXT = """## Mini Gremlin badge

A small gremlin badge sits in the HUD corner of every hologram. It reacts to the state of the build: it shows ON TASK with perked ears, open eyes and tiny sparks while the hologram scans or assembles, and it shows IDLE with resting ears and a slow blink when the blueprint is ready. Reduce Motion shows a still badge with no bounce and no blink. The badge is local SwiftUI geometry. It stays offline, needs no api keys and has no cost.
"""

hud = HUD.read_text(encoding="utf-8")
assert "MiniGremlinBadge" not in hud, "badge already present"
anchor = "private struct HoloProgressRail: View {"
assert anchor in hud, "missing progress rail anchor"
hud = hud.replace(anchor, BADGE + anchor, 1)

start_marker = "private var controlsBlock: some View {"
i = hud.index(start_marker)
j = hud.index("{", i)
depth = 0
k = j
while k < len(hud):
    if hud[k] == "{":
        depth += 1
    elif hud[k] == "}":
        depth -= 1
        if depth == 0:
            break
    k += 1
v = hud.index("VStack(alignment: .trailing, spacing: 6) {", j, k)
opener = (
    "HStack(alignment: .bottom, spacing: 14) {\n"
    "            MiniGremlinBadge(working: frame.stage == .scan || frame.stage == .assemble, time: frame.elapsed)\n"
    "            "
)
hud = hud[:v] + opener + hud[v:]
k2 = k + len(opener)
hud = hud[:k2] + "        }\n" + hud[k2:]
HUD.write_text(hud, encoding="utf-8")

TEST.write_text(TEST_SRC, encoding="utf-8")

docs = DOCS.read_text(encoding="utf-8")
if "## Mini Gremlin badge" not in docs:
    docs = docs.rstrip() + "\n\n" + DOC_TEXT
    DOCS.write_text(docs, encoding="utf-8")

hud = HUD.read_text(encoding="utf-8")
assert "HStack(alignment: .bottom, spacing: 14) {" in hud
assert "MiniGremlinBadge(working: frame.stage == .scan || frame.stage == .assemble, time: frame.elapsed)" in hud
print("patched HoloHud.swift, docs and added tests/test_jarvis_mini_gremlin.py")
