import Foundation
import Testing
@testable import FreefallClient

/// The launch hologram print: timing, scan geometry, Reduce Motion and model wiring.
@Suite struct AlfredHologramTests {
    final class FakeClock {
        var now: TimeInterval
        init(_ start: TimeInterval = 0) { self.now = start }
        func callAsFunction() -> TimeInterval { now }
    }

    @Test func progressIsLinearAndClamped() {
        let start = 10.0
        #expect(AlfredHologram.progress(start: start, now: 9) == 0)
        let half = AlfredHologram.progress(start: start, now: start + AlfredHologram.duration / 2)
        #expect(abs(half - 0.5) < 0.0001)
        #expect(AlfredHologram.progress(start: start, now: start + AlfredHologram.duration) == 1)
        #expect(AlfredHologram.progress(start: start, now: start + 99) == 1)
    }

    @Test func framePrintsFromTopToBottomAndThenClears() {
        let start = AlfredHologram.frame(progress: 0, time: 0, reduce: false)
        #expect(start.isRevealing)
        #expect(start.visibleFraction == 0)
        #expect(start.scanPosition == 0)
        #expect(start.scanOpacity > 0.6)
        #expect(start.glowOpacity > 0)
        #expect(start.ghostOpacity > 0)

        let mid = AlfredHologram.frame(progress: 0.5, time: 0.2, reduce: false)
        #expect(mid.isRevealing)
        #expect(mid.visibleFraction > 0.5)
        #expect(mid.visibleFraction < 1)
        #expect(mid.scanPosition == mid.visibleFraction)
        #expect(mid.ghostOpacity > 0)

        let end = AlfredHologram.frame(progress: 1, time: 0.2, reduce: false)
        #expect(!end.isRevealing)
        #expect(end.visibleFraction == 1)
        #expect(end.scanOpacity == 0)
        #expect(end.ghostOpacity == 0)
        #expect(end.glowOpacity == 0)
    }

    @Test func reduceMotionSkipsThePrintEffect() {
        let frame = AlfredHologram.frame(progress: 0.2, time: 1, reduce: true)
        #expect(!frame.isRevealing)
        #expect(frame.visibleFraction == 1)
        #expect(frame.scanPosition == 1)
        #expect(frame.scanOpacity == 0)
        #expect(frame.ghostOpacity == 0)
        #expect(frame.glowOpacity == 0)
    }

    @Test func modelRevealRunsOnceAndSettles() {
        let clock = FakeClock(5)
        let model = AlfredModel(clock: { clock.now })
        #expect(model.revealProgress == 1)
        #expect(!model.isRevealing)

        model.beginReveal()
        #expect(model.isRevealing)
        #expect(model.revealProgress == 0)
        #expect(model.state == .idle)

        model.tick(now: 5 + AlfredHologram.duration / 2)
        #expect(model.isRevealing)
        #expect(abs(model.revealProgress - 0.5) < 0.0001)

        model.tick(now: 5 + AlfredHologram.duration)
        #expect(!model.isRevealing)
        #expect(model.revealProgress == 1)
        model.tick(now: 99)
        #expect(model.revealProgress == 1)
    }

    @Test func revealLeavesTalkingStateAlone() {
        let clock = FakeClock(0)
        let model = AlfredModel(clock: { clock.now })
        model.speak("At once.", now: 0)
        model.beginReveal(now: 0)
        #expect(model.state == .talking)
        #expect(model.answerText == "At once.")
        model.tick(now: AlfredHologram.duration / 2)
        #expect(model.state == .talking)
        #expect(model.revealProgress > 0)
    }
}
