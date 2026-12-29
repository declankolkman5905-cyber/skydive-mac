import Combine
import Foundation

/// State of Alfred, the small butler side companion.
/// Driven by `AlfredController` on a lightweight timer; views read the
/// published fields and `time` without owning timers or `@State`.
public final class AlfredModel: ObservableObject {
    public enum State: String, Equatable, Sendable {
        case idle, talking, sipping
    }

    public enum Side: String, Equatable, Sendable {
        case left, right

        public init(rawSetting: String) {
            self = rawSetting == "left" ? .left : .right
        }
    }

    @Published public private(set) var state: State = .idle
    @Published public private(set) var answerText: String?
    @Published public private(set) var time: Double = 0
    @Published public var side: Side = .right
    @Published public var visible = false
    /// Linear progress (0...1) of the launch hologram print. It stays at 1 when idle.
    @Published public private(set) var revealProgress: Double = 1

    /// Seconds of idle time between automatic tea sips (default 4 minutes).
    public var sipInterval: TimeInterval = 240
    /// How long each sip animation stays on screen.
    public var sipDuration: TimeInterval = 2.4
    /// Guard checked before starting an automatic sip (e.g. no confirm/listening/live).
    public var canSip: () -> Bool = { true }

    private let clock: () -> TimeInterval
    private var lastActivity: TimeInterval
    private var talkUntil: TimeInterval?
    private var cardUntil: TimeInterval?
    private var sipUntil: TimeInterval?
    private var revealStart: TimeInterval?

    public init(clock: @escaping () -> TimeInterval = { ProcessInfo.processInfo.systemUptime }) {
        self.clock = clock
        let t = clock()
        self.lastActivity = t
        self.time = t
    }

    /// True while the launch hologram print is still playing.
    public var isRevealing: Bool { revealStart != nil }

    public static func talkDuration(for text: String) -> TimeInterval {
        max(1.2, min(8.0, 0.8 + 0.045 * Double(text.count)))
    }

    public static func cardDuration(for text: String) -> TimeInterval {
        max(3.0, min(10.0, 1.0 + 0.05 * Double(text.count)))
    }

    /// Show an answer beside Alfred and switch to his talking face immediately.
    /// Cancels any active sip and resets the idle sip timer.
    public func speak(_ text: String, now: TimeInterval? = nil) {
        let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }
        let t = now ?? clock()
        time = t
        sipUntil = nil
        state = .talking
        answerText = trimmed
        talkUntil = t + Self.talkDuration(for: trimmed)
        cardUntil = t + Self.cardDuration(for: trimmed)
        lastActivity = t
    }

    /// Start the launch hologram print from the top of the badge.
    /// It does not change the talking or sipping state.
    public func beginReveal(now: TimeInterval? = nil) {
        let t = now ?? clock()
        time = t
        revealStart = t
        revealProgress = 0
        lastActivity = t
    }

    /// Start a tea sip. When `force` is false, requires idle state, no visible
    /// card, and `canSip() == true`.
    @discardableResult
    public func requestSip(force: Bool = false, now: TimeInterval? = nil) -> Bool {
        let t = now ?? clock()
        if !force {
            guard state == .idle, answerText == nil, canSip() else { return false }
        } else {
            talkUntil = nil
            cardUntil = nil
            answerText = nil
        }
        time = t
        state = .sipping
        sipUntil = t + sipDuration
        lastActivity = t
        return true
    }

    public func resetIdleTimer(now: TimeInterval? = nil) {
        let t = now ?? clock()
        lastActivity = t
    }

    public func tick(now: TimeInterval? = nil) {
        let t = now ?? clock()
        time = t

        if let start = revealStart {
            let progress = AlfredHologram.progress(start: start, now: t)
            revealProgress = progress
            if progress >= 1 {
                revealStart = nil
                revealProgress = 1
            }
        }

        if let end = cardUntil, t >= end {
            cardUntil = nil
            answerText = nil
        }

        switch state {
        case .talking:
            if let end = talkUntil, t >= end {
                talkUntil = nil
                state = .idle
                lastActivity = t
            }
        case .sipping:
            if let end = sipUntil, t >= end {
                sipUntil = nil
                state = .idle
                lastActivity = t
            }
        case .idle:
            if answerText == nil, canSip(), sipInterval > 0, t - lastActivity >= sipInterval {
                state = .sipping
                sipUntil = t + sipDuration
                lastActivity = t
            }
        }
    }
}
