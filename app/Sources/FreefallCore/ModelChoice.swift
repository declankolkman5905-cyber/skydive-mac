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


    /// Saving an API key never changes the provider automatically.
    public static func providerAfterSavingKey(current name: String, account: String) -> String? {
        nil
    }

    /// Turning "Use my ChatGPT plan" off restores the provider from before,
    /// but never the Demo model (the user already chose a real one).
    public static func providerAfterChatGPTOff(previous: String?) -> String {
        guard let previous, BrainLaunch.providers.contains(where: { $0.name == previous }),
              !BrainLaunch.provider(named: previous).scripted, previous != ChatGPTPlan.providerName
        else { return defaultProvider }
        return previous
    }
}
