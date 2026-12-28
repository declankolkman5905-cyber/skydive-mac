import CoreGraphics
import Testing
@testable import FreefallClient

/// Geometry checks for the compact penguin companion.
@Suite struct PenguinBuddyTests {
    @Test func silhouetteFitsTheExistingBuddyBadge() {
        let bounds = PenguinShape().path(in: CGRect(x: 0, y: 0, width: 28, height: 28)).boundingRect
        #expect(bounds.minX >= 0)
        #expect(bounds.minY >= 0)
        #expect(bounds.maxX <= 28)
        #expect(bounds.maxY <= 28)
        #expect(bounds.width >= 23)
        #expect(bounds.height >= 24)
    }

    @Test func legacyShapeNameUsesTheNewPenguinSilhouette() {
        let rect = CGRect(x: 0, y: 0, width: 28, height: 28)
        #expect(DropShape().path(in: rect).boundingRect == PenguinShape().path(in: rect).boundingRect)
    }
}
