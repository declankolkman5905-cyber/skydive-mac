import Foundation
import Testing
@testable import FreefallClient

@Suite("Gunter drive hologram")
struct HoloGunterTests {
    // The engine route is HoloEngine.buildGunter via HoloKind.gunter.
    @Test("Gunter drive triggers")
    func triggers() {
        #expect(HoloIntent.isDesignRequest("Gunter driving through a department store"))
        #expect(HoloIntent.isHologramRequest("show me penguin driving"))
        #expect(HoloIntent.isHologramRequest("gunter"))
        #expect(HoloIntent.isHologramRequest("wenk"))
        #expect(HoloIntent.holoSubject(from: "show me gunter driving") == "gunter driving")
        #expect(HoloIntent.holoSubject(from: "hologram of a penguin driving a kart") == "penguin driving a kart")
    }

    @Test("Gunter blueprint parts and title")
    func blueprint() {
        let gunter = HoloEngine.make(from: "Gunter driving through a department store")
        #expect(gunter.kind == .gunter)
        #expect(gunter.title == "GUNTER DRIVE")
        #expect(gunter.parts.contains { $0.name == "Car" })
        #expect(gunter.parts.contains { $0.name == "Gunter" })
        #expect(gunter.parts.contains { $0.name == "Wheels" })
        #expect(gunter.parts.contains { $0.name == "Shelves" })
        #expect(gunter.features.contains("Getaway kart"))
        #expect(gunter.callouts.count >= 2)
        let penguin = HoloEngine.make(from: "Penguin driving like a maniac in a store")
        #expect(penguin.kind == .gunter)
        #expect(penguin.title == "GUNTER DRIVE")
        #expect(penguin.features.contains("Department store"))

        #expect(gunter == HoloEngine.make(from: "Gunter driving through a department store"))
        #expect(gunter.totalEdges > 40)
    }

    @Test("Gunter drive upgrades add parts, signs and lights")
    func upgradedParts() {
        let gunter = HoloEngine.make(from: "Gunter driving through a department store")
        for name in ["Aisle", "Shelves", "Signs", "Lights", "Car", "Wheels", "Gunter", "Goods"] {
            #expect(gunter.parts.contains { $0.name == name })
        }
        #expect(gunter.features.contains("Getaway kart"))
        #expect(gunter.features.contains("Department store"))
        #expect(gunter.features.contains("Aisle signs"))
        #expect(gunter.totalEdges > 400)
        let names = gunter.callouts.map { $0.text }
        #expect(names == ["CAR", "GUNTER", "WHEELS", "SHELVES"])
    }

    @Test("Gunter drive covers chase words and shopping cart")
    func chaseWords() {
        #expect(HoloIntent.isDesignRequest("shopping cart race through a department store"))
        #expect(HoloIntent.isDesignRequest("Gunter chasing through the aisles at full speed"))
        let cart = HoloEngine.make(from: "Shopping cart race through a department store")
        #expect(cart.kind == .gunter)
        #expect(cart.features.contains("Shopping cart"))
        #expect(cart.features.contains("Full speed"))
        let chase = HoloEngine.make(from: "Gunter chasing through the aisles at full speed")
        #expect(chase.kind == .gunter)
        #expect(chase.title == "GUNTER DRIVE")
        #expect(chase.features.contains("Full speed"))
        let night = HoloEngine.make(from: "Penguin driving through a department store at night")
        #expect(night.kind == .gunter)
        #expect(night.title == "GUNTER DRIVE")
    }

    @Test("Gunter drive respects explicit sizes")
    func sizes() {
        let prompt = "Gunter driving a 200 x 90 x 70 cm department store kart"
        let sized = HoloEngine.make(from: prompt)
        #expect(sized.kind == .gunter)
        #expect(sized.width == 200)
        #expect(sized.depth == 90)
        #expect(sized.height == 70)
        #expect(sized.totalEdges > 400)
        #expect(sized == HoloEngine.make(from: prompt))
    }
}
