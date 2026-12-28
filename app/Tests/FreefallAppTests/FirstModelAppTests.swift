import Foundation
import FreefallClient
import FreefallCore
import Testing
@testable import FreefallApp

@MainActor
private func freshState(suite: String = "ai.freefall.app.first-model-tests") -> (AppState, UserDefaults) {
    KeychainStore.service = "ai.freefall.first-model-tests"  // never the real keys
    AppState.keyPresence.clear()
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    let s = AppState(store: store)
    s.keyIsSaved = { _ in false }
    s.checkCodexSignIn = { done in done() }  // no `codex` process in tests
    s.listOllamaModels = { done in done([]) }  // no network in tests
    s.applyBrainSettings = {}
    return (s, store)
}

/// Nothing chosen and nothing on this Mac: the compact local model, marked as
/// picked for the user so a better one found later can replace it.
@MainActor @Test func aNewUserWithNothingSetUpStartsOnTheLocalModel() {
    let (s, store) = freshState()
    #expect(s.provider == "Local")
    #expect(s.providerSpec == "ollama:qwen3.5:2b")
    #expect(s.providerPickedForMe)
    #expect(store.string(forKey: "provider") == "Local", "saved, so the next launch keeps the pick")
    #expect(store.string(forKey: "model") == s.model)
}

@MainActor @Test func aChatGPTSignInNeverUpgradesTheFreeLocalPicker() {
    let (s, _) = freshState()
    var codexChecks = 0
    s.checkCodexSignIn = { done in
        codexChecks += 1
        done()
    }
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished)
    #expect(codexChecks == 0, "automatic first-run selection never checks or uses a paid plan")
    #expect(s.provider == "Local")
    #expect(s.providerPickedForMe)
}

@MainActor @Test func aPulledOllamaVisionModelIsUsedWhenNothingElseWorks() {
    let (s, _) = freshState()
    s.listOllamaModels = { done in done(["llama3:8b", "qwen3.5:2b"]) }
    var finished = false
    s.pickFirstModel { finished = true }
    let deadline = Date().addingTimeInterval(2)
    while !finished, Date() < deadline { RunLoop.main.run(until: Date().addingTimeInterval(0.01)) }
    #expect(s.provider == "Local")
    #expect(s.model == "qwen3.5:2b")
}

@MainActor @Test func aProviderTheUserChoseIsNeverReplaced() {
    let (s, store) = freshState()
    s.chooseModel("Anthropic")
    #expect(!s.providerPickedForMe)
    #expect(store.string(forKey: "provider") == "Anthropic")
    s.checkCodexSignIn = { [unowned s] done in
        s.chatgptSignIn = .chatgpt
        done()
    }
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished, "returns at once: nothing to check")
    #expect(s.provider == "Anthropic")
}

/// A saved provider key is not permission to use a hosted model.
@MainActor @Test func aSavedProviderKeyNeverChangesTheFreeLocalModel() {
    let (s, _) = freshState()
    s.keyIsSaved = { $0 == "OPENROUTER_API_KEY" || $0 == "OPENAI_API_KEY" }
    s.listOllamaModels = { done in done(["qwen3.5:2b"]) }
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished)
    #expect(s.provider == "Local")
    #expect(s.model == "qwen3.5:2b")
}

/// An install from before the pick saved the provider only when it changed:
/// it moves to the local model, never back to an implicit cloud provider.
@MainActor @Test func anExistingInstallWithNoSavedProviderMovesToLocal() {
    for seed in [("onboarded", true as Any), ("model", "gpt-6-luna" as Any), ("disclosureRecipients", ["OpenAI"] as Any)] {
        KeychainStore.service = "ai.freefall.first-model-tests"
        let suite = "ai.freefall.app.first-model-existing"
        let store = UserDefaults(suiteName: suite)!
        store.removePersistentDomain(forName: suite)
        store.set(seed.1, forKey: seed.0)
        let s = AppState(store: store)
        #expect(s.provider == "Local", "\(seed.0)")
        #expect(s.model == "qwen3.5:2b")
        #expect(s.providerPickedForMe)
        #expect(store.string(forKey: "provider") == "Local", "saved, so it stays local")
    }
}

/// The old disclosureAccepted flag must not become permission for a hosted
/// provider after migrating the old implicit OpenAI default to Local.
@MainActor @Test func legacyConsentNeverNamesACompanyTheUserDidNotSee() {
    KeychainStore.service = "ai.freefall.first-model-tests"
    let suite = "ai.freefall.app.first-model-legacy"
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    store.set(true, forKey: "disclosureAccepted")
    let s = AppState(store: store)
    #expect(s.provider == "Local")
    let openRouter = Disclosure.recipients(provider: "OpenRouter", model: ModelChoice.defaultModel, liveProvider: nil, openAIKey: false)
    #expect(!s.consent.covers(openRouter), "a legacy consent flag cannot authorize a hosted model")
}

/// A model the user typed is their choice: the next launch's pick keeps it.
@MainActor @Test func aTypedModelIsNeverReplacedByThePick() {
    let (s, store) = freshState()
    #expect(s.providerPickedForMe)
    s.model = "my-own-model"
    #expect(!s.providerPickedForMe)
    s.keyIsSaved = { $0 == "OPENROUTER_API_KEY" }
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished)
    #expect(s.model == "my-own-model")
    #expect(store.string(forKey: "model") == "my-own-model")
}

@MainActor @Test func choosingTheCardTheAppPickedCountsAsTheUsersChoice() {
    let (s, _) = freshState()
    #expect(s.provider == "Local" && s.providerPickedForMe)
    s.chooseModel("Local")
    #expect(!s.providerPickedForMe)
}

/// The next launch reads the same store: it keeps the free local selection,
/// never a hosted provider from an old install.
@MainActor private func nextLaunch(_ store: UserDefaults) -> AppState {
    let s = AppState(store: store)
    s.keyIsSaved = { _ in false }
    s.checkCodexSignIn = { done in done() }
    s.listOllamaModels = { done in done([]) }
    s.applyBrainSettings = {}
    return s
}

@MainActor @Test func theFreshPickSurvivesOnboardingAndTheNextLaunch() {
    let (s, store) = freshState(suite: "ai.freefall.app.first-model-relaunch")
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished)
    s.onboarded = true
    let next = nextLaunch(store)
    #expect(next.provider == s.provider && next.provider == "Local")
    #expect(next.model == s.model)
    #expect(next.providerPickedForMe, "still the app's pick, so a better one may replace it")
}

@MainActor @Test func aFreshPickUsesTheCompactLocalModelAndSurvivesTheNextLaunch() {
    let (s, store) = freshState(suite: "ai.freefall.app.first-model-relaunch")
    s.keyIsSaved = { $0 == "OPENROUTER_API_KEY" }
    s.listOllamaModels = { done in done(["qwen3.5:2b"]) }
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished)
    s.onboarded = true
    let next = nextLaunch(store)
    #expect(next.provider == "Local")
    #expect(next.model == "qwen3.5:2b")
}

@MainActor @Test func aSavedHostedProviderMovesToLocalAndNeverStartsCloud() {
    KeychainStore.service = "ai.freefall.first-model-tests"
    let suite = "ai.freefall.app.migrate-hosted-provider"
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    store.set(true, forKey: "onboarded")
    store.set("OpenAI", forKey: "provider")
    store.set("gpt-6-luna", forKey: "model")
    store.set(true, forKey: "providerPickedForMe")

    let s = AppState(store: store)
    #expect(s.provider == "Local")
    #expect(s.providerSpec == "ollama:qwen3.5:2b")
    #expect(s.providerPickedForMe)
    #expect(store.string(forKey: "provider") == "Local")

    s.listOllamaModels = { done in done(["qwen3.5:2b"]) }
    var finished = false
    s.pickFirstModel { finished = true }
    #expect(finished)
    #expect(s.provider == "Local")
    #expect(s.providerSpec == "ollama:qwen3.5:2b")
}

@MainActor @Test func aTypedModelSurvivesTheNextLaunch() {
    let (s, store) = freshState(suite: "ai.freefall.app.first-model-relaunch")
    s.model = "my-own-model"
    s.onboarded = true
    let next = nextLaunch(store)
    #expect(next.provider == s.provider)
    #expect(next.model == "my-own-model")
    #expect(!next.providerPickedForMe)
}

@MainActor @Test func tappingTheAlreadyPickedCardSurvivesTheNextLaunch() {
    let (s, store) = freshState(suite: "ai.freefall.app.first-model-relaunch")
    s.chooseModel(s.provider)
    s.onboarded = true
    let next = nextLaunch(store)
    #expect(next.provider == s.provider && next.provider == "Local")
    #expect(next.model == s.model)
    #expect(!next.providerPickedForMe)
}
