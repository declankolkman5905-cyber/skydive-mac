import AppKit
import SwiftUI

/// Alfred's badge with a short hologram print-in effect for app launch.
/// It draws the existing badge, then reveals it from top to bottom behind a
/// moving print bar. Reduce Motion skips the effect and shows the full badge.
public struct AlfredHologramBadgeView: View {
    @ObservedObject var model: AlfredModel

    public init(model: AlfredModel) {
        self.model = model
    }

    public var body: some View {
        let reduce = Theme.Motion.reduce
        let frame = AlfredHologram.frame(progress: model.revealProgress, time: model.time, reduce: reduce)
        ZStack {
            if frame.isRevealing {
                AlfredBadgeView(model: model)
                    .opacity(frame.ghostOpacity)
                    .saturation(0)
            }
            AlfredBadgeView(model: model)
                .mask(AlfredHologramRevealMask(fraction: frame.visibleFraction))
            if frame.isRevealing {
                AlfredHologramScanOverlay(frame: frame)
                    .frame(width: 112, height: 112)
            }
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(Self.accessibilityLabel(for: model.state, revealing: frame.isRevealing))
    }

    static func accessibilityLabel(for state: AlfredModel.State, revealing: Bool) -> String {
        if revealing { return "Alfred, printing hologram" }
        switch state {
        case .idle: return "Alfred, waiting"
        case .talking: return "Alfred, speaking"
        case .sipping: return "Alfred, sipping tea"
        }
    }
}

/// Shows only the part of the badge above the print line.
private struct AlfredHologramRevealMask: Shape {
    var fraction: CGFloat

    func path(in rect: CGRect) -> Path {
        let side = min(rect.width, rect.height)
        let inset = max(0, (side - 112) / 2)
        let width = max(0, rect.width - inset * 2)
        let height = max(0, rect.height - inset * 2)
        let visible = height * min(max(fraction, 0), 1)
        return Path(CGRect(x: rect.minX + inset, y: rect.minY + inset, width: width, height: visible))
    }
}

/// Scan lines, edge glow and the bright print bar over the badge.
private struct AlfredHologramScanOverlay: View {
    let frame: AlfredHologram.Frame

    private let holo = Color(nsColor: NSColor(calibratedRed: 0.56, green: 0.90, blue: 1.0, alpha: 1.0))

    var body: some View {
        GeometryReader { geo in
            ZStack(alignment: .top) {
                scanLines
                RoundedRectangle(cornerRadius: 24, style: .continuous)
                    .strokeBorder(holo.opacity(frame.glowOpacity), lineWidth: 1.5)
                LinearGradient(
                    colors: [
                        Color.clear,
                        holo.opacity(0.55 * frame.scanOpacity),
                        Color.white.opacity(frame.scanOpacity),
                        holo.opacity(0.55 * frame.scanOpacity),
                        Color.clear,
                    ],
                    startPoint: .top,
                    endPoint: .bottom
                )
                .frame(height: 16)
                .offset(y: scanOffset(in: geo.size.height))
                .shadow(color: holo.opacity(frame.glowOpacity), radius: 6)
            }
            .frame(width: geo.size.width, height: geo.size.height, alignment: .top)
        }
        .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
        .blendMode(.screen)
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }

    private var scanLines: some View {
        VStack(spacing: 3) {
            ForEach(0..<28, id: \.self) { _ in
                Rectangle()
                    .fill(Color.white.opacity(0.10))
                    .frame(height: 1)
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .top)
    }

    private func scanOffset(in height: CGFloat) -> CGFloat {
        max(0, min(height - 16, height * frame.scanPosition - 8))
    }
}
