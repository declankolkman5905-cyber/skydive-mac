import Foundation
import Testing
@testable import FreefallClient

@Suite("Gremlin drive hologram")
struct HoloGremlinTests {
    // The engine route is HoloEngine.buildGremlin via HoloKind.gremlin.
    @Test("Gremlin drive triggers")
    func triggers() {
        #expect(HoloIntent.isDesignRequest("Gremlin driving through a department store"))
        #expect(HoloIntent.isHologramRequest("show me gizmo driving"))
        #expect(HoloIntent.isHologramRequest("gizmo"))
        #expect(HoloIntent.isHologramRequest("mogwai"))
        #expect(HoloIntent.holoSubject(from: "show me gizmo driving") == "gizmo driving")
        #expect(HoloIntent.holoSubject(from: "hologram of a gremlin driving a kart") == "gremlin driving a kart")
    }

    @Test("Gremlin blueprint parts and title")
    func blueprint() {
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

    @Test("Gremlin drive upgrades add parts, signs and lights")
    func upgradedParts() {
        let gizmo = HoloEngine.make(from: "Gizmo driving through a department store")
        for name in ["Aisle", "Shelves", "Signs", "Lights", "Car", "Wheels", "Gizmo", "Goods"] {
            #expect(gizmo.parts.contains { $0.name == name })
        }
        #expect(gizmo.features.contains("Getaway kart"))
        #expect(gizmo.features.contains("Department store"))
        #expect(gizmo.features.contains("Aisle signs"))
        #expect(gizmo.totalEdges > 400)
        let names = gizmo.callouts.map { $0.text }
        #expect(names == ["CAR", "GIZMO", "WHEELS", "SHELVES"])
    }

    @Test("Gremlin drive covers chase words and shopping cart")
    func chaseWords() {
        #expect(HoloIntent.isDesignRequest("shopping cart race through a department store"))
        #expect(HoloIntent.isDesignRequest("Gremlin chasing through the aisles at full speed"))
        let cart = HoloEngine.make(from: "Shopping cart race through a department store")
        #expect(cart.kind == .gremlin)
        #expect(cart.features.contains("Shopping cart"))
        #expect(cart.features.contains("Full speed"))
        let chase = HoloEngine.make(from: "Gremlin chasing through the aisles at full speed")
        #expect(chase.kind == .gremlin)
        #expect(chase.title == "GREMLIN DRIVE")
        #expect(chase.features.contains("Full speed"))
        let night = HoloEngine.make(from: "Gizmo driving through a department store at night")
        #expect(night.kind == .gremlin)
        #expect(night.title == "GIZMO DRIVE")
    }

    @Test("Gremlin drive respects explicit sizes")
    func sizes() {
        let prompt = "Gizmo driving a 200 x 90 x 70 cm department store kart"
        let sized = HoloEngine.make(from: prompt)
        #expect(sized.kind == .gremlin)
        #expect(sized.width == 200)
        #expect(sized.depth == 90)
        #expect(sized.height == 70)
        #expect(sized.totalEdges > 400)
        #expect(sized == HoloEngine.make(from: prompt))
    }
}
