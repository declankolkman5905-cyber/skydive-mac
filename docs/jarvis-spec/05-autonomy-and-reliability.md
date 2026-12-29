# Part 1E: Autonomy and reliability (principles 41-50)

Stage 5 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 41. Goal orientation

- **Feature:** The task runner keeps the original goal, success test and constraints in view until the task is done or stopped.
- **Acceptance criteria:**
  - [ ] A task ends as done only when its success test passes.
  - [ ] Side tasks are queued or rejected, not followed silently.
  - [ ] The final report states the outcome against the goal.
  - [ ] A stopped task reports its honest partial state.
- **Dependencies:** 56, 89, 42
- **Tests:** `tests/test_jarvis_goals.py` with done, diverted and stopped cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 42. Self-monitoring

- **Feature:** A progress tracker records each action, its expected and observed result, time and retry count. It pauses a task that stops making progress.
- **Acceptance criteria:**
  - [ ] The trace lists action, result and verification for every step.
  - [ ] A task with no progress for the configured steps pauses and asks.
  - [ ] Monitoring data stays local.
  - [ ] Monitoring cannot be silently disabled.
- **Dependencies:** 80, 51
- **Tests:** `tests/test_jarvis_monitor.py` with progress, stall and trace cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 43. Error detection

- **Feature:** Errors are classed as permission, missing target, stale interface, network, policy or model errors from tool results and exceptions.
- **Acceptance criteria:**
  - [ ] Each known error type maps to a plain message and a recovery hint.
  - [ ] Unexpected exceptions are caught and shown.
  - [ ] Failure fixtures prove that no error is silent.
  - [ ] Errors appear in the transcript and the trace.
- **Dependencies:** 42, 58
- **Tests:** `tests/test_jarvis_errors.py` with a fixture for each error class.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 44. Self-correction

- **Feature:** A bounded repair loop handles recoverable errors by finding the target again, refreshing state or trying a safe alternate route. Policy denials are never retried.
- **Acceptance criteria:**
  - [ ] A moved button recovers within two retries.
  - [ ] A policy denial is not retried.
  - [ ] Retry counts are visible in the trace.
  - [ ] The loop stops with a clear reason at the configured limit.
- **Dependencies:** 43, 57
- **Tests:** `tests/test_jarvis_repair.py` with recoverable, policy-denied and limit cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 45. Adaptive behaviour

- **Feature:** The runner replans when the screen, app or window changes in the middle of a task and rechecks preconditions before each step.
- **Acceptance criteria:**
  - [ ] An app switch pauses the task and triggers a replan.
  - [ ] A closed window leads to an alternate path or a question.
  - [ ] The user sees what changed in the plan.
  - [ ] A fake screen-change fixture covers the replan path.
- **Dependencies:** 57, 80, 87
- **Tests:** `tests/test_jarvis_replan.py` with app-switch, closed-window and precondition cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 46. Predictive assistance

- **Feature:** The agent suggests likely next actions from local signals such as an unfinished task, copied text, a calendar event or a repeated routine.
- **Acceptance criteria:**
  - [ ] Each suggestion states its reason and source.
  - [ ] Nothing runs before the user accepts.
  - [ ] An ignored suggestion is not repeated in the same session.
  - [ ] Each suggestion category can be turned off.
- **Dependencies:** 64, 85
- **Tests:** `tests/test_jarvis_predict.py` with signal, accept, ignore and opt-out cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 47. Environmental awareness

- **Feature:** The planner reads a fresh environment snapshot before every step and reacts to modal dialogs, low battery, no network, a locked screen or a missing app.
- **Acceptance criteria:**
  - [ ] A locked screen stops actions safely.
  - [ ] An offline browser task pauses with an explanation.
  - [ ] A modal dialog is reported before the next click.
  - [ ] The snapshot freshness time is checked and stale data is refused.
- **Dependencies:** 29, 75, 80
- **Tests:** `tests/test_jarvis_environment.py` with locked, offline, modal and stale cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 48. Security awareness

- **Feature:** A risk classifier labels actions as read, write, send, pay, delete, install, share or credential use and passes the risk to the approval policy and gate.
- **Acceptance criteria:**
  - [ ] High-impact actions need approval in the default policy.
  - [ ] A lower-risk label cannot be forced without an explicit user policy change.
  - [ ] Tests cover 25 risky prompts.
  - [ ] Dangerous shell and URL patterns are refused.
- **Dependencies:** 91, 93, 94
- **Tests:** `tests/test_jarvis_risk.py` with the 25-prompt table and policy override checks.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 49. Trustworthiness

- **Feature:** Every final answer has an outcome record: what was done, verified, skipped or failed. The agent says tried or failed unless evidence shows the result happened.
- **Acceptance criteria:**
  - [ ] A failed fake tool call is never reported as success.
  - [ ] Each completed step links to its evidence.
  - [ ] Uncertainty is stated in plain words.
  - [ ] A test with a model that claims false success is caught.
- **Dependencies:** 58, 89, 97, 42
- **Tests:** `tests/test_jarvis_trust.py` with success, failed-tool, false-claim and partial cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M

## 50. Human partnership

- **Feature:** The user can approve, edit the plan, pause, take over or undo where possible at any point, and change permissions in plain language.
- **Acceptance criteria:**
  - [ ] A plan can be edited before it runs.
  - [ ] Pause and resume work, and let me do it hands control back with the current state.
  - [ ] Permission prompts explain why the permission is needed.
  - [ ] Preferences are saved only with consent.
- **Dependencies:** 81, 90, 96, 100
- **Tests:** `tests/test_jarvis_partnership.py` with edit, pause, takeover and consent cases.
- **Stage:** 5 - Autonomous workflows
- **Size:** M
