import Foundation
import Testing
@testable import FreefallClient

@Suite("Gremlin drive hologram")
struct HoloGremlinTests {
    @Test("Gremlin drive triggers")
    func triggers() {
        #expect(HoloIntent.isDesignRequest("Gremlin driving through a department store"))
        #expect(HoloIntent.isHologramRequest("show me gizmo driving"))
        #expect(HoloIntent.isHologramRequest("gizmo"))
        #expect(HoloIntent.holoSubject(from: "show me gizmo driving") == "gizmo driving")
        #expect(HoloIntent.holoSubject(from: "hologram of a gremlin driving a kart") == "gremlin driving a kart")
    }

    @Test("Gremlin blueprint parts and title")
    func blueprint() {
        // The engine route is HoloEngine.buildGremlin via HoloKind.gremlin.
        let gizmo = HoloEngine.make(from: "Gizmo driving through a department store")
        #expect(gizmo.kind == .gremlin)
        #expect(gizmo.title == "GIZMO DRIVE")
        #expect(gizmo.parts.contains { $0.name == "Car" })
        #expect(gizmo.parts.contains { $0.name == "Gizmo" })
        #expect(gizmo.parts.contains { $0.name == "Wheels" })
        #expect(gizmo.parts.contains { $0.name == "Shelves" })
        #expect(gizmo.features.contains("Getaway kart"))
        #expect(gizmo.callouts.count >= 2)

        let gremlin = HoloEngine.make(from: "Gremlin driving like a maniac in a store")
        #expect(gremlin.kind == .gremlin)
        #expect(gremlin.title == "GREMLIN DRIVE")
        #expect(gremlin.features.contains("Department store"))

        #expect(gizmo == HoloEngine.make(from: "Gizmo driving through a department store"))
        #expect(gizmo.totalEdges > 40)
    }
}
