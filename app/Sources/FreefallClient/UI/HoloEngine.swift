import Foundation

// Procedural wireframe geometry for the builder hologram. All shapes are
// generated locally from the request text, so the hologram works offline.

enum HoloShape {
    static func box(x: Double, y: Double, z: Double, width: Double, height: Double, depth: Double, role: HoloRole = .primary) -> [HoloEdge] {
        let hw = width / 2, hd = depth / 2
        let x0 = x - hw, x1 = x + hw, y0 = y, y1 = y + height, z0 = z - hd, z1 = z + hd
        let b00 = HoloPoint(x0, y0, z0), b10 = HoloPoint(x1, y0, z0), b11 = HoloPoint(x1, y0, z1), b01 = HoloPoint(x0, y0, z1)
        let t00 = HoloPoint(x0, y1, z0), t10 = HoloPoint(x1, y1, z0), t11 = HoloPoint(x1, y1, z1), t01 = HoloPoint(x0, y1, z1)
        let pairs: [(HoloPoint, HoloPoint)] = [
            (b00, b10), (b10, b11), (b11, b01), (b01, b00),
            (t00, t10), (t10, t11), (t11, t01), (t01, t00),
            (b00, t00), (b10, t10), (b11, t11), (b01, t01),
        ]
        return pairs.map { HoloEdge(a: $0.0, b: $0.1, role: role) }
    }

    static func ring(cx: Double, cy: Double, cz: Double, radius: Double, segments: Int = 24, front: Bool = false, role: HoloRole = .secondary) -> [HoloEdge] {
        var points: [HoloPoint] = []
        for i in 0..<segments {
            let a = 2 * Double.pi * Double(i) / Double(segments)
            if front {
                points.append(HoloPoint(cx + radius * cos(a), cy + radius * sin(a), cz))
            } else {
                points.append(HoloPoint(cx + radius * cos(a), cy, cz + radius * sin(a)))
            }
        }
        var out: [HoloEdge] = []
        for i in 0..<segments {
            out.append(HoloEdge(a: points[i], b: points[(i + 1) % segments], role: role))
        }
        return out
    }

    static func cylinder(cx: Double, bottomY: Double, cz: Double, radius: Double, height: Double, segments: Int = 16, role: HoloRole = .primary) -> [HoloEdge] {
        var out = ring(cx: cx, cy: bottomY, cz: cz, radius: radius, segments: segments, role: role)
        out += ring(cx: cx, cy: bottomY + height, cz: cz, radius: radius, segments: segments, role: role)
        for k in stride(from: 0, to: segments, by: max(1, segments / 4)) {
            let a = 2 * Double.pi * Double(k) / Double(segments)
            let x = cx + radius * cos(a), z = cz + radius * sin(a)
            out.append(HoloEdge(a: HoloPoint(x, bottomY, z), b: HoloPoint(x, bottomY + height, z), role: role))
        }
        return out
    }

    static func cone(cx: Double, bottomY: Double, cz: Double, bottomRadius: Double, topRadius: Double, height: Double, segments: Int = 12, role: HoloRole = .primary) -> [HoloEdge] {
        var out: [HoloEdge] = []
        for i in 0..<segments {
            let a0 = 2 * Double.pi * Double(i) / Double(segments)
            let a1 = 2 * Double.pi * Double((i + 1) % segments) / Double(segments)
            let b0 = HoloPoint(cx + bottomRadius * cos(a0), bottomY, cz + bottomRadius * sin(a0))
            let b1 = HoloPoint(cx + bottomRadius * cos(a1), bottomY, cz + bottomRadius * sin(a1))
            let t0 = HoloPoint(cx + topRadius * cos(a0), bottomY + height, cz + topRadius * sin(a0))
            let t1 = HoloPoint(cx + topRadius * cos(a1), bottomY + height, cz + topRadius * sin(a1))
            out.append(HoloEdge(a: b0, b: b1, role: role))
            out.append(HoloEdge(a: t0, b: t1, role: role))
            if i % max(1, segments / 6) == 0 { out.append(HoloEdge(a: b0, b: t0, role: role)) }
        }
        return out
    }

    static func rectXZ(x0: Double, x1: Double, z0: Double, z1: Double, y: Double, role: HoloRole = .secondary) -> [HoloEdge] {
        let a = HoloPoint(x0, y, z0), b = HoloPoint(x1, y, z0), c = HoloPoint(x1, y, z1), d = HoloPoint(x0, y, z1)
        return [HoloEdge(a: a, b: b, role: role), HoloEdge(a: b, b: c, role: role), HoloEdge(a: c, b: d, role: role), HoloEdge(a: d, b: a, role: role)]
    }

    static func rectXY(x0: Double, x1: Double, y0: Double, y1: Double, z: Double, role: HoloRole = .secondary) -> [HoloEdge] {
        let a = HoloPoint(x0, y0, z), b = HoloPoint(x1, y0, z), c = HoloPoint(x1, y1, z), d = HoloPoint(x0, y1, z)
        return [HoloEdge(a: a, b: b, role: role), HoloEdge(a: b, b: c, role: role), HoloEdge(a: c, b: d, role: role), HoloEdge(a: d, b: a, role: role)]
    }
}

struct HoloDraft {
    var parts: [HoloPart] = []
    private var edges: [HoloEdge] = []
    private var name = "Part"
    private var detail = ""
    private var anchor: HoloPoint?

    mutating func begin(_ name: String, _ detail: String = "") {
        self.name = name
        self.detail = detail
        edges = []
        anchor = nil
    }

    mutating func add(_ newEdges: [HoloEdge]) { edges.append(contentsOf: newEdges) }
    mutating func setAnchor(_ point: HoloPoint) { anchor = point }
    mutating func line(_ a: HoloPoint, _ b: HoloPoint, _ role: HoloRole = .secondary) { edges.append(HoloEdge(a: a, b: b, role: role)) }

    mutating func end() {
        guard !edges.isEmpty else { return }
        let a: HoloPoint
        if let anchor {
            a = anchor
        } else {
            let first = edges[0]
            a = HoloPoint((first.a.x + first.b.x) / 2, (first.a.y + first.b.y) / 2, (first.a.z + first.b.z) / 2)
        }
        parts.append(HoloPart(id: "p\(parts.count)", name: name, detail: detail, edges: edges, anchor: a))
        edges = []
    }
}

struct HoloSpec {
    let w: Double
    let d: Double
    let h: Double
    let tokens: [String]
    let words: Set<String>
    let lower: String
    let seed: UInt64

    func has(_ word: String) -> Bool { words.contains(word) }
    func hasAny(_ list: [String]) -> Bool { list.contains { words.contains($0) } }

    func phrase(_ a: String, _ b: String) -> Bool {
        guard tokens.count > 1 else { return false }
        for i in 0..<(tokens.count - 1) where tokens[i] == a && tokens[i + 1] == b { return true }
        return false
    }

    func count(_ keys: [String], _ def: Int) -> Int {
        let numbers = ["one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "single": 1, "double": 2, "triple": 3]
        for (i, t) in tokens.enumerated() where keys.contains(t) {
            if i > 0 {
                if let n = numbers[tokens[i - 1]] { return n }
                if let n = Int(tokens[i - 1]) { return min(max(n, 1), 8) }
            }
            if i + 1 < tokens.count {
                if let n = numbers[tokens[i + 1]] { return n }
                if let n = Int(tokens[i + 1]) { return min(max(n, 1), 8) }
            }
        }
        return def
    }
}

enum HoloEngine {
    static func make(from description: String) -> HoloBlueprint {
        let clean = description.trimmingCharacters(in: .whitespacesAndNewlines)
        let lower = clean.lowercased()
        let tokens = HoloIntent.tokens(clean)
        let words = Set(tokens)
        let seed = HoloIntent.stableSeed(lower)
        let kind = detectKind(words: words, tokens: tokens, lower: lower)
        let parsed = HoloIntent.dimensionSpec(in: clean)
        let base = defaultDims(kind)
        var scale = 1.0
        if words.contains("small") || words.contains("compact") || words.contains("mini") || words.contains("tiny") { scale = 0.75 }
        if words.contains("large") || words.contains("big") || words.contains("huge") { scale = 1.25 }
        let widthScale = scale * (words.contains("wide") ? 1.25 : 1) * (words.contains("narrow") || words.contains("slim") ? 0.75 : 1)
        let depthScale = scale * (words.contains("deep") ? 1.25 : 1) * (words.contains("shallow") || words.contains("thin") ? 0.75 : 1)
        let heightScale = scale * (words.contains("tall") ? 1.2 : 1) * (words.contains("low") || words.contains("short") ? 0.75 : 1)
        func resolve(_ value: Double?, _ fallback: Double, _ factor: Double) -> Double {
            let v = value.map { min(max($0, 1), 5000) } ?? (fallback * factor)
            return min(max(v, 1), 5000)
        }
        let w = resolve(parsed.width, base.w, widthScale)
        let d = resolve(parsed.depth, base.d, depthScale)
        let h = resolve(parsed.height, base.h, heightScale)
        let spec = HoloSpec(w: w, d: d, h: h, tokens: tokens, words: words, lower: lower, seed: seed)
        var draft = HoloDraft()
        var features: [String] = []
        switch kind {
        case .desk: buildDesk(spec, &draft, &features)
        case .shelf: buildShelf(spec, &draft, &features)
        case .chair: buildChair(spec, &draft, &features)
        case .cabinet: buildCabinet(spec, &draft, &features)
        case .bed: buildBed(spec, &draft, &features)
        case .room: buildRoom(spec, &draft, &features)
        case .suit: buildSuit(spec, &draft, &features)
        case .robot: buildRobot(spec, &draft, &features)
        case .drone: buildDrone(spec, &draft, &features)
        case .lamp: buildLamp(spec, &draft, &features)
        case .stand: buildStand(spec, &draft, &features)
        case .folder: buildFolder(spec, &draft, &features)
        case .file: buildFile(spec, &draft, &features)
        case .window: buildWindow(spec, &draft, &features)
        case .gremlin: buildGremlin(spec, &draft, &features)
        case .box, .generic: buildBox(spec, &draft, &features)
        }
        if draft.parts.isEmpty { buildBox(spec, &draft, &features, minimal: true) }
        if features.isEmpty { features.append("Clean frame") }
        var parts = draft.parts
        let total = max(1, parts.reduce(0) { $0 + $1.edges.count })
        var running = 0
        let heightDen = max(1.0, h)
        for pi in parts.indices {
            for ei in parts[pi].edges.indices {
                let fraction = Double(running) / Double(total)
                let edge = parts[pi].edges[ei]
                let yFraction = max(0, min(1, (edge.a.y + edge.b.y) * 0.5 / heightDen))
                parts[pi].edges[ei].order = min(1, 0.65 * fraction + 0.35 * yFraction)
                running += 1
            }
        }
        let bounds = computeBounds(parts)
        let callouts = makeCallouts(kind: kind, parts: parts)
        let title = makeTitle(kind: kind, spec: spec)
        let source = clean.count > 140 ? String(clean.prefix(140)) + "..." : clean
        let chosen = Array(features.prefix(6))
        let summary = "A \(HoloFormat.cm(w)) x \(HoloFormat.cm(d)) x \(HoloFormat.cm(h)) \(title.lowercased()) with \(chosen.joined(separator: ", ").lowercased()). Built offline on this Mac."
        return HoloBlueprint(title: title, kind: kind, summary: summary, source: source, width: w, depth: d, height: h, parts: parts, features: chosen, callouts: callouts, bounds: bounds, seed: seed)
    }

    static func detectKind(words: Set<String>, tokens: [String], lower: String) -> HoloKind {
        let hasPhrase = { (a: String, b: String) in
            guard tokens.count > 1 else { return false }
            for i in 0..<(tokens.count - 1) where tokens[i] == a && tokens[i + 1] == b { return true }
            return false
        }
        if !words.isDisjoint(with: ["gremlin", "gremlins", "gizmo", "gizmos", "mogwai", "mogwais"]) { return .gremlin }
        if (words.contains("drive") || words.contains("driving") || words.contains("drives") || words.contains("race") || words.contains("racing") || words.contains("chase") || words.contains("chasing") || words.contains("speed") || words.contains("speeding") || words.contains("getaway") || words.contains("runaway") || words.contains("zoom") || words.contains("zooming") || words.contains("flee") || words.contains("fleeing")) && (words.contains("store") || words.contains("stores") || words.contains("department") || words.contains("aisle") || words.contains("aisles") || words.contains("shopping") || words.contains("cart") || words.contains("carts") || words.contains("kart")) { return .gremlin }
        if (words.contains("shopping") && words.contains("cart")) || ((words.contains("gizmo") || words.contains("gremlin")) && words.contains("kart")) { return .gremlin }
        if !words.isDisjoint(with: ["suit", "armor", "armour", "helmet", "gauntlet", "costume", "exosuit"]) || (words.contains("iron") && words.contains("man")) { return .suit }
        if hasPhrase("desk", "lamp") || hasPhrase("table", "lamp") || hasPhrase("desk", "light") || hasPhrase("table", "light") { return .lamp }
        let roomWords: Set<String> = ["room", "office", "studio", "workshop", "garage", "shed", "house", "kitchen", "lab", "floorplan"]
        let furniture: Set<String> = ["desk", "table", "workbench", "bench", "shelf", "shelves", "bookcase", "chair", "stool", "cabinet", "wardrobe", "bed", "couch", "sofa", "drawer", "dresser", "cupboard"]
        let hasRoom = !words.isDisjoint(with: roomWords)
        let hasFurniture = !words.isDisjoint(with: furniture)
        if hasRoom && (!hasFurniture || lower.contains("room with") || lower.contains("office with") || lower.contains("studio with") || lower.contains("garage with") || lower.contains("floor plan") || words.contains("layout")) { return .room }
        if !words.isDisjoint(with: ["desk", "table", "workbench", "bench", "tabletop", "counter"]) { return .desk }
        if !words.isDisjoint(with: ["shelf", "shelves", "bookcase", "bookshelf", "rack", "shelving"]) { return .shelf }
        if !words.isDisjoint(with: ["chair", "stool", "seat"]) { return .chair }
        if !words.isDisjoint(with: ["cabinet", "drawer", "drawers", "dresser", "cupboard", "wardrobe", "closet", "chest"]) { return .cabinet }
        if !words.isDisjoint(with: ["bed", "couch", "sofa"]) { return .bed }
        if !words.isDisjoint(with: ["drone", "quadcopter"]) { return .drone }
        if !words.isDisjoint(with: ["robot", "rover", "android", "mech"]) { return .robot }
        if !words.isDisjoint(with: ["lamp", "light", "lights", "chandelier", "lantern"]) { return .lamp }
        if !words.isDisjoint(with: ["stand", "mount", "holder"]) { return .stand }
        if !words.isDisjoint(with: ["folder", "folders", "directory", "directories"]) { return .folder }
        if !words.isDisjoint(with: ["file", "files", "document", "documents", "doc", "docs", "note", "notes", "image", "images", "photo", "photos", "picture", "pictures", "screenshot", "screenshots", "video", "videos", "pdf", "spreadsheet", "presentation"]) { return .file }
        if !words.isDisjoint(with: ["window", "windows", "app", "apps", "application", "applications", "program", "programs", "browser", "browsers", "website", "websites", "web", "site", "sites", "desktop", "desktops", "finder"]) { return .window }
        if !words.isDisjoint(with: ["box", "case", "crate", "organizer", "tray", "speaker", "speakers", "suitcase", "backpack", "bag", "frame", "panel", "container", "basket", "phone", "tablet", "computer", "pc", "monitor", "tv"]) { return .box }
        return .generic
    }

    static func defaultDims(_ kind: HoloKind) -> (w: Double, d: Double, h: Double) {
        switch kind {
        case .desk: return (120, 60, 75)
        case .shelf: return (80, 30, 180)
        case .chair: return (50, 52, 92)
        case .cabinet: return (90, 45, 100)
        case .bed: return (160, 200, 90)
        case .room: return (360, 420, 260)
        case .suit: return (62, 36, 190)
        case .robot: return (52, 40, 120)
        case .drone: return (60, 60, 20)
        case .lamp: return (32, 32, 150)
        case .box: return (44, 32, 32)
        case .stand: return (36, 26, 110)
        case .folder: return (26, 6, 24)
        case .file: return (21, 4, 28)
        case .window: return (90, 4, 56)
        case .gremlin: return (140, 72, 58)
        case .generic: return (80, 50, 80)
        }
    }

    static func makeTitle(kind: HoloKind, spec: HoloSpec) -> String {
        if kind == .desk && spec.hasAny(["shoe", "shoes", "sneaker", "sneakers"]) { return "SHOE DESK" }
        if kind == .shelf && spec.hasAny(["shoe", "shoes", "sneaker", "sneakers"]) { return "SHOE RACK" }
        if kind == .suit {
            if spec.has("iron") || spec.phrase("iron", "man") || spec.has("stealth") { return "IRON SUIT" }
            if spec.has("helmet") { return "HELMET SYSTEM" }
            return "ARMOR SUIT"
        }
        if kind == .box {
            if spec.has("speaker") || spec.has("speakers") { return "SPEAKER" }
            if spec.has("suitcase") { return "SUITCASE" }
            if spec.has("organizer") { return "ORGANIZER" }
            if spec.has("crate") { return "CRATE" }
            if spec.has("phone") { return "PHONE" }
            return "CASE"
        }
        if kind == .stand && spec.has("phone") { return "PHONE STAND" }
        if kind == .gremlin {
            if spec.has("gizmo") || spec.has("mogwai") { return "GIZMO DRIVE" }
            return "GREMLIN DRIVE"
        }
        if kind == .folder { return spec.has("new") ? "NEW FOLDER" : "FOLDER" }
        if kind == .file {
            if spec.hasAny(["image", "images", "photo", "photos", "picture", "pictures"]) { return "IMAGE FILE" }
            if spec.has("screenshot") { return "SCREENSHOT" }
            if spec.has("video") { return "VIDEO FILE" }
            if spec.hasAny(["note", "notes"]) { return "NOTE" }
            if spec.hasAny(["document", "documents", "doc", "docs"]) { return "DOCUMENT" }
            return spec.has("new") ? "NEW FILE" : "FILE"
        }
        if kind == .window {
            if spec.hasAny(["browser", "browsers", "website", "websites", "web", "site", "sites"]) { return "BROWSER" }
            if spec.hasAny(["app", "apps", "application", "applications", "program", "programs"]) { return "APP WINDOW" }
            if spec.has("desktop") { return "DESKTOP" }
            return "WINDOW"
        }
        if kind == .generic {
            let stop: Set<String> = HoloIntent.verbs.union(["a", "an", "the", "me", "my", "our", "your", "for", "of", "on", "in", "to", "with", "and", "please", "jarvis", "new", "show", "hologram", "visualize", "visualise", "blueprint", "that", "this", "it", "is", "are", "what", "you", "doing", "press", "type", "click", "move", "scroll", "cmd", "shift", "key", "keys", "current", "standby"])
            if let word = spec.tokens.first(where: { $0.count > 2 && !stop.contains($0) && !$0.allSatisfy({ $0.isNumber }) }) {
                return word.uppercased()
            }
            return "CONCEPT OBJECT"
        }
        let mods = ["standing", "adjustable", "corner", "glass", "gaming", "modular", "compact", "floating", "wall", "led", "portable", "heavy"]
        let picked = mods.filter { spec.has($0) }.prefix(2).map { $0.uppercased() }
        return (picked + [kind.noun]).joined(separator: " ")
    }

    static func computeBounds(_ parts: [HoloPart]) -> HoloBounds {
        var minX = Double.infinity, maxX = -Double.infinity
        var minY = Double.infinity, maxY = -Double.infinity
        var minZ = Double.infinity, maxZ = -Double.infinity
        func take(_ p: HoloPoint) {
            minX = min(minX, p.x); maxX = max(maxX, p.x)
            minY = min(minY, p.y); maxY = max(maxY, p.y)
            minZ = min(minZ, p.z); maxZ = max(maxZ, p.z)
        }
        for part in parts {
            for edge in part.edges {
                take(edge.a)
                take(edge.b)
            }
        }
        if !minX.isFinite { return HoloBounds(minX: -1, maxX: 1, minY: 0, maxY: 2, minZ: -1, maxZ: 1) }
        return HoloBounds(minX: minX, maxX: maxX, minY: minY, maxY: maxY, minZ: minZ, maxZ: maxZ)
    }

    static func makeCallouts(kind: HoloKind, parts: [HoloPart]) -> [HoloCallout] {
        let preferred: [String]
        switch kind {
        case .desk: preferred = ["Top", "Shoe rack", "Drawer unit", "Footwear", "LED strip", "Frame"]
        case .shelf: preferred = ["Frame", "Shelves", "Footwear", "Books"]
        case .chair: preferred = ["Seat", "Backrest", "Armrests", "Base"]
        case .cabinet: preferred = ["Carcass", "Drawers", "Doors", "Open shelves"]
        case .bed: preferred = ["Headboard", "Mattress", "Pillows", "Frame"]
        case .room: preferred = ["Floor", "Walls", "Desk", "Bed", "Shelving", "Vehicle", "Window"]
        case .suit: preferred = ["Helmet", "Chest core", "Gauntlets", "Boots", "Thrusters"]
        case .robot: preferred = ["Head", "Torso", "Core", "Arms"]
        case .drone: preferred = ["Rotors", "Body", "Camera"]
        case .lamp: preferred = ["Shade", "Bulb", "Stem"]
        case .stand: preferred = ["Cradle", "Device", "Base"]
        case .box: preferred = ["Shell", "Display", "Drivers", "Drawers", "Light bar"]
        case .gremlin: preferred = ["Car", "Gizmo", "Wheels", "Shelves"]
        case .folder: preferred = ["Tab", "Front", "Label", "Papers"]
        case .file: preferred = ["Sheet", "Fold", "Text", "Picture"]
        case .window: preferred = ["Window", "Title bar", "Sidebar", "Cards"]
        case .generic: preferred = ["Shell", "Legs"]
        }
        var out: [HoloCallout] = []
        for name in preferred {
            if out.count >= 4 { break }
            if let part = parts.first(where: { $0.name == name }), !out.contains(where: { $0.text == name.uppercased() }) {
                out.append(HoloCallout(text: name.uppercased(), anchor: part.anchor))
            }
        }
        if out.count < 2 {
            for part in parts where out.count < 3 {
                let name = part.name.uppercased()
                if !out.contains(where: { $0.text == name }) { out.append(HoloCallout(text: name, anchor: part.anchor)) }
            }
        }
        return out
    }
}
