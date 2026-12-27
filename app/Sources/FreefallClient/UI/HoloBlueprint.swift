import Foundation

// Offline blueprint model and request parser for the builder hologram.
// No network, no model and no keys: the description is parsed on this Mac.

enum HoloKind: String, Equatable, Sendable {
    case desk, shelf, chair, cabinet, bed, room, suit, robot, drone, lamp, box, stand, folder, file, window, gremlin, generic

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
        case .folder: return "FOLDER"
        case .file: return "FILE"
        case .window: return "WINDOW"
        case .gremlin: return "GREMLIN DRIVE"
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
        "build", "building", "design", "designing", "sketch", "sketching", "draft", "drafting", "plan",
        "planning", "construct", "constructing", "fabricate", "fabricating", "make", "making", "create",
        "creating", "render", "rendering", "draw", "drawing", "prototype", "invent", "inventing",
        "engineer", "engineering", "show", "showing", "open", "opening", "launch", "launching", "save",
        "saving", "drive", "driving", "drives", "race", "racing", "speed", "speeding", "escape", "escaping", "chase", "chasing", "flee", "fleeing", "zoom", "zooming", "weave", "weaving", "dash", "dashing",
        "visualize", "visualizing", "visualise", "visualising", "display", "displaying",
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
        "wallet", "sword", "shield", "blaster", "folder", "folders", "directory", "directories", "file",
        "files", "document", "documents", "doc", "docs", "note", "notes", "image", "images", "photo",
        "photos", "picture", "pictures", "screenshot", "screenshots", "video", "videos", "pdf",
        "spreadsheet", "presentation", "app", "apps", "application", "applications", "program",
        "programs", "window", "windows", "browser", "browsers", "website", "websites", "web", "site",
        "sites", "desktop", "desktops", "company", "companies", "business", "businesses", "brand",
        "brands", "startup", "startups", "logo", "logos", "email", "emails", "message", "messages",
        "icon", "icons", "banner", "poster", "card", "invitation", "resume", "letter", "report",
        "chart", "diagram", "map", "gremlin", "gremlins", "gizmo", "gizmos", "mogwai", "mogwais", "store", "stores", "department", "aisle", "aisles", "shopping", "cart", "carts", "getaway", "runaway", "chase",
        "something", "thing",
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

    static func isActivityQuery(_ text: String) -> Bool {
        let lower = text.lowercased()
        if lower.contains("what are you doing") || lower.contains("what you're doing") || lower.contains("what you are doing") { return true }
        if lower.contains("show activity") || lower.contains("current activity") || lower.contains("show me the activity") { return true }
        return false
    }

    static func isHologramRequest(_ text: String) -> Bool {
        let lower = text.lowercased()
        if isActivityQuery(text) || isDesignRequest(text) { return true }
        if lower.contains("hologram") { return true }
        if lower.contains("gremlin") || lower.contains("gizmo") || lower.contains("mogwai") { return true }
        let set = Set(tokens(text))
        if set.contains("visualize") || set.contains("visualise") { return true }
        if lower.hasPrefix("show me ") || lower.hasPrefix("show ") || lower.hasPrefix("display ") { return true }
        if lower.hasPrefix("bring up ") || lower.hasPrefix("give me ") { return true }
        if lower.hasPrefix("open ") || lower.hasPrefix("launch ") { return true }
        return false
    }

    static func holoSubject(from text: String) -> String {
        if isActivityQuery(text) { return "" }
        var s = text.trimmingCharacters(in: .whitespacesAndNewlines)
        let bare = s.lowercased().trimmingCharacters(in: CharacterSet(charactersIn: ".!? "))
        if ["hologram", "hologram mode", "blueprint", "show hologram", "show the hologram"].contains(bare) { return "" }
        let prefixes = ["please ", "hey jarvis ", "ok jarvis ", "okay jarvis ", "jarvis ", "can you ", "could you ", "would you ", "show me ", "show ", "display ", "bring up ", "give me ", "visualize ", "visualise "]
        let triggers = ["hologram of ", "hologram for ", "hologram about ", "hologram ", "hologram:", "blueprint of ", "blueprint for ", "blueprint ", "blueprint:"]
        let articles = ["a ", "an ", "the "]
        var changed = true
        var rounds = 0
        while changed && rounds < 24 {
            changed = false
            rounds += 1
            let l = s.lowercased().trimmingCharacters(in: .whitespaces)
            for p in prefixes where l.hasPrefix(p) { s = String(s.dropFirst(p.count)); changed = true; break }
            if changed { continue }
            for t in triggers where l.hasPrefix(t) { s = String(s.dropFirst(t.count)); changed = true; break }
            if changed { continue }
            for art in articles where l.hasPrefix(art) { s = String(s.dropFirst(art.count)); changed = true; break }
        }
        var out = s.trimmingCharacters(in: .whitespacesAndNewlines)
        out = out.trimmingCharacters(in: CharacterSet(charactersIn: " ,.!?"))
        if ["hologram", "hologram mode", "mode", "blueprint", ""].contains(out.lowercased()) { return "" }
        return out
    }

    static func isMeaningfulActivity(_ text: String) -> Bool {
        let clean = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard clean.count >= 3 else { return false }
        if isDesignRequest(clean) || isHologramRequest(clean) { return true }
        let lower = clean.lowercased()
        if lower.contains("new folder") || lower.contains("shift+n") || lower.contains("cmd+") || lower.contains("screenshot") { return true }
        let set = Set(tokens(clean))
        let actions: Set<String> = ["create", "creating", "made", "make", "making", "build", "building", "design", "designing", "open", "opening", "launch", "launching", "save", "saving", "download", "downloading", "install", "installing", "copy", "copying", "move", "moving", "rename", "renaming", "delete", "deleting", "type", "typing", "write", "writing", "send", "sending", "search", "searching", "find", "finding", "folder", "file", "document", "desktop", "app", "window", "browser", "website", "export", "exporting", "import", "importing", "upload", "uploading", "edit", "editing", "draft", "drafting", "plan", "planning", "email", "message"]
        return !set.isDisjoint(with: actions)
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
