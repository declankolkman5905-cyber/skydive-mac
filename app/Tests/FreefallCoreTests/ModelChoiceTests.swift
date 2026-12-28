import Testing
@testable import FreefallCore

/// A fresh install and all recovery prompts stay on the free local model.
@Suite struct ModelChoiceTests {
    let noKeys: (String) -> Bool = { _ in false }

    @Test func demoSaysPlainlyThatItNeverActs() {
        #expect(ModelChoice.demoNotice.contains("Demo model"))
        #expect(ModelChoice.demoNotice.contains("never clicks or types"))
        #expect(ModelChoice.needsRealModel(provider: "Demo", keySaved: { _ in true }))
    }

    @Test func demoOffersTheFreeLocalModelEvenWhenChatGPTIsSignedIn() {
        let offer = ModelChoice.offer(provider: "Demo", chatgpt: .chatgpt, keySaved: noKeys)
        #expect(offer?.provider == "Local")
        #expect(offer?.title == "Use Local")
        #expect(offer?.note.contains("without an API key") == true)
    }

    @Test func savedKeysNeverChangeTheFreeRecommendation() {
        let offer = ModelChoice.offer(provider: "Demo", chatgpt: .missing, keySaved: { $0 == "GEMINI_API_KEY" })
        #expect(offer?.provider == "Local")
        #expect(ModelChoice.providerAfterSavingKey(current: "Demo", account: "ANTHROPIC_API_KEY") == nil)
        #expect(ModelChoice.providerAfterSavingKey(current: "Demo", account: "OPENAI_API_KEY") == nil)
    }

    @Test func hostedProvidersAreDirectedBackToLocalEvenWhenTheirKeysExist() {
        for provider in ["OpenAI", "Anthropic", "OpenRouter", "Gemini", "DeepSeek", ChatGPTPlan.providerName] {
            let offer = ModelChoice.offer(provider: provider, chatgpt: .chatgpt, keySaved: { _ in true })
            #expect(offer?.provider == "Local", "hosted providers point to Local")
            #expect(offer?.title == "Use Local", "hosted providers point to Local")
        }
    }

    @Test func localNeedsNoSetupOffer() {
        #expect(ModelChoice.offer(provider: "Local", chatgpt: .chatgpt, keySaved: noKeys) == nil)
    }

    @Test func savingAKeyDoesNotChangeTheCurrentProvider() {
        for name in ["Demo", "Local", "OpenAI", "Anthropic"] {
            #expect(ModelChoice.providerAfterSavingKey(current: name, account: "OPENAI_API_KEY") == nil)
        }
    }

    @Test func savingAKeyNeverSilentlySelectsAPaidProvider() {
        #expect(ModelChoice.providerAfterSavingKey(current: "Demo", account: "ANTHROPIC_API_KEY") == nil)
        #expect(ModelChoice.providerAfterSavingKey(current: "Local", account: "OPENAI_API_KEY") == nil)
        #expect(ModelChoice.providerAfterSavingKey(current: "Demo", account: "NOT_A_KEY") == nil)
    }

    @Test func newInstallsAlwaysChooseTheSingleLocalModel() {
        let savedKey: (String) -> Bool = { _ in true }
        let local = BrainLaunch.provider(named: "Local").defaultModel
        #expect(ModelChoice.defaultProvider == "Local")
        #expect(ModelChoice.defaultModel == "qwen3.5:2b")
        #expect(ModelChoice.defaultSpec == "ollama:qwen3.5:2b")
        #expect(ModelChoice.firstWorking(keySaved: savedKey, chatgpt: .chatgpt, ollamaModels: []) == ("Local", local))
        #expect(ModelChoice.firstWorking(keySaved: savedKey, chatgpt: .chatgpt,
                                          ollamaModels: ["qwen3-vl:4b-instruct"]) == ("Local", local))
        #expect(ModelChoice.firstWorking(keySaved: savedKey, chatgpt: .missing,
                                          ollamaModels: ["qwen3.5:2b"]) == ("Local", local))
        #expect(ModelChoice.mayImprove(provider: "Local"))
        #expect(!ModelChoice.mayImprove(provider: "OpenAI"))
    }

    @Test func turningTheChatGPTPlanOffNeverGoesBackToDemo() {
        #expect(ModelChoice.providerAfterChatGPTOff(previous: "Demo") == ModelChoice.defaultProvider)
        #expect(ModelChoice.providerAfterChatGPTOff(previous: nil) == ModelChoice.defaultProvider)
        #expect(ModelChoice.providerAfterChatGPTOff(previous: ChatGPTPlan.providerName) == ModelChoice.defaultProvider)
        #expect(ModelChoice.providerAfterChatGPTOff(previous: "Anthropic") == "Anthropic")
        #expect(ModelChoice.providerAfterChatGPTOff(previous: "gone") == ModelChoice.defaultProvider)
    }
}
