import Foundation
import Testing
@testable import FreefallCore

/// The local-first default is the single approved small vision model for this Mac.
@Suite struct LocalModelDefaultTests {
    @Test func localDefaultsToTheApprovedModel() {
        #expect(BrainLaunch.provider(named: "Local").defaultModel == "qwen3.5:2b")
        #expect(ModelChoice.defaultProvider == "Local")
        #expect(ModelChoice.defaultModel == "qwen3.5:2b")
        #expect(ModelChoice.defaultSpec == "ollama:qwen3.5:2b")
        #expect(BrainLaunch.spec(provider: "Local", model: "") == "ollama:qwen3.5:2b")
        #expect(BrainLaunch.spec(provider: "Local", model: "llava") == "ollama:llava",
                "an explicitly chosen model still wins")
    }

    @Test func onboardingNamesTheExactPullCommandAndCurrentSize() {
        let empty = BrainLaunch.localPullHint(model: "")
        #expect(empty.contains("ollama pull qwen3.5:2b once in Terminal (about 2.7–3.1 GB)"))
        #expect(empty.contains("No key, no paid API and no cloud fallback."))
        #expect(empty.contains("Freefall never downloads it for you."))
        #expect(BrainLaunch.localPullHint(model: "qwen3.5:2b") == empty)

        let other = BrainLaunch.localPullHint(model: " llava:13b ")
        #expect(other.contains("ollama pull llava:13b once in Terminal."))
        #expect(!other.contains("GB"), "the size is known only for the approved default")
    }
}
