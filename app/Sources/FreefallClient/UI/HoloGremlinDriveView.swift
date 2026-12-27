import CoreGraphics
import Foundation
import SwiftUI

private enum HoloGremlinPalette {
    static let deep = Color(red: 0.016, green: 0.035, blue: 0.066)
    static let cyan = Color(red: 0.36, green: 0.88, blue: 1.0)
    static let ice = Color(red: 0.82, green: 0.97, blue: 1.0)
    static let spark = Color(red: 1.0, green: 0.98, blue: 0.90)
    static let amber = Color(red: 1.0, green: 0.74, blue: 0.32)
}

// Animated Gremlin drive scene: Gizmo races a toy kart through a department
// store aisle. It is drawn from local shapes only, with no video and no network.
struct HoloGremlinDriveCanvas: View {
    let blueprint: HoloBlueprint
    let frame: HoloTimeline.Frame
    let reduceMotion: Bool

    var body: some View {
        Canvas { context, size in
            draw(context: &context, size: size)
        }
    }

    private func draw(context: inout GraphicsContext, size: CGSize) {
        let model = frame.modelOpacity
        guard model > 0.005 else { return }
        let w = size.width
        let h = size.height
        let cx = w * 0.5
        let horizonY = h * 0.37
        let laneY = h * 0.74
        let drive = reduceMotion ? 0 : max(0, frame.elapsed - HoloTimeline.assembleStart)
        let t = CGFloat(drive)
        let bob = reduceMotion ? 0 : CGFloat(sin(Double(t) * 9.5)) * h * 0.007
        let weave = reduceMotion ? 0 : CGFloat(sin(Double(t) * 2.6)) * w * 0.018
        let scroll = reduceMotion ? 0 : t * w * 0.34
        let slide: CGFloat
        if !reduceMotion && frame.stage == .assemble {
            slide = CGFloat(1 - HoloTimeline.easeOut(frame.stageProgress)) * w * 0.6
        } else {
            slide = 0
        }

        // Aisle lane and moving floor bars.
        var lane = Path()
        lane.move(to: CGPoint(x: cx - w * 0.52, y: h * 0.90))
        lane.addLine(to: CGPoint(x: cx - w * 0.035, y: horizonY))
        lane.move(to: CGPoint(x: cx + w * 0.52, y: h * 0.90))
        lane.addLine(to: CGPoint(x: cx + w * 0.035, y: horizonY))
        context.stroke(lane, with: .color(HoloGremlinPalette.cyan.opacity(0.42 * model)), lineWidth: 1.4)

        var bars = Path()
        for i in 0..<6 {
            let frac = (CGFloat(i) + (t * 0.85).truncatingRemainder(dividingBy: 1)) / 6
            let y = horizonY + (h * 0.90 - horizonY) * frac * frac
            let half = w * (0.012 + 0.20 * frac)
            bars.move(to: CGPoint(x: cx - half, y: y))
            bars.addLine(to: CGPoint(x: cx + half, y: y))
        }
        context.stroke(bars, with: .color(HoloGremlinPalette.ice.opacity(0.24 * model)), lineWidth: 1.0)

        // Store shelves sliding past on both sides.
        let shelfTop = h * 0.30
        let shelfBottom = laneY + h * 0.02
        let bands: [(CGFloat, CGFloat)] = [(w * 0.06, w * 0.30), (w * 0.70, w * 0.94)]
        for band in bands {
            let bx0 = band.0
            let bx1 = band.1
            let bw = bx1 - bx0
            let shift = scroll.truncatingRemainder(dividingBy: bw)
            let framePath = Path(CGRect(x: bx0, y: shelfTop, width: bw, height: shelfBottom - shelfTop))
            context.stroke(framePath, with: .color(HoloGremlinPalette.cyan.opacity(0.38 * model)), lineWidth: 1.1)
            var shelves = Path()
            for row in 1...3 {
                let y = shelfTop + (shelfBottom - shelfTop) * CGFloat(row) / 4
                shelves.move(to: CGPoint(x: bx0, y: y))
                shelves.addLine(to: CGPoint(x: bx1, y: y))
            }
            context.stroke(shelves, with: .color(HoloGremlinPalette.cyan.opacity(0.48 * model)), lineWidth: 1.0)
            var goods = Path()
            for i in 0..<6 {
                let raw = CGFloat(i) * bw / 6 + bw / 12 - shift
                let wrapped = raw.truncatingRemainder(dividingBy: bw)
                let gx = bx0 + (wrapped < 0 ? wrapped + bw : wrapped)
                let gy = shelfTop + (shelfBottom - shelfTop) * 0.5
                goods.move(to: CGPoint(x: gx, y: gy))
                goods.addLine(to: CGPoint(x: gx, y: gy - h * 0.035))
            }
            context.stroke(goods, with: .color(HoloGremlinPalette.amber.opacity(0.55 * model)), lineWidth: 1.2)
        }

        if !reduceMotion && t > 0.2 {
            var streaks = Path()
            let span = w * 1.1
            let offset = (t * w * 0.9).truncatingRemainder(dividingBy: span)
            for i in 0..<7 {
                let base = w * (0.08 + CGFloat(i) * 0.13) - offset
                let x = base < -w * 0.15 ? base + span : base
                let y = h * (0.24 + CGFloat(i % 4) * 0.11)
                streaks.move(to: CGPoint(x: x, y: y))
                streaks.addLine(to: CGPoint(x: x + w * 0.09, y: y))
            }
            context.stroke(streaks, with: .color(HoloGremlinPalette.ice.opacity(0.35 * model)), lineWidth: 1.2)
        }

        let carW = w * 0.24
        let carH = h * 0.115
        let carX = cx - carW * 0.5 + weave + slide
        let baseY = laneY + bob - h * 0.015
        let carTop = baseY - carH
        let wheelR = h * 0.034
        var bodyPath = Path()
        bodyPath.move(to: CGPoint(x: carX, y: baseY))
        bodyPath.addLine(to: CGPoint(x: carX + carW * 0.04, y: carTop + carH * 0.42))
        bodyPath.addLine(to: CGPoint(x: carX + carW * 0.22, y: carTop))
        bodyPath.addLine(to: CGPoint(x: carX + carW * 0.50, y: carTop))
        bodyPath.addLine(to: CGPoint(x: carX + carW * 0.60, y: carTop + carH * 0.22))
        bodyPath.addLine(to: CGPoint(x: carX + carW * 0.92, y: carTop + carH * 0.48))
        bodyPath.addLine(to: CGPoint(x: carX + carW, y: baseY - carH * 0.22))
        bodyPath.addLine(to: CGPoint(x: carX + carW, y: baseY))
        bodyPath.closeSubpath()
        context.stroke(bodyPath, with: .color(HoloGremlinPalette.ice.opacity(0.18 * model)), lineWidth: 5.0)
        context.stroke(bodyPath, with: .color(HoloGremlinPalette.ice.opacity(0.92 * model)), lineWidth: 1.6)

        var spoiler = Path()
        spoiler.move(to: CGPoint(x: carX + carW * 0.03, y: carTop + carH * 0.42))
        spoiler.addLine(to: CGPoint(x: carX - carW * 0.03, y: carTop + carH * 0.08))
        spoiler.addLine(to: CGPoint(x: carX + carW * 0.08, y: carTop + carH * 0.08))
        context.stroke(spoiler, with: .color(HoloGremlinPalette.amber.opacity(0.9 * model)), lineWidth: 1.5)

        let light = CGPoint(x: carX + carW * 0.94, y: carTop + carH * 0.52)
        var beam = Path()
        beam.move(to: light)
        beam.addLine(to: CGPoint(x: light.x + w * 0.22, y: light.y - h * 0.05))
        beam.addLine(to: CGPoint(x: light.x + w * 0.22, y: light.y + h * 0.045))
        beam.closeSubpath()
        context.fill(beam, with: .color(HoloGremlinPalette.spark.opacity(0.14 * model)))
        context.stroke(beam, with: .color(HoloGremlinPalette.amber.opacity(0.55 * model)), lineWidth: 1.0)

        // Spinning wheels.
        let spin = Double(reduceMotion ? 0 : t) * 15.0
        for wx in [carX + carW * 0.22, carX + carW * 0.80] {
            let wheel = Path(ellipseIn: CGRect(x: wx - wheelR, y: baseY - wheelR, width: wheelR * 2, height: wheelR * 2))
            context.stroke(wheel, with: .color(HoloGremlinPalette.ice.opacity(0.92 * model)), lineWidth: 1.6)
            let hub = Path(ellipseIn: CGRect(x: wx - wheelR * 0.32, y: baseY - wheelR * 0.32, width: wheelR * 0.64, height: wheelR * 0.64))
            context.stroke(hub, with: .color(HoloGremlinPalette.amber.opacity(0.85 * model)), lineWidth: 1.2)
            var spokes = Path()
            for k in 0..<4 {
                let a = spin + Double(k) * Double.pi / 2
                let dx = CGFloat(cos(a))
                let dy = CGFloat(sin(a))
                spokes.move(to: CGPoint(x: wx + dx * wheelR * 0.30, y: baseY + dy * wheelR * 0.30))
                spokes.addLine(to: CGPoint(x: wx + dx * wheelR * 0.86, y: baseY + dy * wheelR * 0.86))
            }
            context.stroke(spokes, with: .color(HoloGremlinPalette.cyan.opacity(0.80 * model)), lineWidth: 1.1)
        }

        // Gizmo: big ears, round eyes and hands on the wheel.
        let gizmoX = carX + carW * 0.36
        let torsoBottom = carTop + carH * 0.36
        let torsoTop = torsoBottom - h * 0.065
        let headR = h * 0.042
        let headCenter = CGPoint(x: gizmoX, y: torsoTop - headR * 0.8)
        var ears = Path()
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let baseX = gizmoX + s * headR * 0.55
            let baseY2 = headCenter.y - headR * 0.62
            let tip = CGPoint(x: gizmoX + s * headR * 2.1, y: headCenter.y - headR * 3.0)
            ears.move(to: CGPoint(x: baseX - s * headR * 0.25, y: baseY2 + headR * 0.18))
            ears.addLine(to: tip)
            ears.addLine(to: CGPoint(x: baseX + s * headR * 0.42, y: baseY2 - headR * 0.10))
            ears.closeSubpath()
        }
        context.fill(ears, with: .color(HoloGremlinPalette.amber.opacity(0.16 * model)))
        context.stroke(ears, with: .color(HoloGremlinPalette.amber.opacity(0.92 * model)), lineWidth: 1.4)

        let torso = Path(roundedRect: CGRect(x: gizmoX - headR * 0.62, y: torsoTop, width: headR * 1.24, height: torsoBottom - torsoTop), cornerRadius: headR * 0.4)
        context.stroke(torso, with: .color(HoloGremlinPalette.cyan.opacity(0.85 * model)), lineWidth: 1.3)
        let head = Path(ellipseIn: CGRect(x: headCenter.x - headR, y: headCenter.y - headR, width: headR * 2, height: headR * 2))
        context.fill(head, with: .color(HoloGremlinPalette.deep.opacity(0.75 * model)))
        context.stroke(head, with: .color(HoloGremlinPalette.ice.opacity(0.95 * model)), lineWidth: 1.6)
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let eye = Path(ellipseIn: CGRect(x: headCenter.x + s * headR * 0.40 - headR * 0.13, y: headCenter.y - headR * 0.32, width: headR * 0.26, height: headR * 0.26))
            context.fill(eye, with: .color(HoloGremlinPalette.spark.opacity(0.95 * model)))
        }
        var mouth = Path()
        mouth.move(to: CGPoint(x: headCenter.x - headR * 0.28, y: headCenter.y + headR * 0.38))
        mouth.addLine(to: CGPoint(x: headCenter.x + headR * 0.28, y: headCenter.y + headR * 0.38))
        context.stroke(mouth, with: .color(HoloGremlinPalette.amber.opacity(0.85 * model)), lineWidth: 1.2)
        let wheelX = gizmoX + headR * 1.7
        let wheelY = torsoTop + h * 0.012
        let steerR = h * 0.022
        let steer = Path(ellipseIn: CGRect(x: wheelX - steerR, y: wheelY - steerR, width: steerR * 2, height: steerR * 2))
        context.stroke(steer, with: .color(HoloGremlinPalette.amber.opacity(0.9 * model)), lineWidth: 1.3)
        var arms = Path()
        arms.move(to: CGPoint(x: gizmoX + headR * 0.5, y: torsoTop + h * 0.02))
        arms.addLine(to: CGPoint(x: wheelX - steerR, y: wheelY))
        arms.move(to: CGPoint(x: gizmoX + headR * 0.1, y: torsoTop + h * 0.03))
        arms.addLine(to: CGPoint(x: wheelX - steerR * 0.4, y: wheelY + steerR * 0.7))
        context.stroke(arms, with: .color(HoloGremlinPalette.cyan.opacity(0.8 * model)), lineWidth: 1.2)

        // Callout labels appear with the ready phase.
        let reveal: Double
        switch frame.stage {
        case .assemble: reveal = max(0, min(1, (frame.stageProgress - 0.86) / 0.14))
        case .ready, .release: reveal = 1
        default: reveal = 0
        }
        let calloutAlpha = reveal * model
        if frame.calloutsVisible && calloutAlpha > 0.01 {
            let style = Font.system(size: 11, weight: .bold, design: .monospaced)
            let labels: [(String, CGPoint)] = [
                ("GIZMO", CGPoint(x: gizmoX, y: headCenter.y - headR * 3.4)),
                ("GETAWAY KART", CGPoint(x: carX + carW * 0.52, y: baseY + wheelR * 2.3)),
                ("DEPARTMENT STORE", CGPoint(x: cx, y: shelfTop - 18)),
            ]
            for item in labels {
                context.draw(
                    Text(item.0)
                        .font(style)
                        .foregroundColor(HoloGremlinPalette.ice.opacity(0.92 * calloutAlpha)),
                    at: item.1,
                    anchor: .center
                )
            }
        }
    }
}
