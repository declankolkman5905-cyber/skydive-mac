import AppKit
import SwiftUI

/// Small butler badge and inward answer card rendered inside Alfred's click-through
/// panels. Uses `@ObservedObject` and `model.time` (no `@State` or internal timer).
public struct AlfredBadgeView: View {
    @ObservedObject var model: AlfredModel

    public init(model: AlfredModel) {
        self.model = model
    }

    public var body: some View {
        let reduce = Theme.Motion.reduce
        let motion = Self.motion(state: model.state, time: model.time, reduce: reduce)
        ZStack {
            if let image = AlfredArt.image(for: model.state) {
                Image(nsImage: image)
                    .resizable()
                    .interpolation(.high)
                    .scaledToFit()
                    .frame(width: 112, height: 112)
                    .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
            } else {
                AlfredFallbackBadge(state: model.state)
            }
        }
        .frame(width: AlfredLayout.badgeSize, height: AlfredLayout.badgeSize)
        .shadow(color: Color.black.opacity(0.28), radius: 8, x: 0, y: 4)
        .offset(y: motion.bobY)
        .rotationEffect(.degrees(motion.tiltDeg))
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(Self.accessibilityLabel(for: model.state))
    }

    static func motion(state: AlfredModel.State, time: Double, reduce: Bool) -> (bobY: CGFloat, tiltDeg: Double) {
        guard !reduce else { return (0, 0) }
        switch state {
        case .idle:
            return (CGFloat(sin(time * 1.4) * 2.0), 0)
        case .talking:
            return (CGFloat(sin(time * 9.0) * 3.5), sin(time * 6.0) * 1.5)
        case .sipping:
            return (CGFloat(sin(time * 2.5) * 1.5), sin(time * 3.2) * 5.0)
        }
    }

    static func accessibilityLabel(for state: AlfredModel.State) -> String {
        switch state {
        case .idle: return "Alfred, waiting"
        case .talking: return "Alfred, speaking"
        case .sipping: return "Alfred, sipping tea"
        }
    }
}

/// Rounded dark + gold placeholder when bundled PNGs are absent (never crashes).
struct AlfredFallbackBadge: View {
    let state: AlfredModel.State

    private let ink = Color(nsColor: NSColor(calibratedRed: 0.11, green: 0.11, blue: 0.13, alpha: 0.94))
    private let gold = Color(nsColor: NSColor(calibratedRed: 0.85, green: 0.68, blue: 0.34, alpha: 1.0))

    var body: some View {
        RoundedRectangle(cornerRadius: 24, style: .continuous)
            .fill(ink)
            .overlay(
                RoundedRectangle(cornerRadius: 24, style: .continuous)
                    .strokeBorder(gold, lineWidth: 2)
            )
            .overlay(
                VStack(spacing: 4) {
                    Text("A")
                        .font(.system(size: 38, weight: .semibold, design: .serif))
                        .foregroundStyle(gold)
                    if state == .sipping {
                        Text("Tea")
                            .font(.system(size: 11, weight: .medium))
                            .foregroundStyle(gold.opacity(0.9))
                    } else if state == .talking {
                        Text("...")
                            .font(.system(size: 13, weight: .bold))
                            .foregroundStyle(gold.opacity(0.9))
                    }
                }
            )
            .frame(width: 104, height: 104)
    }
}

/// Cream + dark answer card opened inward beside Alfred.
public struct AlfredCardView: View {
    @ObservedObject var model: AlfredModel

    private let cream = Color(nsColor: NSColor(calibratedRed: 0.98, green: 0.95, blue: 0.88, alpha: 0.97))
    private let darkInk = Color(nsColor: NSColor(calibratedRed: 0.13, green: 0.11, blue: 0.09, alpha: 1.0))
    private let goldBorder = Color(nsColor: NSColor(calibratedRed: 0.72, green: 0.56, blue: 0.25, alpha: 0.75))

    public init(model: AlfredModel) {
        self.model = model
    }

    public var body: some View {
        HStack(spacing: 0) {
            if model.side == .right { Spacer(minLength: 0) }
            if let text = model.answerText {
                Text(text)
                    .font(.system(size: 13, weight: .regular))
                    .foregroundStyle(darkInk)
                    .lineLimit(6)
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: 260, alignment: .leading)
                    .padding(.horizontal, 14)
                    .padding(.vertical, 10)
                    .background(
                        RoundedRectangle(cornerRadius: 14, style: .continuous)
                            .fill(cream)
                    )
                    .overlay(
                        RoundedRectangle(cornerRadius: 14, style: .continuous)
                            .strokeBorder(goldBorder, lineWidth: 1)
                    )
                    .shadow(color: Color.black.opacity(0.18), radius: 8, x: 0, y: 3)
            }
            if model.side == .left { Spacer(minLength: 0) }
        }
        .padding(8)
        .frame(maxWidth: .infinity, maxHeight: .infinity,
               alignment: model.side == .right ? .trailing : .leading)
    }
}

/// Cached loader for Alfred's pre-made PNGs inside `Contents/Resources/Alfred/`.
enum AlfredArt {
    static func resourceName(for state: AlfredModel.State) -> String {
        switch state {
        case .idle: return "alfred-idle"
        case .talking: return "alfred-talk"
        case .sipping: return "alfred-sip"
        }
    }

    @MainActor private static var cache: [AlfredModel.State: NSImage] = [:]

    @MainActor static func image(for state: AlfredModel.State) -> NSImage? {
        if let cached = cache[state] { return cached }
        let name = resourceName(for: state)
        guard let url = Bundle.main.url(forResource: name, withExtension: "png", subdirectory: "Alfred"),
              let image = NSImage(contentsOf: url) else {
            return nil
        }
        cache[state] = image
        return image
    }
}
