# Part 2C: Computer intelligence (principles 71-80)

Stage 3 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 71. Advanced screen perception

- **Feature:** A screen capture pipeline takes frames for one or more displays at the right scale, detects real changes and passes the result to the scene reader. Capture stays local.
- **Acceptance criteria:**
  - [ ] Fixture screenshots produce the expected text and regions.
  - [ ] Change detection fires only when the screen really changed.
  - [ ] A missing permission gives a clear error.
  - [ ] A typical capture and change check finishes in under 500 ms on the test Mac.
- **Dependencies:** 74, 80
- **Tests:** `tests/test_jarvis_screen.py` with fixture frames, no-change and permission cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 72. Accessibility integration

- **Feature:** A macOS Accessibility wrapper reads roles, titles, values, actions and focus, and can press or set a control. It uses public APIs only.
- **Acceptance criteria:**
  - [ ] A fixture app returns its control tree.
  - [ ] Press and set actions work through Accessibility when available.
  - [ ] Missing permission shows a guided setup step.
  - [ ] Tests use a fake Accessibility source, with no private API use.
- **Dependencies:** 75
- **Tests:** `tests/test_jarvis_accessibility.py` with the fixture tree and action cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M

## 73. Semantic targeting

- **Feature:** The target finder resolves a described control such as the Send button by role, label, nearby text and state. Accessibility comes first and vision is the fallback.
- **Acceptance criteria:**
  - [ ] A named control is found after the window moves or resizes.
  - [ ] Two equally good matches ask the user to choose.
  - [ ] A missing target returns a clear not-found result.
  - [ ] Label synonyms pass fixture tests.
- **Dependencies:** 72, 74
- **Tests:** `tests/test_jarvis_targeting.py` with moved-window, ambiguous, missing and synonym cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 74. Spatial awareness

- **Feature:** Coordinate helpers convert between screenshot pixels, Accessibility points, screen scale and display layout on one or more screens.
- **Acceptance criteria:**
  - [ ] Conversions are exact on 1x and 2x fixtures.
  - [ ] Window moves update control bounds.
  - [ ] Off-screen and negative coordinates are handled safely.
  - [ ] Transform tests cover two displays.
- **Dependencies:** 75
- **Tests:** `tests/test_jarvis_spatial.py` with 1x, 2x, move and two-display fixtures.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** S

## 75. Application identification

- **Feature:** The app identity layer maps the front process to bundle identifier, name, version, windows and active document, and tracks app switches.
- **Acceptance criteria:**
  - [ ] A fixture app is recognized with its bundle identifier.
  - [ ] Its window list matches the fixture.
  - [ ] An app switch emits one event.
  - [ ] An unknown process gets a safe fallback label.
- **Dependencies:** None
- **Tests:** `tests/test_jarvis_apps.py` with fixture identity, window and switch cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** S

## 76. Multi-application orchestration

- **Feature:** The orchestration engine runs plan steps across several apps, with a target app and window per step, data handoff and waits for conditions.
- **Acceptance criteria:**
  - [ ] A two-app fixture workflow passes.
  - [ ] Conditional waits time out safely.
  - [ ] Step state survives between steps.
  - [ ] A quit app fails safely, and the log shows the app for each step.
- **Dependencies:** 59, 81, 82
- **Tests:** `tests/test_jarvis_orchestration.py` with two-app, timeout, quit and state cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 77. Browser intelligence

- **Feature:** The browser reader understands page structure: text, links, buttons and forms by meaning. Login and payment pages are marked sensitive and handled with extra care.
- **Acceptance criteria:**
  - [ ] A local fixture page returns its title, text, links and controls.
  - [ ] Login and payment pages are flagged before any action.
  - [ ] Navigation events update the current page state.
  - [ ] The reader never reads stored passwords.
- **Dependencies:** 72, 73, 91
- **Tests:** `tests/test_jarvis_browser.py` with fixture pages, sensitive-page and navigation cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 78. File intelligence

- **Feature:** A local index of allowed folders supports search by name, content and type and extracts text from common documents. Indexing is opt-in.
- **Acceptance criteria:**
  - [ ] Text is extracted from the fixture PDF, text, Markdown and Word files.
  - [ ] Results show path, type and snippet.
  - [ ] Excluded folders are never indexed.
  - [ ] The index can be rebuilt, and an unsupported type gives a clear note.
- **Dependencies:** 62, 63
- **Tests:** `tests/test_jarvis_file_intel.py` with document fixtures, exclusions and rebuild cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 79. System diagnostics

- **Feature:** Local checks cover permissions, audio, screen capture, automation, models, disk and ports, with plain fixes. The app screen reuses the same checks as the doctor command.
- **Acceptance criteria:**
  - [ ] Each check returns ok, missing or warn with a fix.
  - [ ] The app screen shows the same result as the doctor output.
  - [ ] No secret appears in a report.
  - [ ] Simulated failures produce the correct status.
- **Dependencies:** 29, 51
- **Tests:** `tests/test_jarvis_diagnostics.py` and a view test in `app/Tests/FreefallClientTests/`.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M

## 80. Live state tracking

- **Feature:** An event bus reports screen, window, app, clipboard, focus and system changes with debounce and freshness times.
- **Acceptance criteria:**
  - [ ] App switch and window change events arrive within one second.
  - [ ] Clipboard changes are detected.
  - [ ] Each event has a time and source, and bursts are coalesced safely.
  - [ ] A fake event source makes tests repeatable.
- **Dependencies:** 75
- **Tests:** `tests/test_jarvis_events.py` with app, window, clipboard, debounce and coalesce cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M
