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

## Gunter drive scene

Gunter the penguin from Adventure Time drives a toy kart through a department store. Ask for it on demand:

- "Gunter driving through a department store"
- "Gunter driving"
- "hologram of a penguin driving a kart"
- "show me gunter"
- "wenk"

It shows a Gunter drive blueprint: a toy kart with spinning wheels, Gunter the penguin with a black body and black wings, a flat white belly, big dark eyes, a pointed yellow beak and yellow feet with three toes, store shelves on both sides and an escape lane. The ready phase plays a local animation: shelves slide past, the kart bobs and weaves, the wheels spin and speed lines streak behind it. Reduce Motion shows a still frame. The scene uses only local shapes. It does not download the video and does not need the network.

## Behavior and safety

- The panel is click-through and never becomes key. It is hidden from screen capture.
- It closes by itself after the build timeline.
- Esc twice closes it. The first Esc does not close it. Stop also closes it.
- Reduce Motion shows the finished blueprint for a short time with no animation.
- The hologram only observes local session events. It never sends a command and never changes the safety gate, confirmations or confirmation flows.
- The existing launch badge hologram stays unchanged. The companion orb overlay now draws Gunter the penguin.

## Files

- `app/Sources/FreefallClient/UI/HoloBlueprint.swift`: blueprint model and intent.
- `app/Sources/FreefallClient/UI/HoloEngine.swift`: shape engine and archetypes.
- `app/Sources/FreefallClient/UI/HoloEngineActions.swift`: folder, file and window builders and activity mapper.
- `app/Sources/FreefallClient/UI/HoloGunter.swift`: Gunter drive builder.
- `app/Sources/FreefallClient/UI/HoloEngineFurniture.swift`, `HoloEngineRooms.swift`, `HoloEngineFigures.swift`: part builders.
- `app/Sources/FreefallClient/UI/HoloBlueprintView.swift`, `HoloHud.swift`, `HoloTimeline.swift`: animation and HUD.
- `app/Sources/FreefallClient/UI/HoloGunterDriveView.swift`: animated Gunter drive canvas.
- `app/Sources/FreefallClient/UI/BuddyViews.swift`: Gunter companion orb.
- `app/Sources/FreefallClient/UI/HoloController.swift`: full-screen panel controller and activity state.
- `app/Sources/FreefallClient/ClientSession.swift`: local session hooks.
- `app/Tests/FreefallClientTests/HoloBlueprintTests.swift`, `HoloActivityTests.swift`, `HoloGunterTests.swift`: Swift tests.
- `tests/test_jarvis_hologram.py`, `tests/test_jarvis_hologram_activity.py`, `tests/test_jarvis_gunter.py`: static checks.

## Gunter drive upgrades

The Gunter drive scene shows more parts and more motion:

- New blueprint parts: hanging aisle signs, ceiling strip lights, shelf product boxes with price tags, spilled goods and exhaust rings. The kart has a spoiler, headlights and a bumper.
- The canvas draws scrolling aisle signs (TOYS, SPORT, HOME, PETS), scrolling product boxes with blinking tags, Gunter with flapping wings and a moving beak, exhaust puffs, a floor glow, a speed gauge and full speed streaks.
- New trigger words: chase, flee, zoom, weave, dash, shopping cart, getaway and runaway. "wenk" alone opens the scene.
- Reduce Motion still shows a still frame with no scrolling, no streaks and no flicker.
- Everything stays offline, free and local. No network, no api keys and no cost.

## Gunter companion orb

The companion orb is Gunter the penguin from Adventure Time. It keeps the same 28 pt box, tip hotspot, listening rings, done burst and speech bubble. The orb draws Gunter with a black back and black wings, a flat white belly, a pointed yellow beak, yellow feet with three toes and big dark eyes. The state glyph sits on the white belly. Reduce Motion keeps the orb still. The orb is local SwiftUI geometry. It works offline, is free and needs no api keys and no cost.

## Gunter badge

A small Gunter badge sits in the HUD corner of every hologram. It reacts to the state of the build: it shows ON TASK with wide eyes and tiny sparks while the hologram scans or assembles, and it shows IDLE with a slow blink when the blueprint is ready. Reduce Motion shows a still badge with no bounce and no blink. The badge is local SwiftUI geometry. It stays offline, needs no api keys and has no cost.
