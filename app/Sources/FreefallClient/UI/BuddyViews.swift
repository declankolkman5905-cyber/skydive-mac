import AppKit
import SwiftUI

/// The Drop: a circle (r 9, centre 16,16 in a 28 pt box) with a tangent point
/// at (3, 3), which is the hotspot.
public struct DropShape: Shape {
    public init() {}
    public func path(in rect: CGRect) -> Path {
        let k = rect.width / 28
        func p(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: rect.minX + x * k, y: rect.minY + y * k) }
        var path = Path()
        path.move(to: p(3, 3))
        path.addLine(to: p(18.43, 7.34))
        let c = p(16, 16)
        let a0 = atan2(7.34 - 16, 18.43 - 16)
        let a1 = atan2(18.43 - 16, 7.34 - 16)
        path.addArc(center: c, radius: 9 * k, startAngle: .radians(a0), endAngle: .radians(a1), clockwise: false)
        path.closeSubpath()
        return path
    }
}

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

/// Inner glyph: pause bars, check or "!".
struct BuddyGlyph: View {
    let state: BuddyState

    private var glyphColor: Color {
        switch state {
        case .error: return Theme.Palette.cutaway
        case .done: return Theme.Palette.landed
        case .waiting, .paused: return Theme.Palette.holdDeep
        default: return GunterPalette.black
        }
    }

    var body: some View {
        Group {
            switch state {
            case .paused, .waiting:
                HStack(spacing: 2.2) {
                    RoundedRectangle(cornerRadius: 0.8).frame(width: 2.2, height: 7)
                    RoundedRectangle(cornerRadius: 0.8).frame(width: 2.2, height: 7)
                }
            case .error:
                Text("!").font(.system(size: 10, weight: .heavy))
            case .done:
                Image(systemName: "checkmark").font(.system(size: 7.5, weight: .heavy))
            default:
                EmptyView()
            }
        }
        .foregroundStyle(glyphColor)
        .position(x: 14, y: 17.2)
        .transition(.scale.combined(with: .opacity))
    }
}

/// The companion body with its state effects. 28 x 28, tip at (3, 3).
public struct BuddyView: View {
    public let state: BuddyState
    public var micLevel: Double = 0
    public var time: Double = 0
    public var breath: Double = 0
    public var burst: Double? = nil  // seconds since a done burst started
    public var accent: Color = Theme.Palette.canopy

    public init(state: BuddyState, micLevel: Double = 0, time: Double = 0, breath: Double = 0, burst: Double? = nil,
                accent: Color = Theme.Palette.canopy) {
        self.state = state
        self.micLevel = micLevel
        self.time = time
        self.breath = breath
        self.burst = burst
        self.accent = accent
    }

    var glow: (Color, CGFloat, CGFloat) {
        switch state {
        case .waiting, .paused: return (Theme.Palette.hold.opacity(0.45), 7, 4)
        case .error: return (Theme.Palette.cutaway.opacity(0.4), 6, 4)
        case .working: return (accent.opacity(0.55), 10, 6)
        default: return (accent.opacity(0.40), 6, 4)
        }
    }

    public var body: some View {
        let reduce = Theme.Motion.reduce
        ZStack {
            if state == .listening {
                let lv = micLevel
                Circle().stroke(accent, lineWidth: 1.6)
                    .frame(width: 22, height: 22)
                    .scaleEffect(reduce ? 1.3 : 1 + lv * 0.9)
                    .opacity(reduce ? 0.2 + lv * 0.5 : 0.55)
                    .position(x: 16, y: 16)
                if !reduce {
                    Circle().stroke(accent, lineWidth: 1.2)
                        .frame(width: 22, height: 22)
                        .scaleEffect(1.3 + lv * 1.3)
                        .opacity(0.22)
                        .position(x: 16, y: 16)
                }
            }
            if let b = burst, b < 0.6 {
                Circle().stroke(Theme.Palette.landed, lineWidth: 2)
                    .frame(width: 22, height: 22)
                    .scaleEffect(0.6 + 1.6 * (b / 0.6))
                    .opacity(0.5 * (1 - b / 0.6))
                    .position(x: 16, y: 16)
            }
            GunterPenguin(state: state).frame(width: 28, height: 28)
            if state == .thinking {
                ShimmerBand(time: time).frame(width: 28, height: 28).clipped()
                    .mask(Ellipse().frame(width: 16, height: 18))
            }
            BuddyGlyph(state: state)
        }
        .frame(width: 28, height: 28)
        .compositingGroup()
        .shadow(color: glow.0, radius: glow.1, y: glow.2)
        .scaleEffect(1 + 0.035 * breath, anchor: UnitPoint(x: 16 / 28, y: 16 / 28))
        .offset(y: -1.5 * breath)
        .animation(.easeInOut(duration: Theme.Duration.fast), value: state)
        .accessibilityHidden(true)
    }
}

extension BuddyState {
    var usesCanopy: Bool { !(self == .waiting || self == .paused || self == .error) }
}

/// A light band sweeping across at 115 degrees every 1.1 s.
struct ShimmerBand: View {
    let time: Double
    var body: some View {
        let phase: Double = time.truncatingRemainder(dividingBy: 1.1) / 1.1
        let colors: [Color] = [Color.clear, Color.white.opacity(0.8), Theme.Palette.sky.opacity(0.5), Color.clear]
        let x: CGFloat = -24 + 48 * CGFloat(phase)
        return LinearGradient(colors: colors, startPoint: .leading, endPoint: .trailing)
            .frame(width: 14, height: 48)
            .rotationEffect(.degrees(25))
            .offset(x: x)
            .frame(width: 28, height: 28)
    }
}

/// Capsule under the buddy: state dot, word, stop button.
public struct LabelPill: View {
    public let state: BuddyState
    public let text: String
    public var time: Double = 0
    public var accent: Color = Theme.Palette.canopy
    public var onStop: () -> Void

    public init(state: BuddyState, text: String, time: Double = 0, accent: Color = Theme.Palette.canopy,
                onStop: @escaping () -> Void) {
        self.state = state
        self.text = text
        self.time = time
        self.accent = accent
        self.onStop = onStop
    }

    public var body: some View {
        HStack(spacing: 7) {
            Circle().fill(state.dot(accent: accent)).frame(width: 6, height: 6)
                .opacity(state == .listening ? 0.55 + 0.45 * cos(2 * .pi * time / 1.2) : 1)
            labelText
            Button(action: onStop) {
                ZStack {
                    Circle().fill(Theme.Palette.ink.opacity(0.10))
                    RoundedRectangle(cornerRadius: 1.5).fill(Theme.Palette.ink).frame(width: 7, height: 7)
                }
                .frame(width: 18, height: 18)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Stop task")
        }
        .padding(.leading, 10)
        .padding(.trailing, 4)
        .frame(height: 26)
        .floatingSurface(Capsule(), material: .ultraThinMaterial)
        .fixedSize()
        .accessibilityElement(children: .combine)
        .accessibilityLabel("Freefall, \(text)")
    }

    @ViewBuilder var labelText: some View {
        let t = Text(text).font(Theme.Typography.label).foregroundStyle(Theme.Palette.ink)
        if state == .thinking && !Theme.Motion.reduce {
            let phase = time.truncatingRemainder(dividingBy: 1.1) / 1.1
            t.overlay(
                LinearGradient(stops: [.init(color: .clear, location: max(0, phase - 0.25)),
                                       .init(color: Theme.Palette.sky, location: phase),
                                       .init(color: .clear, location: min(1, phase + 0.25))],
                               startPoint: .leading, endPoint: .trailing)
                    .mask(t)
            )
        } else {
            t.contentTransition(.interpolate)
        }
    }
}

/// Countdown ring + summary + Cancel / Now. Replaces the label pill.
public struct ConfirmPill: View {
    public let summary: String
    public let remaining: Double
    public let total: Double
        public var hovering = false
    public var accent: Color = Theme.Palette.canopy
    public var onApprove: (BuddyModel.ConfirmSource) -> Void
    public var onCancel: () -> Void

    public init(summary: String, remaining: Double, total: Double, hovering: Bool = false,
                accent: Color = Theme.Palette.canopy,
                onApprove: @escaping (BuddyModel.ConfirmSource) -> Void, onCancel: @escaping () -> Void) {
        self.summary = summary
        self.remaining = remaining
        self.total = total
        self.hovering = hovering
        self.accent = accent
        self.onApprove = onApprove
        self.onCancel = onCancel
    }

    public var body: some View {
        let secs = Int(remaining.rounded(.up))
        HStack(spacing: 8) {
            ZStack {
                Circle().stroke(hovering ? Theme.Palette.hold.opacity(0.2) : Theme.Palette.ink.opacity(0.12), lineWidth: 2.2)
                Circle().trim(from: 0, to: total > 0 ? remaining / total : 0)
                    .stroke(Theme.Palette.hold, style: StrokeStyle(lineWidth: 2.2, lineCap: .round))
                    .rotationEffect(.degrees(-90))
                Text("\(secs)").font(Theme.Typography.monoStrong).foregroundStyle(Theme.Palette.ink)
            }
            .frame(width: 22, height: 22)
            Text(summary).font(Theme.Typography.label).foregroundStyle(Theme.Palette.ink).lineLimit(1)
            Text("in \(secs) s").font(Theme.Typography.callout.monospacedDigit()).foregroundStyle(Theme.Palette.ink2)
            Rectangle().fill(Theme.Palette.hairlineStrong).frame(width: 0.5, height: 18)
            Button("Cancel", action: onCancel)
                .buttonStyle(PillTextButton(color: Theme.Palette.ink, filled: true))
                .keyboardShortcut(.cancelAction)
            // No Return shortcut: a Return still on its way from the agent's
            // own typed line must never approve. Esc still cancels.
            Button("Now") { onApprove(Self.buttonSource()) }
                .buttonStyle(PillTextButton(color: accent, filled: false))
        }
        .padding(.leading, 6)
        .padding(.trailing, 6)
        .frame(height: 34)
        .floatingSurface(Capsule(), material: .ultraThinMaterial)
        .fixedSize()
        .accessibilityElement(children: .contain)
        .accessibilityLabel("Freefall wants to \(summary.lowercased()) in \(secs) seconds")
        .accessibilityAction(named: "Cancel", onCancel)
        .accessibilityAction(named: "Do it now") { onApprove(.accessibility) }
    }

    /// A click, or a key on the focused button (full keyboard access).
    static func buttonSource() -> BuddyModel.ConfirmSource {
        switch (NSApp as NSApplication?)?.currentEvent?.type {
        case .keyDown?, .keyUp?: return .key
        default: return .click
        }
    }
}

struct PillTextButton: ButtonStyle {
    let color: Color
    let filled: Bool
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(Theme.Typography.label)
            .foregroundStyle(color)
            .padding(.horizontal, 9)
            .frame(height: 22)
            .background(Capsule().fill(filled ? Theme.Palette.ink.opacity(configuration.isPressed ? 0.14 : 0.07) : .clear))
            .contentShape(Capsule())
    }
}

/// Rounded bubble with a tail toward the buddy.
public struct BubbleShape: Shape {
    public var tailOnLeft: Bool
    public func path(in r: CGRect) -> Path {
        let tail: CGFloat = 8
        let rect = CGRect(x: tailOnLeft ? r.minX + tail : r.minX, y: r.minY, width: r.width - tail, height: r.height)
        var p = Path(roundedRect: rect, cornerRadius: min(Theme.Radius.bubble, rect.height / 2), style: .continuous)
        let cy = r.midY
        if tailOnLeft {
            p.move(to: CGPoint(x: rect.minX + 1, y: cy - 5))
            p.addQuadCurve(to: CGPoint(x: r.minX, y: cy), control: CGPoint(x: rect.minX - 2, y: cy - 1))
            p.addQuadCurve(to: CGPoint(x: rect.minX + 1, y: cy + 5), control: CGPoint(x: rect.minX - 2, y: cy + 1))
        } else {
            p.move(to: CGPoint(x: rect.maxX - 1, y: cy - 5))
            p.addQuadCurve(to: CGPoint(x: r.maxX, y: cy), control: CGPoint(x: rect.maxX + 2, y: cy - 1))
            p.addQuadCurve(to: CGPoint(x: rect.maxX - 1, y: cy + 5), control: CGPoint(x: rect.maxX + 2, y: cy + 1))
        }
        return p
    }
}

public struct SpeechBubble: View {
    public let bubble: BuddyModel.Bubble
    public let time: Double
    public let tailOnLeft: Bool
    public var accent: Color = Theme.Palette.canopy

    public var body: some View {
        let shown = String(bubble.text.prefix(bubble.visible(at: time)))
        HStack(spacing: 1) {
            Text(shown)
                .font(Theme.Typography.bubble)
                .foregroundStyle(bubble.style == .transcript ? Theme.Palette.ink2 : Theme.Palette.ink)
            if bubble.style == .transcript {
                Rectangle().fill(accent).frame(width: 1.5, height: 15)
                    .opacity(time.truncatingRemainder(dividingBy: 1) < 0.5 ? 1 : 0)
            }
        }
        .lineLimit(4)
        .frame(maxWidth: 240 - 24, alignment: .leading)
        .fixedSize(horizontal: false, vertical: true)
        .padding(.vertical, 9)
        .padding(.leading, 12 + (tailOnLeft ? 8 : 0))
        .padding(.trailing, 12 + (tailOnLeft ? 0 : 8))
        .floatingSurface(BubbleShape(tailOnLeft: tailOnLeft), material: .regularMaterial)
        .opacity(bubble.opacity(at: time))
        .offset(y: -4 * (1 - bubble.opacity(at: time)))
        .accessibilityHidden(true)
    }
}
