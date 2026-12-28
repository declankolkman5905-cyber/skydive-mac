import CoreGraphics
import Foundation
import SwiftUI

private enum HoloGunterPalette {
    static let deep = Color(red: 0.016, green: 0.035, blue: 0.066)
    static let cyan = Color(red: 0.36, green: 0.88, blue: 1.0)
    static let ice = Color(red: 0.82, green: 0.97, blue: 1.0)
    static let spark = Color(red: 1.0, green: 0.98, blue: 0.90)
    static let amber = Color(red: 1.0, green: 0.74, blue: 0.32)
    static let neon = Color(red: 1.0, green: 0.36, blue: 0.62)
    static let snow = Color(red: 0.97, green: 0.97, blue: 0.99)
}

// Animated Gunter drive scene: Gunter the penguin from Adventure Time
// drives a toy kart through a department store aisle. It is drawn from
// local shapes only, with no video and no network.
struct HoloGunterDriveCanvas: View {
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
        let pulse: CGFloat = reduceMotion ? 1 : CGFloat(0.72 + 0.28 * sin(Double(t) * 6.0))
        let slide: CGFloat
        if !reduceMotion && frame.stage == .assemble {
            slide = CGFloat(1 - HoloTimeline.easeOut(frame.stageProgress)) * w * 0.6
        } else {
            slide = 0
        }
        let kartX = cx + weave - slide
        let fullSpeed = blueprint.features.contains("Full speed")

        // Aisle lane and moving floor bars.
        var lane = Path()
        lane.move(to: CGPoint(x: cx - w * 0.52, y: h * 0.90))
        lane.addLine(to: CGPoint(x: cx - w * 0.035, y: horizonY))
        lane.move(to: CGPoint(x: cx + w * 0.52, y: h * 0.90))
        lane.addLine(to: CGPoint(x: cx + w * 0.035, y: horizonY))
        context.stroke(lane, with: .color(HoloGunterPalette.cyan.opacity(0.42 * model)), lineWidth: 1.4)
        var bars = Path()
        for i in 0..<6 {
            let frac = (CGFloat(i) + (t * 0.85).truncatingRemainder(dividingBy: 1)) / 6
            let y = horizonY + (h * 0.90 - horizonY) * frac * frac
            let half = w * (0.012 + 0.20 * frac)
            bars.move(to: CGPoint(x: cx - half, y: y))
            bars.addLine(to: CGPoint(x: cx + half, y: y))
        }
        context.stroke(bars, with: .color(HoloGunterPalette.ice.opacity(0.24 * model)), lineWidth: 1.0)

        // Hanging aisle signs slide past overhead.
        let signNames = ["TOYS", "SPORT", "HOME", "PETS"]
        let signSpan = w * 1.25
        let signShift: CGFloat = reduceMotion ? 0 : (t * w * 0.17).truncatingRemainder(dividingBy: signSpan / 2)
        let signStyle = Font.system(size: 9, weight: .bold, design: .monospaced)
        for i in 0..<signNames.count {
            var sx = w * 0.08 + CGFloat(i) * signSpan / 4 - signShift
            if sx < -w * 0.18 { sx += signSpan / 2 }
            if sx > w * 0.94 { sx -= signSpan / 2 }
            let panel = Path(roundedRect: CGRect(x: sx, y: h * 0.055, width: w * 0.17, height: h * 0.062), cornerRadius: 4)
            context.stroke(panel, with: .color(HoloGunterPalette.cyan.opacity(0.55 * model)), lineWidth: 1.0)
            context.draw(
                Text(signNames[i]).font(signStyle).foregroundColor(HoloGunterPalette.ice.opacity(0.75 * model)),
                at: CGPoint(x: sx + w * 0.085, y: h * 0.086),
                anchor: .center
            )
        }

        // Store shelves slide past on both sides.
        let shelfTop = h * 0.30
        let shelfBottom = laneY + h * 0.02
        let shelfH = shelfBottom - shelfTop
        let bands: [(CGFloat, CGFloat)] = [(w * 0.06, w * 0.30), (w * 0.70, w * 0.94)]
        for (bandIndex, band) in bands.enumerated() {
            let bx0 = band.0
            let bw = band.1 - band.0
            let shift = scroll.truncatingRemainder(dividingBy: bw)
            let framePath = Path(CGRect(x: bx0, y: shelfTop, width: bw, height: shelfH))
            context.stroke(framePath, with: .color(HoloGunterPalette.cyan.opacity(0.38 * model)), lineWidth: 1.1)
            var shelves = Path()
            for row in 1...3 {
                let y = shelfTop + shelfH * CGFloat(row) / 4
                shelves.move(to: CGPoint(x: bx0, y: y))
                shelves.addLine(to: CGPoint(x: bx0 + bw, y: y))
            }
            context.stroke(shelves, with: .color(HoloGunterPalette.cyan.opacity(0.48 * model)), lineWidth: 1.0)
            var goods = Path()
            var tags = Path()
            for row in 0..<3 {
                let baseY = shelfTop + shelfH * CGFloat(row) / 4
                for i in 0..<3 {
                    let raw = CGFloat(i) * bw / 3 + bw / 6 - shift
                    let wrapped = raw.truncatingRemainder(dividingBy: bw)
                    let gx = bx0 + (wrapped < 0 ? wrapped + bw : wrapped)
                    let boxW = bw * 0.13
                    let boxH = shelfH * (row == bandIndex ? 0.19 : 0.15)
                    goods.addRect(CGRect(x: gx - boxW * 0.5, y: baseY - boxH, width: boxW, height: boxH))
                    tags.move(to: CGPoint(x: gx - boxW * 0.28, y: baseY - boxH * 0.35))
                    tags.addLine(to: CGPoint(x: gx + boxW * 0.28, y: baseY - boxH * 0.35))
                }
            }
            context.stroke(goods, with: .color(HoloGunterPalette.ice.opacity(0.35 * model)), lineWidth: 1.0)
            context.stroke(tags, with: .color(HoloGunterPalette.amber.opacity((0.35 + 0.45 * pulse) * model)), lineWidth: 1.6)
        }

        // Gunter's getaway kart and Gunter the penguin driver.
        let groundY = laneY + h * 0.14
        let wheelR = h * 0.075
        let wheelY = groundY - wheelR
        let kartBottom = groundY - wheelR * 1.05
        let kartTop = kartBottom - h * 0.085
        let kartW = w * 0.34
        let kartRect = CGRect(x: kartX - kartW * 0.5, y: kartTop, width: kartW, height: kartBottom - kartTop)
        let glow = Path(ellipseIn: CGRect(x: kartX - w * 0.17, y: groundY - h * 0.018, width: w * 0.34, height: h * 0.05))
        context.fill(glow, with: .color(HoloGunterPalette.neon.opacity(0.18 * model)))

        // Exhaust puffs trail behind the kart.
        var puffs = Path()
        let puffLife: CGFloat = 0.7
        let puffAge: CGFloat = reduceMotion ? 0.35 : (t * 0.8).truncatingRemainder(dividingBy: puffLife)
        for i in 0..<5 {
            let frac = (puffAge + CGFloat(i) * 0.14).truncatingRemainder(dividingBy: puffLife) / puffLife
            let pr = wheelR * (0.22 + 0.34 * frac)
            let px = kartX - kartW * 0.52 - frac * w * 0.13
            let py = kartBottom - h * 0.03 - frac * h * 0.09 + CGFloat(i % 2) * h * 0.006
            puffs.addEllipse(in: CGRect(x: px - pr, y: py - pr, width: pr * 2, height: pr * 2))
        }
        context.stroke(puffs, with: .color(HoloGunterPalette.ice.opacity(0.34 * model)), lineWidth: 1.4)

        // Kart body, spoiler and headlight.
        let kartBody = Path(roundedRect: kartRect, cornerRadius: h * 0.03)
        context.fill(kartBody, with: .color(HoloGunterPalette.deep.opacity(0.85 * model)))
        context.stroke(kartBody, with: .color(HoloGunterPalette.amber.opacity(0.92 * model)), lineWidth: 2.4)
        var kartTrim = Path()
        kartTrim.move(to: CGPoint(x: kartX - kartW * 0.42, y: kartTop + h * 0.018))
        kartTrim.addLine(to: CGPoint(x: kartX + kartW * 0.42, y: kartTop + h * 0.018))
        kartTrim.move(to: CGPoint(x: kartX - kartW * 0.40, y: kartBottom - h * 0.016))
        kartTrim.addLine(to: CGPoint(x: kartX + kartW * 0.40, y: kartBottom - h * 0.016))
        context.stroke(kartTrim, with: .color(HoloGunterPalette.neon.opacity(0.8 * model)), lineWidth: 1.4)
        var spoiler = Path()
        spoiler.move(to: CGPoint(x: kartX - kartW * 0.44, y: kartBottom - h * 0.02))
        spoiler.addLine(to: CGPoint(x: kartX - kartW * 0.52, y: kartTop - h * 0.035))
        spoiler.addLine(to: CGPoint(x: kartX - kartW * 0.30, y: kartTop - h * 0.035))
        spoiler.addLine(to: CGPoint(x: kartX - kartW * 0.26, y: kartTop + h * 0.004))
        context.stroke(spoiler, with: .color(HoloGunterPalette.cyan.opacity(0.9 * model)), lineWidth: 1.8)
        var headlight = Path()
        headlight.addEllipse(in: CGRect(x: kartX + kartW * 0.42, y: kartTop + h * 0.026, width: h * 0.022, height: h * 0.022))
        context.fill(headlight, with: .color(HoloGunterPalette.spark.opacity((0.55 + 0.4 * pulse) * model)))

        // Gunter: black body, flat white belly, yellow beak and feet, big eyes.
        let torsoH = h * 0.17
        let torsoW = torsoH * 0.74
        let torsoBottom = kartTop + h * 0.016 + bob
        let torsoTop = torsoBottom - torsoH
        let gx = kartX + w * 0.008
        let bodyRect = CGRect(x: gx - torsoW * 0.5, y: torsoTop, width: torsoW, height: torsoH)
        let wingW = torsoW * 0.26
        let wingH = torsoH * 0.60
        for (side, angle) in [(-1.0, -0.42), (1.0, 0.42)] {
            let s = CGFloat(side)
            let wingRect = CGRect(x: -wingW * 0.5, y: -wingH * 0.5, width: wingW, height: wingH)
            let transform = CGAffineTransform(translationX: gx + s * torsoW * 0.44, y: torsoBottom - torsoH * 0.52)
                .rotated(by: CGFloat(angle))
            let wing = Path(ellipseIn: wingRect).applying(transform)
            context.fill(wing, with: .color(.black.opacity(0.96 * model)))
            context.stroke(wing, with: .color(HoloGunterPalette.ice.opacity(0.9 * model)), lineWidth: 1.8)
        }
        let body = Path(ellipseIn: bodyRect)
        context.fill(body, with: .color(.black.opacity(0.97 * model)))
        context.stroke(body, with: .color(HoloGunterPalette.ice.opacity(0.95 * model)), lineWidth: 2.4)
        let bellyRect = CGRect(
            x: gx - torsoW * 0.33,
            y: torsoBottom - torsoH * 0.68,
            width: torsoW * 0.66,
            height: torsoH * 0.62
        )
        let belly = Path(ellipseIn: bellyRect)
        context.fill(belly, with: .color(HoloGunterPalette.snow.opacity(0.98 * model)))
        context.stroke(belly, with: .color(HoloGunterPalette.cyan.opacity(0.35 * model)), lineWidth: 1.0)

        // Big dark eyes with white sclera and a small glint.
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let ex = gx + s * torsoW * 0.17
            let ey = torsoTop + torsoH * 0.27
            let eyeR = torsoW * 0.15
            let eye = Path(ellipseIn: CGRect(x: ex - eyeR, y: ey - eyeR * 1.05, width: eyeR * 2, height: eyeR * 2.1))
            context.fill(eye, with: .color(.white.opacity(0.98 * model)))
            let pupilR = eyeR * 0.58
            let pupil = Path(ellipseIn: CGRect(x: ex - pupilR + eyeR * 0.20, y: ey - pupilR + eyeR * 0.08, width: pupilR * 2, height: pupilR * 2))
            context.fill(pupil, with: .color(.black.opacity(0.98 * model)))
            let glint = Path(ellipseIn: CGRect(x: ex - pupilR + eyeR * 0.08, y: ey - pupilR - eyeR * 0.08, width: pupilR * 0.5, height: pupilR * 0.5))
            context.fill(glint, with: .color(.white.opacity(0.95 * model)))
            context.stroke(eye, with: .color(HoloGunterPalette.ice.opacity(0.55 * model)), lineWidth: 1.0)
        }

        // Pointed yellow beak, opens slightly with the drive pulse.
        let beakTop = torsoTop + torsoH * 0.50
        let mouthOpen = reduceMotion ? CGFloat(0.0) : (0.35 + 0.65 * pulse) * torsoH * 0.055
        var beak = Path()
        beak.move(to: CGPoint(x: gx - torsoW * 0.17, y: beakTop))
        beak.addLine(to: CGPoint(x: gx + torsoW * 0.17, y: beakTop))
        beak.addLine(to: CGPoint(x: gx + torsoW * 0.10, y: beakTop + torsoH * 0.16))
        beak.addLine(to: CGPoint(x: gx + torsoW * 0.01, y: beakTop + torsoH * 0.24 + mouthOpen))
        beak.addLine(to: CGPoint(x: gx - torsoW * 0.09, y: beakTop + torsoH * 0.15))
        beak.closeSubpath()
        context.fill(beak, with: .color(HoloGunterPalette.amber.opacity(0.98 * model)))
        context.stroke(beak, with: .color(HoloGunterPalette.neon.opacity(0.75 * model)), lineWidth: 1.6)

        // Yellow feet with three toes peek over the kart rim.
        var feet = Path()
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let fx = gx + s * torsoW * 0.26
            let fy = kartTop + h * 0.012 + bob
            for toe in [-1.0, 0.0, 1.0] {
                let tx = fx + CGFloat(toe) * torsoW * 0.11
                feet.move(to: CGPoint(x: fx, y: fy))
                feet.addLine(to: CGPoint(x: tx, y: fy + torsoH * 0.085))
            }
        }
        context.stroke(
            feet,
            with: .color(HoloGunterPalette.amber.opacity(0.98 * model)),
            style: StrokeStyle(lineWidth: 3.2, lineCap: .round, lineJoin: .round)
        )

        // Spinning wheels.
        let wheelSpin = reduceMotion ? CGFloat(0) : t * 9.5
        for wx in [kartX - kartW * 0.30, kartX + kartW * 0.29] {
            let tire = Path(ellipseIn: CGRect(x: wx - wheelR, y: wheelY - wheelR, width: wheelR * 2, height: wheelR * 2))
            context.fill(tire, with: .color(HoloGunterPalette.deep.opacity(0.92 * model)))
            context.stroke(tire, with: .color(HoloGunterPalette.amber.opacity(0.95 * model)), lineWidth: 3.0)
            let hubR = wheelR * 0.36
            let hub = Path(ellipseIn: CGRect(x: wx - hubR, y: wheelY - hubR, width: hubR * 2, height: hubR * 2))
            context.stroke(hub, with: .color(HoloGunterPalette.ice.opacity(0.85 * model)), lineWidth: 1.5)
            var spokes = Path()
            for k in 0..<4 {
                let a = wheelSpin + CGFloat(k) * CGFloat.pi / 2
                let ca = CGFloat(cos(Double(a)))
                let sa = CGFloat(sin(Double(a)))
                spokes.move(to: CGPoint(x: wx + ca * hubR, y: wheelY + sa * hubR))
                spokes.addLine(to: CGPoint(x: wx + ca * wheelR * 0.88, y: wheelY + sa * wheelR * 0.88))
            }
            context.stroke(spokes, with: .color(HoloGunterPalette.neon.opacity(0.9 * model)), lineWidth: 1.6)
        }

        // WENK callout near Gunter.
        if !reduceMotion {
            let alpha = model * (0.45 + 0.55 * abs(sin(Double(t) * 3.0)))
            context.draw(
                Text("WENK!").font(.system(size: 13, weight: .heavy, design: .rounded))
                    .foregroundColor(HoloGunterPalette.spark.opacity(alpha)),
                at: CGPoint(x: gx + torsoW * 0.95, y: torsoTop - h * 0.02),
                anchor: .center
            )
        }

        // Full speed streaks behind the kart.
        if fullSpeed && !reduceMotion {
            var speedLines = Path()
            for i in 0..<7 {
                let frac = (CGFloat(i) * 0.13 + t * 0.7).truncatingRemainder(dividingBy: 1)
                let y = kartTop + (kartBottom - kartTop) * (0.08 + 0.84 * CGFloat(i) / 6)
                let length = w * (0.04 + 0.05 * frac)
                let x = kartX - kartW * 0.58 - frac * w * 0.22
                speedLines.move(to: CGPoint(x: x, y: y))
                speedLines.addLine(to: CGPoint(x: x - length, y: y))
            }
            context.stroke(speedLines, with: .color(HoloGunterPalette.spark.opacity(0.55 * model)), lineWidth: 1.8)
        }

        // Speed gauge fills with the drive.
        let gaugeFill: CGFloat = reduceMotion ? 0.55 : CGFloat(0.35 + 0.55 * pulse)
        let gaugeX = cx + w * 0.31
        let gaugeY = h * 0.855
        let gaugeW = w * 0.18
        let gaugeH = h * 0.018
        let gaugeBack = Path(roundedRect: CGRect(x: gaugeX, y: gaugeY, width: gaugeW, height: gaugeH), cornerRadius: gaugeH / 2)
        context.fill(gaugeBack, with: .color(HoloGunterPalette.cyan.opacity(0.16 * model)))
        let gaugeFront = Path(
            roundedRect: CGRect(x: gaugeX + 2, y: gaugeY + 2, width: max(4, (gaugeW - 4) * gaugeFill), height: gaugeH - 4),
            cornerRadius: (gaugeH - 4) / 2
        )
        context.fill(gaugeFront, with: .color(HoloGunterPalette.amber.opacity(0.92 * model)))
        context.stroke(gaugeBack, with: .color(HoloGunterPalette.cyan.opacity(0.55 * model)), lineWidth: 1.0)
        let gaugeLabel = fullSpeed ? "FULL SPEED" : "SPEED"
        context.draw(
            Text(gaugeLabel).font(.system(size: 10, weight: .bold, design: .monospaced))
                .foregroundColor(HoloGunterPalette.ice.opacity(0.82 * model)),
            at: CGPoint(x: gaugeX + gaugeW * 0.5, y: gaugeY - h * 0.022),
            anchor: .center
        )
    }
}
