import CoreGraphics
import Foundation
import SwiftUI

private enum HoloHudPalette {
    static let deep = Color(red: 0.016, green: 0.035, blue: 0.066)
    static let cyan = Color(red: 0.36, green: 0.88, blue: 1.0)
    static let ice = Color(red: 0.82, green: 0.97, blue: 1.0)
    static let amber = Color(red: 1.0, green: 0.74, blue: 0.32)
}

struct HoloHud: View {
    let blueprint: HoloBlueprint
    let frame: HoloTimeline.Frame
    let remaining: Double?

    private let mono = Font.system(size: 11, weight: .semibold, design: .monospaced)

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(alignment: .top, spacing: 24) {
                titleBlock
                Spacer(minLength: 16)
                statusBlock
            }
            Spacer(minLength: 0)
            HStack(alignment: .bottom, spacing: 24) {
                telemetryBlock
                Spacer(minLength: 16)
                controlsBlock
            }
        }
        .padding(42)
        .overlay(HoloCornerFrame().padding(20))
        .overlay(alignment: .top) { HoloTopTicks().padding(.top, 12) }
    }

    private var titleBlock: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("J.A.R.V.I.S. // BUILDER HOLOGRAM").font(mono).foregroundStyle(HoloHudPalette.cyan)
            Text(blueprint.title)
                .font(.system(size: 46, weight: .heavy, design: .rounded))
                .foregroundStyle(HoloHudPalette.ice)
                .shadow(color: HoloHudPalette.cyan.opacity(0.6), radius: 14)
                .lineLimit(1)
                .minimumScaleFactor(0.6)
            Text("OFFLINE BLUEPRINT  ·  \(blueprint.dimensionsLine.uppercased())")
                .font(mono)
                .foregroundStyle(HoloHudPalette.ice.opacity(0.72))
        }
    }

    private var statusBlock: some View {
        VStack(alignment: .trailing, spacing: 8) {
            Text(stageLabel)
                .font(.system(size: 13, weight: .bold, design: .monospaced))
                .foregroundStyle(stageColor)
                .padding(.horizontal, 12)
                .padding(.vertical, 6)
                .background(RoundedRectangle(cornerRadius: 6, style: .continuous).fill(stageColor.opacity(0.12)))
                .overlay(RoundedRectangle(cornerRadius: 6, style: .continuous).stroke(stageColor.opacity(0.7), lineWidth: 1))
            Text("\(blueprint.parts.count) PARTS  ·  \(blueprint.totalEdges) EDGES")
                .font(mono)
                .foregroundStyle(HoloHudPalette.ice.opacity(0.7))
            Text("LOCAL ENGINE  ·  NO NETWORK")
                .font(mono)
                .foregroundStyle(HoloHudPalette.cyan.opacity(0.78))
            HoloProgressRail(progress: frame.stageProgress, color: stageColor)
                .frame(width: 220, height: 4)
        }
    }

    private var telemetryBlock: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("BLUEPRINT SPEC").font(mono).foregroundStyle(HoloHudPalette.cyan.opacity(0.85))
            Text(HoloTimeline.typed(blueprint.summary, fraction: frame.typedFraction))
                .font(.system(size: 13, weight: .medium, design: .monospaced))
                .foregroundStyle(HoloHudPalette.ice.opacity(0.92))
                .lineSpacing(4)
                .frame(maxWidth: 460, alignment: .leading)
                .fixedSize(horizontal: false, vertical: true)
            LazyVGrid(
                columns: [GridItem(.adaptive(minimum: 104), spacing: 8, alignment: .leading)],
                alignment: .leading,
                spacing: 8
            ) {
                ForEach(blueprint.features, id: \.self) { feature in
                    Text(feature.uppercased())
                        .font(.system(size: 10, weight: .semibold, design: .monospaced))
                        .foregroundStyle(HoloHudPalette.ice)
                        .lineLimit(1)
                        .padding(.horizontal, 8)
                        .padding(.vertical, 4)
                        .background(RoundedRectangle(cornerRadius: 4, style: .continuous).fill(HoloHudPalette.cyan.opacity(0.10)))
                        .overlay(RoundedRectangle(cornerRadius: 4, style: .continuous).stroke(HoloHudPalette.cyan.opacity(0.35), lineWidth: 1))
                }
            }
            .frame(maxWidth: 460, alignment: .leading)
            .opacity(frame.calloutsVisible ? 1 : 0)
        }
    }

    private var controlsBlock: some View {
        HStack(alignment: .bottom, spacing: 14) {
            MiniGremlinBadge(working: frame.stage == .scan || frame.stage == .assemble, time: frame.elapsed)
            VStack(alignment: .trailing, spacing: 6) {
            Text("ESC × 2  OR  STOP  TO DISMISS")
                .font(mono)
                .foregroundStyle(HoloHudPalette.cyan.opacity(0.86))
            if let remaining {
                Text("AUTO-CLOSE  \(countdown(remaining))")
                    .font(mono)
                    .foregroundStyle(HoloHudPalette.ice.opacity(0.7))
            } else {
                Text("REDUCE MOTION  ·  STATIC VIEW")
                    .font(mono)
                    .foregroundStyle(HoloHudPalette.ice.opacity(0.7))
            }
        }
            }
}

    private var stageLabel: String {
        switch frame.stage {
        case .link: return "LINKING"
        case .scan: return "SCANNING"
        case .assemble: return "ASSEMBLING"
        case .ready: return "BLUEPRINT READY"
        case .release: return "CLOSING"
        }
    }

    private var stageColor: Color {
        frame.stage == .ready ? HoloHudPalette.amber : HoloHudPalette.cyan
    }

    private func countdown(_ remaining: Double) -> String {
        let secs = max(0, Int(remaining.rounded(.up)))
        return String(format: "%02d:%02d", secs / 60, secs % 60)
    }
}

private struct MiniGremlinBadge: View {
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

private struct HoloProgressRail: View {
    let progress: Double
    let color: Color

    var body: some View {
        GeometryReader { geo in
            ZStack(alignment: .leading) {
                Capsule().fill(color.opacity(0.18))
                Capsule()
                    .fill(color.opacity(0.9))
                    .frame(width: max(2, geo.size.width * CGFloat(min(1, max(0, progress)))))
            }
        }
    }
}

private struct HoloCornerFrame: View {
    var body: some View {
        GeometryReader { geo in
            let w = geo.size.width
            let h = geo.size.height
            let l: CGFloat = 30
            Path { p in
                p.move(to: CGPoint(x: 0, y: l))
                p.addLine(to: CGPoint(x: 0, y: 0))
                p.addLine(to: CGPoint(x: l, y: 0))
                p.move(to: CGPoint(x: w - l, y: 0))
                p.addLine(to: CGPoint(x: w, y: 0))
                p.addLine(to: CGPoint(x: w, y: l))
                p.move(to: CGPoint(x: w, y: h - l))
                p.addLine(to: CGPoint(x: w, y: h))
                p.addLine(to: CGPoint(x: w - l, y: h))
                p.move(to: CGPoint(x: l, y: h))
                p.addLine(to: CGPoint(x: 0, y: h))
                p.addLine(to: CGPoint(x: 0, y: h - l))
            }
            .stroke(HoloHudPalette.cyan.opacity(0.62), style: StrokeStyle(lineWidth: 1.5, lineCap: .square))
        }
        .allowsHitTesting(false)
    }
}

private struct HoloTopTicks: View {
    var body: some View {
        Canvas { context, size in
            var path = Path()
            let count = 24
            let w = size.width
            for i in 0..<count {
                let x = w * (0.32 + 0.36 * CGFloat(i) / CGFloat(count - 1))
                let tick: CGFloat = i % 3 == 0 ? 10 : 5
                path.move(to: CGPoint(x: x, y: 0))
                path.addLine(to: CGPoint(x: x, y: tick))
            }
            context.stroke(path, with: .color(HoloHudPalette.cyan.opacity(0.45)), lineWidth: 1)
        }
        .frame(height: 10)
    }
}
