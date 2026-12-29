import CoreGraphics
import Foundation

/// Timing and visual values for Alfred's hologram print-in reveal at launch.
/// Pure math so the reveal can be tested without AppKit or SwiftUI.
public enum AlfredHologram {
    /// How long the print-in takes, in seconds.
    public static let duration: TimeInterval = 1.6

    /// Values used by one frame of the reveal.
    public struct Frame: Equatable, Sendable {
        public let isRevealing: Bool
        public let visibleFraction: CGFloat
        public let scanPosition: CGFloat
        public let scanOpacity: Double
        public let ghostOpacity: Double
        public let glowOpacity: Double
    }

    /// Linear progress from 0 to 1 for a reveal that started at `start`.
    public static func progress(start: TimeInterval, now: TimeInterval) -> Double {
        guard duration > 0 else { return 1 }
        let elapsed = now - start
        if elapsed <= 0 { return 0 }
        if elapsed >= duration - 1e-9 { return 1 }
        return elapsed / duration
    }

    /// Ease-out curve for the reveal edge. It starts fast and settles softly.
    public static func eased(_ progress: Double) -> Double {
        let p = min(max(progress, 0), 1)
        let left = 1 - p
        return 1 - left * left * left
    }

    /// Values for one frame of the reveal. With Reduce Motion on, or after the
    /// reveal ends, the badge shows fully with no scan overlay.
    public static func frame(progress: Double, time: Double, reduce: Bool) -> Frame {
        let p = min(max(progress, 0), 1)
        guard !reduce, p < 1 else {
            return Frame(isRevealing: false, visibleFraction: 1, scanPosition: 1,
                         scanOpacity: 0, ghostOpacity: 0.35, glowOpacity: 0)
        }
        let eased = eased(p)
        let flicker = 0.85 + 0.15 * sin(time * 31.0)
        let glow = 0.62 + 0.22 * sin(time * 23.0) + 0.08 * sin(time * 61.0)
        return Frame(
            isRevealing: true,
            visibleFraction: CGFloat(eased),
            scanPosition: CGFloat(eased),
            scanOpacity: min(max(flicker, 0), 1),
            ghostOpacity: 0.16 * (1 - p * 0.5),
            glowOpacity: min(max(glow, 0.35), 0.95)
        )
    }
}
