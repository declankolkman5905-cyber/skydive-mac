# Part 1A: Intelligence and reasoning (principles 1-10)

Stage 1 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 1. Natural understanding

- **Feature:** One language-understanding layer turns free-form typed or spoken input into a structured request (intent, objects, constraints, confidence). It does not need exact commands or slash syntax.
- **Acceptance criteria:**
  - [ ] 30 paraphrase cases across open, close, reply and summarize map to the same intent.
  - [ ] Unknown input returns a short clarifying question, not a crash.
  - [ ] The structured request and its confidence appear in the task trace.
  - [ ] A task the local parser handles makes no cloud call.
- **Dependencies:** 51, 52, 53
- **Tests:** `tests/test_jarvis_understanding.py` with the paraphrase table, clarification cases and an offline-route check.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 2. Context awareness

- **Feature:** Conversation state keeps the current task, last app and window, recent turns and any pending question. It resolves words like it, that and them.
- **Acceptance criteria:**
  - [ ] Send it to Sam uses the last drafted file or message as it.
  - [ ] Stale topics expire after a set number of turns or minutes.
  - [ ] The model context includes only items marked relevant for the current turn.
  - [ ] A new session starts with empty conversation state.
- **Dependencies:** 1, 12, 61
- **Tests:** `tests/test_jarvis_context.py` with follow-up, pronoun and expiry cases.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 3. Complex reasoning

- **Feature:** A reasoning step breaks a hard question into premises, evidence, options and a conclusion. It asks the verifier (principle 58) to check each support link.
- **Acceptance criteria:**
  - [ ] An answer with no supporting tool or memory evidence is marked unverified.
  - [ ] Contradictions between two tool results are shown, not hidden.
  - [ ] The trace lists the evidence for the conclusion.
  - [ ] Seeded fake-model fixtures give repeatable answers.
- **Dependencies:** 51, 56, 58
- **Tests:** `tests/test_jarvis_reasoning.py` with supported, unsupported and contradictory fixtures.
- **Stage:** 1 - Core intelligence and planning
- **Size:** L

## 4. Task decomposition

- **Feature:** The planner turns a goal into ordered subtasks with inputs, expected outputs and a done check for each step.
- **Acceptance criteria:**
  - [ ] Make a weekly report from Downloads yields read, extract, draft and save steps.
  - [ ] Every step has a completion check.
  - [ ] Step count and depth stay inside configured limits.
  - [ ] A plan with a cycle or a missing tool is rejected with a reason.
- **Dependencies:** 56
- **Tests:** `tests/test_jarvis_planning.py` with goal fixtures and a malformed-plan test.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 5. Independent planning

- **Feature:** The planner produces a full plan without asking the user to explain each step. It asks at most one question when the goal is ambiguous and shows a short plan before risky actions.
- **Acceptance criteria:**
  - [ ] 10 sample goals produce plans with no missing required input.
  - [ ] An ambiguous goal triggers one clarifying question.
  - [ ] A read-only plan can run without approval when policy allows, and a risky plan cannot.
  - [ ] The transcript shows the plan as a checklist.
- **Dependencies:** 4, 56, 90
- **Tests:** `tests/test_jarvis_planning.py` with the goal set, plus a checklist view test in `app/Tests/FreefallClientTests/`.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 6. Situational awareness

- **Feature:** A context snapshot service gives the brain the frontmost app, window title, screen bounds, focused element, time, network and battery state. Each field has a source and freshness time.
- **Acceptance criteria:**
  - [ ] Missing permission returns unknown for that field, never a guess.
  - [ ] The snapshot refreshes on app switch and focus events.
  - [ ] The planner receives a snapshot with a freshness time before each step.
  - [ ] A stub snapshot provider makes Stage 1 tests deterministic.
- **Dependencies:** 71, 75, 80
- **Tests:** `tests/test_jarvis_situation.py` with stub snapshots and a stale-snapshot case.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 7. Common-sense reasoning

- **Feature:** A sanity checker looks for impossible dates, negative or mismatched quantities, wrong units and outcomes that make no sense before and after an action.
- **Acceptance criteria:**
  - [ ] At least 15 seeded nonsense cases are flagged with a plain reason.
  - [ ] Possible but unusual requests are questioned, not blocked.
  - [ ] A post-action result that breaks common sense triggers verification.
  - [ ] The check can run offline with no model.
- **Dependencies:** 3, 58
- **Tests:** `tests/test_jarvis_sanity.py` with the seeded case table.
- **Stage:** 1 - Core intelligence and planning
- **Size:** S

## 8. Decision-making

- **Feature:** A decision step scores options against explicit criteria (relevance, privacy, cost, latency, risk, reversibility), records the choice and uses a reversible default for ties.
- **Acceptance criteria:**
  - [ ] When two tools match, the route scores and reason appear in the trace.
  - [ ] A tie goes to the local and reversible option.
  - [ ] A user preference can override the default order.
  - [ ] Tests cover local versus cloud, cheap versus risky and no-option cases.
- **Dependencies:** 55, 58, 59
- **Tests:** `tests/test_jarvis_decisions.py` with option tables and expected choices.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 9. Uncertainty awareness

- **Feature:** The brain estimates confidence for understanding, memory recall and tool results. Low confidence leads to a clarifying question or an honest I am not sure.
- **Acceptance criteria:**
  - [ ] A low-confidence memory hit is never stated as a fact.
  - [ ] A final claim with no evidence says it is unknown.
  - [ ] Thresholds live in one config file and have tests.
  - [ ] Confidence values appear in the trace.
- **Dependencies:** 1, 58, 63
- **Tests:** `tests/test_jarvis_uncertainty.py` with low, medium and high confidence fixtures.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 10. Continuous improvement

- **Feature:** Feedback (helpful, not helpful, correction) is stored locally. Offline evaluation compares a fixed task set and benchmark before and after any behaviour change. The agent proposes changes with tests, and does not rewrite itself at runtime.
- **Acceptance criteria:**
  - [ ] Feedback is stored without task content by default.
  - [ ] A report card shows accuracy on the fixed local eval set.
  - [ ] A behaviour change needs before and after numbers from the eval set or bench script.
  - [ ] No feedback path writes secrets or uploads data.
- **Dependencies:** 17, 99
- **Tests:** `tests/test_jarvis_feedback.py` and a fixture run of `scripts/bench_speed.py`.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M
