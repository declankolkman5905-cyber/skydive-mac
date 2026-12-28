import AVFoundation
import Foundation

/// Keeps corrupt or out-of-range preferences from creating invalid audio rates.
enum SpeechRate {
    static let defaultValue = 0.54

    static func normalized(_ rate: Double) -> Double {
        guard rate.isFinite else { return defaultValue }
        return min(1, max(0, rate))
    }

    static func cloudSpeed(_ rate: Double) -> Double {
        pow(2, (normalized(rate) - 0.5) * 2)
    }
}

enum SpeechCadence {
    /// The pause after one queued `say` line, before the next line begins.
    /// Varying it with punctuation avoids the metronomic gap between every reply.
    static func pauseAfter(_ text: String) -> TimeInterval {
        let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let last = trimmed.last else { return 0 }

        if trimmed.hasSuffix("...") || last == "…" { return 0.22 }
        switch last {
        case "?", "？": return 0.18
        case "!", "！": return 0.15
        case ".", "。": return 0.14
        case ",", ";", ":", "，", "；", "：": return 0.07
        default: return 0.035
        }
    }
}


enum ButlerVoiceQuality: Int, Equatable {
    case standard = 0
    case enhanced = 1
    case premium = 2
}

struct ButlerVoiceCandidate: Equatable {
    let identifier: String
    let name: String
    let language: String
    let quality: ButlerVoiceQuality
    let isMale: Bool
    let isNovelty: Bool
    let isPersonal: Bool
}

enum BritishButlerVoice {
    private static func eligible(_ candidate: ButlerVoiceCandidate) -> Bool {
        candidate.language.lowercased().hasPrefix("en-gb")
            && candidate.isMale && !candidate.isNovelty && !candidate.isPersonal
    }

    private static func namePriority(_ name: String) -> Int {
        let raw = name.lowercased()
        let base = raw.components(separatedBy: "(").first?
            .trimmingCharacters(in: .whitespacesAndNewlines) ?? raw
        switch base {
        case "daniel": return 0
        case "arthur": return 1
        case "oliver": return 2
        default: return 3
        }
    }

    static func shouldUseBritishButler(for language: String) -> Bool {
        let normalized = language.trimmingCharacters(in: .whitespacesAndNewlines).lowercased().replacingOccurrences(of: "_", with: "-")
        guard !normalized.isEmpty else { return true } // auto-detect defaults to English butler delivery
        return normalized.split(separator: "-", maxSplits: 1).first.map(String.init) == "en"
    }

    static func preferredIdentifier(in candidates: [ButlerVoiceCandidate]) -> String? {
        candidates.filter(eligible).sorted {
            if $0.quality != $1.quality { return $0.quality.rawValue > $1.quality.rawValue }
            let a = namePriority($0.name)
            let b = namePriority($1.name)
            if a != b { return a < b }
            return $0.name.localizedCaseInsensitiveCompare($1.name) == .orderedAscending
        }.first?.identifier
    }

    static func shouldSuggestDownload(in candidates: [ButlerVoiceCandidate]) -> Bool {
        let eligible = candidates.filter(eligible)
        return eligible.contains { $0.quality == .standard }
            && !eligible.contains { $0.quality != .standard }
    }

    private static let installedCandidates: [ButlerVoiceCandidate] =
        AVSpeechSynthesisVoice.speechVoices().map { voice in
            let quality: ButlerVoiceQuality
            switch voice.quality {
            case .premium: quality = .premium
            case .enhanced: quality = .enhanced
            default: quality = .standard
            }
            return ButlerVoiceCandidate(
                identifier: voice.identifier, name: voice.name, language: voice.language,
                quality: quality, isMale: voice.gender == .male,
                isNovelty: voice.voiceTraits.contains(.isNoveltyVoice),
                isPersonal: voice.voiceTraits.contains(.isPersonalVoice)
            )
        }

    static func preferredVoice() -> AVSpeechSynthesisVoice? {
        guard let identifier = preferredIdentifier(in: installedCandidates) else { return nil }
        return AVSpeechSynthesisVoice(identifier: identifier)
    }

    static var shouldSuggestDownload: Bool {
        shouldSuggestDownload(in: installedCandidates)
    }
}

enum SpokenText {
    private static func replace(_ pattern: String, in text: String, with replacement: String = " ") -> String {
        text.replacingOccurrences(of: pattern, with: replacement, options: .regularExpression)
    }

    /// Strip a URL token but retain punctuation that belongs to the sentence.
    private static func removeURLs(_ text: String) -> String {
        let pattern = #"(?i)\b(?:(?:https?://|www\.)[^\s<>()]+|(?:[a-z0-9-]+\.)+(?:com|org|net|io|ai|dev|app|co|edu|gov|uk|us|info|biz|me|tech|xyz)(?:/[^\s<>()]*)?)"#
        guard let expression = try? NSRegularExpression(pattern: pattern) else { return text }
        let source = text as NSString
        var result = text
        let matches = expression.matches(in: text, range: NSRange(location: 0, length: source.length))
        for match in matches.reversed() {
            let token = source.substring(with: match.range)
            let punctuation = String(token.reversed().prefix { ".!?;:,".contains($0) })
            let url = String(token.dropLast(punctuation.count))
            let urlLength = (url as NSString).length
            guard urlLength > 0 else { continue }
            let range = NSRange(location: match.range.location, length: urlLength)
            result = (result as NSString).replacingCharacters(in: range, with: " ")
        }
        // A removed URL may follow punctuation used only to introduce it.
        return replace(#"[:;,]\s*([.!?])"#, in: result, with: "$1")
    }

    static let maxCharacters = 1_200
    private static let lengthNotice = " More details are on screen."

    private static func limitLength(_ text: String) -> String {
        guard text.count > maxCharacters else { return text }
        let contentLimit = maxCharacters - lengthNotice.count
        let prefix = String(text.prefix(contentLimit))
        let sentenceEnds = [". ", "? ", "! "]
            .compactMap { prefix.range(of: $0, options: .backwards)?.upperBound }
        let end = sentenceEnds.max() ?? prefix.lastIndex(of: " ") ?? prefix.endIndex
        let useful = String(prefix[..<end]).trimmingCharacters(in: .whitespacesAndNewlines)
        return useful + lengthNotice
    }

    static func clean(_ source: String) -> String {
        var inFence = false
        var lines: [String] = []
        let tripleTick = String(repeating: Character(UnicodeScalar(96)!), count: 3)
        for line in source.components(separatedBy: .newlines) {
            let trimmed = line.trimmingCharacters(in: .whitespaces)
            if trimmed.hasPrefix(tripleTick) {
                inFence.toggle()
                continue
            }
            if !inFence { lines.append(line) }
        }
        guard !inFence || !lines.isEmpty else { return "" }
        var text = lines.joined(separator: "\n")
        let tick = String(UnicodeScalar(96)!)
        text = replace(tick + "[^" + tick + "]*" + tick, in: text)
        text = replace(#"!?\[([^\]]*)\]\([^)]*\)"#, in: text, with: "$1")
        text = replace(#"\[([^\]]+)\]\[[^\]]*\]"#, in: text, with: "$1")
        text = replace(#"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"#, in: text)
        text = removeURLs(text)
        text = replace(#"<\s*>"#, in: text)
        text = replace(#"</?[A-Za-z][^>]*>"#, in: text)
        text = replace(#"(?i)\[(?:laughs?|chuckles?|sighs?|whispers?|pauses?|smiles?|gasps?|coughs?|clears? throat|door (?:opens?|closes?)|footsteps|knocking|phone rings|applause|music|sound effects?|speaking (?:softly|quietly|loudly)|voice (?:drops|rises|softens)|brief pause|long pause|silence|beat)\]"#, in: text)
        text = replace(#"(?i)\((?:laughs?|chuckles?|sighs?|whispers?|pauses?|smiles?|gasps?|coughs?|clears? throat|speaking (?:softly|quietly|loudly)|voice (?:drops|rises|softens)|brief pause|long pause)[^)]*\)"#, in: text)
        text = replace(#"(?i)\*(?:laughs?|chuckles?|sighs?|whispers?|pauses?|smiles?|gasps?|coughs?)[^*]*\*"#, in: text)
        text = replace(#"(?m)^[ \t]*#{1,6}[ \t]*"#, in: text)
        text = replace(#"(?m)^[ \t]*>[ \t]?"#, in: text)

        var spoken: [String] = []
        var bullets = 0
        var skipped = false
        for raw in text.components(separatedBy: .newlines) {
            var line = raw.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !line.isEmpty else { continue }
            if line.hasPrefix("|"), line.hasSuffix("|") {
                let cells = line.split(separator: "|").map { $0.trimmingCharacters(in: .whitespaces) }
                let values = cells.filter { !$0.isEmpty }
                if !values.isEmpty && values.allSatisfy({ $0.allSatisfy({ $0 == "-" || $0 == ":" }) }) { continue }
                bullets += 1
                if bullets > 3 {
                    skipped = true
                    continue
                }
                line = values.joined(separator: ", ")
            }
            if line.range(of: #"^\s*([-*+]|\d+[.)])\s+"#, options: .regularExpression) != nil {
                bullets += 1
                if bullets > 3 {
                    skipped = true
                    continue
                }
                line = replace(#"^\s*([-*+]|\d+[.)])\s+"#, in: line, with: "")
            }
            line = replace(#"[*_~]+"#, in: line, with: "")
            line = replace(#"\s+"#, in: line).trimmingCharacters(in: .whitespacesAndNewlines)
            if !line.isEmpty { spoken.append(line) }
        }
        text = spoken.joined(separator: " ")
        text = replace(#"([!?.,;:])[!?.,;:]+"#, in: text, with: "$1")
        text = replace(#"\s+([,.!?;:])"#, in: text, with: "$1")
        if skipped { text += " More details are on screen." }
        return limitLength(text.trimmingCharacters(in: .whitespacesAndNewlines))
    }
}
