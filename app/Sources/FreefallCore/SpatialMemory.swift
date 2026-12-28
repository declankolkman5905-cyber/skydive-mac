import Foundation

/// Successful app workflows remembered as semantic control references.
///
/// A record contains only the task label, target app, action, accessibility
/// role and control label. It never stores screenshots, screen coordinates,
/// accessibility values or arbitrary typed text. Memory is opt-in through
/// CompanionSettings.memoryEnabled.
public final class SpatialMemoryStore {
    public struct Entry: Codable, Equatable, Sendable, Identifiable {
        public var task: String
        public var at: Date
        public var plan: RoutinePlan
        public var id: String { "\(at.timeIntervalSince1970)|\(plan.target)|\(task)" }

        public init(task: String, at: Date, plan: RoutinePlan) {
            self.task = task
            self.at = at
            self.plan = plan
        }
    }

    public struct Contents: Codable, Equatable, Sendable {
        public var version: Int = 1
        public var routines: [Entry] = []
        public init() {}
        public var isEmpty: Bool { routines.isEmpty }
    }

    public static let maxRoutines = 16
    public static let maxContextChars = 700
    public static let contextRoutines = 3
    public static let contextSteps = 4
    public static let fileName = "spatial-memory.json"

    public let directory: URL
    public var url: URL { directory.appendingPathComponent(Self.fileName) }
    public private(set) var contents: Contents

    public init(directory: URL = MemoryStore.defaultDirectory) {
        self.directory = directory
        contents = Contents()
        contents = load()
    }

    public func load() -> Contents {
        guard let data = try? Data(contentsOf: url),
              let decoded = try? JSONDecoder.memory.decode(Contents.self, from: data),
              decoded.version == 1
        else { return Contents() }
        var loaded = Contents()
        loaded.version = decoded.version
        loaded.routines = decoded.routines.filter { Self.valid($0) }
        return loaded
    }

    /// Store only an acknowledged successful routine for a user-started task.
    /// The caller enforces the Memory toggle, user origin and first-run policy.
    @discardableResult
    public func record(task: String, plan: RoutinePlan, at now: Date = Date()) -> Bool {
        guard let cleanTask = Self.clean(task, limit: 200), Self.valid(plan) else { return false }
        var next = contents
        next.routines.removeAll {
            $0.plan.target.caseInsensitiveCompare(plan.target) == .orderedSame
                && $0.task.caseInsensitiveCompare(cleanTask) == .orderedSame
        }
        next.routines.insert(Entry(task: cleanTask, at: now, plan: plan), at: 0)
        next.routines = Array(next.routines.prefix(Self.maxRoutines))
        do {
            try write(next)
            contents = next
            return true
        } catch {
            return false
        }
    }

    public func clear() throws {
        contents = Contents()
        if FileManager.default.fileExists(atPath: url.path) {
            try FileManager.default.removeItem(at: url)
        }
    }

    /// Compact planner hints. Old positions are absent by design; the planner
    /// must find the controls again in the current accessibility table.
    public func context() -> String { Self.context(contents) }

    public static func context(_ contents: Contents) -> String {
        guard !contents.routines.isEmpty else { return "" }
        var lines = [
            "Successful workflows remembered by app (semantic control references only):"
        ]
        for entry in contents.routines.prefix(contextRoutines) {
            let steps = entry.plan.steps.prefix(contextSteps).map { step -> String in
                let role = step.role ?? "control"
                let label = step.label.map { "\"\($0)\"" } ?? ""
                switch step.action {
                case "press": return "press \(role) \(label)"
                case "focus": return "focus \(role) \(label)"
                case "type": return "type the current request's search term in \(role) \(label)"
                default: return "re-check the screen and plan this step"
                }
            }
            var line = "- \(entry.plan.target): \(entry.task) — " + steps.joined(separator: "; ")
            if entry.plan.steps.count > contextSteps {
                line += "; plus \(entry.plan.steps.count - contextSteps) more step(s)"
            }
            lines.append(line)
        }
        return lines.joined(separator: "\n").prefixScalars(maxContextChars)
    }

    private func write(_ next: Contents) throws {
        let fm = FileManager.default
        if !fm.fileExists(atPath: directory.path) {
            try fm.createDirectory(
                at: directory, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700]
            )
        }
        let attrs = try fm.attributesOfItem(atPath: directory.path)
        let owner = (attrs[.ownerAccountID] as? NSNumber)?.uint32Value
        let mode = (attrs[.posixPermissions] as? NSNumber)?.intValue ?? 0
        guard owner == getuid(), mode & 0o022 == 0 else { throw MemoryError.folderNotPrivate }
        let data = try JSONEncoder.memory.encode(next)
        let tmp = directory.appendingPathComponent(".spatial-memory.json.tmp")
        try? fm.removeItem(at: tmp)
        guard fm.createFile(atPath: tmp.path, contents: data, attributes: [.posixPermissions: 0o600]) else {
            throw MemoryError.writeFailed
        }
        if fm.fileExists(atPath: url.path) {
            _ = try fm.replaceItemAt(url, withItemAt: tmp)
        } else {
            try fm.moveItem(at: tmp, to: url)
        }
        try fm.setAttributes([.posixPermissions: 0o600], ofItemAtPath: url.path)
    }

    private static func clean(_ text: String, limit: Int) -> String? {
        let value = text.split(whereSeparator: \.isWhitespace).joined(separator: " ")
        guard !value.isEmpty, value.count <= limit,
              value.unicodeScalars.allSatisfy({ !CharacterSet.controlCharacters.contains($0) }),
              MemoryStore.clean(value) == value
        else { return nil }
        return value
    }

    private static let actionableRoles: Set<String> = [
        "AXButton", "AXCheckBox", "AXRadioButton", "AXMenuItem", "AXMenuButton", "AXPopUpButton",
        "AXLink", "AXDisclosureTriangle", "AXTab", "AXTextField", "AXSecureTextField", "AXTextArea",
        "AXSearchField", "AXComboBox", "AXCell", "AXRow", "AXSlider", "AXIncrementor", "AXColorWell",
        "button", "field", "link", "tab", "menuitem", "cell", "row", "checkbox", "radio", "combobox", "slider",
    ]

    private static func valid(_ entry: Entry) -> Bool {
        clean(entry.task, limit: 200) == entry.task && valid(entry.plan)
    }

    private static func valid(_ plan: RoutinePlan) -> Bool {
        guard clean(plan.request, limit: 200) != nil,
              clean(plan.target, limit: 200) != nil,
              !plan.steps.isEmpty, plan.steps.count <= 40
        else { return false }
        let words = plan.request.split(whereSeparator: \.isWhitespace)
        for step in plan.steps {
            switch step.action {
            case "plan":
                guard step.role == nil, step.label == nil, step.word == nil else { return false }
            case "press", "focus":
                guard let role = step.role, actionableRoles.contains(role),
                      let label = step.label, clean(label, limit: 200) == label, step.word == nil
                else { return false }
            case "type":
                guard let role = step.role, actionableRoles.contains(role),
                      let label = step.label, clean(label, limit: 200) == label,
                      role == "AXSearchField" || label.localizedCaseInsensitiveContains("search"),
                      let index = step.word, index > 0, index <= words.count
                else { return false }
                let word = words[index - 1]
                guard word.count <= 40,
                      word.unicodeScalars.allSatisfy({ CharacterSet.letters.contains($0) })
                else { return false }
            default:
                return false
            }
        }
        return true
    }
}
