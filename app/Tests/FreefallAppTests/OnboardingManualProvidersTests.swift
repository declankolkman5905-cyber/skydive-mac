"""Regression tests for free-local-only voice and model setup UI."""

import FreefallCore
import Testing
@testable import FreefallApp

@MainActor @Test func onboardingOffersOnlyTheFreeLocalModel() {
    #expect(OnboardingView.manualProviders.map(\\.value) == ["Local"])
}
