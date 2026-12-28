import FreefallCore
import Testing
@testable import FreefallApp

/// Regression tests for free-local-only onboarding setup UI.
@MainActor @Test func onboardingOffersOnlyTheFreeLocalModel() {
    #expect(OnboardingView.manualProviders.map(\.value) == ["Local"])
}
