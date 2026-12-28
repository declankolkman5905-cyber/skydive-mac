import Foundation
import FreefallClient
import FreefallCore
import Testing
@testable import FreefallApp

@MainActor
private func freshState(suite: String = "ai.freefall.app.first-model-tests.\(UUID().uuidString)")
    -> (AppState, UserDefaults) {
    KeychainStore.service = "ai.freefall.first-model-tests"
    AppState.keyPresence.clear()
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    let state = AppState(store: store)
    state.keyIsSaved = { _ in false }
    state.listOllamaModels = { done in done([]) }
    state.applyBrainSettings = {}
    return (state, store)
}

@MainActor
private func nextLaunch(_ store: UserDefaults) -> AppState {
    let state = AppState(store: store)
    state.keyIsSaved = { _ in false }
    state.listOllamaModels = { done in done([]) }
    state.applyBrainSettings = {}
    return state
}

@MainActor @Test func aFreshInstallStartsOnTheApprovedLocalModel() {
    let (state, store) = freshState()
    #expect(state.provider == "Local")
    #expect(state.model == "qwen3.5:2b")
    #expect(state.providerSpec == "ollama:qwen3.5:2b")
    #expect(state.providerPickedForMe)
    #expect(store.string(forKey: "provider") == "Local")
    #expect(store.string(forKey: "model") == "qwen3.5:2b")
}

@MainActor @Test func firstModelCheckOnlyListsLocalModelsAndNeverChecksCloudSignIn() {
    let (state, _) = freshState()
    var cloudChecks = 0
    var localChecks = 0
    state.checkCodexSignIn = { done in
        cloudChecks += 1
        done()
    }
    state.keyIsSaved = { _ in true }
    state.listOllamaModels = { done in
        localChecks += 1
        done(["llama3:8b", "qwen3-vl:4b-instruct"])
    }

    var finished = false
    state.pickFirstModel { finished = true }
    #expect(finished)
    #expect(cloudChecks == 0)
    #expect(localChecks == 1)
    #expect(state.provider == "Local")
    #expect(state.model == "qwen3.5:2b")
}

@MainActor @Test func theApprovedModelIsRecognizedWhenAlreadyPulled() {
    let (state, _) = freshState()
    state.listOllamaModels = { done in done(["llama3:8b", "qwen3.5:2b"]) }
    var finished = false
    state.pickFirstModel { finished = true }
    #expect(finished)
    #expect(state.provider == "Local")
    #expect(state.model == "qwen3.5:2b")
}

@MainActor @Test func aProviderTheUserExplicitlyChoseIsNeverReplaced() {
    let (state, store) = freshState()
    state.chooseModel("Anthropic")
    let explicitSpec = state.providerSpec
    #expect(!state.providerPickedForMe)
    #expect(store.string(forKey: "provider") == "Anthropic")

    var localChecks = 0
    state.listOllamaModels = { done in
        localChecks += 1
        done(["qwen3.5:2b"])
    }
    var finished = false
    state.pickFirstModel { finished = true }
    #expect(finished)
    #expect(localChecks == 0)
    #expect(state.provider == "Anthropic")
    #expect(state.providerSpec == explicitSpec)
}

@MainActor @Test func anExplicitHostedProviderWithItsSavedKeyRemainsAvailable() {
    let suite = "ai.freefall.app.first-model-hosted.\(UUID().uuidString)"
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    store.set("OpenAI", forKey: "provider")
    store.set("gpt-6-luna", forKey: "model")
    store.set(false, forKey: "providerPickedForMe")
    let state = AppState(store: store)
    state.keyIsSaved = { $0 == "OPENAI_API_KEY" }

    #expect(state.provider == "OpenAI")
    #expect(state.providerSpec == "openai:gpt-6-luna")
    #expect(!ModelChoice.needsRealModel(provider: state.provider, keySaved: state.keyIsSaved))
    #expect(!state.providerPickedForMe)
}

@MainActor @Test func anImplicitLegacyHostedPickMigratesToLocalButAnExplicitOneDoesNot() {
    let implicitSuite = "ai.freefall.app.first-model-migrate.\(UUID().uuidString)"
    let implicitStore = UserDefaults(suiteName: implicitSuite)!
    implicitStore.removePersistentDomain(forName: implicitSuite)
    implicitStore.set(true, forKey: "onboarded")
    implicitStore.set("OpenAI", forKey: "provider")
    implicitStore.set("gpt-6-luna", forKey: "model")
    implicitStore.set(true, forKey: "providerPickedForMe")
    let migrated = AppState(store: implicitStore)
    #expect(migrated.provider == "Local")
    #expect(migrated.model == "qwen3.5:2b")
    #expect(implicitStore.string(forKey: "provider") == "Local")

    let explicitSuite = "ai.freefall.app.first-model-explicit.\(UUID().uuidString)"
    let explicitStore = UserDefaults(suiteName: explicitSuite)!
    explicitStore.removePersistentDomain(forName: explicitSuite)
    explicitStore.set("OpenAI", forKey: "provider")
    explicitStore.set("gpt-6-luna", forKey: "model")
    explicitStore.set(false, forKey: "providerPickedForMe")
    let explicit = AppState(store: explicitStore)
    #expect(explicit.provider == "OpenAI")
    #expect(explicit.model == "gpt-6-luna")
}

@MainActor @Test func anExistingInstallWithoutAnExplicitProviderMigratesToLocal() {
    let suite = "ai.freefall.app.first-model-old-install.\(UUID().uuidString)"
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    store.set(true, forKey: "onboarded")
    store.set("gpt-6-luna", forKey: "model")
    let state = AppState(store: store)
    #expect(state.provider == "Local")
    #expect(state.model == "qwen3.5:2b")
    #expect(store.string(forKey: "provider") == "Local")
    #expect(state.providerPickedForMe)
}

@MainActor @Test func legacyConsentDoesNotSilentlyGrantConsentToAHostedProvider() {
    let suite = "ai.freefall.app.first-model-consent.\(UUID().uuidString)"
    let store = UserDefaults(suiteName: suite)!
    store.removePersistentDomain(forName: suite)
    store.set(true, forKey: "disclosureAccepted")
    let state = AppState(store: store)
    #expect(state.provider == "Local")
    #expect(!state.consent.covers(["OpenAI"]))
}

@MainActor @Test func aTypedModelIsNeverReplacedByTheFirstModelCheck() {
    let (state, store) = freshState()
    state.model = "my-own-model"
    #expect(!state.providerPickedForMe)
    var localChecks = 0
    state.listOllamaModels = { done in
        localChecks += 1
        done(["qwen3.5:2b"])
    }
    var finished = false
    state.pickFirstModel { finished = true }
    #expect(finished)
    #expect(localChecks == 0)
    #expect(state.provider == "Local")
    #expect(state.model == "my-own-model")
    #expect(store.string(forKey: "model") == "my-own-model")
}

@MainActor @Test func choosingTheAlreadySelectedLocalModelCountsAsTheUsersChoice() {
    let (state, _) = freshState()
    #expect(state.provider == "Local" && state.providerPickedForMe)
    state.chooseModel("Local")
    #expect(!state.providerPickedForMe)
}

@MainActor @Test func theLocalDefaultSurvivesOnboardingAndTheNextLaunch() {
    let (state, store) = freshState()
    state.onboarded = true
    let next = nextLaunch(store)
    #expect(next.provider == "Local")
    #expect(next.model == "qwen3.5:2b")
    #expect(next.providerPickedForMe)
}
