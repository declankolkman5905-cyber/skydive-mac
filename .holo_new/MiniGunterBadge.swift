private struct MiniGunterBadge: View {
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
        let cy = h * 0.50
        let r = min(w, h) * 0.29
        let black = Color(red: 0.07, green: 0.09, blue: 0.13)
        let belly = Color(red: 0.97, green: 0.97, blue: 0.95)
        let yellow = Color(red: 1.0, green: 0.78, blue: 0.16)
        let yellowEdge = Color(red: 0.72, green: 0.48, blue: 0.05)
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let fx = cx + s * r * 0.52
            let ankle = CGPoint(x: fx, y: cy + r * 1.04)
            for toe in [-1.0, 0.0, 1.0] {
                var p = Path()
                p.move(to: ankle)
                p.addLine(to: CGPoint(x: fx + CGFloat(toe) * r * 0.36, y: ankle.y + r * 0.34))
                context.stroke(p, with: .color(yellowEdge), style: StrokeStyle(lineWidth: 2.2, lineCap: .round))
                context.stroke(p, with: .color(yellow), style: StrokeStyle(lineWidth: 1.3, lineCap: .round))
            }
        }
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let wing = Path(ellipseIn: CGRect(x: cx + s * r * 1.02 - r * 0.20, y: cy - r * 0.18, width: r * 0.40, height: r * 1.02))
            context.fill(wing, with: .color(black))
            context.stroke(wing, with: .color(HoloHudPalette.ice.opacity(0.85)), lineWidth: 1.0)
        }
        let body = Path(ellipseIn: CGRect(x: cx - r * 0.80, y: cy - r * 1.0, width: r * 1.60, height: r * 1.84))
        context.fill(body, with: .color(black))
        context.stroke(body, with: .color(HoloHudPalette.ice.opacity(0.95)), lineWidth: 1.3)
        let bellyRect = CGRect(x: cx - r * 0.48, y: cy - r * 0.14, width: r * 0.96, height: r * 0.84)
        context.fill(Path(ellipseIn: bellyRect), with: .color(belly))
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let ex = cx + s * r * 0.30
            let ey = cy - r * 0.40
            if blink {
                var lid = Path()
                lid.move(to: CGPoint(x: ex - r * 0.17, y: ey))
                lid.addLine(to: CGPoint(x: ex + r * 0.17, y: ey))
                context.stroke(lid, with: .color(HoloHudPalette.ice.opacity(0.9)), lineWidth: 1.1)
            } else {
                let eyeR = r * (working ? 0.19 : 0.16)
                let eye = Path(ellipseIn: CGRect(x: ex - eyeR, y: ey - eyeR * 1.05, width: eyeR * 2, height: eyeR * 2.1))
                context.fill(eye, with: .color(.white))
                let pupilR = eyeR * 0.58
                let pupil = Path(ellipseIn: CGRect(x: ex - pupilR, y: ey - pupilR * 0.95, width: pupilR * 2, height: pupilR * 2))
                context.fill(pupil, with: .color(black))
            }
        }
        var beak = Path()
        beak.move(to: CGPoint(x: cx - r * 0.20, y: cy - r * 0.12))
        beak.addLine(to: CGPoint(x: cx + r * 0.20, y: cy - r * 0.12))
        beak.addLine(to: CGPoint(x: cx, y: cy + r * 0.30))
        beak.closeSubpath()
        context.fill(beak, with: .color(yellow))
        context.stroke(beak, with: .color(yellowEdge), lineWidth: 0.9)
        if working {
            var sparks = Path()
            for side in [-1.0, 1.0] {
                let s = CGFloat(side)
                sparks.move(to: CGPoint(x: cx + s * r * 1.34, y: cy - r * 0.95))
                sparks.addLine(to: CGPoint(x: cx + s * r * 1.64, y: cy - r * 1.32))
            }
            context.stroke(sparks, with: .color(HoloHudPalette.amber.opacity(0.9)), lineWidth: 1.2)
        }
    }
}
