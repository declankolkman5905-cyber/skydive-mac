import Foundation
import Testing
@testable import FreefallClient

@Suite("Hologram on demand and activity")
struct HoloActivityTests {
    @Test("On-demand triggers and subjects")
    func onDemand() {
        #expect(HoloIntent.isHologramRequest("Show me a hologram"))
        #expect(HoloIntent.isHologramRequest("show me the weather"))
        #expect(HoloIntent.isHologramRequest("visualize a new folder"))
        #expect(HoloIntent.isHologramRequest("What are you doing?"))
        #expect(HoloIntent.isHologramRequest("Create a new folder on my desktop"))
        #expect(!HoloIntent.isHologramRequest("hello"))
        #expect(HoloIntent.holoSubject(from: "Show me a hologram of a shoe desk") == "shoe desk")
        #expect(HoloIntent.holoSubject(from: "visualize a new folder on my desktop") == "new folder on my desktop")
        #expect(HoloIntent.holoSubject(from: "Show me the weather") == "weather")
        #expect(HoloIntent.holoSubject(from: "hologram").isEmpty)
        #expect(HoloIntent.holoSubject(from: "What are you doing?").isEmpty)
    }

    @Test("Folder, file and window blueprints")
    func actions() {
        let folder = HoloEngine.make(from: "Create a new folder on my desktop")
        #expect(folder.kind == .folder)
        #expect(folder.title == "NEW FOLDER")
        #expect(folder.features.contains("Desktop target"))
        #expect(folder.parts.contains { $0.name == "Tab" })
        #expect(folder.callouts.count >= 2)

        let file = HoloEngine.make(from: "Create a new document and save it")
        #expect(file.kind == .file)
        #expect(file.title == "DOCUMENT")
        #expect(file.parts.contains { $0.name == "Fold" })

        let image = HoloEngine.make(from: "Take a screenshot of the window")
        #expect(image.kind == .file)
        #expect(image.title == "SCREENSHOT")
        #expect(image.parts.contains { $0.name == "Picture" })

        let browser = HoloEngine.make(from: "Open the browser")
        #expect(browser.kind == .window)
        #expect(browser.title == "BROWSER")
        #expect(browser.parts.contains { $0.name == "Title bar" })
        #expect(browser.callouts.count >= 2)
    }

    @Test("Any subject gets a title")
    func anySubject() {
        let company = HoloEngine.make(from: "Create a new company")
        #expect(company.kind == .generic)
        #expect(company.title == "COMPANY")
        #expect(!company.parts.isEmpty)
    }

    @Test("Activity mapper follows actions")
    func activity() {
        let folder = HoloEngine.makeActivity(from: "press cmd+shift+n")
        #expect(folder.kind == .folder)
        #expect(folder.title == "NEW FOLDER")

        let typed = HoloEngine.makeActivity(from: "type hello world")
        #expect(typed.kind == .file)

        let opened = HoloEngine.makeActivity(from: "Opening Safari")
        #expect(opened.kind == .window)

        let saved = HoloEngine.makeActivity(from: "Downloading a report")
        #expect(saved.kind == .file)

        #expect(HoloIntent.isMeaningfulActivity("Creating a new folder on your desktop"))
        #expect(HoloIntent.isMeaningfulActivity("Opening Safari"))
        #expect(!HoloIntent.isMeaningfulActivity("Here is what I found."))
        #expect(!HoloIntent.isMeaningfulActivity(""))
    }
}
