# Part 1D: Communication and interaction (principles 31-40)

Stage 4 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 31. Natural voice interaction

- **Feature:** Push-to-talk and an optional wake word turn speech into text with language selection and end-of-speech detection. Stop words end capture.
- **Acceptance criteria:**
  - [ ] A fixture spoken request reaches the brain as text with its language.
  - [ ] The stop word ends capture at once.
  - [ ] The language picker offers the same 99 languages as the shared catalogue.
  - [ ] Raw audio stays local by default.
- **Dependencies:** 1, 39, 53
- **Tests:** `tests/test_jarvis_voice.py` with fixture audio and stop-word cases.
- **Stage:** 4 - Voice and communication
- **Size:** M

## 32. Natural speech generation

- **Feature:** Local text-to-speech reads answers with a chosen voice and rate and starts speaking before the full answer is ready. Stop cuts the audio at once.
- **Acceptance criteria:**
  - [ ] An answer is spoken with the selected voice.
  - [ ] Stop silences speech in under 200 ms.
  - [ ] When speech is unavailable, the answer falls back to text with a short note.
  - [ ] No cloud speech service is used by default.
- **Dependencies:** 51, 53
- **Tests:** `tests/test_jarvis_speech.py` with a fake speaker and a stop-latency check.
- **Stage:** 4 - Voice and communication
- **Size:** M

## 33. Conversational continuity

- **Feature:** Voice and text share one dialogue state. Follow-ups, corrections and stop apply to the active conversation.
- **Acceptance criteria:**
  - [ ] A five-turn fixture conversation keeps its topic and pending question.
  - [ ] Switching from voice to text keeps context.
  - [ ] An interruption and redirect resumes the right task.
  - [ ] A new session clears short-term dialogue state.
- **Dependencies:** 2, 12, 61
- **Tests:** `tests/test_jarvis_dialogue.py` with five-turn, channel-switch and redirect cases.
- **Stage:** 4 - Voice and communication
- **Size:** M

## 34. Interruptibility

- **Feature:** The user can stop or redirect speech and actions at any time with voice, the keyboard shortcut or the existing Esc-twice stop.
- **Acceptance criteria:**
  - [ ] Esc-twice stop still works as before.
  - [ ] Voice stop halts speech and any pending action.
  - [ ] The app returns to idle within one second.
  - [ ] After a stop, the app lists any partial action that already happened.
- **Dependencies:** 25, 32, 96
- **Tests:** `tests/test_jarvis_interrupt.py` and `app/Tests/FreefallClientTests/` stop-flow tests.
- **Stage:** 4 - Voice and communication
- **Size:** M

## 35. Status communication

- **Feature:** Each task shows a plain-language status such as reading your files, waiting for approval or done, with the current step and next step.
- **Acceptance criteria:**
  - [ ] Status changes appear within 200 ms.
  - [ ] Long tasks show step counts.
  - [ ] Errors explain what failed and what remains.
  - [ ] Repeated identical status lines are not spammed.
- **Dependencies:** 42, 81
- **Tests:** `tests/test_jarvis_status.py` with long-task, error and duplicate-event cases.
- **Stage:** 4 - Voice and communication
- **Size:** S

## 36. Concise communication

- **Feature:** Answers lead with the result in short, plain language. Detail and logs appear only when the user asks.
- **Acceptance criteria:**
  - [ ] A simple task answer is three sentences or fewer by default.
  - [ ] More detail expands the answer.
  - [ ] Code and logs are hidden unless requested.
  - [ ] A fixture test checks default answer length across the sample tasks.
- **Dependencies:** 14, 18
- **Tests:** `tests/test_jarvis_brevity.py` with the sample task answer set.
- **Stage:** 4 - Voice and communication
- **Size:** S

## 37. Adaptive communication

- **Feature:** Explanations adjust to the user's knowledge level, set in preferences or stated in the conversation.
- **Acceptance criteria:**
  - [ ] A beginner profile gets short definitions for jargon.
  - [ ] An expert profile gets a compact answer.
  - [ ] Explain like I am new switches the level for the current conversation.
  - [ ] The chosen level is saved only after confirmation.
- **Dependencies:** 14, 36, 65
- **Tests:** `tests/test_jarvis_adaptive.py` with beginner, expert and switch-request cases.
- **Stage:** 4 - Voice and communication
- **Size:** S

## 38. Proactive notifications

- **Feature:** Local macOS notifications report relevant events: task done, approval needed or an error. They respect quiet hours and have a Settings switch.
- **Acceptance criteria:**
  - [ ] A notification states the event, the reason and the next action.
  - [ ] Clicking a notification opens the related task.
  - [ ] Notifications are rate-limited and respect quiet hours.
  - [ ] The Settings switch turns all notifications off.
- **Dependencies:** 35, 85
- **Tests:** `tests/test_jarvis_notifications.py` with rate-limit, quiet-hours and click-routing cases.
- **Stage:** 4 - Voice and communication
- **Size:** M

## 39. Multiple input methods

- **Feature:** Text, voice, selected text and an image or screenshot all become one request envelope with a source tag.
- **Acceptance criteria:**
  - [ ] The same request from text and voice produces the same envelope, except for the source and input type.
  - [ ] An image from a file or the clipboard is accepted.
  - [ ] An unsupported input returns a clear error.
  - [ ] Each input parser has offline tests.
- **Dependencies:** 1, 21
- **Tests:** `tests/test_jarvis_inputs.py` with text, voice, selection, image and bad-input cases.
- **Stage:** 4 - Voice and communication
- **Size:** M

## 40. Multiple output methods

- **Feature:** One response model can render as text, speech, notification and visual state (listening, thinking, done, error).
- **Acceptance criteria:**
  - [ ] Every response can render to text and visual state.
  - [ ] Speech is optional and notifications are used only for background tasks.
  - [ ] All visual states have accessibility labels.
  - [ ] Text and speech carry the same answer content.
- **Dependencies:** 32, 35, 38
- **Tests:** `tests/test_jarvis_outputs.py` and a view test in `app/Tests/FreefallClientTests/`.
- **Stage:** 4 - Voice and communication
- **Size:** M
