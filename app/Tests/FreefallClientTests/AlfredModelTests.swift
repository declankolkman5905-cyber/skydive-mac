import Foundation
import FreefallCore
import Testing
@testable import FreefallClient

/// State transitions, tea sip timing/guards, CompanionSettings defaults/round-trip,
/// and pure screen-edge frame math for Alfred.
@Suite struct AlfredModelTests {
    final class FakeClock {
        var now: TimeInterval
        init(_ start: TimeInterval = 0) { self.now = start }
        func callAsFunction() -> TimeInterval { now }
    }

    @Test func speakTransitionsToTalkingThenIdleAndClearsCard() {
        let clock = FakeClock(10)
        let model = AlfredModel(clock: { clock.now })
        model.speak("Hello, sir.")
        #expect(model.state == .talking)
        #expect(model.answerText == "Hello, sir.")

        let talkEnd = 10 + AlfredModel.talkDuration(for: "Hello, sir.")
        let cardEnd = 10 + AlfredModel.cardDuration(for: "Hello, sir.")

        model.tick(now: talkEnd - 0.05)
        #expect(model.state == .talking)
        #expect(model.answerText == "Hello, sir.")

        model.tick(now: talkEnd)
        #expect(model.state == .idle)
        #expect(model.answerText == "Hello, sir.")

        model.tick(now: cardEnd)
        #expect(model.state == .idle)
        #expect(model.answerText == nil)
    }

    @Test func sipRunsAfterIdleIntervalAndHonorsGuards() {
        let clock = FakeClock(0)
        var allowed = false
        let model = AlfredModel(clock: { clock.now })
        model.sipInterval = 240
        model.sipDuration = 2.4
        model.canSip = { allowed }

        model.tick(now: 239)
        #expect(model.state == .idle)

        // Guard blocks automatic sip.
        model.tick(now: 240)
        #expect(model.state == .idle)

        allowed = true
        model.tick(now: 240)
        #expect(model.state == .sipping)

        model.tick(now: 242.3)
        #expect(model.state == .sipping)

        model.tick(now: 242.4)
        #expect(model.state == .idle)
    }

    @Test func speakCancelsActiveSipAndResetsIdleTimer() {
        let clock = FakeClock(0)
        let model = AlfredModel(clock: { clock.now })
        model.sipInterval = 240
        model.sipDuration = 2.4

        model.tick(now: 240)
        #expect(model.state == .sipping)

        model.speak("At once.", now: 240)
        #expect(model.state == .talking)
        #expect(model.answerText == "At once.")

        let talkEnd = 240 + AlfredModel.talkDuration(for: "At once.")
        let cardEnd = 240 + AlfredModel.cardDuration(for: "At once.")
        model.tick(now: talkEnd)
        #expect(model.state == .idle)
        model.tick(now: cardEnd)
        #expect(model.state == .idle)
        #expect(model.answerText == nil)

        // Idle timer restarted when talking ended, not from 0.
        model.tick(now: talkEnd + 239)
        #expect(model.state == .idle)
        model.tick(now: talkEnd + 240)
        #expect(model.state == .sipping)
    }

    @Test func forceSipPreviewsImmediately() {
        let clock = FakeClock(5)
        let model = AlfredModel(clock: { clock.now })
        model.canSip = { false }
        model.speak("Working on it.")
        #expect(model.requestSip(force: false) == false)
        #expect(model.state == .talking)

        #expect(model.requestSip(force: true) == true)
        #expect(model.state == .sipping)
        #expect(model.answerText == nil)
    }

    @Test func companionSettingsRoundTripAndOldJSONDefaults() throws {
        let oldJSON = Data(#"{"memoryEnabled":false}"#.utf8)
        let decodedOld = try JSONDecoder().decode(CompanionSettings.self, from: oldJSON)
        #expect(decodedOld.memoryEnabled == false)
        #expect(decodedOld.alfredEnabled == true)
        #expect(decodedOld.alfredSide == "right")
        #expect(decodedOld.alfredSipMinutes == 4)

        let invalidJSON = Data(#"{"alfredSide":"top","alfredSipMinutes":7}"#.utf8)
        let decodedInvalid = try JSONDecoder().decode(CompanionSettings.self, from: invalidJSON)
        #expect(decodedInvalid.alfredSide == "right")
        #expect(decodedInvalid.alfredSipMinutes == 4)

        var custom = CompanionSettings()
        custom.alfredEnabled = false
        custom.alfredSide = "left"
        custom.alfredSipMinutes = 10
        let data = try JSONEncoder().encode(custom)
        let roundTripped = try JSONDecoder().decode(CompanionSettings.self, from: data)
        #expect(roundTripped.alfredEnabled == false)
        #expect(roundTripped.alfredSide == "left")
        #expect(roundTripped.alfredSipMinutes == 10)
    }

    @Test func layoutPinsToEdgesAndOpensInward() {
        let large = CGRect(x: 0, y: 0, width: 1920, height: 1080)
        let rightBadge = AlfredLayout.badgeFrame(side: .right, in: large)
        let rightCard = AlfredLayout.cardFrame(side: .right, badgeFrame: rightBadge, in: large)
        #expect(rightBadge.width == 128 && rightBadge.height == 128)
        #expect(rightBadge.maxX == large.maxX - 12)
        #expect(rightCard.maxX < rightBadge.minX)
        #expect(large.contains(rightBadge))
        #expect(large.contains(rightCard))

        let leftBadge = AlfredLayout.badgeFrame(side: .left, in: large)
        let leftCard = AlfredLayout.cardFrame(side: .left, badgeFrame: leftBadge, in: large)
        #expect(leftBadge.minX == large.minX + 12)
        #expect(leftCard.minX > leftBadge.maxX)
        #expect(large.contains(leftBadge))
        #expect(large.contains(leftCard))

        let small = CGRect(x: 0, y: 0, width: 400, height: 300)
        let smallRightBadge = AlfredLayout.badgeFrame(side: .right, in: small)
        let smallRightCard = AlfredLayout.cardFrame(side: .right, badgeFrame: smallRightBadge, in: small)
        #expect(small.contains(smallRightBadge))
        #expect(small.contains(smallRightCard))

        let smallLeftBadge = AlfredLayout.badgeFrame(side: .left, in: small)
        let smallLeftCard = AlfredLayout.cardFrame(side: .left, badgeFrame: smallLeftBadge, in: small)
        #expect(small.contains(smallLeftBadge))
        #expect(small.contains(smallLeftCard))
    }
}
