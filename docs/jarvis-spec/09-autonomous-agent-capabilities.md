# Part 2D: Autonomous agent capabilities (principles 81-90)

Stage 5 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 81. Multi-step execution

- **Feature:** The task runner executes plan steps with a check before each action, the safety gate, the action, a result check, and a retry or stop rule.
- **Acceptance criteria:**
  - [ ] A five-step fixture task completes.
  - [ ] Every step has a precheck and a result check.
  - [ ] A failure stops or recovers by policy.
  - [ ] A paused task can resume, and fake-tool tests cover the cycle.
- **Dependencies:** 56, 42, 58
- **Tests:** `tests/test_jarvis_runner.py` with five-step, pause-resume, failure and missing-precheck cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** L

## 82. Task queues

- **Feature:** A local persistent queue holds user-approved tasks with states: queued, running, waiting for approval, paused, done, failed and cancelled.
- **Acceptance criteria:**
  - [ ] Several tasks can be queued, and one runs at a time by default.
  - [ ] A restart restores queued and waiting tasks.
  - [ ] Cancelling a waiting task removes it.
  - [ ] State tests cover each queue state.
- **Dependencies:** 81, 61
- **Tests:** `tests/test_jarvis_queue.py` with order, restart, cancel and state cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 83. Task prioritisation

- **Feature:** Queued tasks are ordered by user priority, deadline, dependency and age. A running task is interrupted only at a safe checkpoint.
- **Acceptance criteria:**
  - [ ] A high-priority task moves ahead of waiting tasks.
  - [ ] A task waits for its dependencies.
  - [ ] A task waiting for approval does not block an unrelated task.
  - [ ] The ordering reason is visible and tests are deterministic.
- **Dependencies:** 82, 90
- **Tests:** `tests/test_jarvis_queue_order.py` with priority, dependency, approval and reason cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** S

## 84. Background processing

- **Feature:** Approved long tasks run in a worker so the app and brain stay responsive. The worker reports progress, can be cancelled and has resource limits.
- **Acceptance criteria:**
  - [ ] The interface stays responsive while a task runs.
  - [ ] Progress events are emitted.
  - [ ] Cancel stops the worker within one second.
  - [ ] A worker crash is reported and the queue continues.
- **Dependencies:** 82
- **Tests:** `tests/test_jarvis_worker.py` with responsiveness, cancel, crash and limit cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 85. Event-driven intelligence

- **Feature:** User-defined local triggers such as a file change, app open, timer or screen state start or resume approved tasks without busy polling.
- **Acceptance criteria:**
  - [ ] A file event triggers its workflow.
  - [ ] Timers use a low-power schedule.
  - [ ] Polling rates stay inside the configured bound.
  - [ ] A fake event source and clock make tests repeatable.
- **Dependencies:** 80, 82
- **Tests:** `tests/test_jarvis_triggers.py` with file, timer, bound and no-poll cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 86. Workflow learning

- **Feature:** An approved, successful task can be saved as a named reusable skill with inputs, steps, checks and policy.
- **Acceptance criteria:**
  - [ ] A successful task becomes a saved skill after user review.
  - [ ] Variables and secrets are detected and parameterised.
  - [ ] A failed task cannot be saved as a skill.
  - [ ] The skill is stored locally and a diff is shown before save.
- **Dependencies:** 64, 81, 90
- **Tests:** `tests/test_jarvis_skill_learning.py` with save, variable, secret, failed-task and review cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** L

## 87. Workflow execution

- **Feature:** A saved skill runs with fresh permission, safety and state checks and prompts for missing inputs.
- **Acceptance criteria:**
  - [ ] A saved skill runs with new input values.
  - [ ] Preconditions are checked on every run.
  - [ ] A changed interface fails safely or replans.
  - [ ] The skill version is recorded, and disable and delete work.
- **Dependencies:** 86, 81, 91
- **Tests:** `tests/test_jarvis_skill_run.py` with fresh-input, changed-state and disable cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 88. Failure recovery

- **Feature:** Each error class has a recovery path: retry, refresh, use a safe alternate tool, roll back, ask the user or stop.
- **Acceptance criteria:**
  - [ ] A recoverable fixture error recovers.
  - [ ] A non-recoverable error stops with a partial report.
  - [ ] A file edit rollback restores the previous state.
  - [ ] Recovery is logged and has a retry limit.
- **Dependencies:** 43, 44, 57
- **Tests:** `tests/test_jarvis_recovery.py` with recoverable, fatal, rollback and limit cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 89. Outcome verification

- **Feature:** After an action the agent checks the real outcome, such as the file exists, the text is present or the page state changed, and writes an outcome report.
- **Acceptance criteria:**
  - [ ] A task is done only when its check passes.
  - [ ] A false-success fixture is caught.
  - [ ] The report lists the goal, checks, evidence and skipped checks.
  - [ ] A failed check triggers recovery.
- **Dependencies:** 58, 80
- **Tests:** `tests/test_jarvis_outcome.py` with pass, false-success, skipped-check and retry cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 90. Human approval checkpoints

- **Feature:** Policy requires approval for risky actions. The prompt shows the exact action, target, reason and options: allow once, allow for this task, deny or edit.
- **Acceptance criteria:**
  - [ ] A high-impact action waits for explicit approval.
  - [ ] Deny stops safely, and allow once does not persist.
  - [ ] Allow for this task is scoped and expires with the task.
  - [ ] An expired prompt counts as deny, and tests use a fake prompt.
- **Dependencies:** 48, 91, 96
- **Tests:** `tests/test_jarvis_approval.py` with allow, deny, scope, edit and expiry cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M
