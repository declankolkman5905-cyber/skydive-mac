# Part 2A: The intelligence engine (principles 51-60)

Stage 1 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 51. Central brain architecture

- **Feature:** One brain service owns request intake, context, planning, routing, safety checks, verification and the answer. Interfaces are thin adapters over one shared protocol. Every request uses this cycle, and no feature may run its own reasoning loop.
- **Acceptance criteria:**
  - [ ] Voice, text, CLI and app requests all use the same request cycle.
  - [ ] A bypass test proves that no feature can act without the brain.
  - [ ] The brain runs headless with a fake model.
  - [ ] A new client only needs to implement the shared protocol.
  - [ ] Every request records one trace with context, plan, route, gate verdicts, actions, checks and the final answer.
  - [ ] Missing context or a brain failure returns a clear error and never falls through to an unguarded path.
- **Dependencies:** None
- **Tests:** `tests/test_jarvis_brain.py` with one request from each interface and a bypass check.
- **Stage:** 1 - Core intelligence and planning
- **Size:** L

## 52. Model independence

- **Feature:** A provider adapter interface covers chat, streaming and tool calls. Local and hosted providers plug in through configuration without changing brain code. Provider errors use one common shape.
- **Acceptance criteria:**
  - [ ] One conformance suite passes for the fake adapter and each configured adapter.
  - [ ] A missing provider degrades with a clear message.
  - [ ] Provider types do not leak into brain core modules.
  - [ ] Tests use the fake adapter only.
  - [ ] Switching provider changes no plan, safety or verification code.
  - [ ] No provider can bypass the tool registry or the safety gate.
- **Dependencies:** 51
- **Tests:** `tests/test_jarvis_providers.py` with the shared conformance suite.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 53. Local-first intelligence

- **Feature:** The default pipeline uses local rules and local models first. A capability registry records what can run offline, and cloud use needs opt-in. Privacy-sensitive tasks stay local unless the user allows otherwise.
- **Acceptance criteria:**
  - [ ] A default install completes simple tasks with no network.
  - [ ] The planner labels any step that needs cloud.
  - [ ] Offline tests pass with the network blocked.
  - [ ] The interface shows whether a task ran local or cloud.
  - [ ] A local failure never falls back to cloud without consent.
  - [ ] Secrets and private screen content are never sent to cloud by default.
- **Dependencies:** 52, 55
- **Tests:** `tests/test_jarvis_local_first.py` with a no-network test and route labels.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 54. Cloud intelligence

- **Feature:** An optional adapter talks to a hosted model only after explicit consent, with redaction, a usage cap and keys kept out of logs. Consent is per provider and can be revoked.
- **Acceptance criteria:**
  - [ ] Cloud use is off by default and needs an explicit setting.
  - [ ] The first request states what data leaves the device.
  - [ ] Keys load from Keychain or the environment and never appear in logs.
  - [ ] A usage cap stops extra calls, and tests use a mock HTTP server.
  - [ ] A failed or capped cloud call returns a plain error and does not retry with hidden data.
  - [ ] Revoking consent stops all future cloud calls at once.
- **Dependencies:** 52
- **Tests:** `tests/test_jarvis_cloud.py` with the mock server, cap and consent cases.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 55. Intelligent model routing

- **Feature:** The router scores task features (complexity, privacy, latency, tool need, offline state) against available models and chooses a route with a fallback chain. A user override always wins.
- **Acceptance criteria:**
  - [ ] Simple tasks stay local.
  - [ ] A complex task selects a hosted model only when policy allows.
  - [ ] Fallback works when the first model fails.
  - [ ] The route and reason are recorded in the trace.
  - [ ] Privacy-sensitive tasks never route to cloud unless the user explicitly allows it.
  - [ ] The router fails safe to local or stops when no allowed model exists.
  - [ ] A route change never drops the safety gate.
- **Dependencies:** 52, 59
- **Tests:** `tests/test_jarvis_router.py` with routing policy fixtures and fallback cases.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 56. Task planning engine

- **Feature:** Requests become a structured plan with steps, tools, inputs, success tests and risk level, validated before any step runs. Plans are bounded and every step is checkable.
- **Acceptance criteria:**
  - [ ] Plan output validates against a schema.
  - [ ] Every executable step names a registered tool.
  - [ ] Step count and depth limits are enforced.
  - [ ] An invalid plan is rejected with reasons, and fixture plans are tested.
  - [ ] Every step states a success check and a stop condition, and a step without one is rejected.
  - [ ] A plan cannot grant itself new permissions or raise its own limits.
- **Dependencies:** 51, 52
- **Tests:** `tests/test_jarvis_planner.py` with valid, invalid and over-limit plans.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 57. Dynamic replanning

- **Feature:** New facts, a failed check, an environment change or a user edit update the current plan while completed steps and the goal are kept. Replanning needs a recorded cause, and the user can reject a new plan.
- **Acceptance criteria:**
  - [ ] Replanning keeps completed work.
  - [ ] Plan versions are recorded and the cause is shown.
  - [ ] Replans stop at the configured limit.
  - [ ] The user can reject a new plan.
  - [ ] Replanning never re-runs a completed side effect unless the user asks.
  - [ ] A replan cannot expand the permission scope or risk level without a new approval.
- **Dependencies:** 56, 58
- **Tests:** `tests/test_jarvis_replan.py` with changed-fact, failed-check and user-reject cases.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 58. Reasoning verification

- **Feature:** A separate verifier checks factual claims and conclusions against tool results, memory or stated evidence, and marks unsupported claims as unverified. A model cannot approve its own unsupported conclusion.
- **Acceptance criteria:**
  - [ ] An unsupported claim is flagged before the final answer.
  - [ ] Verification covers every factual claim that affects an action.
  - [ ] The verdict is stored in the trace.
  - [ ] Seeded right and wrong evidence cases pass.
  - [ ] A claim with no supporting evidence is never marked complete or success.
  - [ ] Tool failures and empty results are never treated as evidence of success.
  - [ ] The final answer states when verification could not run.
- **Dependencies:** 51, 56
- **Tests:** `tests/test_jarvis_verify.py` with supported, unsupported and mixed evidence fixtures.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 59. Tool selection

- **Feature:** A tool registry stores each tool's schema, permissions, cost and availability. The selector matches plan steps to available tools. Tool arguments are validated before execution, and the gate sees every tool call that touches the computer.
- **Acceptance criteria:**
  - [ ] Only registered and available tools can be selected.
  - [ ] A missing tool gives a plain message and a possible alternative.
  - [ ] Each tool's description and risk appear in the plan.
  - [ ] A registry conformance test checks every tool schema.
  - [ ] Unknown tools and invalid arguments are rejected before any action.
  - [ ] A tool cannot be called with more permissions or scope than it declares.
  - [ ] Sensitive tools use the standard approval path and never run in parallel background groups.
- **Dependencies:** 52
- **Tests:** `tests/test_jarvis_tools.py` with registry, missing-tool and schema cases.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M

## 60. Parallel reasoning

- **Feature:** Independent read-only steps run at the same time with timeouts and a joined result. Writes, approvals, sensitive actions and other unsafe steps never run in parallel.
- **Acceptance criteria:**
  - [ ] Two fixture lookups run at the same time and merge.
  - [ ] Output does not depend on completion order.
  - [ ] One failed lookup does not cancel a successful one.
  - [ ] Writes and approval steps are rejected from parallel groups.
  - [ ] Parallel work is capped in count and time, and a stop request cancels it.
  - [ ] Shared state and files stay read-only in parallel groups.
- **Dependencies:** 59, 51
- **Tests:** `tests/test_jarvis_parallel.py` with read-only, failure and refused-write cases.
- **Stage:** 1 - Core intelligence and planning
- **Size:** M
