import Foundation
import Testing
@testable import FreefallCore

/// Keep the MacBook Neo's default model small and consistent with the Python brain.
@Suite struct LocalModelDefaultTests {
    @Test func localDefaultsToTheModelTheReadmeRecommends() {
        #expect(BrainLaunch.provider(named: "Local").defaultModel == "qwen3-vl:2b-instruct")
        #expect(BrainLaunch.spec(provider: "Local", model: "") == "ollama:qwen3-vl:2b-instruct")
        #expect(BrainLaunch.spec(provider: "Local", model: "llava") == "ollama:llava", "a chosen model still wins")
    }

    @Test func onboardingNamesTheExactPullCommand() {
        let empty = BrainLaunch.localPullHint(model: "")
        #expect(empty.contains("ollama pull qwen3-vl:2b-instruct once in Terminal (a 1.9 GB download)"))
        #expect(empty.contains("Freefall never downloads it for you."))
        #expect(BrainLaunch.localPullHint(model: "qwen3-vl:2b-instruct") == empty)
        let other = BrainLaunch.localPullHint(model: " llava:13b ")
        #expect(other.contains("ollama pull llava:13b once in Terminal."))
        #expect(!other.contains("GB"), "the size is known only for the default")
    }
}
