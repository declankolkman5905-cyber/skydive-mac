import CoreGraphics
import Foundation
import SwiftUI

private enum HoloPalette {
    static let deep = Color(red: 0.016, green: 0.035, blue: 0.066)
    static let cyan = Color(red: 0.36, green: 0.88, blue: 1.0)
    static let ice = Color(red: 0.82, green: 0.97, blue: 1.0)
    static let spark = Color(red: 1.0, green: 0.98, blue: 0.90)
    static let amber = Color(red: 1.0, green: 0.74, blue: 0.32)
}

private struct HoloLineStyle {
    let color: Color
    let width: CGFloat
    let alpha: Double
}

private func holoLineStyle(_ role: HoloRole) -> HoloLineStyle {
    switch role {
    case .primary: return HoloLineStyle(color: HoloPalette.ice, width: 1.5, alpha: 0.92)
    case .secondary: return HoloLineStyle(color: HoloPalette.cyan, width: 0.95, alpha: 0.58)
    case .accent: return HoloLineStyle(color: HoloPalette.spark, width: 1.7, alpha: 0.96)
    case .detail: return HoloLineStyle(color: HoloPalette.cyan, width: 0.8, alpha: 0.4)
    }
}

struct HoloBlueprintView: View {
    let blueprint: HoloBlueprint
    let startedAt: Date
    let reduceMotion: Bool

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 30.0, paused: reduceMotion)) { context in
            let tick = context.date.timeIntervalSince(startedAt)
            let elapsed = reduceMotion ? HoloTimeline.readyStart + 0.6 : tick
            let frame = HoloTimeline.frame(elapsed: elapsed, reduceMotion: reduceMotion, partCount: blueprint.parts.count)
            ZStack {
                HoloBackdrop()
                    .opacity(frame.gridOpacity)
                if blueprint.kind == .gremlin {
                    HoloGremlinDriveCanvas(blueprint: blueprint, frame: frame, reduceMotion: reduceMotion)
                } else {
                    HoloStageCanvas(blueprint: blueprint, frame: frame, reduceMotion: reduceMotion)
                }
                HoloHud(blueprint: blueprint, frame: frame, remaining: reduceMotion ? nil : max(0, HoloTimeline.total - tick))
                    .opacity(frame.hudOpacity)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .background(Color.clear)
        .ignoresSafeArea()
        .allowsHitTesting(false)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(blueprint.accessibilityLabel)
    }
}

private struct HoloBackdrop: View {
    var body: some View {
        ZStack {
            RadialGradient(
                colors: [
                    Color(red: 0.04, green: 0.10, blue: 0.16).opacity(0.95),
                    HoloPalette.deep.opacity(0.88),
                    Color.black.opacity(0.80),
                ],
                center: .center,
                startRadius: 60,
                endRadius: 900
            )
            LinearGradient(
                colors: [HoloPalette.cyan.opacity(0.10), Color.clear, HoloPalette.cyan.opacity(0.06)],
                startPoint: .top,
                endPoint: .bottom
            )
        }
    }
}

private struct HoloStageCanvas: View {
    let blueprint: HoloBlueprint
    let frame: HoloTimeline.Frame
    let reduceMotion: Bool

    var body: some View {
        Canvas { context, size in
            draw(context: &context, size: size)
        }
    }

    private func draw(context: inout GraphicsContext, size: CGSize) {
        let bounds = blueprint.bounds
        let pivot = HoloPoint(bounds.centerX, bounds.centerY, bounds.centerZ)
        let spanW = max(1, max(bounds.width, bounds.depth))
        let spanH = max(1, bounds.height)
        let usableW = Double(size.width) * 0.44
        let usableH = Double(size.height) * 0.56
        let scale = max(0.05, min(usableW / (spanW * 1.25), usableH / (spanH * 1.2)))
        let center = CGPoint(x: size.width * 0.5, y: size.height * 0.53)
        let orbit = reduceMotion ? 0 : sin(frame.elapsed * 0.42) * 0.32
        let yaw = -0.58 + orbit
        let pitch = 0.30 + (reduceMotion ? 0 : sin(frame.elapsed * 0.27) * 0.04)
        let perspective = 0.00085

        func project(_ p: HoloPoint) -> HoloProjected {
            HoloProjection.project(p, pivot: pivot, yaw: yaw, pitch: pitch, scale: scale, center: center, perspective: perspective)
        }

        let ringRadius = max(bounds.width, bounds.depth) * 0.62
        let maxRadiusX = CGFloat(ringRadius * scale)
        let ringEdges = HoloShape.ring(cx: bounds.centerX, cy: bounds.minY, cz: bounds.centerZ, radius: ringRadius, segments: 48, role: .detail)
        var ringPath = Path()
        for edge in ringEdges {
            ringPath.move(to: project(edge.a).point)
            ringPath.addLine(to: project(edge.b).point)
        }
        context.stroke(ringPath, with: .color(HoloPalette.cyan.opacity(0.30 * frame.gridOpacity)), lineWidth: 1)
        let innerEdges = HoloShape.ring(cx: bounds.centerX, cy: bounds.minY, cz: bounds.centerZ, radius: ringRadius * 0.36, segments: 32, role: .detail)
        var innerPath = Path()
        for edge in innerEdges {
            innerPath.move(to: project(edge.a).point)
            innerPath.addLine(to: project(edge.b).point)
        }
        context.stroke(innerPath, with: .color(HoloPalette.cyan.opacity(0.20 * frame.gridOpacity)), lineWidth: 1)

        guard frame.stage != .link, frame.modelOpacity > 0.005 else { return }

        var paths = [Path](repeating: Path(), count: 4)
        var scanPath = Path()
        for (index, part) in blueprint.parts.enumerated() {
            let reveal: Double
            if index < frame.partReveal.count {
                reveal = frame.partReveal[index]
            } else {
                reveal = frame.stage == .ready || frame.stage == .release ? 1 : 0
            }
            for edge in part.edges where edge.order <= reveal + 0.0001 {
                let pa = project(edge.a).point
                let pb = project(edge.b).point
                paths[edge.role.rawValue].move(to: pa)
                paths[edge.role.rawValue].addLine(to: pb)
                if frame.scanOpacity > 0.01 {
                    let mid = ((edge.a.y + edge.b.y) * 0.5 - bounds.minY) / spanH
                    if abs(mid - frame.scanPosition) < 0.07 {
                        scanPath.move(to: pa)
                        scanPath.addLine(to: pb)
                    }
                }
            }
        }

        for role in HoloRole.allCases {
            let path = paths[role.rawValue]
            if path.isEmpty { continue }
            let style = holoLineStyle(role)
            let alpha = style.alpha * frame.modelOpacity
            context.stroke(path, with: .color(style.color.opacity(alpha * 0.20)), lineWidth: style.width * 4.0)
            context.stroke(path, with: .color(style.color.opacity(alpha)), lineWidth: style.width)
        }
        if !scanPath.isEmpty {
            context.stroke(scanPath, with: .color(HoloPalette.spark.opacity(frame.scanOpacity * 0.9)), lineWidth: 2.0)
        }

        if frame.scanOpacity > 0.01 {
            let yModel = bounds.minY + bounds.height * frame.scanPosition
            let bar = project(HoloPoint(bounds.centerX, yModel, bounds.centerZ)).point
            let half = max(40, maxRadiusX * 1.12)
            let rect = CGRect(x: bar.x - half, y: bar.y - 1.2, width: half * 2, height: 2.4)
            let op = frame.scanOpacity
            context.fill(
                Path(rect),
                with: .linearGradient(
                    Gradient(colors: [
                        Color.clear,
                        HoloPalette.cyan.opacity(0.75 * op),
                        HoloPalette.spark.opacity(op),
                        HoloPalette.cyan.opacity(0.75 * op),
                        Color.clear,
                    ]),
                    startPoint: CGPoint(x: rect.minX, y: rect.midY),
                    endPoint: CGPoint(x: rect.maxX, y: rect.midY)
                )
            )
            context.stroke(Path(rect.insetBy(dx: -2, dy: -6)), with: .color(HoloPalette.cyan.opacity(0.16 * op)), lineWidth: 8)
        }

        if frame.calloutsVisible {
            let ramp: Double
            switch frame.stage {
            case .assemble: ramp = max(0, min(1, (frame.stageProgress - 0.86) / 0.14))
            case .ready, .release: ramp = 1
            default: ramp = 0
            }
            let alpha = ramp * frame.modelOpacity
            if alpha > 0.01 {
                for (i, callout) in blueprint.callouts.enumerated() {
                    let anchor = project(callout.anchor).point
                    let side: CGFloat = i % 2 == 0 ? 1 : -1
                    let jitter = CGFloat((i / 2) % 2 == 0 ? -24 : 24)
                    let labelY = min(max(anchor.y + jitter, 110), size.height - 170)
                    let text = callout.text
                    let textWidth = CGFloat(text.count) * 7.4 + 18
                    var rect: CGRect
                    if side > 0 {
                        let x = min(center.x + maxRadiusX * 0.72 + 70, size.width - 40 - textWidth)
                        rect = CGRect(x: x, y: labelY - 11, width: textWidth, height: 22)
                    } else {
                        let x = max(center.x - maxRadiusX * 0.72 - 70, 40 + textWidth)
                        rect = CGRect(x: x - textWidth, y: labelY - 11, width: textWidth, height: 22)
                    }
                    let attach = CGPoint(x: side > 0 ? rect.minX : rect.maxX, y: labelY)
                    let elbow = CGPoint(x: attach.x + (side > 0 ? -16 : 16), y: labelY)
                    var leader = Path()
                    leader.move(to: anchor)
                    leader.addLine(to: elbow)
                    leader.addLine(to: attach)
                    context.stroke(leader, with: .color(HoloPalette.cyan.opacity(0.75 * alpha)), lineWidth: 1)
                    context.fill(
                        Path(ellipseIn: CGRect(x: anchor.x - 3, y: anchor.y - 3, width: 6, height: 6)),
                        with: .color(HoloPalette.spark.opacity(alpha))
                    )
                    let box = Path(roundedRect: rect, cornerRadius: 5)
                    context.fill(box, with: .color(HoloPalette.deep.opacity(0.80 * alpha)))
                    context.stroke(box, with: .color(HoloPalette.cyan.opacity(0.70 * alpha)), lineWidth: 1)
                    context.draw(
                        Text(text)
                            .font(.system(size: 11, weight: .bold, design: .monospaced))
                            .foregroundColor(HoloPalette.ice.opacity(alpha)),
                        at: CGPoint(x: rect.midX, y: labelY),
                        anchor: .center
                    )
                }
            }
        }
    }
}
