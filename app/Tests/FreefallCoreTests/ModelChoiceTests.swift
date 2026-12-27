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
            #expect(offer?.provider == "Local", provider)
            #expect(offer?.title == "Use Local", provider)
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

    @Test func turningChatGPTOffAlwaysReturnsToLocal() {
        #expect(ModelChoice.providerAfterChatGPTOff(previous: "Demo") == "Local")
        #expect(ModelChoice.providerAfterChatGPTOff(previous: nil) == "Local")
        #expect(ModelChoice.providerAfterChatGPTOff(previous: ChatGPTPlan.providerName) == "Local")
        #expect(ModelChoice.providerAfterChatGPTOff(previous: "Anthropic") == "Local")
        #expect(ModelChoice.defaultProvider == "Local")
    }
}
