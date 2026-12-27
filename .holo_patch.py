from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
UI = ROOT / "app/Sources/FreefallClient/UI"
SESSION = ROOT / "app/Sources/FreefallClient/ClientSession.swift"


def patch(path, old, new):
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        print(f"PATCH FAIL {path.name}: found {count} for {old[:70]!r}")
        sys.exit(1)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"patched {path.name}")


bp = UI / "HoloBlueprint.swift"
patch(
    bp,
    "    case desk, shelf, chair, cabinet, bed, room, suit, robot, drone, lamp, box, stand, generic",
    "    case desk, shelf, chair, cabinet, bed, room, suit, robot, drone, lamp, box, stand, folder, file, window, generic",
)
patch(
    bp,
    '        case .generic: return "CONCEPT OBJECT"',
    '        case .folder: return "FOLDER"\n        case .file: return "FILE"\n        case .window: return "WINDOW"\n        case .generic: return "CONCEPT OBJECT"',
)
patch(
    bp,
    '        "build", "building", "design", "designing", "sketch", "draft", "plan", "construct",\n        "fabricate", "make", "create", "render", "draw", "prototype", "invent", "engineer", "show",',
    '        "build", "building", "design", "designing", "sketch", "sketching", "draft", "drafting", "plan",\n        "planning", "construct", "constructing", "fabricate", "fabricating", "make", "making", "create",\n        "creating", "render", "rendering", "draw", "drawing", "prototype", "invent", "inventing",\n        "engineer", "engineering", "show", "showing", "open", "opening", "launch", "launching", "save",\n        "saving", "visualize", "visualizing", "visualise", "visualising", "display", "displaying",',
)
patch(
    bp,
    '"wallet", "sword", "shield", "blaster", "something", "thing",',
    '"wallet", "sword", "shield", "blaster", "folder", "folders", "directory", "directories", "file",\n        "files", "document", "documents", "doc", "docs", "note", "notes", "image", "images", "photo",\n        "photos", "picture", "pictures", "screenshot", "screenshots", "video", "videos", "pdf",\n        "spreadsheet", "presentation", "app", "apps", "application", "applications", "program",\n        "programs", "window", "windows", "browser", "browsers", "website", "websites", "web", "site",\n        "sites", "desktop", "desktops", "company", "companies", "business", "businesses", "brand",\n        "brands", "startup", "startups", "logo", "logos", "email", "emails", "message", "messages",\n        "icon", "icons", "banner", "poster", "card", "invitation", "resume", "letter", "report",\n        "chart", "diagram", "map", "something", "thing",',
)
old_intent = (
    '        let hasObject = !set.isDisjoint(with: objects) || lower.contains("3d model") || lower.contains("3d print")\n'
    '        return hasVerb && hasObject\n'
    '    }'
)
new_intent = old_intent + '''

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
    }'''
patch(bp, old_intent, new_intent)

eng = UI / "HoloEngine.swift"
stand = '        if !words.isDisjoint(with: ["stand", "mount", "holder"]) { return .stand }\n'
patch(
    eng,
    stand,
    stand
    + '        if !words.isDisjoint(with: ["folder", "folders", "directory", "directories"]) { return .folder }\n'
    + '        if !words.isDisjoint(with: ["file", "files", "document", "documents", "doc", "docs", "note", "notes", "image", "images", "photo", "photos", "picture", "pictures", "screenshot", "screenshots", "video", "videos", "pdf", "spreadsheet", "presentation"]) { return .file }\n'
    + '        if !words.isDisjoint(with: ["window", "windows", "app", "apps", "application", "applications", "program", "programs", "browser", "browsers", "website", "websites", "web", "site", "sites", "desktop", "desktops", "finder"]) { return .window }\n',
)
patch(
    eng,
    '        case .generic: return (80, 50, 80)',
    '        case .folder: return (26, 6, 24)\n        case .file: return (21, 4, 28)\n        case .window: return (90, 4, 56)\n        case .generic: return (80, 50, 80)',
)
patch(
    eng,
    '.box, .generic: buildBox(spec, &draft, &features)',
    '.folder: buildFolder(spec, &draft, &features)\n        case .file: buildFile(spec, &draft, &features)\n        case .window: buildWindow(spec, &draft, &features)\n        case .box, .generic: buildBox(spec, &draft, &features)',
)
old_title = '        if kind == .generic { return "CONCEPT OBJECT" }'
new_title = '''        if kind == .folder { return spec.has("new") ? "NEW FOLDER" : "FOLDER" }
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
        }'''
patch(eng, old_title, new_title)
patch(
    eng,
    '        case .generic: preferred = ["Shell", "Legs"]',
    '        case .folder: preferred = ["Tab", "Front", "Label", "Papers"]\n        case .file: preferred = ["Sheet", "Fold", "Text", "Picture"]\n        case .window: preferred = ["Window", "Title bar", "Sidebar", "Cards"]\n        case .generic: preferred = ["Shell", "Legs"]',
)

ctl = UI / "HoloController.swift"
patch(ctl, "        lastShownActivity = blueprint.title\n", "")

patch(
    SESSION,
    'detail: l.detail)\n                events.label(l)',
    'detail: l.detail)\n                HoloController.shared.noteActivity(l.detail ?? "")\n                events.label(l)',
)
patch(
    SESSION,
    '                queue += fresh.map { var w = $0; if w.frame_seq == nil { w.frame_seq = c.frame_seq }; return w }\n                pump()',
    '                queue += fresh.map { var w = $0; if w.frame_seq == nil { w.frame_seq = c.frame_seq }; return w }\n                if let first = fresh.first { HoloController.shared.noteActivity(first.line) }\n                pump()',
)
patch(
    SESSION,
    '        case EventType.say:\n            if let s = try? env.payload(SayEvent.self) { say(s.text) }',
    '        case EventType.say:\n            if let s = try? env.payload(SayEvent.self) {\n                say(s.text)\n                HoloController.shared.noteActivity(s.text)\n            }',
)
patch(
    SESSION,
    '                } else { overlay?.model.say(t.text) }',
    '                } else {\n                    overlay?.model.say(t.text)\n                    HoloController.shared.noteActivity(t.text)\n                }',
)
patch(
    SESSION,
    '                if t.state == "done", overlay?.model.state != .error { overlay?.model.set(state: .done) }\n                events.task(t)',
    '                if t.state == "done", overlay?.model.state != .error { overlay?.model.set(state: .done) }\n                if t.state != "done" { HoloController.shared.noteActivity(t.title) }\n                events.task(t)',
)

for t in ["tests/test_jarvis_hologram.py", "tests/test_jarvis_hologram_activity.py"]:
    r = subprocess.run([sys.executable, t, "-v"])
    if r.returncode != 0:
        sys.exit(1)

subprocess.run(["git", "rm", "-q", ".holo_patch.py", ".github/workflows/holo-patch-enable.yml"], check=True)
subprocess.run(["git", "add", "-A"], check=True)
subprocess.run(["git", "commit", "-m", "Wire on-demand and activity hologram into engine and session"], check=True)
subprocess.run(["git", "push", "origin", "HEAD:feat/freecode-jarvis-extras"], check=True)
