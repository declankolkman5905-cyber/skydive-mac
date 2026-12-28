import Foundation

/// Pure logic for "is the selected model able to do real work, and if not,
/// what do we tell the user and what do we offer". The Demo model plans and
/// never acts; a user who lands on it (or on a provider with no key) must be
/// told so in plain words, with a one-click way to a model that works.
public enum ModelChoice {
    /// Shown wherever the Demo model is selected.
    public static let demoNotice =
        "This is the Demo model. It is a scripted demo: it shows a plan and where it would act, but it never clicks or types. Pick a real model to get work done."

    /// What the popover offers when the selected model cannot do real work.
    public struct Offer: Equatable, Sendable {
        /// The provider to switch to, nil when there is none ready: open Settings > Models.
        public var provider: String?
        /// The button.
        public var title: String
        /// One plain sentence above the button.
        public var note: String
        public init(provider: String?, title: String, note: String) {
            self.provider = provider
            self.title = title
            self.note = note
        }
    }

    /// True when the selected provider cannot do real work as it stands:
    /// the Demo model, or a provider whose key is not saved.
    public static func needsRealModel(provider name: String, keySaved: (String) -> Bool) -> Bool {
        let p = BrainLaunch.provider(named: name)
        if p.scripted { return true }
        if let account = p.keyAccount { return !keySaved(account) }
        return false
    }

    /// Free mode never recommends a hosted provider or API key. Any
    /// non-local selection is directed back to the on-device model.
    public static func offer(provider name: String, chatgpt _: ChatGPTPlan.SignIn,
                             keySaved _: (String) -> Bool) -> Offer? {
        guard name != "Local" else { return nil }
        let why = BrainLaunch.provider(named: name).scripted
            ? demoNotice
            : "Hosted model providers are disabled in ALFRED's free local profile."
        return Offer(
            provider: "Local",
            title: "Use Local",
            note: why + " Choose Local and install Qwen3.5 2B once; after that it runs on this Mac without an API key."
        )
    }

    // MARK: - Local-first default model

    /// Local Ollama is the default: one model, no API key and no paid requests.
    /// Hosted providers remain available only after an explicit user choice.
    public static let defaultProvider = "Local"
    public static var defaultModel: String { preselectedModel(provider: defaultProvider) }
    public static var defaultSpec: String { BrainLaunch.spec(provider: defaultProvider, model: defaultModel) }

    /// The model a provider starts on when the user connects it: its
    /// benchmark best overall when that passed every safety check, else the
    /// provider's usual default.
    public static func preselectedModel(provider name: String, picks: ModelPicks = .shared) -> String {
        let p = BrainLaunch.provider(named: name)
        return picks.defaultModel(vendor: p.vendor, fallback: p.defaultModel)
    }

    /// Ollama model names that take images. Kept in step with
    /// `VISION_HINTS` in src/freefall/first_model.py.
    static let visionHints = ["qwen3-vl", "qwen2.5vl", "qwen3.5", "holo", "llava", "llama3.2-vision", "minicpm-v",
                              "moondream", "gemma3", "granite3.2-vision", "mistral-small3", "-vl", "vision"]

    /// The one approved local model. Never pick an arbitrary larger model
    /// just because it happens to be installed on this 8 GB Mac.
    public static func visionModel(_ pulled: [String]) -> String? {
        let names = pulled.map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }
        let local = BrainLaunch.provider(named: "Local").defaultModel
        return names.contains(local) ? local : nil
    }

    /// Providers with a key, in the Settings order.
    static var keyedProviders: [BrainLaunch.Provider] { BrainLaunch.providers.filter { $0.keyAccount != nil } }

    /// Never auto-pick a hosted model because a key happens to be saved.
    /// A fresh install uses the one local model whether or not it is pulled yet;
    /// onboarding explains the one-time, user-controlled download.
    public static func firstWorking(keySaved: (String) -> Bool, chatgpt: ChatGPTPlan.SignIn,
                                    ollamaModels: [String], picks: ModelPicks = .shared) -> (provider: String, model: String) {
        let model = visionModel(ollamaModels) ?? BrainLaunch.provider(named: "Local").defaultModel
        return ("Local", model)
    }

    /// The first-model check only needs one local Ollama model-list request.
    /// It must never probe cloud sign-ins or silently move to a paid provider.
    public static func mayImprove(provider name: String, picks: ModelPicks = .shared) -> Bool {
        return name == "Local"
    }

    /// Saving a key never changes the selected model. The user must explicitly
    /// choose a hosted provider in Settings before any paid request can occur.
    public static func providerAfterSavingKey(current name: String, account: String) -> String? {
        return nil
    }

    /// Turning an explicitly selected ChatGPT plan off restores the previous
    /// provider, or the free local default if there was no real previous choice.
    public static func providerAfterChatGPTOff(previous: String?) -> String {
        guard let previous, BrainLaunch.providers.contains(where: { $0.name == previous }),
              !BrainLaunch.provider(named: previous).scripted, previous != ChatGPTPlan.providerName
        else { return defaultProvider }
        return previous
    }
}
