import AVFoundation
import Foundation

/// Spoken replies: every `say` line is spoken as it arrives.
///
/// The default engine is the on-device voice (AVSpeechSynthesizer): no key,
/// no network. The optional cloud voice uses the OpenAI key the app already
/// keeps for the brain, streams PCM and starts playing on the first chunk.
/// It is off by default and falls back to the on-device voice without a key.
/// `stop()` silences either engine at once (talk shortcut, Esc).
public protocol SpeechEngine: AnyObject {
    var name: String { get }
    /// Queue one line; lines play in order.
    func speak(_ text: String)
    /// Stop now and drop everything queued.
    func stop()
}

/// What the user picked in Settings > Voice.
public struct SpeechSettings: Equatable, Sendable {
    public enum Engine: String, CaseIterable, Sendable {
        case system  // on-device, default
        case openai  // cloud, optional
    }

    /// Spoken replies are opt-in: off unless the user turned them on.
    public var enabled = false
    public var engine: Engine = .system
    /// On-device: an AVSpeechSynthesisVoice identifier (nil = the system
    /// voice for the user's language). Cloud: an OpenAI voice name.
    public var voice: String?
    /// Language code used by the app's existing voice-language setting; empty = detect.
    public var language: String = ""
    /// 0...1; default is just brisker than normal without sounding hurried.
    public var rate: Double = 0.54

    public init(enabled: Bool = false, engine: Engine = .system, voice: String? = nil, rate: Double = 0.54, language: String = "") {
        self.enabled = enabled
        self.engine = engine
        self.voice = voice
        self.rate = rate
        self.language = language
    }

    public static let defaultCloudVoice = "cedar"
    public static let cloudVoices = ["alloy", "ash", "ballad", "coral", "echo", "fable", "marin", "nova", "onyx", "sage", "shimmer", "verse", "cedar"]
}

public enum Speech {
    /// The engine for these settings, or nil when voice is off. The cloud
    /// voice needs an OpenAI key; without one the on-device voice speaks.
    public static func make(_ s: SpeechSettings, openAIKey: () -> String?) -> SpeechEngine? {
        guard s.enabled else { return nil }
        let local = SystemSpeech(voice: s.engine == .system ? s.voice : nil, language: s.language, rate: s.rate)
        if s.engine == .openai, let key = openAIKey()?.trimmingCharacters(in: .whitespacesAndNewlines), !key.isEmpty {
            let voice = s.voice.flatMap { SpeechSettings.cloudVoices.contains($0) ? $0 : nil } ?? SpeechSettings.defaultCloudVoice
            return OpenAISpeech(key: key, voice: voice, rate: s.rate,
                                instructions: OpenAISpeech.instructions(for: s.language), fallback: local)
        }
        return local
    }
}

// MARK: - On-device

public final class SystemSpeech: SpeechEngine {
    public let name = "system"
    public static var shouldSuggestBritishVoiceDownload: Bool { BritishButlerVoice.shouldSuggestDownload }
    public static func usesBritishButler(for language: String) -> Bool {
        BritishButlerVoice.shouldUseBritishButler(for: language)
    }
    let synth = AVSpeechSynthesizer()
    let voice: AVSpeechSynthesisVoice?
    let rate: Float

    public init(voice: String? = nil, language: String = "", rate: Double = 0.54) {
        let languageVoice = language.isEmpty ? nil : AVSpeechSynthesisVoice(language: language)
        self.voice = voice.flatMap { AVSpeechSynthesisVoice(identifier: $0) }
            ?? (BritishButlerVoice.shouldUseBritishButler(for: language) ? BritishButlerVoice.preferredVoice() : languageVoice)
        // AVSpeechUtterance's own scale: 0...1, default 0.5.
        let lo = Double(AVSpeechUtteranceMinimumSpeechRate), hi = Double(AVSpeechUtteranceMaximumSpeechRate)
        self.rate = Float(lo + (hi - lo) * SpeechRate.normalized(rate))
    }

    /// The utterance `speak` plays for a line; nil for a blank one.
    public func utterance(_ text: String) -> AVSpeechUtterance? {
        let t = SpokenText.clean(text)
        guard !t.isEmpty else { return nil }
        let u = AVSpeechUtterance(string: t)
        u.voice = voice
        u.rate = rate
        u.preUtteranceDelay = 0
        u.postUtteranceDelay = SpeechCadence.pauseAfter(t)
        return u
    }

    public func speak(_ text: String) {
        guard let u = utterance(text) else { return }
        synth.speak(u)  // queued after anything still speaking
    }

    public func stop() { synth.stopSpeaking(at: .immediate) }

    /// Cache the picker labels: Settings can refresh its body frequently, but
    /// macOS voice enumeration is not needed on every redraw.
    private static let installedVoiceOptions: [(id: String, name: String)] =
        AVSpeechSynthesisVoice.speechVoices()
            .sorted { ($0.language, $0.name) < ($1.language, $1.name) }
            .map { ($0.identifier, "\($0.name) (\($0.language))") }

    /// Installed voices for the Settings picker: (identifier, "Name (language)").
    public static var voices: [(id: String, name: String)] { installedVoiceOptions }
}

// MARK: - Cloud (OpenAI), streamed

/// Where streamed PCM16 24 kHz mono audio goes. `VoicePlayer` plays it.
public protocol PCMSink: AnyObject {
    func play(_ pcm: Data)
    func flush()
}

extension VoicePlayer: PCMSink {}

public final class OpenAISpeech: SpeechEngine {
    public let name = "openai"
    public static let endpoint = URL(string: "https://api.openai.com/v1/audio/speech")!
    public static let model = "gpt-4o-mini-tts"
    /// Supported by gpt-4o-mini-tts; legacy tts-1 models ignore this field.
    public static let britishInstructions = """
        Speak as a real, warm, articulate British English man, with the understated manner of a good butler rather than a theatrical character. Use a natural contemporary British accent, a relaxed mid-low register, conversational rhythm and gently varied intonation. Let clauses breathe: use light pauses at commas and natural pauses at sentence endings. Place subtle emphasis on meaningful words, but never sound like an announcer, a customer-service recording or an exaggerated RP performance. Keep acknowledgements relaxed and concise, not clipped or over-polished. Let dry wit remain understated and only use it where the supplied wording already invites it. For serious topics, be calm, direct and reassuring. Read only the supplied text in English; never add, remove, paraphrase, translate or narrate instructions.
        """
    public static let multilingualInstructions = """
        Read the supplied text in its original language with a warm, natural, conversational voice. Use connected phrasing, gently varied intonation and a steady, relaxed pace. Preserve that language's natural rhythm and pronunciation; do not impose a British or English accent. Read only the supplied text; never add, remove, paraphrase or translate words.
        """

    public static func instructions(for language: String) -> String {
        BritishButlerVoice.shouldUseBritishButler(for: language) ? britishInstructions : multilingualInstructions
    }
    /// 100 ms of PCM16 at 24 kHz: the first chunk played, and each after it.
    static let chunkBytes = 4_800

    /// Bytes of the response body as they arrive; throws on a non-2xx status.
    public typealias Fetch = (URLRequest) -> AsyncThrowingStream<Data, Error>

    let key: String
    let voice: String
    let speed: Double
    let requestInstructions: String
    let sink: PCMSink
    let fetch: Fetch
    let fallback: SpeechEngine?
    /// Plain-words errors (never the key), for the client log.
    public var onError: ((String) -> Void)?

    private let lock = NSLock()
    /// Held while a chunk goes to the sink and while `stop` flushes it, so a
    /// stopped line cannot play after the flush. Taken before `lock`; separate
    /// from it so `speak` never waits for the audio engine to start.
    private let output = NSLock()
    private var queue: [String] = []
    private var worker: Task<Void, Never>?
    private var generation = 0

    public init(key: String, voice: String = SpeechSettings.defaultCloudVoice, rate: Double = 0.54,
                instructions: String = OpenAISpeech.britishInstructions, sink: PCMSink = VoicePlayer(),
                fallback: SpeechEngine? = nil, fetch: @escaping Fetch = OpenAISpeech.urlSessionFetch) {
        self.key = key
        self.voice = voice
        self.requestInstructions = instructions
        // 0.5 -> 1x; 0 -> 0.5x; 1 -> 2x (the API takes 0.25...4).
        self.speed = SpeechRate.cloudSpeed(rate)
        self.sink = sink
        self.fallback = fallback
        self.fetch = fetch
    }

    public func request(for text: String) -> URLRequest {
        request(forCleanedText: SpokenText.clean(text))
    }

    /// The queued path has already passed through SpokenText.clean in speak().
    /// Avoid running the Markdown and URL filters a second time.
    private func request(forCleanedText text: String) -> URLRequest {
        var r = URLRequest(url: Self.endpoint)
        r.httpMethod = "POST"
        r.timeoutInterval = 20
        r.setValue("Bearer \(key)", forHTTPHeaderField: "Authorization")
        r.setValue("application/json", forHTTPHeaderField: "Content-Type")
        let body: [String: Any] = ["model": Self.model, "input": text, "voice": voice,
                                   "response_format": "pcm", "speed": (speed * 100).rounded() / 100,
                                   "instructions": requestInstructions]
        r.httpBody = try? JSONSerialization.data(withJSONObject: body, options: [.sortedKeys])
        return r
    }

    public func speak(_ text: String) {
        let t = SpokenText.clean(text)
        guard !t.isEmpty else { return }
        lock.lock()
        queue.append(String(t.prefix(4_000)))
        let start = worker == nil
        let gen = generation
        if start { worker = Task { [weak self] in await self?.drain(gen) } }
        lock.unlock()
    }

    public func stop() {
        // End the line first, then wait for a chunk already in the sink. A
        // worker that let go of `output` can take it again before this thread
        // (NSLock is not fair), so ending the line only once `output` is held
        // let one more of its chunks play.
        lock.lock()
        generation += 1
        queue.removeAll()
        worker?.cancel()
        worker = nil
        lock.unlock()
        output.lock()
        sink.flush()
        output.unlock()
        fallback?.stop()
    }

    /// Queue local fallback only while this cloud line is still current.
    /// Holding the generation lock closes the race where Stop lands between
    /// an async response and the fallback's speak() call.
    private func fallbackIfCurrent(_ text: String, _ gen: Int) {
        lock.lock()
        defer { lock.unlock() }
        guard gen == generation, !Task.isCancelled else { return }
        fallback?.speak(text)
    }

    /// Hands a chunk to the sink unless its line was stopped.
    private func play(_ pcm: Data, _ gen: Int) -> Bool {
        output.lock()
        defer { output.unlock() }
        guard current(gen) else { return false }
        sink.play(pcm)
        return true
    }

    func next(_ gen: Int) -> String? {
        lock.lock()
        defer { lock.unlock() }
        guard gen == generation, !queue.isEmpty else {
            if gen == generation { worker = nil }
            return nil
        }
        return queue.removeFirst()
    }

    func current(_ gen: Int) -> Bool {
        lock.lock()
        defer { lock.unlock() }
        return gen == generation && !Task.isCancelled
    }

    /// One line at a time; each line's audio is scheduled while it streams,
    /// so the player starts on the first chunk and lines stay in order.
    func drain(_ gen: Int) async {
        var useLocalFallback = false
        while let text = next(gen) {
            if useLocalFallback {
                fallbackIfCurrent(text, gen)
                continue
            }
            var pending = Data()
            var played = false
            do {
                for try await bytes in fetch(request(forCleanedText: text)) {
                    guard current(gen) else { return }
                    pending.append(bytes)
                    while pending.count >= Self.chunkBytes {
                        guard play(pending.prefix(Self.chunkBytes), gen) else { return }
                        pending.removeFirst(Self.chunkBytes)
                        played = true
                    }
                }
                guard current(gen) else { return }
                let even = pending.count - pending.count % 2
                if even > 0 {
                    guard play(pending.prefix(even), gen) else { return }
                    played = true
                }
                // A successful HTTP response can still contain no usable PCM.
                // Do not leave the user with silence: use the free local voice.
                if !played {
                    if fallback != nil {
                        onError?("cloud voice returned no audio; using the on-device voice")
                        fallbackIfCurrent(text, gen)
                        useLocalFallback = true
                    } else {
                        onError?("cloud voice returned no audio")
                    }
                }
            } catch {
                guard current(gen) else { return }
                onError?("cloud voice failed: \(Self.describe(error)); using the on-device voice")
                if !played, fallback != nil {
                    fallbackIfCurrent(text, gen)
                    useLocalFallback = true
                }
            }
        }
    }

    public enum FetchError: Error, Equatable { case status(Int) }

    static func describe(_ error: Error) -> String {
        if case FetchError.status(let code) = error { return "HTTP \(code)" }
        return (error as? URLError).map { "network error \($0.code.rawValue)" } ?? "error"
    }

    /// URLSession streaming: yields the body in pieces as they arrive.
    public static func urlSessionFetch(_ request: URLRequest) -> AsyncThrowingStream<Data, Error> {
        AsyncThrowingStream { continuation in
            let task = Task {
                do {
                    let (bytes, response) = try await URLSession.shared.bytes(for: request)
                    if let http = response as? HTTPURLResponse, !(200..<300).contains(http.statusCode) {
                        throw FetchError.status(http.statusCode)
                    }
                    var buf = Data()
                    buf.reserveCapacity(chunkBytes)
                    for try await b in bytes {
                        buf.append(b)
                        if buf.count >= chunkBytes {
                            continuation.yield(buf)
                            buf = Data()
                            buf.reserveCapacity(chunkBytes)
                        }
                    }
                    if !buf.isEmpty { continuation.yield(buf) }
                    continuation.finish()
                } catch {
                    continuation.finish(throwing: error)
                }
            }
            continuation.onTermination = { _ in task.cancel() }
        }
    }
}
