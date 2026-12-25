import Foundation
import Testing
import FreefallCore
@testable import FreefallClient

/// The local mode file (`~/.freefall/mode.json`) and `mode.changed` event
/// change the companion's accent colour; anything unreadable falls back to
/// the normal teal skin.
@Test func modeFileReadsSavedModesAndFallsBackToNormal() throws {
    let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
    defer { try? FileManager.default.removeItem(at: dir) }
    let url = dir.appendingPathComponent("mode.json")
    #expect(ModeFile.load(from: url) == .normal)
    try Data(#"{"version":1,"mode":"study"}"#.utf8).write(to: url)
    let study = ModeFile.load(from: url)
    #expect(study.key == "study" && study.title == "Study mode")
    try Data(#"{"version":1,"mode":"red_alert"}"#.utf8).write(to: url)
    #expect(ModeFile.load(from: url).key == "red_alert" && ModeFile.load(from: url).title == "Red alert")
    try Data("{not json".utf8).write(to: url)
    #expect(ModeFile.load(from: url) == .normal)
}

@Test func modeChangedEventCarriesTheHudColour() throws {
    let event = ModeChanged(mode: "suit", title: "Suit up", hudColor: "#E6B422")
    let back = try JSONDecoder().decode(ModeChanged.self, from: try JSONEncoder().encode(event))
    #expect(back == event)
    let custom = ModeSkin(key: "study", title: "Study mode", hudColor: "#5B8DEF")
    #expect(custom.key == "study" && custom.title == "Study mode")
    #expect(custom != .normal)
}

@MainActor @Test func buddyModelPublishesTheModeSkin() {
    let m = BuddyModel()
    #expect(m.mode == .normal)
    m.setMode(key: "study", title: "Study mode", hudColor: "#5B8DEF")
    #expect(m.mode.key == "study" && m.mode.title == "Study mode")
    m.setMode(.normal)
    #expect(m.mode == .normal)
}
