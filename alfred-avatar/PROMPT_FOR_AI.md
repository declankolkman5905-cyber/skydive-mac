# Task for the AI: add "Alfred", a side companion, to skydive-mac

You are working on https://github.com/declankolkman5905-cyber/skydive-mac (a fork of Freefall). It is a macOS 14+ menu-bar voice-and-screen agent: the Swift app is in `app/` (Swift Package, builds with Command Line Tools) and the Python brain is in `src/freefall`. Work in the Swift app only. Do not touch the Python brain, protocol, safety gate or the existing companion orb.

## Goal
Add a small butler face, "Alfred", pinned to the side edge of the main screen. He is always visible on that side. When the user asks anything and an answer arrives, he visibly responds: he switches to his talking face, bobs slightly, and shows the answer text in a small card beside him. Every few minutes (default 4, configurable 1–10) while idle, he sips his tea once: the sip image comes up for about 2.5 seconds with a tiny sway, then he returns to idle. Everything is local: no paid service, key, network call or new dependency.

## Art (already made; do not redraw)
The icons are in this repo at `alfred-avatar/`. Open and look at them before you build the view.

![Alfred idle](alfred-idle.png) ![Alfred talking](alfred-talk.png) ![Alfred sipping tea](alfred-sip.png)

- `alfred-avatar/alfred-idle.png` — 448×448 PNG, transparent corners, round badge with dark and gold rim.
- `alfred-avatar/alfred-talk.png` — the talking face (mouth open, with a "…" bubble).
- `alfred-avatar/alfred-sip.png` — the tea-sip face (teacup at his lips, small gold glint).

The round badge shows at 104 pt in the app; the 448 px icons give smooth edges at Retina size. These three PNGs are all the app needs. Copy them into `app/Resources/Alfred/` and update `app/scripts/bundle.sh` (`make_app`, the Freefall branch) so `make app` copies them into `Freefall.app/Contents/Resources/Alfred/`. Load them from `Bundle.main.url(forResource: "alfred-idle", withExtension: "png", subdirectory: "Alfred")`. If an image is missing, show a plain rounded fallback and never crash.

## Read these files first
- `app/Sources/FreefallClient/UI/Overlay.swift` — `OverlayPanel` (borderless nonactivating `NSPanel`, `sharingType = .none`, click-through), `OverlayRootView`, `OverlayController` (60 Hz timer, panels per screen, `Theme.Motion.reduce`).
- `app/Sources/FreefallClient/UI/BuddyModel.swift` — `BuddyState`, `bubble`, `say`, `transcript`, `requestConfirm`, `confirm`, `mode`.
- `app/Sources/FreefallApp/AppState.swift` — `let overlay = OverlayController()`, `showAnswer(_:)`, `notify(_:state:)`, answers and session events.
- `app/Sources/FreefallApp/SettingsView.swift` — panes; General has `Toggle("Show the buddy", isOn: $state.showBuddy)`.
- `app/Sources/FreefallCore/Companion.swift` — `CompanionSettings` (Codable, `CodingKeys`, custom decoder with defaults, saved in UserDefaults).
- `app/scripts/bundle.sh`, `app/scripts/test.sh`, `app/Package.swift`.
- Existing tests under `app/Tests/FreefallClientTests/` (for example `PilotRingTests.swift`, `ModeSkinTests.swift`) to copy the test style.

## What to build
1. `app/Sources/FreefallClient/UI/AlfredModel.swift` — pure state machine (`ObservableObject`): states `.idle`, `.talking`, `.sipping`; `answerText: String?`; `speak(_ text: String)`; `requestSip()`; `tick(now:)`. Use an injectable clock/scheduler so tests need no real timers. Defaults: sip interval 240 s, talk time `max(1.2, min(8.0, 0.8 + 0.045 * characters))` s, answer card stays `max(3.0, min(10.0, 1.0 + 0.05 * characters))` s. A new `speak` switches to `.talking`, sets `answerText`, and resets the sip countdown. A sip starts only when state is `.idle`, no answer card is showing, `overlay.model.confirm == nil`, and the app is not listening or live. Sip lasts about 2.4 s, then returns to `.idle`. `speak` while sipping cancels the sip and talks at once.
2. `app/Sources/FreefallClient/UI/AlfredView.swift` — SwiftUI view: shows the state PNG; gentle vertical bob (1–2 pt) in idle/talk, tiny sway in sip; answer card beside the face (wraps, max width about 260 pt, max 6 lines, cream fill and dark outline to match the badge, hidden when `answerText == nil`). Use `Theme` colors and fonts. When `Theme.Motion.reduce` is true, keep the states and card but drop the bob/sway. SwiftUI views here use `@ViewState`, not `@State` (repo lint rejects `@State` in `app/Sources` and `app/Tests`).
3. `app/Sources/FreefallClient/UI/AlfredController.swift` — an `AlfredPanel: NSPanel` plus a controller. Panel: borderless, `nonactivatingPanel`, `isOpaque = false`, `backgroundColor = .clear`, `hasShadow = false`, `ignoresMouseEvents = true`, `canBecomeKey = false`, `level = .floating`, `collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]`, `sharingType = .none`. Pin the 104 pt badge to the right edge of the main screen's `visibleFrame` (use `NSScreen.main`, fall back to `NSScreen.screens.first`), vertically about 62% down, inside the frame. The answer card opens inward (to the left when on the right edge). Size the panel for the card (about 104 pt idle, about 420 × 180 pt while a card shows) or use a fixed panel that is click-through; it must never block clicks or take focus. Reposition on `NSApplication.didChangeScreenParametersNotification` and on settings changes. Use a timer (10–30 Hz) that calls `model.tick`.
4. Hook it into `AppState`: create one `AlfredController`, call `show()` at startup and `hide()` where the overlay hides. Add `alfredEnabled` (default true) and wire the Settings toggle. Call `alfred.speak(text)` whenever an answer text arrives through `showAnswer(_:)` and `notify(_:state:)`; also call it when `overlay.model.bubble` gets `.say` or `.transcript` text if that is easy to observe. Keep the mapping in one small function with a comment. Show idle otherwise. While the brain is `.thinking`/`.working`, keeping idle is fine.
5. Settings (`SettingsView.swift`, General pane, next to "Show the buddy"): "Show Alfred" toggle, "Side" picker (Right / Left), "Sip tea every" picker (1, 2, 3, 4, 5, 10 minutes; default 4), and a "Preview sip" button. Add `alfredEnabled = true`, `alfredSide = "right"`, `alfredSipMinutes = 4` to `CompanionSettings`, update `CodingKeys` and `init(from:)` with `decodeIfPresent` defaults so old saved settings still load. Save through the existing `companion` binding/save flow.
6. Tests (`app/Tests/FreefallClientTests/AlfredModelTests.swift`, matching the framework used by neighbor tests): idle → speak → talking with text → idle after talk time; answer card clears at its timeout; no sip before interval; sip at interval when idle; no sip while talking or while `confirm != nil`; a new talk resets the timer; speak during sip talks at once; settings round-trip and old JSON without alfred keys loads defaults; frame math for right/left edge on small and large screens.

## Checks and rules
- Run `cd app && ./scripts/test.sh --filter Alfred` first, then the full Swift tests for the files you changed, `swift build --package-path app`, and `make app` if this Mac has the toolchain.
- macOS CI runners may be unavailable. Say exactly what you ran and what you could not check (for example, no visual check on a real screen). Do not claim it looks right or works on a Mac unless you saw it.
- Keep it small and in project style. No new libraries. Do not change the existing buddy, overlay behavior, confirmations, Esc-twice stop, or the Python brain. All art is local; no telemetry.
