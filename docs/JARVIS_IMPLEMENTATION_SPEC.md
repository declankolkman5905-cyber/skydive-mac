# JARVIS implementation specification

This is the build-ready expansion of the 100 principles in [JARVIS_PRINCIPLES.md](JARVIS_PRINCIPLES.md). Each principle has a feature, acceptance criteria, dependencies, tests, a stage and a size.

## How to read an entry

Every principle lives in one of the ten files under `docs/jarvis-spec/`. Each entry has these fields:

- **Feature:** what to build, in one or two sentences.
- **Acceptance criteria:** checks that must pass before the principle is done. A test or a named manual check must cover each one.
- **Dependencies:** principle numbers that must work first. `None` means it can start at once.
- **Tests:** the test file and cases to add or update with the feature. Automated tests run offline with fake models and fixtures, unless a manual macOS check is named.
- **Stage:** the development stage from [JARVIS_PRINCIPLES.md](JARVIS_PRINCIPLES.md#part-4---development-order).
- **Size:** `S`, `M` or `L` for the expected change size. `S` = one focused change, `M` = one feature with tests, `L` = one module or cross-cutting feature with tests and a migration.

The structural checks for this spec are in `tests/test_jarvis_principles.py`: all 100 principles are present once, every entry has every field, the dependency graph is acyclic, and the index lists every principle and section.

## Baseline and limits

Skydive already has a Python brain, a Swift macOS app, Rust clients, a shared protocol and a central safety gate. This specification does not certify which principles are complete. Before Stage 1, run `make test` and `make ci` on the Mac and mark each principle as done, partial or missing. Add each gap to the stage plan.

No principle requires a paid service. Local-first behaviour is the default. Hosted models stay optional and need clear consent. Every computer action must pass through the central safety gate (principle 91).

## Development order

| Stage | Focus | Principles | Exit condition |
| --- | --- | --- | --- |
| Stage 1 | Core intelligence and planning | 1-10, 51-60 | One request can be understood, planned, routed, executed with a fake tool and verified, all offline, with tests. |
| Stage 2 | Memory and personalisation | 11-20, 61-70 | A fact or preference can be stored, recalled, corrected and deleted, with privacy checks and isolation tests. |
| Stage 3 | Computer and visual intelligence | 21-30, 71-80 | The agent can find and use a named control in a fixture app and file, with AX and vision fallback, through the gate. |
| Stage 4 | Voice and communication | 31-40 | A spoken request can be answered by voice and text, interrupted, and shown as status, with notifications optional. |
| Stage 5 | Autonomous workflows | 41-50, 81-90 | A multi-step task with approval, verification, failure recovery and an honest report runs from the queue. |
| Stage 6 | Safety and security | 91-97, 100 | Every action has a gate verdict, approval policy, audit entry and working kill switch, and the user can export or delete all local data. |
| Stage 7 | Performance and reliability | 98-99 | Resource budgets are measured and enforced, and fault, offline and stop-during-action tests pass. |
| Stage 8 | Integration and optimisation | All 100 | The full suite passes, all stages are checked on a real Mac, and open gaps are listed. |

Implement the foundational intelligence, memory and verification systems before chasing advanced autonomy.

## Rules for every pull request

1. Work on a feature branch. Do not merge to main without the user's approval.
2. One principle per pull request, or a small vertical slice. Name the principle numbers and the acceptance criteria it meets.
3. Add or update the tests named in the specification. Keep automated tests offline and deterministic with fake models and fixture data.
4. Do not add a Swift library, Python package, paid API, telemetry or secret. Ask the user first if one seems needed.
5. Local by default. Hosted AI is opt-in, and each hosted call shows what data leaves the device.
6. Every computer action goes through the central safety gate (principle 91). No feature bypasses it.
7. No API key, secret or personal data in the repo, logs, memory or tests.
8. Check UI, permissions and live automation on a real Mac before marking a UI principle complete.
9. Keep the system lightweight, modular, transparent and secure.
10. When in doubt, stop and ask the user. The user keeps final control.

## Index

| # | Principle | Stage | Size | Depends on | Spec |
| --- | --- | --- | --- | --- | --- |
| 1 | Natural understanding | 1 | M | 51, 52, 53 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 2 | Context awareness | 1 | M | 1, 12, 61 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 3 | Complex reasoning | 1 | L | 51, 56, 58 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 4 | Task decomposition | 1 | M | 56 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 5 | Independent planning | 1 | M | 4, 56, 90 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 6 | Situational awareness | 1 | M | 71, 75, 80 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 7 | Common-sense reasoning | 1 | S | 3, 58 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 8 | Decision-making | 1 | M | 55, 58, 59 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 9 | Uncertainty awareness | 1 | M | 1, 58, 63 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 10 | Continuous improvement | 1 | M | 17, 99 | [01](jarvis-spec/01-intelligence-and-reasoning.md) |
| 11 | Long-term memory | 2 | M | 62, 68, 69 | [02](jarvis-spec/02-memory-and-personality.md) |
| 12 | Short-term memory | 2 | S | 61 | [02](jarvis-spec/02-memory-and-personality.md) |
| 13 | Personal preferences | 2 | M | 11, 65 | [02](jarvis-spec/02-memory-and-personality.md) |
| 14 | Personalisation | 2 | M | 13, 18, 65 | [02](jarvis-spec/02-memory-and-personality.md) |
| 15 | Relationship context | 2 | M | 11, 64, 70 | [02](jarvis-spec/02-memory-and-personality.md) |
| 16 | Historical recall | 2 | M | 63, 64, 68 | [02](jarvis-spec/02-memory-and-personality.md) |
| 17 | Learning from corrections | 2 | M | 13, 66, 68 | [02](jarvis-spec/02-memory-and-personality.md) |
| 18 | Personality consistency | 2 | S | 13, 51 | [02](jarvis-spec/02-memory-and-personality.md) |
| 19 | Proactive assistance | 2 | M | 38, 46, 66 | [02](jarvis-spec/02-memory-and-personality.md) |
| 20 | Privacy awareness | 2 | M | 62, 69, 95 | [02](jarvis-spec/02-memory-and-personality.md) |
| 21 | Computer vision | 3 | L | 71, 72, 74 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 22 | Application awareness | 3 | M | 75, 80 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 23 | UI understanding | 3 | L | 72, 73, 74 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 24 | Mouse control | 3 | M | 23, 73, 91 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 25 | Keyboard control | 3 | M | 23, 91, 96 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 26 | Multitasking | 3 | L | 76, 81, 82 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 27 | File management | 3 | M | 78, 91, 93 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 28 | Browser control | 3 | L | 77, 91, 93 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 29 | System awareness | 3 | S | 74, 75, 80 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 30 | Workflow automation | 3 | L | 86, 87, 81, 88 | [03](jarvis-spec/03-computer-and-digital-control.md) |
| 31 | Natural voice interaction | 4 | M | 1, 39, 53 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 32 | Natural speech generation | 4 | M | 51, 53 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 33 | Conversational continuity | 4 | M | 2, 12, 61 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 34 | Interruptibility | 4 | M | 25, 32, 96 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 35 | Status communication | 4 | S | 42, 81 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 36 | Concise communication | 4 | S | 14, 18 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 37 | Adaptive communication | 4 | S | 14, 36, 65 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 38 | Proactive notifications | 4 | M | 35, 85 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 39 | Multiple input methods | 4 | M | 1, 21 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 40 | Multiple output methods | 4 | M | 32, 35, 38 | [04](jarvis-spec/04-communication-and-interaction.md) |
| 41 | Goal orientation | 5 | M | 56, 89, 42 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 42 | Self-monitoring | 5 | M | 80, 51 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 43 | Error detection | 5 | M | 42, 58 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 44 | Self-correction | 5 | M | 43, 57 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 45 | Adaptive behaviour | 5 | M | 57, 80, 87 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 46 | Predictive assistance | 5 | M | 64, 85 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 47 | Environmental awareness | 5 | M | 29, 75, 80 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 48 | Security awareness | 5 | M | 91, 93, 94 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 49 | Trustworthiness | 5 | M | 58, 89, 97, 42 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 50 | Human partnership | 5 | M | 81, 90, 96, 100 | [05](jarvis-spec/05-autonomy-and-reliability.md) |
| 51 | Central brain architecture | 1 | L | None | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 52 | Model independence | 1 | M | 51 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 53 | Local-first intelligence | 1 | M | 52, 55 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 54 | Cloud intelligence | 1 | M | 52 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 55 | Intelligent model routing | 1 | M | 52, 59 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 56 | Task planning engine | 1 | M | 51, 52 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 57 | Dynamic replanning | 1 | M | 56, 58 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 58 | Reasoning verification | 1 | M | 51, 56 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 59 | Tool selection | 1 | M | 52 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 60 | Parallel reasoning | 1 | M | 59, 51 | [06](jarvis-spec/06-the-intelligence-engine.md) |
| 61 | Working memory | 2 | S | 51 | [07](jarvis-spec/07-memory-architecture.md) |
| 62 | Persistent memory | 2 | M | 51 | [07](jarvis-spec/07-memory-architecture.md) |
| 63 | Semantic memory search | 2 | M | 62, 53 | [07](jarvis-spec/07-memory-architecture.md) |
| 64 | Episodic memory | 2 | M | 62, 42 | [07](jarvis-spec/07-memory-architecture.md) |
| 65 | Preference memory | 2 | S | 62 | [07](jarvis-spec/07-memory-architecture.md) |
| 66 | Memory prioritisation | 2 | S | 63, 61 | [07](jarvis-spec/07-memory-architecture.md) |
| 67 | Memory expiration | 2 | S | 62, 66 | [07](jarvis-spec/07-memory-architecture.md) |
| 68 | Memory correction | 2 | S | 62, 69 | [07](jarvis-spec/07-memory-architecture.md) |
| 69 | Memory controls | 2 | M | 62 | [07](jarvis-spec/07-memory-architecture.md) |
| 70 | Memory isolation | 2 | M | 62, 91 | [07](jarvis-spec/07-memory-architecture.md) |
| 71 | Advanced screen perception | 3 | L | 74, 80 | [08](jarvis-spec/08-computer-intelligence.md) |
| 72 | Accessibility integration | 3 | M | 75 | [08](jarvis-spec/08-computer-intelligence.md) |
| 73 | Semantic targeting | 3 | L | 72, 74 | [08](jarvis-spec/08-computer-intelligence.md) |
| 74 | Spatial awareness | 3 | S | 75 | [08](jarvis-spec/08-computer-intelligence.md) |
| 75 | Application identification | 3 | S | None | [08](jarvis-spec/08-computer-intelligence.md) |
| 76 | Multi-application orchestration | 3 | L | 59, 81, 82 | [08](jarvis-spec/08-computer-intelligence.md) |
| 77 | Browser intelligence | 3 | L | 72, 73, 91 | [08](jarvis-spec/08-computer-intelligence.md) |
| 78 | File intelligence | 3 | L | 62, 63 | [08](jarvis-spec/08-computer-intelligence.md) |
| 79 | System diagnostics | 3 | M | 29, 51 | [08](jarvis-spec/08-computer-intelligence.md) |
| 80 | Live state tracking | 3 | M | 75 | [08](jarvis-spec/08-computer-intelligence.md) |
| 81 | Multi-step execution | 5 | L | 56, 42, 58 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 82 | Task queues | 5 | M | 81, 61 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 83 | Task prioritisation | 5 | S | 82, 90 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 84 | Background processing | 5 | M | 82 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 85 | Event-driven intelligence | 5 | M | 80, 82 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 86 | Workflow learning | 5 | L | 64, 81, 90 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 87 | Workflow execution | 5 | M | 86, 81, 91 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 88 | Failure recovery | 5 | M | 43, 44, 57 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 89 | Outcome verification | 5 | M | 58, 80 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 90 | Human approval checkpoints | 5 | M | 48, 91, 96 | [09](jarvis-spec/09-autonomous-agent-capabilities.md) |
| 91 | Central safety gate | 6 | L | 51, 59 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 92 | Permission management | 6 | M | 29, 79, 91 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 93 | Sensitive action protection | 6 | M | 91 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 94 | Credential protection | 6 | M | 51, 91 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 95 | Data-sharing transparency | 6 | M | 53, 54, 97 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 96 | Kill switch | 6 | M | 82, 84, 51 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 97 | Action audit trail | 6 | M | 69, 91 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 98 | Resource optimisation | 7 | M | 55, 82 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 99 | Reliability testing | 7 | M | 43, 88, 96, 97 | [10](jarvis-spec/10-safety-security-and-performance.md) |
| 100 | User sovereignty | 6 | M | 69, 92, 95, 96 | [10](jarvis-spec/10-safety-security-and-performance.md) |
