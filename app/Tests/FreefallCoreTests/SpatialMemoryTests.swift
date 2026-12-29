import Foundation
import Testing
@testable import FreefallCore

@Suite struct SpatialMemoryTests {
    func scratchDir() -> URL {
        URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
            .deletingLastPathComponent().appendingPathComponent(".build/test-scratch/\(UUID().uuidString)/.freefall")
    }

    func mode(_ url: URL) throws -> Int {
        try (FileManager.default.attributesOfItem(atPath: url.path)[.posixPermissions] as! NSNumber).intValue & 0o777
    }

    func samplePlan() -> RoutinePlan {
        RoutinePlan(
            request: "search for a report",
            target: "Safari",
            steps: [
                RoutineStep(action: "type", role: "AXTextField", label: "Search", word: 4),
                RoutineStep(action: "press", role: "AXButton", label: "Search", word: nil),
            ]
        )
    }

    @Test func savesSemanticReferencesLocallyAndReloads() throws {
        let dir = scratchDir()
        defer { try? FileManager.default.removeItem(at: dir.deletingLastPathComponent()) }
        let store = SpatialMemoryStore(directory: dir)
        #expect(store.context().isEmpty)
        #expect(store.record(task: "Search a report", plan: samplePlan(), at: Date(timeIntervalSince1970: 100)))
        #expect(try mode(dir) == 0o700)
        #expect(try mode(store.url) == 0o600)

        let loaded = SpatialMemoryStore(directory: dir)
        #expect(loaded.contents.routines.count == 1)
        #expect(loaded.contents.routines[0].plan == samplePlan())
        let hint = loaded.context()
        #expect(hint.contains("Safari"))
        #expect(hint.contains("AXButton"))
        #expect(hint.contains("Search"))
        #expect(!hint.contains("x=") && !hint.contains("y="))
    }

    @Test func refreshesDuplicateAndCapsTheStore() throws {
        let dir = scratchDir()
        defer { try? FileManager.default.removeItem(at: dir.deletingLastPathComponent()) }
        let store = SpatialMemoryStore(directory: dir)
        let plan = samplePlan()
        #expect(store.record(task: "Search a report", plan: plan, at: Date(timeIntervalSince1970: 1)))
        #expect(store.record(task: "search a report", plan: plan, at: Date(timeIntervalSince1970: 2)))
        #expect(store.contents.routines.count == 1)
        for i in 0..<30 {
            var variant = plan
            variant.request = "search for report number \(i)"
            #expect(store.record(task: "report workflow \(i)", plan: variant, at: Date(timeIntervalSince1970: Double(i + 3))))
        }
        #expect(store.contents.routines.count == SpatialMemoryStore.maxRoutines)
        #expect(store.contents.routines.first?.task == "report workflow 29")
        #expect(store.context().count <= SpatialMemoryStore.maxContextChars)
    }

    @Test func refusesSecretsAndUnsafeOrMalformedSteps() throws {
        let dir = scratchDir()
        defer { try? FileManager.default.removeItem(at: dir.deletingLastPathComponent()) }
        let store = SpatialMemoryStore(directory: dir)
        #expect(!store.record(task: "reset my password", plan: samplePlan()))
        var secretLabel = samplePlan()
        secretLabel.steps[1].label = "Password"
        #expect(!store.record(task: "Search a report", plan: secretLabel))
        var freeTyping = samplePlan()
        freeTyping.steps[0].word = nil
        #expect(!store.record(task: "Search a report", plan: freeTyping))
        var badRole = samplePlan()
        badRole.steps[1].role = "terminal"
        #expect(!store.record(task: "Search a report", plan: badRole))
        #expect(store.contents.isEmpty)
    }

    @Test func clearRemovesTheStoreFile() throws {
        let dir = scratchDir()
        defer { try? FileManager.default.removeItem(at: dir.deletingLastPathComponent()) }
        let store = SpatialMemoryStore(directory: dir)
        #expect(store.record(task: "Search a report", plan: samplePlan()))
        try store.clear()
        #expect(store.contents.isEmpty)
        #expect(!FileManager.default.fileExists(atPath: store.url.path))
        #expect(SpatialMemoryStore(directory: dir).contents.isEmpty)
    }
}
