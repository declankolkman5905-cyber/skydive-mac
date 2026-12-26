# Part 2E: Safety, security and performance (principles 91-100)

Stage 6 principles (91-97, 100) and Stage 7 principles (98-99). [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 91. Central safety gate

- **Feature:** One gate decides allow, deny or needs approval for every computer action, based on action, context, policy and risk. It fails closed.
- **Acceptance criteria:**
  - [ ] A bypass test shows that no executor acts without a gate verdict.
  - [ ] The gate covers macOS actions, files, browser, shell and network.
  - [ ] Each denial has a plain reason, and policy tests are deterministic.
  - [ ] Existing confirmation flows still pass.
- **Dependencies:** 51, 59
- **Tests:** `tests/test_jarvis_gate.py` with allow, deny, approval, bypass and existing-flow cases.
- **Stage:** 6 - Safety and security
- **Size:** L

## 92. Permission management

- **Feature:** The app asks for only the macOS permission a feature needs, at the moment it is needed, with a plain reason and a link to the right Settings pane.
- **Acceptance criteria:**
  - [ ] Each capability maps to one permission.
  - [ ] No permission is requested before its feature is used.
  - [ ] A denied permission shows a fix path and does not prompt again until asked.
  - [ ] The doctor lists permission status.
- **Dependencies:** 29, 79, 91
- **Tests:** `tests/test_jarvis_permissions.py` with map, deny, fix and doctor cases.
- **Stage:** 6 - Safety and security
- **Size:** M

## 93. Sensitive action protection

- **Feature:** Payments, deletion, sending, installing, sharing and credential use get extra protection: an exact target and amount preview, safe defaults and explicit confirmation.
- **Acceptance criteria:**
  - [ ] Send, pay, delete and install need confirmation in the default policy.
  - [ ] The preview shows the exact target, amount or file list.
  - [ ] Delete uses the Trash by default and bulk delete asks for typed confirmation.
  - [ ] A missing target fails closed, with tests for each action type.
- **Dependencies:** 91
- **Tests:** `tests/test_jarvis_sensitive.py` with send, pay, delete, install and missing-target cases.
- **Stage:** 6 - Safety and security
- **Size:** M

## 94. Credential protection

- **Feature:** API keys and private credentials live in Keychain or the environment. They never reach logs, memory, prompts, tool output or the repository.
- **Acceptance criteria:**
  - [ ] Keys are read from Keychain or the environment only at use time.
  - [ ] Redaction tests catch seeded keys in logs, traces and prompts.
  - [ ] The memory store refuses secrets, and cloud request builders refuse raw secret fields.
  - [ ] A scan of the repo finds no keys.
- **Dependencies:** 51, 91
- **Tests:** `tests/test_jarvis_credentials.py` with seeded keys and redaction checks.
- **Stage:** 6 - Safety and security
- **Size:** M

## 95. Data-sharing transparency

- **Feature:** The app tells the user what data goes to a hosted service, before the first call and in Settings. It lists the provider, the fields sent and how to revoke access.
- **Acceptance criteria:**
  - [ ] The first cloud call shows a visible notice and writes a log entry.
  - [ ] Settings lists each provider and the exact fields sent.
  - [ ] Local-only mode makes zero outbound model calls in tests.
  - [ ] The user can revoke consent and turn cloud off.
- **Dependencies:** 53, 54, 97
- **Tests:** `tests/test_jarvis_transparency.py` with notice, field-list, local-only and revoke cases.
- **Stage:** 6 - Safety and security
- **Size:** M

## 96. Kill switch

- **Feature:** One stop control (Esc twice, menu item, voice stop or CLI) cancels speech, queued tasks and active actions within one second and needs an explicit resume.
- **Acceptance criteria:**
  - [ ] Stop works from each input and meets the one-second limit.
  - [ ] Open approval prompts are dismissed as denied.
  - [ ] Tasks are marked cancelled with a partial report.
  - [ ] Resume is a separate user action.
- **Dependencies:** 82, 84, 51
- **Tests:** `tests/test_jarvis_stop.py` with keyboard, voice, menu and CLI stop cases.
- **Stage:** 6 - Safety and security
- **Size:** M

## 97. Action audit trail

- **Feature:** A local append-only log records actions, gate verdicts, approvals, outcomes and errors with time and redaction. The user can view and export it.
- **Acceptance criteria:**
  - [ ] Every gate decision and action has an entry.
  - [ ] Secrets are redacted before writing.
  - [ ] The log rotates and has a retention setting.
  - [ ] Export to JSON and CSV works, and clear needs confirmation.
- **Dependencies:** 69, 91
- **Tests:** `tests/test_jarvis_audit.py` with entry, redaction, rotation, export and clear cases.
- **Stage:** 6 - Safety and security
- **Size:** M

## 98. Resource optimisation

- **Feature:** CPU, RAM, disk, network and model-call budgets are measured, enforced and shown per feature. Idle time uses backoff and large data is streamed.
- **Acceptance criteria:**
  - [ ] Idle CPU and memory stay inside the documented budgets.
  - [ ] There is no busy polling.
  - [ ] Large files are streamed, and safe model calls are cached.
  - [ ] Before and after numbers are recorded with the benchmark script.
- **Dependencies:** 55, 82
- **Tests:** `tests/test_jarvis_resources.py` and a fixture run of `scripts/bench_speed.py`.
- **Stage:** 7 - Performance and reliability
- **Size:** M

## 99. Reliability testing

- **Feature:** Tests cover normal paths, failures, interruptions and edge cases: fault injection, restart recovery, offline mode, stop during each stage, and a soak run.
- **Acceptance criteria:**
  - [ ] Each critical path has at least one failure test.
  - [ ] Offline, stop-during-action and restart-recovery tests pass.
  - [ ] A soak run finds no leaks or stuck tasks.
  - [ ] Baseline metrics are stored for comparison.
- **Dependencies:** 43, 88, 96, 97
- **Tests:** `tests/test_jarvis_reliability.py` and a CI soak job in `scripts/ci/`.
- **Stage:** 7 - Performance and reliability
- **Size:** M

## 100. User sovereignty

- **Feature:** The user owns the data, settings, memory and permissions. The app offers full local export, delete all local data, pause features and revert changes, with no lock-in or forced cloud.
- **Acceptance criteria:**
  - [ ] One action exports memory, settings and audit data.
  - [ ] One confirmed action deletes all local data.
  - [ ] Cloud is off by default, and the user can override any automatic choice.
  - [ ] Disabling the assistant stops all background work.
- **Dependencies:** 69, 92, 95, 96
- **Tests:** `tests/test_jarvis_sovereignty.py` and a view test in `app/Tests/FreefallClientTests/`.
- **Stage:** 6 - Safety and security
- **Size:** M
