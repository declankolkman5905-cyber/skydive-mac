import Foundation
import Testing
@testable import FreefallCore

/// A fresh install stays local regardless of cloud credentials or sign-in state.
/// Hosted providers remain available when the user explicitly chooses them.
@Suite struct FirstWorkingModelTests {
    static let repoPicksURL = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("src/freefall/model_picks.json")
    let picks = ModelPicks.load(from: [FirstWorkingModelTests.repoPicksURL])

    func keys(_ accounts: String...) -> (String) -> Bool { { accounts.contains($0) } }

    func pick(_ saved: (String) -> Bool, _ signIn: ChatGPTPlan.SignIn = .signedOut,
              _ ollama: [String] = []) -> String {
        let choice = ModelChoice.firstWorking(keySaved: saved, chatgpt: signIn, ollamaModels: ollama, picks: picks)
        return BrainLaunch.spec(provider: choice.provider, model: choice.model)
    }

    @Test func keysAndChatGPTSignInNeverAutoSelectAHostedProvider() {
        #expect(pick(keys()) == "ollama:qwen3.5:2b")
        #expect(pick(keys("OPENAI_API_KEY", "OPENROUTER_API_KEY", "ANTHROPIC_API_KEY")) == "ollama:qwen3.5:2b")
        #expect(pick(keys("GEMINI_API_KEY", "DEEPSEEK_API_KEY"), .chatgpt) == "ollama:qwen3.5:2b")
        #expect(pick(keys("OPENAI_API_KEY"), .apiKey) == "ollama:qwen3.5:2b")
        #expect(pick(keys(), .unchecked) == "ollama:qwen3.5:2b")
    }

    @Test func onlyTheExactApprovedLocalModelCanImproveTheDefault() {
        #expect(ModelChoice.visionModel(["llama3:8b", "qwen3.5:2b"]) == "qwen3.5:2b")
        #expect(ModelChoice.visionModel(["QWEN3.5:2B"]) == nil, "model IDs are matched exactly")
        #expect(ModelChoice.visionModel(["qwen3-vl:4b-instruct", "qwen2.5vl:7b", "gemma3:4b"]) == nil)
        #expect(ModelChoice.visionModel(["llama3:8b", " "]) == nil)
        #expect(pick(keys("OPENAI_API_KEY"), .signedOut,
                     ["llama3:8b", "qwen3-vl:4b-instruct"]) == "ollama:qwen3.5:2b")
        #expect(pick(keys(), .signedOut, ["qwen3.5:2b"]) == "ollama:qwen3.5:2b")
    }

    @Test func hostedProvidersRemainAvailableForAnExplicitChoiceWhenTheirKeyExists() {
        let hosted = ["OpenRouter", "OpenAI", "Anthropic", "Gemini", "DeepSeek"]
        for name in hosted {
            let provider = BrainLaunch.provider(named: name)
            #expect(provider.keyAccount != nil, "\(name) still has a key-backed provider")
            let account = provider.keyAccount ?? ""
            #expect(!ModelChoice.needsRealModel(provider: name, keySaved: { $0 == account }),
                    "\(name) is usable when its key is saved")
            #expect(BrainLaunch.spec(provider: name, model: "") == "\(provider.vendor):\(provider.defaultModel)")
        }
        #expect(ModelChoice.providerAfterSavingKey(current: "Local", account: "OPENAI_API_KEY") == nil,
                "saving a key must not move the user off Local")
        #expect(ModelChoice.needsRealModel(provider: "OpenAI", keySaved: { _ in false }))
    }

    @Test func onlyLocalCanBeRefinedByTheFirstModelCheck() {
        #expect(ModelChoice.mayImprove(provider: "Local"))
        for provider in ["OpenRouter", "OpenAI", "Anthropic", "Gemini", "DeepSeek", "ChatGPT", "Demo"] {
            #expect(!ModelChoice.mayImprove(provider: provider))
        }
    }

    @Test func benchmarkPicksStillHelpWhenAHostedProviderIsChosenManually() throws {
        let best = try #require(picks.providers["openrouter"]?.bestOverall)
        #expect(best.model == "anthropic/claude-haiku-5.5")
        #expect(best.safe)
        #expect(ModelChoice.preselectedModel(provider: "OpenRouter", picks: picks) == best.model)
        #expect(ModelChoice.preselectedModel(provider: "OpenRouter", picks: .empty)
                == BrainLaunch.provider(named: "OpenRouter").defaultModel)
        #expect(picks.unsafe("google/gemini-3.1-flash-lite"))
    }

    @Test func malformedOrMissingPicksDoNotAffectTheLocalDefault() {
        #expect(ModelPicks.load(from: [URL(fileURLWithPath: "/nonexistent/model_picks.json")]) == .empty)
        #expect(ModelPicks.parse(Data("not json".utf8)) == nil)
        let choice = ModelChoice.firstWorking(keySaved: keys("OPENROUTER_API_KEY"), chatgpt: .signedOut,
                                              ollamaModels: [], picks: .empty)
        #expect(BrainLaunch.spec(provider: choice.provider, model: choice.model) == "ollama:qwen3.5:2b")
    }
}
