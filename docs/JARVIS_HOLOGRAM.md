# JARVIS hologram

The JARVIS hologram is a full-screen, free Iron Man-style builder view. It runs fully offline on this Mac. It uses no network, no api keys and no cost. It has no telemetry and no mcp servers. All shapes come from local Swift geometry.

## On demand

The hologram comes up whenever you ask for it, on demand:

- Say or type "hologram" or "blueprint" to open it, for example "hologram of a new company".
- Say "show me ..." or "visualize ..." with any subject: "show me the weather", "visualize a new folder on my desktop".
- Build or design asks work as before: "design a desk", "build me an iron man suit".
- Ask "what are you doing?" or "show activity" to see the current activity.

It opens a blueprint for the subject. A folder, a file, a window, an app, a browser or any other subject gets a title and a 3D shape.

## Activity hologram

The hologram also shows what the app and the brain are doing. It reads local session events:

- Command lines from the brain ("press cmd+shift+n", "type ...", "open ...").
- Label details, spoken lines and live transcript lines.
- Task titles from the task list.

A new folder request or a new folder shortcut shows a folder blueprint. A file or a screenshot shows a file blueprint. An open or launch line shows an app window blueprint. Any other meaningful activity shows a blueprint titled by its main word. Empty or chat-only lines are ignored. A repeated activity does not restart the hologram.

The animation builds the shape part by part with a HUD, callouts and features. The HUD shows the title, kind, summary, dimensions and features along with the core principles: Skydiving and Freefall. The message stays simple: Build it. Test it. Freefall.

## Gremlin drive scene

A reel of Gizmo driving through a department store inspired a built-in scene. Ask for it on demand:

- "Gremlin driving through a department store"
- "Gizmo driving"
- "hologram of a gremlin driving a kart"
- "show me gizmo"

It shows a Gremlin drive blueprint: a toy kart with spinning wheels, Gizmo with big ears, store shelves on both sides and an escape lane. The ready phase plays a local animation: shelves slide past, the car bobs and weaves, the wheels spin and speed lines streak behind it. Reduce Motion shows a still frame. The scene uses only local shapes. It does not download the video and does not need the network.

## Behavior and safety

- The panel is click-through and never becomes key. It is hidden from screen capture.
- It closes by itself after the build timeline.
- Esc twice closes it. The first Esc does not close it. Stop also closes it.
- Reduce Motion shows the finished blueprint for a short time with no animation.
- The hologram only observes local session events. It never sends a command and never changes the safety gate, confirmations or confirmation flows.
- The existing launch badge hologram and the companion orb overlay are unchanged.

## Files

- `app/Sources/FreefallClient/UI/HoloBlueprint.swift`: blueprint model and intent.
- `app/Sources/FreefallClient/UI/HoloEngine.swift`: shape engine and archetypes.
- `app/Sources/FreefallClient/UI/HoloEngineActions.swift`: folder, file and window builders and activity mapper.
- `app/Sources/FreefallClient/UI/HoloGremlin.swift`: gremlin drive builder.
- `app/Sources/FreefallClient/UI/HoloEngineFurniture.swift`, `HoloEngineRooms.swift`, `HoloEngineFigures.swift`: part builders.
- `app/Sources/FreefallClient/UI/HoloBlueprintView.swift`, `HoloHud.swift`, `HoloTimeline.swift`: animation and HUD.
- `app/Sources/FreefallClient/UI/HoloGremlinDriveView.swift`: animated gremlin drive canvas.
- `app/Sources/FreefallClient/UI/HoloController.swift`: full-screen panel controller and activity state.
- `app/Sources/FreefallClient/ClientSession.swift`: local session hooks.
- `app/Tests/FreefallClientTests/HoloBlueprintTests.swift`, `HoloActivityTests.swift`, `HoloGremlinTests.swift`: Swift tests.
- `tests/test_jarvis_hologram.py`, `tests/test_jarvis_hologram_activity.py`, `tests/test_jarvis_gremlin.py`: static checks.

## Gremlin drive upgrades

The gremlin drive scene now shows more parts and more motion:

- New blueprint parts: hanging aisle signs, ceiling strip lights, shelf product boxes with price tags, spilled goods and exhaust cones. The kart has a spoiler, headlights and a bumper.
- The canvas draws scrolling aisle signs (TOYS, SPORT, HOME, PETS), scrolling product boxes with blinking tags, Gizmo with flapping ears and a moving mouth, exhaust puffs, a floor glow, a speed gauge and full speed streaks.
- New trigger words: chase, flee, zoom, weave, dash, shopping cart, getaway and runaway. "mogwai" alone opens the scene.
- Reduce Motion still shows a still frame with no scrolling, no streaks and no flicker.
- Everything stays offline, free and local. No network, no api keys and no cost.

## Mini Gremlin badge

A small gremlin badge sits in the HUD corner of every hologram. It reacts to the state of the build: it shows ON TASK with perked ears, open eyes and tiny sparks while the hologram scans or assembles, and it shows IDLE with resting ears and a slow blink when the blueprint is ready. Reduce Motion shows a still badge with no bounce and no blink. The badge is local SwiftUI geometry. It stays offline, needs no api keys and has no cost.
