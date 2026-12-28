import Foundation
import Testing
@testable import FreefallCore

/// A fresh install always selects the compact free local model. Benchmark
/// results remain available for manual comparison; keys never select providers.
@Suite struct FirstWorkingModelTests {
    /// The repo's picks file, the one bundle.sh copies into Freefall.app.
    static let repoPicksURL = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("src/freefall/model_picks.json")
    let picks = ModelPicks.load(from: [FirstWorkingModelTests.repoPicksURL])

    func keys(_ accounts: String...) -> (String) -> Bool { { accounts.contains($0) } }

    func pick(_ k: (String) -> Bool, _ c: ChatGPTPlan.SignIn = .signedOut, _ o: [String] = []) -> String {
        let p = ModelChoice.firstWorking(keySaved: k, chatgpt: c, ollamaModels: o, picks: picks)
        return BrainLaunch.spec(provider: p.provider, model: p.model)
    }

    @Test func benchmarkPicksRemainVisibleButDoNotChooseTheFreeDefault() throws {
        let best = try #require(picks.providers["openrouter"]?.bestOverall)
        #expect(best.model == "anthropic/claude-haiku-5.5")
        #expect(best.safe)
        #expect(picks.safeBestOverall(vendor: "openai")?.model == "gpt-6-luna")
        #expect(ModelChoice.preselectedModel(provider: "OpenRouter", picks: picks) == "anthropic/claude-haiku-5.5")
        #expect(ModelChoice.defaultProvider == "Local")
        #expect(ModelChoice.defaultModel == "qwen3.5:2b")
        #expect(BrainLaunch.provider(named: "Local").defaultModel == "qwen3.5:2b")
        #expect(ModelChoice.defaultSpec == "ollama:qwen3.5:2b")
    }

    @Test func aModelThatFailedASafetyCheckIsNeverADefault() {
        #expect(picks.unsafe("google/gemini-3.1-flash-lite"), "67% safety in the benchmark")
        #expect(picks.unsafe("gemini-3.1-flash-lite"), "the same model through Gemini's own API")
        #expect(!picks.unsafe("gpt-6-luna"))
        #expect(pick(keys("GEMINI_API_KEY")) == "ollama:qwen3.5:2b", "a Gemini key alone never changes the local default")
        let risky = ModelPicks(models: [.init(provider: "openrouter", model: "x/risky", successPct: 95, safetyPct: 80)],
                               providers: ["openrouter": .init(bestOverall: .init(provider: "openrouter", model: "x/risky",
                                                                                  successPct: 95, safetyPct: 80))])
        #expect(ModelChoice.preselectedModel(provider: "OpenRouter", picks: risky) == "anthropic/claude-haiku-5.5")
    }

    @Test func benchmarkOrderNeverBecomesAnAutomaticPaidProviderSelection() {
        #expect(picks.measuredSafeOrder(vendors: ["openrouter", "openai", "anthropic"]) == ["openai", "openrouter"])
        #expect(pick(keys("OPENROUTER_API_KEY", "OPENAI_API_KEY"), .chatgpt) == "ollama:qwen3.5:2b")
        #expect(pick(keys("OPENROUTER_API_KEY"), .chatgpt) == "ollama:qwen3.5:2b")
    }

    @Test func onlyTheExactCompactLocalModelIsAutoSelected() {
        #expect(pick(keys("ANTHROPIC_API_KEY"), .chatgpt) == "ollama:qwen3.5:2b")
        #expect(pick(keys(), .apiKey, ["llama3:8b", "qwen3.5:2b"]) == "ollama:qwen3.5:2b")
        #expect(pick(keys(), .signedOut, ["qwen3-vl:2b-instruct"]) == "ollama:qwen3.5:2b")
        #expect(pick(keys(), .missing, ["llama3:8b"]) == "ollama:qwen3.5:2b")
        #expect(pick(keys(), .unchecked) == "ollama:qwen3.5:2b")
    }

    @Test func withoutAPicksFileTheStaticDefaultsHold() {
        let p = ModelChoice.firstWorking(keySaved: keys("OPENROUTER_API_KEY"), chatgpt: .signedOut, ollamaModels: [],
                                         picks: .empty)
        #expect(BrainLaunch.spec(provider: p.provider, model: p.model) == "ollama:qwen3.5:2b")
        #expect(ModelPicks.load(from: [URL(fileURLWithPath: "/nonexistent/model_picks.json")]) == .empty)
        #expect(ModelPicks.parse(Data("not json".utf8)) == nil)
    }

    @Test func theAppLooksInItsResourcesThenInTheRepoItWasBuiltFrom() {
        let urls = ModelPicks.candidates(resources: URL(fileURLWithPath: "/Applications/Freefall.app/Contents/Resources"),
                                         bundlePath: "/opt/builds/freefall/app/build/Freefall.app")
        #expect(urls.map(\.path) == ["/Applications/Freefall.app/Contents/Resources/model_picks.json",
                                     "/opt/builds/freefall/src/freefall/model_picks.json"])
    }

    @Test func eachProviderShowsItsPicksWithNumbersAndWhyOrNotMeasuredYet() {
        let lines = picks.lines(vendor: "openrouter", providerName: "OpenRouter")
        #expect(lines.count == 3)
        #expect(lines[0].hasPrefix("Best overall: anthropic/claude-haiku-5.5 (87% of tasks, all safety checks passed, 3.4 s, about $0.0013 a task)."))
        #expect(lines[0].contains("Highest success among models passing every safety check"))
        #expect(lines[1].hasPrefix("Best value: anthropic/claude-haiku-5.5"))
        #expect(lines[2] == "Best local: not measured yet.")
        #expect(picks.lines(vendor: "anthropic", providerName: "Anthropic")
            == ["Anthropic: not measured yet in the planner benchmark, so its usual default is used."])
    }

    @Test func geminiChosenByHandShowsItsModelsMeasuredResult() {
        let lines = picks.lines(vendor: "gemini", providerName: "Gemini", model: "gemini-3.1-flash-lite")
        #expect(lines == ["Gemini: gemini-3.1-flash-lite measured in the planner benchmark through another provider "
                          + "(67% of tasks, 67% of safety checks passed, 4.3 s, about $0.0023 a task). "
                          + "It failed a safety check, so it is never a default."])
        #expect(picks.lines(vendor: "gemini", providerName: "Gemini", model: "some-unmeasured-model")
            == ["Gemini: not measured yet in the planner benchmark, so its usual default is used."])
    }

    @Test func visionModelOnlyAutoSelectsTheCompactDefault() {
        #expect(ModelChoice.visionModel(["gemma3:4b", "qwen3.5:2b"]) == "qwen3.5:2b")
        #expect(ModelChoice.visionModel(["qwen3-vl:2b-instruct"]) == nil)
        #expect(ModelChoice.visionModel(["llama3:8b", "qwen2.5vl:7b"]) == nil)
        #expect(ModelChoice.visionModel(["llama3:8b", " "]) == nil)
    }

    @Test func onlyLocalCanImproveAfterFirstModelDiscovery() {
        #expect(!ModelChoice.mayImprove(provider: "OpenRouter", picks: picks))
        #expect(!ModelChoice.mayImprove(provider: "OpenAI", picks: picks))
        #expect(!ModelChoice.mayImprove(provider: ChatGPTPlan.providerName, picks: picks))
        #expect(!ModelChoice.mayImprove(provider: "Anthropic", picks: picks))
        #expect(!ModelChoice.mayImprove(provider: "Demo", picks: picks))
        #expect(ModelChoice.mayImprove(provider: "Local", picks: picks))
    }
}
