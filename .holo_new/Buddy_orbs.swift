/// Gunter, the small penguin from Adventure Time. Black back and
/// wings, flat white belly, pointed yellow beak, yellow feet with
/// three toes and big dark eyes. Local shapes only.
private enum GunterPalette {
    static let black = Color(red: 0.07, green: 0.09, blue: 0.13)
    static let blackEdge = Color(red: 0.02, green: 0.03, blue: 0.05)
    static let belly = Color(red: 0.97, green: 0.97, blue: 0.95)
    static let beak = Color(red: 1.0, green: 0.78, blue: 0.16)
    static let beakEdge = Color(red: 0.72, green: 0.48, blue: 0.05)
    static let eye = Color(red: 0.04, green: 0.05, blue: 0.08)
}

struct GunterPenguin: View {
    let state: BuddyState

    var body: some View {
        Canvas { context, size in
            Self.draw(context: &context, size: size)
        }
        .frame(width: 28, height: 28)
    }

    private static func draw(context: inout GraphicsContext, size: CGSize) {
        let k = min(size.width, size.height) / 28
        let cx: CGFloat = 14 * k
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let fx = cx + s * 3.4 * k
            let ankle = CGPoint(x: fx, y: 23.4 * k)
            for toe in [-1.0, 0.0, 1.0] {
                var p = Path()
                p.move(to: ankle)
                p.addLine(to: CGPoint(x: fx + CGFloat(toe) * 2.2 * k, y: 25.6 * k))
                context.stroke(p, with: .color(GunterPalette.beakEdge), style: StrokeStyle(lineWidth: 2.0 * k, lineCap: .round))
                context.stroke(p, with: .color(GunterPalette.beak), style: StrokeStyle(lineWidth: 1.2 * k, lineCap: .round))
            }
        }
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let wing = Path(ellipseIn: CGRect(x: cx + s * 6.9 * k - 1.9 * k, y: 10.4 * k, width: 3.8 * k, height: 10.6 * k))
            context.fill(wing, with: .color(GunterPalette.black))
            context.stroke(wing, with: .color(.white.opacity(0.85)), lineWidth: 0.9 * k)
        }
        let body = Path(ellipseIn: CGRect(x: cx - 7.6 * k, y: 5.5 * k, width: 15.2 * k, height: 17.5 * k))
        context.fill(body, with: .color(GunterPalette.black))
        context.stroke(body, with: .color(.white.opacity(0.92)), lineWidth: 1.1 * k)
        let belly = Path(ellipseIn: CGRect(x: cx - 4.8 * k, y: 11.2 * k, width: 9.6 * k, height: 10.4 * k))
        context.fill(belly, with: .color(GunterPalette.belly))
        for side in [-1.0, 1.0] {
            let s = CGFloat(side)
            let ex = cx + s * 2.9 * k
            let ey = 10.3 * k
            let eyeR = 1.9 * k
            let eye = Path(ellipseIn: CGRect(x: ex - eyeR, y: ey - eyeR * 1.08, width: eyeR * 2, height: eyeR * 2.16))
            context.fill(eye, with: .color(.white))
            let pupilR = eyeR * 0.58
            let pupil = Path(ellipseIn: CGRect(x: ex - pupilR, y: ey - pupilR * 0.95, width: pupilR * 2, height: pupilR * 2))
            context.fill(pupil, with: .color(GunterPalette.eye))
        }
        var beak = Path()
        beak.move(to: CGPoint(x: cx - 2.2 * k, y: 12.4 * k))
        beak.addLine(to: CGPoint(x: cx + 2.2 * k, y: 12.4 * k))
        beak.addLine(to: CGPoint(x: cx + 0.5 * k, y: 16.4 * k))
        beak.addLine(to: CGPoint(x: cx, y: 18.2 * k))
        beak.addLine(to: CGPoint(x: cx - 0.7 * k, y: 16.2 * k))
        beak.closeSubpath()
        context.fill(beak, with: .color(GunterPalette.beak))
        context.stroke(beak, with: .color(GunterPalette.beakEdge), lineWidth: 0.8 * k)
        if Theme.Accessibility.increaseContrast {
            context.stroke(body, with: .color(GunterPalette.blackEdge), lineWidth: 1.6 * k)
        }
    }
}
