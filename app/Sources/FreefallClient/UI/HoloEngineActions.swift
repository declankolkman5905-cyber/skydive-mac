import Foundation

// Builders for everyday actions: folders, files and app windows.
// They let the hologram show any activity, such as making a new folder.

extension HoloEngine {
    static func buildFolder(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, h = s.h, d = s.d
        let thick = min(max(d * 0.22, 0.8), 2.2)
        let tabW = w * 0.34
        let tabH = h * 0.16
        let frontH = h * 0.76
        dr.begin("Back", "Folder back panel")
        dr.setAnchor(HoloPoint(-w * 0.28, h * 0.9, thick))
        dr.add(HoloShape.box(x: 0, y: 0, z: 0, width: w, height: h * 0.94, depth: thick))
        dr.end()
        dr.begin("Tab", "Index tab")
        dr.setAnchor(HoloPoint(-w * 0.28, h * 0.92, thick))
        dr.add(HoloShape.box(x: -w * 0.5 + tabW * 0.5, y: h * 0.94, z: 0, width: tabW, height: tabH, depth: thick, role: .accent))
        dr.end()
        dr.begin("Front", "Front flap")
        dr.setAnchor(HoloPoint(0, frontH * 0.55, thick * 1.8))
        dr.add(HoloShape.box(x: 0, y: 0, z: thick * 1.4, width: w * 0.96, height: frontH, depth: thick, role: .secondary))
        dr.add(HoloShape.rectXY(x0: -w * 0.4, x1: w * 0.4, y0: frontH * 0.16, y1: frontH * 0.84, z: thick * 1.95, role: .detail))
        dr.end()
        dr.begin("Label", "Name label")
        dr.setAnchor(HoloPoint(0, frontH * 0.72, thick * 2.2))
        dr.add(HoloShape.rectXY(x0: -w * 0.28, x1: w * 0.28, y0: frontH * 0.6, y1: frontH * 0.78, z: thick * 2.0, role: .accent))
        dr.line(HoloPoint(-w * 0.2, frontH * 0.69, thick * 2.1), HoloPoint(w * 0.16, frontH * 0.69, thick * 2.1), .accent)
        dr.end()
        dr.begin("Papers", "Stored documents")
        dr.setAnchor(HoloPoint(w * 0.2, h * 0.86, thick * 0.6))
        for i in 0..<2 {
            let y = frontH + h * (0.06 + Double(i) * 0.06)
            dr.line(HoloPoint(-w * 0.32, y, thick * 0.7), HoloPoint(w * 0.32, y, thick * 0.7), .detail)
        }
        dr.end()
        feats.append("Folder tab")
        feats.append("Label field")
        if s.has("desktop") { feats.append("Desktop target") }
        if s.has("new") { feats.append("New folder") }
    }

    static func buildFile(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, h = s.h, d = s.d
        let t = min(max(d * 0.35, 0.8), 1.8)
        let image = s.hasAny(["image", "images", "photo", "photos", "picture", "pictures", "screenshot", "screenshots", "video", "videos"])
        let fold = min(w, h) * 0.2
        let face = t * 0.5 + 0.06
        dr.begin("Sheet", "\(HoloFormat.cm(w)) x \(HoloFormat.cm(h)) page")
        dr.setAnchor(HoloPoint(-w * 0.42, h * 0.9, face))
        dr.add(HoloShape.box(x: 0, y: 0, z: 0, width: w, height: h, depth: t))
        dr.end()
        dr.begin("Fold", "Folded corner")
        dr.setAnchor(HoloPoint(w * 0.5 - fold, h * 0.9, face))
        let fx = w * 0.5
        dr.line(HoloPoint(fx - fold, h, face), HoloPoint(fx, h - fold, face), .accent)
        dr.line(HoloPoint(fx, h - fold, face), HoloPoint(fx, h, face), .accent)
        dr.line(HoloPoint(fx - fold, h, face), HoloPoint(fx - fold, h - fold, face), .detail)
        dr.line(HoloPoint(fx - fold, h - fold, face), HoloPoint(fx, h - fold, face), .detail)
        dr.end()
        dr.begin("Label", "Title line")
        dr.setAnchor(HoloPoint(-w * 0.3, h * 0.9, face))
        dr.line(HoloPoint(-w * 0.34, h * 0.9, face), HoloPoint(w * 0.16, h * 0.9, face), .accent)
        dr.end()
        if image {
            dr.begin("Picture", "Preview image")
            dr.setAnchor(HoloPoint(0, h * 0.66, face))
            dr.add(HoloShape.rectXY(x0: -w * 0.36, x1: w * 0.36, y0: h * 0.5, y1: h * 0.82, z: face, role: .accent))
            dr.add(HoloShape.ring(cx: 0, cy: h * 0.68, cz: face, radius: min(w, h) * 0.12, segments: 12, front: true, role: .secondary))
            dr.line(HoloPoint(-w * 0.3, h * 0.56, face), HoloPoint(-w * 0.08, h * 0.72, face), .secondary)
            dr.line(HoloPoint(-w * 0.08, h * 0.72, face), HoloPoint(w * 0.14, h * 0.6, face), .secondary)
            dr.end()
            feats.append("Preview image")
        } else {
            dr.begin("Text", "Text lines")
            dr.setAnchor(HoloPoint(-w * 0.3, h * 0.76, face))
            for i in 0..<5 {
                let y = h * 0.76 - Double(i) * h * 0.11
                let end = i == 4 ? w * 0.12 : w * 0.34
                dr.line(HoloPoint(-w * 0.34, y, face), HoloPoint(end, y, face), .detail)
            }
            dr.end()
            feats.append("Text lines")
        }
        feats.append("Folded corner")
        if s.has("desktop") { feats.append("Desktop target") }
        if s.has("new") { feats.append("New file") }
    }

    static func buildWindow(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, h = s.h, d = s.d
        let slab = min(max(d * 0.5, 1.0), 3.0)
        let face = slab * 0.5 + 0.08
        let barH = h * 0.14
        let side = w * 0.26
        dr.begin("Window", "App window frame")
        dr.setAnchor(HoloPoint(-w * 0.42, h * 0.92, slab))
        dr.add(HoloShape.box(x: 0, y: 0, z: 0, width: w, height: h, depth: slab))
        dr.end()
        dr.begin("Title bar", "Top bar")
        dr.setAnchor(HoloPoint(0, h - barH / 2, face))
        dr.add(HoloShape.rectXY(x0: -w * 0.48, x1: w * 0.48, y0: h - barH, y1: h, z: face, role: .secondary))
        dr.end()
        dr.begin("Buttons", "Window controls")
        dr.setAnchor(HoloPoint(-w * 0.42, h - barH / 2, face + 0.05))
        for i in 0..<3 {
            let cx = -w * 0.42 + Double(i) * w * 0.055
            dr.add(HoloShape.ring(cx: cx, cy: h - barH / 2, cz: face + 0.05, radius: min(1.4, w * 0.016), segments: 10, front: true, role: .accent))
        }
        dr.end()
        dr.begin("Sidebar", "Left panel")
        dr.setAnchor(HoloPoint(-w * 0.35, h * 0.45, face))
        dr.add(HoloShape.rectXY(x0: -w * 0.44, x1: -w * 0.44 + side, y0: h * 0.08, y1: h - barH - h * 0.06, z: face, role: .secondary))
        dr.end()
        dr.begin("Cards", "Content panels")
        dr.setAnchor(HoloPoint(w * 0.14, h * 0.62, face))
        let left = -w * 0.44 + side + w * 0.05
        let right = w * 0.44
        let mid = (left + right) / 2
        dr.add(HoloShape.rectXY(x0: left, x1: mid - w * 0.02, y0: h * 0.4, y1: h - barH - h * 0.06, z: face, role: .detail))
        dr.add(HoloShape.rectXY(x0: mid + w * 0.02, x1: right, y0: h * 0.4, y1: h - barH - h * 0.06, z: face, role: .detail))
        dr.add(HoloShape.rectXY(x0: left, x1: right, y0: h * 0.08, y1: h * 0.32, z: face, role: .detail))
        dr.end()
        feats.append("Window frame")
        feats.append("Title bar")
        if s.hasAny(["browser", "website", "web", "site"]) { feats.append("Browser tabs") }
        if s.has("desktop") { feats.append("Desktop view") }
    }

    /// Makes a blueprint for an activity line from the app or the brain.
    static func makeActivity(from text: String) -> HoloBlueprint {
        let clean = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty else { return make(from: "Activity overview") }
        let lower = clean.lowercased()
        let tokens = HoloIntent.tokens(clean)
        let words = Set(tokens)
        func pair(_ a: String, _ b: String) -> Bool {
            guard tokens.count > 1 else { return false }
            for i in 0..<(tokens.count - 1) where tokens[i] == a && tokens[i + 1] == b { return true }
            return false
        }
        let folderKeys: Set<String> = ["folder", "folders", "directory", "directories"]
        if !words.isDisjoint(with: folderKeys) || lower.contains("shift+n") || pair("shift", "n") || lower.contains("new folder") {
            let subject = words.isDisjoint(with: folderKeys) ? "Create a new folder on the desktop" : clean
            return make(from: subject)
        }
        let fileKeys: Set<String> = ["file", "files", "document", "documents", "doc", "docs", "note", "notes", "image", "images", "photo", "photos", "picture", "pictures", "screenshot", "screenshots", "video", "videos", "pdf", "spreadsheet", "presentation"]
        if !words.isDisjoint(with: fileKeys) || lower.contains("cmd+s") || pair("cmd", "s") || lower.contains("download") || lower.contains("save") || lower.contains("screenshot") {
            let subject = words.isDisjoint(with: fileKeys) ? "Create a new file on the desktop" : clean
            return make(from: subject)
        }
        let typeKeys: Set<String> = ["type", "typing", "typed", "write", "writing", "insert", "inserting"]
        if !words.isDisjoint(with: typeKeys) {
            return make(from: "Write a new note: \(clean)")
        }
        let windowKeys: Set<String> = ["window", "windows", "app", "apps", "application", "applications", "program", "programs", "browser", "browsers", "website", "websites", "web", "site", "sites", "desktop", "desktops", "finder"]
        let launchKeys: Set<String> = ["open", "opening", "opened", "launch", "launching", "launched", "start", "starting"]
        if !words.isDisjoint(with: windowKeys) || !words.isDisjoint(with: launchKeys) {
            let subject = words.isDisjoint(with: windowKeys) ? "Open app window \(clean)" : clean
            return make(from: subject)
        }
        return make(from: clean)
    }
}
