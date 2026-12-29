# Part 1C: Computer and digital control (principles 21-30)

Stage 3 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 21. Computer vision

- **Feature:** A vision layer turns screen frames into a structured scene: windows, regions, text, controls and bounding boxes. It runs locally and only reads the screen after capture permission is granted.
- **Acceptance criteria:**
  - [ ] Three fixture screenshots yield the expected windows, text and control boxes.
  - [ ] A blank screen or denied permission returns a clear status, not an empty guess.
  - [ ] Captured frames never leave the device.
  - [ ] A typical frame is processed in under 500 ms on the test Mac.
- **Dependencies:** 71, 72, 74
- **Tests:** `tests/test_jarvis_vision.py` with the fixture screenshots and a permission-denied case.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 22. Application awareness

- **Feature:** The app layer lists running applications, the frontmost app, its windows and bundle identifiers, and emits an event when the front app changes.
- **Acceptance criteria:**
  - [ ] A snapshot of a seeded desktop matches the fixture app list.
  - [ ] App activation is detected within one second.
  - [ ] A missing permission gives an explicit status.
  - [ ] Unknown processes are listed with a safe fallback label.
- **Dependencies:** 75, 80
- **Tests:** `tests/test_jarvis_apps.py` with a fake app source and a switch-event test.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M

## 23. UI understanding

- **Feature:** A control reader identifies buttons, fields, menus and checkboxes with role, title, value, enabled state and bounds. It uses the Accessibility tree first and vision as fallback.
- **Acceptance criteria:**
  - [ ] 20 fixture interfaces return the expected role and label for each control.
  - [ ] Disabled controls are marked as disabled.
  - [ ] Menu items are found by label.
  - [ ] An unknown control is never clicked blindly.
- **Dependencies:** 72, 73, 74
- **Tests:** `tests/test_jarvis_ui.py` with the 20 interface fixtures and an unknown-control case.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 24. Mouse control

- **Feature:** The agent can move, click, double-click, drag and scroll at a semantic target through the safety gate. A dry-run mode reports the planned action without touching the screen.
- **Acceptance criteria:**
  - [ ] A click lands on the target found by Accessibility bounds or vision bounds.
  - [ ] A missing target fails closed with a clear message.
  - [ ] Dry-run reports the exact target and coordinates.
  - [ ] Fake backend tests cover click, double-click, drag and scroll, plus one live macOS check.
- **Dependencies:** 23, 73, 91
- **Tests:** `tests/test_jarvis_mouse.py` with the fake backend and a manual check list for `app/Tests/FreefallClientTests/`.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M

## 25. Keyboard control

- **Feature:** The agent can type text, press shortcuts, focus fields and use menus. Secure and password fields are always refused.
- **Acceptance criteria:**
  - [ ] A shortcut spec produces the expected key event on the fake backend.
  - [ ] Typed text matches the expected field value.
  - [ ] Password and secure fields are refused.
  - [ ] The stop control ends typing within one second.
- **Dependencies:** 23, 91, 96
- **Tests:** `tests/test_jarvis_keyboard.py` with 15 shortcut cases, secure-field refusal and stop cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M

## 26. Multitasking

- **Feature:** A plan can work across several apps: switch apps and windows, pass data between them and wait for a condition before the next step.
- **Acceptance criteria:**
  - [ ] A two-app fixture task (copy text from one app to another) passes with fake backends.
  - [ ] The task state records which app owns each step.
  - [ ] Clipboard secrets are cleared after the configured short time limit.
  - [ ] App switches and risky steps ask for approval when policy requires it.
- **Dependencies:** 76, 81, 82
- **Tests:** `tests/test_jarvis_multitask.py` with the two-app fixture and clipboard timeout.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 27. File management

- **Feature:** The agent finds, reads, creates, moves, renames and organises files inside user-approved folders. Writes show a preview first.
- **Acceptance criteria:**
  - [ ] Search by name and content works inside allowed folders only.
  - [ ] Writes use a temporary file and rename.
  - [ ] Delete moves files to the Trash by default.
  - [ ] Protected paths are refused with a clear message.
- **Dependencies:** 78, 91, 93
- **Tests:** `tests/test_jarvis_files.py` in temporary folders with allowed, protected and delete cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** M

## 28. Browser control

- **Feature:** The agent reads and acts on web pages in the user's browser: page text, links, buttons and fields. It blocks password and payment fields and asks before submit.
- **Acceptance criteria:**
  - [ ] A local fixture site returns the expected title, text, links and controls.
  - [ ] Non-secret forms can be filled.
  - [ ] Password and payment fields are blocked.
  - [ ] Submit needs user confirmation.
- **Dependencies:** 77, 91, 93
- **Tests:** `tests/test_jarvis_browser.py` against the local fixture site and refusal cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L

## 29. System awareness

- **Feature:** A capability snapshot reports battery, power, disk space, network status, screen bounds, OS version, permissions and running services to the planner.
- **Acceptance criteria:**
  - [ ] The snapshot is available to the brain with a freshness time.
  - [ ] Missing permissions are listed with a fix hint.
  - [ ] State refreshes on power, network and display events.
  - [ ] No hardware serial or personal identifier is stored.
- **Dependencies:** 74, 75, 80
- **Tests:** `tests/test_jarvis_system.py` with a stub system source and a freshness check.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** S

## 30. Workflow automation

- **Feature:** The user can record or teach a routine, review it, save it and run it with variables and checks between steps.
- **Acceptance criteria:**
  - [ ] A record, approve and replay demo completes on a fixture app.
  - [ ] Each replay starts with a fresh state check.
  - [ ] Variables can be filled at run time.
  - [ ] Failures stop safely with a plain explanation, and edit and delete work.
- **Dependencies:** 86, 87, 81, 88
- **Tests:** `tests/test_jarvis_workflows.py` with record, replay, variable and failure cases.
- **Stage:** 3 - Computer and visual intelligence
- **Size:** L
