# JARVIS Builder Hologram

The builder hologram is a full-screen, Iron Man-style blueprint view. It opens
on the Mac screen when you ask the assistant to build or design something.

## Trigger

The hologram opens when a request has a build/design verb and an object.
Examples:

- "Build me a shoe desk"
- "Design an iron man suit"
- "Design a workshop room with a desk, shelf and window"
- "Blueprint for a drone"
- "Draw a hologram of a phone stand"

Typed text, push-to-talk (on-device speech) and Live user transcripts all
trigger it. Replayed history does not trigger it.

## Offline blueprint from your description

The blueprint is generated on this Mac by `HoloEngine`:

- `HoloIntent` finds the verb, object, size words and dimensions.
- `HoloEngine` picks an archetype (desk, shelf, chair, cabinet, bed, room,
suit, robot, drone, lamp, stand, case/box, or a generic concept object).
- Builders in `HoloEngineFurniture.swift`, `HoloEngineRooms.swift` and
`HoloEngineFigures.swift` generate 3D wireframe parts, features and callouts.
- The result is deterministic for the same text. No model, no network, no API
keys and no cost.

Dimensions use centimeters internally. These forms are parsed:

- `140 x 70 x 75 cm`, `80 × 30 × 180 cm`, `2 ft wide, 30 cm deep, 1 m tall`
- Size words: small/compact/mini/tiny, large/big/huge, wide/narrow/slim,
deep/shallow/thin, tall/low/short.

Feature words in the description add parts: shoe/shoes/sneaker, drawers, LED
strip, standing/adjustable, glass, wheels/casters, pegboard, armrest/office,
window, door, light, shelves, dividers, speaker, handle, vents, phone, etc.

## Phases

`HoloTimeline` drives one 23.5 second sequence:

| Phase | Duration | What shows |
| --- | --- | --- |
| Link | 0.7 s | Grid and HUD fade in |
| Scan | 3.1 s | Scan bar sweeps the ghost wireframe; spec text types out |
| Assemble | 1.5 s | Parts draw in order |
| Ready | 17.0 s | Slow orbit, callouts and feature chips |
| Release | 1.2 s | Fade out |

With Reduce Motion on, the view holds a static ready frame with no sweep,
no orbit and no callouts moving. The panel closes after about 8.6 seconds.

## View and panel

- `HoloBlueprintView.swift`: SwiftUI `TimelineView` + `Canvas` wireframe,
  landing rings, scan bar and callouts.
- `HoloHud.swift`: title, dimensions, phase chip, progress rail, typed spec,
  feature chips and dismiss hints.
- `HoloController.swift`: a borderless, non-activating, click-through
  `NSPanel` at screen-saver level minus one, on the screen with the pointer.
  It never becomes key or main, never captures the mouse, does not activate
  the app and is hidden from screen capture (`sharingType = .none`).

## Dismiss

- Press Esc twice within 1.5 seconds (global and local key monitors).
- Use the existing Stop control, or let the app's Esc-twice stop path run:
  `ClientSession.halt(nack: .escape)` calls `HoloController.shared.dismiss()`.
- Wait for the automatic close at the end of the timeline.

A new design request replaces the current hologram.

## Safety and existing behaviour

- The hologram adds no network calls, no telemetry, no API keys and no new
dependencies.
- The confirmation flow, safety gate, companion orb/overlay, Esc-twice stop
  semantics and the existing launch badge hologram are unchanged.
- The global Esc monitor may need Input Monitoring or Accessibility
  permission to see Esc in other apps. The Stop control and the local Esc
  monitor always work while the app is active.
- Panel mouse events are ignored, so the desktop stays usable while the
  hologram is on screen.

## MCP servers

No MCP servers are required for this feature. The blueprint generator is
local. MCP servers can be added later if you want external tools or data.

## Files

- `app/Sources/FreefallClient/UI/HoloBlueprint.swift`
- `app/Sources/FreefallClient/UI/HoloEngine.swift`
- `app/Sources/FreefallClient/UI/HoloEngineFurniture.swift`
- `app/Sources/FreefallClient/UI/HoloEngineRooms.swift`
- `app/Sources/FreefallClient/UI/HoloEngineFigures.swift`
- `app/Sources/FreefallClient/UI/HoloTimeline.swift`
- `app/Sources/FreefallClient/UI/HoloBlueprintView.swift`
- `app/Sources/FreefallClient/UI/HoloHud.swift`
- `app/Sources/FreefallClient/UI/HoloController.swift`
- `app/Sources/FreefallClient/ClientSession.swift` (hooks)
- `app/Tests/FreefallClientTests/HoloBlueprintTests.swift`
- `tests/test_jarvis_hologram.py`

## Tests

- Swift tests: `HoloBlueprintTests.swift` covers intent, dimensions, seeds,
  archetypes, features, bounds, determinism, shape edge counts, timeline
  phases, Reduce Motion, typing and projection.
- Static Python test: `tests/test_jarvis_hologram.py` checks files, offline
  rules, hooks, panel settings and docs.
