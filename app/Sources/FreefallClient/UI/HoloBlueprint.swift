import Foundation

// Offline blueprint model and request parser for the builder hologram.
// No network, no model and no keys: the description is parsed on this Mac.

enum HoloKind: String, Equatable, Sendable {
    case desk, shelf, chair, cabinet, bed, room, suit, robot, drone, lamp, box, stand, generic

    var noun: String {
        switch self {
        case .desk: return "DESK"
        case .shelf: return "SHELF"
        case .chair: return "CHAIR"
        case .cabinet: return "CABINET"
        case .bed: return "BED"
        case .room: return "ROOM"
        case .suit: return "ARMOR SUIT"
        case .robot: return "ROBOT"
        case .drone: return "DRONE"
        case .lamp: return "LAMP"
        case .box: return "CASE"
        case .stand: return "STAND"
        case .generic: return "CONCEPT OBJECT"
        }
    }
}

struct HoloPoint: Equatable, Sendable {
    var x: Double
    var y: Double
    var z: Double

    init(_ x: Double, _ y: Double, _ z: Double) {
        self.x = x
        self.y = y
        self.z = z
    }
}

enum HoloRole: Int, CaseIterable, Equatable, Sendable {
    case primary, secondary, accent, detail
}

struct HoloEdge: Equatable, Sendable {
    var a: HoloPoint
    var b: HoloPoint
    var role: HoloRole
    var order: Double = 0
}

struct HoloPart: Identifiable, Equatable, Sendable {
    var id: String
    var name: String
    var detail: String
    var edges: [HoloEdge]
    var anchor: HoloPoint
}

struct HoloCallout: Identifiable, Equatable, Sendable {
    var id: String { text }
    var text: String
    var anchor: HoloPoint
}

struct HoloBounds: Equatable, Sendable {
    var minX: Double
    var maxX: Double
    var minY: Double
    var maxY: Double
    var minZ: Double
    var maxZ: Double

    var width: Double { maxX - minX }
    var height: Double { maxY - minY }
    var depth: Double { maxZ - minZ }
    var centerX: Double { (minX + maxX) / 2 }
    var centerY: Double { (minY + maxY) / 2 }
    var centerZ: Double { (minZ + maxZ) / 2 }
    var radius: Double {
        let w = width, h = height, d = depth
        return max(1, 0.5 * (w * w + h * h + d * d).squareRoot())
    }
}

struct HoloBlueprint: Equatable, Sendable {
    var title: String
    var kind: HoloKind
    var summary: String
    var source: String
    var width: Double
    var depth: Double
    var height: Double
    var parts: [HoloPart]
    var features: [String]
    var callouts: [HoloCallout]
    var bounds: HoloBounds
    var seed: UInt64

    var dimensionsLine: String {
        "\(HoloFormat.cm(width)) x \(HoloFormat.cm(depth)) x \(HoloFormat.cm(height))"
    }
    var totalEdges: Int { parts.reduce(0) { $0 + $1.edges.count } }
    var accessibilityLabel: String { "Blueprint hologram: \(title). \(summary)" }
}

enum HoloFormat {
    static func cm(_ value: Double) -> String {
        let r = (value * 10).rounded() / 10
        if abs(r - r.rounded()) < 0.05 { return "\(Int(r.rounded())) cm" }
        return String(format: "%.1f cm", r)
    }
}

enum HoloIntent {
    static let verbs: Set<String> = [
        "build", "building", "design", "designing", "sketch", "draft", "plan", "construct",
        "fabricate", "make", "create", "render", "draw", "prototype", "invent", "engineer", "show",
    ]
    static let objects: Set<String> = [
        "desk", "table", "workbench", "bench", "tabletop", "counter", "shelf", "shelves", "bookcase",
        "bookshelf", "rack", "shelving", "cabinet", "drawer", "drawers", "dresser", "cupboard",
        "wardrobe", "closet", "chest", "chair", "stool", "seat", "bed", "couch", "sofa", "room",
        "office", "studio", "workshop", "garage", "shed", "house", "kitchen", "lab", "suit", "armor",
        "armour", "helmet", "mask", "gauntlet", "costume", "exosuit", "robot", "drone", "quadcopter",
        "rover", "machine", "gadget", "device", "lamp", "light", "speaker", "box", "case", "crate",
        "stand", "mount", "holder", "organizer", "frame", "panel", "shoe", "shoes", "sneaker",
        "sneakers", "bike", "bicycle", "car", "kart", "boat", "plane", "rocket", "tool", "tray",
        "planter", "mirror", "clock", "watch", "phone", "computer", "pc", "monitor", "tv", "pillow",
        "door", "window", "stairs", "railing", "fence", "deck", "patio", "suitcase", "backpack", "bag",
        "wallet", "sword", "shield", "blaster", "something", "thing",
    ]

    static func tokens(_ text: String) -> [String] {
        var out: [String] = []
        var word = ""
        var number = ""
        func flushWord() { if !word.isEmpty { out.append(word); word = "" } }
        func flushNumber() { if !number.isEmpty { out.append(number); number = "" } }
        for ch in text.lowercased() {
            if ch.isNumber || ch == "." {
                flushWord()
                number.append(ch)
            } else if ch == "×" {
                flushWord(); flushNumber(); out.append("x")
            } else if ch.isLetter {
                flushNumber()
                word.append(ch)
            } else {
                flushWord(); flushNumber()
            }
        }
        flushWord(); flushNumber()
        return out
    }

    static func isDesignRequest(_ text: String) -> Bool {
        let lower = text.lowercased()
        let words = tokens(text)
        let set = Set(words)
        guard !set.isEmpty else { return false }
        if set.contains("blueprint") || set.contains("hologram") { return true }
        let hasVerb = !set.isDisjoint(with: verbs) || lower.contains("build me") || lower.contains("design me")
        let hasObject = !set.isDisjoint(with: objects) || lower.contains("3d model") || lower.contains("3d print")
        return hasVerb && hasObject
    }

    struct Dimensions {
        var width: Double?
        var depth: Double?
        var height: Double?
    }

    static func unitScale(_ word: String) -> Double? {
        switch word {
        case "mm": return 0.1
        case "cm", "centimeter", "centimeters", "centimetre", "centimetres": return 1
        case "m", "meter", "meters", "metre", "metres": return 100
        case "in", "inch", "inches": return 2.54
        case "ft", "foot", "feet": return 30.48
        case "yd", "yard", "yards": return 91.44
        default: return nil
        }
    }

    private static func separator(_ word: String) -> Bool { word == "x" || word == "by" || word == "times" }

    static func dimensionSpec(in text: String) -> Dimensions {
        let t = tokens(text)
        var result = Dimensions()
        var i = 0
        while i + 2 < t.count {
            guard let a = Double(t[i]) else { i += 1; continue }
            var ia = i + 1
            var unitA: Double?
            if ia < t.count, let s = unitScale(t[ia]) { unitA = s; ia += 1 }
            guard ia + 2 < t.count, separator(t[ia]), let b = Double(t[ia + 1]) else { i += 1; continue }
            var ib = ia + 2
            var unitB: Double?
            if ib < t.count, let s = unitScale(t[ib]) { unitB = s; ib += 1 }
            guard ib + 1 < t.count, separator(t[ib]), let c = Double(t[ib + 1]) else { i += 1; continue }
            var unitC: Double?
            let ic = ib + 2
            if ic < t.count, let s = unitScale(t[ic]) { unitC = s }
            let fallback = unitC ?? unitA ?? unitB ?? 1
            if a > 0, b > 0, c > 0 {
                result.width = a * (unitA ?? fallback)
                result.depth = b * (unitB ?? fallback)
                result.height = c * (unitC ?? fallback)
                return result
            }
            i += 1
        }
        let wide: Set<String> = ["wide", "width"]
        let deep: Set<String> = ["deep", "depth", "long", "length"]
        let tall: Set<String> = ["tall", "high", "height"]
        for j in t.indices {
            guard let value = Double(t[j]), value > 0 else { continue }
            var unit: Double?
            var after = j + 1
            if after < t.count, let s = unitScale(t[after]) { unit = s; after += 1 }
            guard let scale = unit else { continue }
            let before = j > 0 ? t[j - 1] : ""
            let next = after < t.count ? t[after] : ""
            let next2 = after + 1 < t.count ? t[after + 1] : ""
            let cm = value * scale
            if tall.contains(before) || tall.contains(next) || tall.contains(next2) {
                result.height = result.height ?? cm
            } else if deep.contains(before) || deep.contains(next) || deep.contains(next2) {
                result.depth = result.depth ?? cm
            } else if wide.contains(before) || wide.contains(next) || wide.contains(next2) {
                result.width = result.width ?? cm
            }
        }
        return result
    }

    static func stableSeed(_ text: String) -> UInt64 {
        var hash: UInt64 = 1469598103934665603
        for byte in text.lowercased().utf8 {
            hash ^= UInt64(byte)
            hash = hash &* 1099511628211
        }
        return hash
    }
}

// Labeled convenience initializer for hologram builders.
extension HoloPoint {
    init(x: Double, y: Double, z: Double) {
        self.init(x, y, z)
    }
}
