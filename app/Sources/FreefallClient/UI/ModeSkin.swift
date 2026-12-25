import AppKit
import Foundation
import SwiftUI

/// The HUD skin of a free local mode: name, title and accent colour.
public struct ModeSkin: Equatable, Sendable {
    public var key: String
    public var title: String
    public var accent: Color

    public init(key: String, title: String, accent: Color) {
        self.key = key
        self.title = title
        self.accent = accent
    }

    /// A mode from a `mode.changed` event or `~/.freefall/mode.json`.
    public init(key: String, title: String? = nil, hudColor: String? = nil) {
        let builtin = ModeSkin.builtin(key)
        self.key = builtin.key
        self.title = title?.isEmpty == false ? title! : builtin.title
        self.accent = hudColor.flatMap(Theme.accent(hex:)) ?? builtin.accent
    }

    public static let normal = ModeSkin(key: "normal", title: "Normal", accent: Theme.accent(hex: "#3FA7A0")!)

    public static func builtin(_ raw: String) -> ModeSkin {
        switch raw.trimmingCharacters(in: .whitespacesAndNewlines).lowercased() {
        case "suit": return ModeSkin(key: "suit", title: "Suit up", accent: Theme.accent(hex: "#E6B422")!)
        case "study": return ModeSkin(key: "study", title: "Study mode", accent: Theme.accent(hex: "#5B8DEF")!)
        case "red_alert", "red alert": return ModeSkin(key: "red_alert", title: "Red alert", accent: Theme.accent(hex: "#FF3B30")!)
        default: return .normal
        }
    }
}

/// Reads the mode saved by the free extras (`~/.freefall/mode.json`).
public enum ModeFile {
    public static var defaultURL: URL {
        FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".freefall/mode.json")
    }

    public static func load(from url: URL = defaultURL) -> ModeSkin {
        guard let data = try? Data(contentsOf: url),
              let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let key = object["mode"] as? String else { return .normal }
        return ModeSkin.builtin(key)
    }
}
