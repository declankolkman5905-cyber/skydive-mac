import Foundation
import Testing
@testable import FreefallClient

@Suite("Hologram blueprint")
struct HoloBlueprintTests {
    @Test("Design requests are detected")
    func intent() {
        #expect(HoloIntent.isDesignRequest("Build me a shoe desk"))
        #expect(HoloIntent.isDesignRequest("Design an iron man suit"))
        #expect(HoloIntent.isDesignRequest("Blueprint for a shoe rack"))
        #expect(HoloIntent.isDesignRequest("Draw me a hologram of a drone"))
        #expect(!HoloIntent.isDesignRequest("What is the weather?"))
        #expect(!HoloIntent.isDesignRequest("hello"))
        #expect(!HoloIntent.isDesignRequest("   "))
    }

    @Test("Dimensions parse metric and imperial units")
    func dimensions() {
        let metric = HoloIntent.dimensionSpec(in: "Design a desk 140 x 70 x 75 cm")
        #expect(metric.width == 140)
        #expect(metric.depth == 70)
        #expect(metric.height == 75)

        let mixed = HoloIntent.dimensionSpec(in: "make a box 2 ft wide, 30 cm deep, 1 m tall")
        #expect(abs((mixed.width ?? 0) - 60.96) < 0.001)
        #expect(abs((mixed.depth ?? 0) - 30) < 0.001)
        #expect(abs((mixed.height ?? 0) - 100) < 0.001)

        let unicode = HoloIntent.dimensionSpec(in: "Design a shelf 80 × 30 × 180 cm")
        #expect(unicode.width == 80)
        #expect(unicode.depth == 30)
        #expect(unicode.height == 180)

        let none = HoloIntent.dimensionSpec(in: "design a lamp")
        #expect(none.width == nil && none.depth == nil && none.height == nil)
    }

    @Test("Stable seed is deterministic")
    func seed() {
        #expect(HoloIntent.stableSeed("Shoe Desk") == HoloIntent.stableSeed("shoe desk"))
        #expect(HoloIntent.stableSeed("shoe desk") != HoloIntent.stableSeed("shoe rack"))
    }

    @Test("Desk blueprint uses defaults and size words")
    func desk() {
        let plain = HoloEngine.make(from: "Design a desk")
        #expect(plain.kind == .desk)
        #expect(plain.title == "DESK")
        #expect(plain.width == 120)
        #expect(plain.depth == 60)
        #expect(plain.height == 75)
        #expect(!plain.parts.isEmpty)
        #expect(plain.totalEdges > 0)
        #expect(plain.summary.contains("Built offline on this Mac"))
        #expect(plain.callouts.count >= 2)
        #expect(plain.bounds.minY.isFinite && plain.bounds.maxY.isFinite)
        #expect(plain.bounds.maxY <= 77 && plain.bounds.maxY >= 74)

        let small = HoloEngine.make(from: "Design a small desk")
        #expect(abs(small.width - 90) < 0.001)
        #expect(abs(small.depth - 45) < 0.001)
        #expect(abs(small.height - 56.25) < 0.001)

        let exact = HoloEngine.make(from: "Build a desk 150 x 80 x 90 cm")
        #expect(exact.width == 150)
        #expect(exact.depth == 80)
        #expect(exact.height == 90)
    }

    @Test("Desk features respond to the description")
    func deskFeatures() {
        let shoe = HoloEngine.make(from: "Build me a shoe desk with a shoe rack")
        #expect(shoe.kind == .desk)
        #expect(shoe.title == "SHOE DESK")
        #expect(shoe.features.contains("Shoe rack"))
        #expect(shoe.parts.contains { $0.name == "Footwear" })

        let drawers = HoloEngine.make(from: "Build a desk with 4 drawers and led strip")
        #expect(drawers.features.contains("Drawers x4"))
        #expect(drawers.features.contains("LED strip"))
        #expect(drawers.parts.contains { $0.name == "Drawer unit" })

        let standing = HoloEngine.make(from: "Design a standing desk")
        #expect(standing.features.contains("Sit-stand frame"))
    }

    @Test("Shoe rack, speaker and suit get specific blueprints")
    func specificKinds() {
        let rack = HoloEngine.make(from: "Design a shoe rack")
        #expect(rack.kind == .shelf)
        #expect(rack.title == "SHOE RACK")
        #expect(rack.features.contains("Shoe rack"))
        #expect(rack.parts.contains { $0.name == "Footwear" })

        let speaker = HoloEngine.make(from: "Build a bluetooth speaker")
        #expect(speaker.kind == .box)
        #expect(speaker.title == "SPEAKER")
        #expect(speaker.features.contains("Dual drivers"))
        #expect(speaker.parts.contains { $0.name == "Drivers" })

        let suit = HoloEngine.make(from: "Design an Iron Man suit")
        #expect(suit.kind == .suit)
        #expect(suit.title == "IRON SUIT")
        #expect(suit.features.contains("Arc reactor"))
        #expect(suit.features.contains("Flight thrusters"))
        #expect(suit.parts.contains { $0.name == "Chest core" })
        #expect(suit.parts.contains { $0.name == "Thrusters" })
    }

    @Test("Room blueprint includes requested zones")
    func room() {
        let room = HoloEngine.make(from: "Design a workshop room with a desk, shelf and window")
        #expect(room.kind == .room)
        let names = Set(room.parts.map { $0.name })
        #expect(names.contains("Floor"))
        #expect(names.contains("Walls"))
        #expect(names.contains("Desk"))
        #expect(names.contains("Shelving"))
        #expect(names.contains("Window"))
        #expect(room.totalEdges > 20)
    }

    @Test("Every archetype builds non-empty geometry within sane bounds")
    func archetypes() {
        let requests: [(String, HoloKind)] = [
            ("Design a desk", .desk),
            ("Design a shelf", .shelf),
            ("Design an ergonomic office chair", .chair),
            ("Design a cabinet with three drawers", .cabinet),
            ("Design a bed with a headboard", .bed),
            ("Design a studio room with a bed", .room),
            ("Design an armor suit", .suit),
            ("Design a helper robot", .robot),
            ("Build a quadcopter drone", .drone),
            ("Design a table lamp", .lamp),
            ("Design a phone stand", .stand),
            ("Build a bluetooth speaker", .box),
            ("Build me a something", .generic),
        ]
        for (text, kind) in requests {
            let blueprint = HoloEngine.make(from: text)
            #expect(blueprint.kind == kind, "kind for \(text)")
            #expect(!blueprint.parts.isEmpty, "parts for \(text)")
            #expect(blueprint.totalEdges > 0, "edges for \(text)")
            #expect(blueprint.bounds.width.isFinite, "bounds for \(text)")
            #expect(blueprint.bounds.height > 0, "height for \(text)")
            #expect(blueprint.bounds.width <= blueprint.width * 1.35 + 4, "width bound for \(text)")
            #expect(blueprint.bounds.height <= blueprint.height * 1.35 + 4, "height bound for \(text)")
            #expect(!blueprint.features.isEmpty, "features for \(text)")
            #expect(blueprint.callouts.count >= 2, "callouts for \(text)")
            for part in blueprint.parts {
                #expect(!part.edges.isEmpty, "edges in \(part.name) for \(text)")
                for edge in part.edges {
                    #expect(edge.order >= 0 && edge.order <= 1, "order for \(text)")
                }
            }
        }
    }

    @Test("Blueprint generation is deterministic")
    func deterministic() {
        let text = "Build me a shoe desk with a shoe rack and led strip"
        let first = HoloEngine.make(from: text)
        let second = HoloEngine.make(from: text)
        #expect(first == second)
        #expect(first.seed == HoloIntent.stableSeed(text))
    }

    @Test("Shape edge counts are stable")
    func shapes() {
        #expect(HoloShape.box(x: 0, y: 0, z: 0, width: 10, height: 10, depth: 10).count == 12)
        #expect(HoloShape.ring(cx: 0, cy: 0, cz: 0, radius: 5, segments: 12).count == 12)
        #expect(HoloShape.rectXZ(x0: -1, x1: 1, z0: -1, z1: 1, y: 0).count == 4)
        #expect(HoloShape.rectXY(x0: -1, x1: 1, y0: 0, y1: 2, z: 0).count == 4)
        #expect(HoloShape.cylinder(cx: 0, bottomY: 0, cz: 0, radius: 4, height: 10, segments: 16).count == 36)
        #expect(HoloShape.cone(cx: 0, bottomY: 0, cz: 0, bottomRadius: 6, topRadius: 2, height: 8, segments: 12).count > 24)
    }
}

@Suite("Hologram timeline and projection")
struct HoloTimelineTests {
    @Test("Timeline phases advance in order")
    func phases() {
        #expect(HoloTimeline.total == 23.5)
        let start = HoloTimeline.frame(elapsed: 0, partCount: 3)
        #expect(start.stage == .link)
        #expect(start.modelOpacity == 0)
        #expect(start.hudOpacity == 0)

        let scanA = HoloTimeline.frame(elapsed: HoloTimeline.scanStart + 0.2, partCount: 3)
        let scanB = HoloTimeline.frame(elapsed: HoloTimeline.scanStart + 1.8, partCount: 3)
        #expect(scanA.stage == .scan)
        #expect(scanB.stage == .scan)
        #expect(scanA.scanOpacity > 0)
        #expect(scanA.scanPosition > scanB.scanPosition)

        let build = HoloTimeline.frame(elapsed: HoloTimeline.assembleStart + 0.75, partCount: 3)
        #expect(build.stage == .assemble)
        #expect(build.drawProgress > 0 && build.drawProgress < 1)
        #expect(build.partReveal.count == 3)
        #expect(build.partReveal[0] > build.partReveal[2])

        let ready = HoloTimeline.frame(elapsed: HoloTimeline.readyStart + 0.2, partCount: 3)
        #expect(ready.stage == .ready)
        #expect(ready.modelOpacity == 1)
        #expect(ready.drawProgress == 1)
        #expect(ready.calloutsVisible)
        #expect(ready.typedFraction == 1)
        #expect(ready.partReveal.allSatisfy { $0 == 1 })
        #expect(!ready.isFinished)

        let closing = HoloTimeline.frame(elapsed: HoloTimeline.releaseStart + 0.6, partCount: 3)
        #expect(closing.stage == .release)
        #expect(closing.fade > 0 && closing.fade < 1)
        #expect(closing.calloutsVisible)
        #expect(!closing.isFinished)

        let end = HoloTimeline.frame(elapsed: HoloTimeline.total + 1, partCount: 3)
        #expect(end.stage == .release)
        #expect(end.isFinished)
        #expect(end.fade == 0)
        #expect(end.hudOpacity == 0)
    }

    @Test("Reduce Motion holds a static scan state")
    func reduceMotion() {
        let f = HoloTimeline.frame(elapsed: HoloTimeline.scanStart + 1.0, reduceMotion: true, partCount: 2)
        #expect(f.stage == .scan)
        #expect(f.scanOpacity == 0)
        #expect(f.scanPosition == 0.5)
        #expect(f.typedFraction == 1)
        let done = HoloTimeline.frame(elapsed: HoloTimeline.readyStart + 0.5, reduceMotion: true, partCount: 2)
        #expect(done.stage == .ready)
        #expect(done.scanOpacity == 0)
        #expect(done.modelOpacity == 1)
    }

    @Test("Typewriter text follows fraction")
    func typed() {
        #expect(HoloTimeline.typed("HELLO", fraction: 0) == "")
        #expect(HoloTimeline.typed("HELLO", fraction: 0.5) == "HE")
        #expect(HoloTimeline.typed("HELLO", fraction: 1) == "HELLO")
        #expect(HoloTimeline.typed("HELLO", fraction: 4) == "HELLO")
        #expect(HoloTimeline.typed("HELLO", fraction: -1) == "")
    }

    @Test("Projection rotates and scales around the pivot")
    func projection() {
        let center = CGPoint(x: 100, y: 100)
        let flat = HoloProjection.project(
            HoloPoint(10, 20, 0),
            pivot: HoloPoint(0, 0, 0),
            yaw: 0,
            pitch: 0,
            scale: 2,
            center: center,
            perspective: 0
        )
        #expect(abs(flat.point.x - 120) < 0.0001)
        #expect(abs(flat.point.y - 60) < 0.0001)
        #expect(abs(flat.depth) < 0.0001)

        let yawed = HoloProjection.project(
            HoloPoint(10, 0, 0),
            pivot: HoloPoint(0, 0, 0),
            yaw: Double.pi / 2,
            pitch: 0,
            scale: 1,
            center: center
        )
        #expect(abs(yawed.point.x - 100) < 0.0001)
        #expect(abs(yawed.depth + 10) < 0.0001)

        let pitched = HoloProjection.project(
            HoloPoint(0, 10, 0),
            pivot: HoloPoint(0, 0, 0),
            yaw: 0,
            pitch: Double.pi / 2,
            scale: 1,
            center: center
        )
        #expect(abs(pitched.point.y - 100) < 0.0001)
        #expect(abs(pitched.depth - 10) < 0.0001)

        let shifted = HoloProjection.project(
            HoloPoint(11, 22, 0),
            pivot: HoloPoint(1, 2, 0),
            yaw: 0,
            pitch: 0,
            scale: 1,
            center: center
        )
        #expect(abs(shifted.point.x - 110) < 0.0001)
        #expect(abs(shifted.point.y - 80) < 0.0001)

        let near = HoloProjection.project(
            HoloPoint(10, 0, -50),
            pivot: HoloPoint(0, 0, 0),
            yaw: 0,
            pitch: 0,
            scale: 2,
            center: center,
            perspective: 0.001
        )
        let far = HoloProjection.project(
            HoloPoint(10, 0, 50),
            pivot: HoloPoint(0, 0, 0),
            yaw: 0,
            pitch: 0,
            scale: 2,
            center: center,
            perspective: 0.001
        )
        let flatDistance = abs(flat.point.x - center.x)
        #expect(abs(near.point.x - center.x) < flatDistance)
        #expect(abs(far.point.x - center.x) > flatDistance)
    }
}
