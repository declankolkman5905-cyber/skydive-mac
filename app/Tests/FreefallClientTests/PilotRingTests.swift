import CoreGraphics
import Testing
@testable import FreefallClient
@testable import FreefallCore

/// The gold target ring that shows where the companion is about to act.
@Suite struct PilotRingTests {
    @Test func elementFrameGetsAPaddedRing() {
        let ring = ClientSession.pilotRingRect([100, 200, 80, 30])
        #expect(ring == CGRect(x: 94, y: 194, width: 92, height: 42))
    }

    @Test func unusableFramesMakeNoRing() {
        #expect(ClientSession.pilotRingRect([]) == nil)
        #expect(ClientSession.pilotRingRect([1, 2, 3]) == nil)
        #expect(ClientSession.pilotRingRect([10, 20, 0, 30]) == nil)
        #expect(ClientSession.pilotRingRect([Double.nan, 20, 30, 40]) == nil)
        #expect(ClientSession.pilotRingRect([0, 0, 20_000, 10]) == nil)
    }

    @Test func pointRingIsCentredOnThePoint() {
        let ring = ClientSession.pointRing(CGPoint(x: 500, y: 250))
        #expect(ring == CGRect(x: 478, y: 228, width: 44, height: 44))
    }

    @Test func onlyPointerActionsGetAPointRing() {
        #expect(ClientSession.actsAtPoint(.click(x: 1, y: 2, button: .left, count: 1)))
        #expect(ClientSession.actsAtPoint(.double(x: 1, y: 2)))
        #expect(ClientSession.actsAtPoint(.drag(x1: 1, y1: 2, x2: 3, y2: 4)))
        #expect(ClientSession.actsAtPoint(.move(x: 1, y: 2)))
        #expect(!ClientSession.actsAtPoint(.inspect(x: 1, y: 2, w: 3, h: 4)))
        #expect(!ClientSession.actsAtPoint(.scroll(x: 1, y: 2, dx: 0, dy: 5)))
        #expect(!ClientSession.actsAtPoint(.type(text: "hi")))
        #expect(!ClientSession.actsAtPoint(.say(text: "hi")))
    }
}
