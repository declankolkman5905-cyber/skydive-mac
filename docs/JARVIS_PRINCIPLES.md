# JARVIS Principles for Skydive

## The one rule

Skydive exists to be an intelligent, capable and reliable personal AI assistant. It should understand the user, reason through complex tasks, remember approved context, operate digital environments, learn from feedback and improve its ability to assist. It must remain lightweight, modular, transparent and secure. It should act autonomously within explicitly granted permissions, verify its work and preserve the user's ultimate control.

This is the target: not a chatbot that pretends to be JARVIS, but a real personal computer agent built around JARVIS-like capabilities.

## How to use this document

This document holds the 100 principles that guide Skydive. It has four parts:

1. The 50 JARVIS assistant principles (1-50).
2. The 50 Skydive engineering principles (51-100).
3. The architecture that connects the principles.
4. The order in which to build them.

Each principle is expanded in the [implementation specification](JARVIS_IMPLEMENTATION_SPEC.md). Each entry there has a feature, acceptance criteria, dependencies, tests, a stage and a size. `tests/test_jarvis_principles.py` checks that all 100 entries are present and complete.

## Part 1 - 50 JARVIS principles

These describe the ideal assistant.

### A. Intelligence and reasoning

1. **Natural understanding** - Understand ordinary human language, not just commands.
2. **Context awareness** - Understand what the user means based on the conversation.
3. **Complex reasoning** - Work through difficult problems logically.
4. **Task decomposition** - Break large requests into smaller tasks.
5. **Independent planning** - Develop a plan without requiring every step to be explained.
6. **Situational awareness** - Understand what is happening around the user digitally.
7. **Common-sense reasoning** - Recognise when something does not make sense.
8. **Decision-making** - Compare options and choose a suitable course of action.
9. **Uncertainty awareness** - Recognise when information is insufficient.
10. **Continuous improvement** - Improve its performance through feedback and evaluation.

### B. Memory and personality

11. **Long-term memory** - Remember useful information between sessions.
12. **Short-term memory** - Keep track of the current conversation and task.
13. **Personal preferences** - Learn how the user likes things done.
14. **Personalisation** - Adapt its responses and behaviour to the user.
15. **Relationship context** - Understand recurring people, projects and responsibilities.
16. **Historical recall** - Retrieve information from previous interactions.
17. **Learning from corrections** - Avoid repeating mistakes the user has corrected.
18. **Personality consistency** - Maintain a recognisable communication style.
19. **Proactive assistance** - Offer useful help before being explicitly asked, when appropriate.
20. **Privacy awareness** - Know what information should not be retained or exposed.

### C. Computer and digital control

21. **Computer vision** - Understand what appears on the screen.
22. **Application awareness** - Recognise which applications are open.
23. **UI understanding** - Identify buttons, fields, menus and other controls.
24. **Mouse control** - Move, click, drag and interact with the interface.
25. **Keyboard control** - Type, navigate and execute keyboard shortcuts.
26. **Multitasking** - Coordinate work across multiple applications.
27. **File management** - Find, organise, move and create files.
28. **Browser control** - Navigate websites and complete browser tasks.
29. **System awareness** - Understand relevant device state and available capabilities.
30. **Workflow automation** - Complete repetitive tasks with minimal user input.

### D. Communication and interaction

31. **Natural voice interaction** - Understand spoken requests.
32. **Natural speech generation** - Speak responses clearly.
33. **Conversational continuity** - Maintain context during back-and-forth interactions.
34. **Interruptibility** - Allow the user to stop or redirect it.
35. **Status communication** - Explain what it is doing.
36. **Concise communication** - Avoid unnecessary explanations.
37. **Adaptive communication** - Adjust explanations to the user's knowledge.
38. **Proactive notifications** - Alert the user about relevant events.
39. **Multiple input methods** - Support text, voice and visual input.
40. **Multiple output methods** - Support text, speech, notifications and visual feedback.

### E. Autonomy and reliability

41. **Goal orientation** - Focus on completing the requested outcome.
42. **Self-monitoring** - Monitor its own actions and progress.
43. **Error detection** - Recognise when something goes wrong.
44. **Self-correction** - Correct recoverable mistakes.
45. **Adaptive behaviour** - Adjust plans when circumstances change.
46. **Predictive assistance** - Anticipate likely needs using available context.
47. **Environmental awareness** - Account for changing application and system conditions.
48. **Security awareness** - Recognise potentially dangerous actions.
49. **Trustworthiness** - Be honest about what it has and has not accomplished.
50. **Human partnership** - Assist the user without trying to take away their control.

## Part 2 - 50 Skydive engineering principles

These describe how Skydive should be built.

### A. The intelligence engine

51. **Central brain architecture** - One shared reasoning architecture across Skydive.
52. **Model independence** - Support different AI providers without rebuilding the application.
53. **Local-first intelligence** - Handle suitable tasks locally whenever possible.
54. **Cloud intelligence** - Use optional hosted models for more demanding reasoning.
55. **Intelligent model routing** - Choose an appropriate model based on task complexity.
56. **Task planning engine** - Turn requests into structured plans.
57. **Dynamic replanning** - Update plans when new information appears.
58. **Reasoning verification** - Check whether conclusions are supported.
59. **Tool selection** - Select the appropriate available tool for a task.
60. **Parallel reasoning** - Run independent research or analysis tasks concurrently when safe.

### B. Memory architecture

61. **Working memory** - Maintain temporary information about active tasks.
62. **Persistent memory** - Store approved information across sessions.
63. **Semantic memory search** - Find relevant information by meaning.
64. **Episodic memory** - Recall previous tasks and their outcomes.
65. **Preference memory** - Store user-approved preferences.
66. **Memory prioritisation** - Give more importance to useful and relevant information.
67. **Memory expiration** - Allow outdated temporary information to expire.
68. **Memory correction** - Update inaccurate stored information.
69. **Memory controls** - Allow users to inspect, edit and delete stored information.
70. **Memory isolation** - Keep private information separated and protected.

### C. Computer intelligence

71. **Advanced screen perception** - Understand screenshots and changing interfaces.
72. **Accessibility integration** - Use macOS accessibility information to identify controls.
73. **Semantic targeting** - Find controls by their meaning and labels, not just coordinates.
74. **Spatial awareness** - Understand where interface elements are located.
75. **Application identification** - Identify the active application and window.
76. **Multi-application orchestration** - Coordinate workflows across applications.
77. **Browser intelligence** - Understand website structures and interactions.
78. **File intelligence** - Search and understand documents and files.
79. **System diagnostics** - Identify relevant system errors and limitations.
80. **Live state tracking** - Keep track of changes to the interface and environment.

### D. Autonomous agent capabilities

81. **Multi-step execution** - Complete tasks involving multiple actions.
82. **Task queues** - Manage several user-approved tasks.
83. **Task prioritisation** - Determine which task should happen first.
84. **Background processing** - Perform permitted work without blocking the interface.
85. **Event-driven intelligence** - React to relevant events instead of constantly polling.
86. **Workflow learning** - Turn approved successful workflows into reusable skills.
87. **Workflow execution** - Execute saved workflows with fresh checks.
88. **Failure recovery** - Recover from errors when safe.
89. **Outcome verification** - Confirm that the requested result actually happened.
90. **Human approval checkpoints** - Request approval when an action requires it.

### E. Safety, security and performance

91. **Central safety gate** - Every computer action passes through one authoritative safety system.
92. **Permission management** - Request only the permissions necessary.
93. **Sensitive action protection** - Protect payments, deletion, sending and other high-impact actions.
94. **Credential protection** - Securely handle API keys and private credentials.
95. **Data-sharing transparency** - Tell users when information is sent to hosted AI services.
96. **Kill switch** - Immediately stop active automation.
97. **Action audit trail** - Record useful information about actions and outcomes without exposing secrets.
98. **Resource optimisation** - Minimise unnecessary CPU, RAM, storage and network usage.
99. **Reliability testing** - Test normal behaviour, failures, interruptions and edge cases.
100. **User sovereignty** - The user remains in control of their device, data and assistant.

## Part 3 - How the 100 principles fit together

```mermaid
flowchart TD
    INPUT[Voice text visual input] --> PERCEPTION[Perception engine]
    PERCEPTION --> BRAIN[Central Skydive brain]
    BRAIN <--> MEMORY[Memory system]
    BRAIN --> PLANNING[Reasoning and planning]
    PLANNING --> ROUTER[Tool and model router]
    ROUTER --> LOCAL[Local AI]
    ROUTER --> CLOUD[Optional cloud AI with consent]
    ROUTER --> EXECUTOR[Action executor]
    EXECUTOR --> GATE[Central safety gate]
    GATE --> WORLD[Mac apps browser files]
    WORLD --> VERIFY[Verification and recovery]
    VERIFY --> BRAIN
    BRAIN --> OUTPUT[Voice text notifications visual feedback]
```

The critical design choice: memory, reasoning, tools and safety are separate responsibilities, but they work together through one central brain.

| Component | Responsibility | Main principles |
| --- | --- | --- |
| Interfaces and perception | Take in voice, text, images, screen, app and system state. | 6, 21-23, 29, 31, 39, 71-75, 80 |
| Central brain | Own the request cycle: context, plan, route, act, check, answer. | 51, 52, 55, 56 |
| Memory system | Keep working memory, approved long-term memory and search. | 11-20, 61-70 |
| Reasoning and planning | Break down goals, choose options, replan and check claims. | 1-10, 56-58, 60 |
| Tool and model router | Pick the right tool or model, local first, cloud only by consent. | 8, 53-55, 59 |
| Local and optional cloud AI | Run local models first and hosted models only when allowed. | 52-54, 95 |
| Action executor | Carry out plan steps against apps, files, browser and system. | 24-30, 76-78, 81 |
| Central safety gate | Allow, deny or require approval for every computer action. | 48, 91-94, 96, 97 |
| Verification and recovery | Check outcomes, detect errors, recover or stop honestly. | 41-49, 58, 88, 89 |
| Outputs | Answer by text, voice, notification and visual state. | 32-40 |

## Part 4 - Development order

Do not attempt to implement all 100 at once. That is how you get a giant codebase that looks impressive and breaks when you click a button. Build in eight stages:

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

Implement the foundational intelligence, memory and verification systems before chasing advanced autonomy. A system that can reliably plan, act, check its work and recover is much more impressive than one that can perform 500 actions but does not know whether it just broke something.

## Rules for every stage

1. Work on a feature branch. Do not merge to main without the user's approval.
2. One principle per pull request, or a small vertical slice. Name the principle numbers and the acceptance criteria it meets.
3. Add or update the tests named in the specification. Keep automated tests offline and deterministic with fake models and fixture data.
4. No new Swift library, no new Python package, no paid API, no telemetry and no secret. Ask the user first if one seems needed.
5. Local by default. Hosted AI is opt-in, and each hosted call shows what data leaves the device.
6. Every computer action goes through the central safety gate (principle 91). No feature bypasses it.
7. No API key, secret or personal data in the repo, logs, memory or tests.
8. Check UI, permissions and live automation on a real Mac before marking a UI principle complete.
9. Keep the system lightweight, modular, transparent and secure.
10. When in doubt, stop and ask the user. The user keeps final control.

## Part 5 - Implementation specification

See [JARVIS_IMPLEMENTATION_SPEC.md](JARVIS_IMPLEMENTATION_SPEC.md) for the build-ready format. Each of the 100 principles has its own entry in one of the ten files under `docs/jarvis-spec/`.

- [01-intelligence-and-reasoning.md](jarvis-spec/01-intelligence-and-reasoning.md): principles 1-10.
- [02-memory-and-personality.md](jarvis-spec/02-memory-and-personality.md): principles 11-20.
- [03-computer-and-digital-control.md](jarvis-spec/03-computer-and-digital-control.md): principles 21-30.
- [04-communication-and-interaction.md](jarvis-spec/04-communication-and-interaction.md): principles 31-40.
- [05-autonomy-and-reliability.md](jarvis-spec/05-autonomy-and-reliability.md): principles 41-50.
- [06-the-intelligence-engine.md](jarvis-spec/06-the-intelligence-engine.md): principles 51-60.
- [07-memory-architecture.md](jarvis-spec/07-memory-architecture.md): principles 61-70.
- [08-computer-intelligence.md](jarvis-spec/08-computer-intelligence.md): principles 71-80.
- [09-autonomous-agent-capabilities.md](jarvis-spec/09-autonomous-agent-capabilities.md): principles 81-90.
- [10-safety-security-and-performance.md](jarvis-spec/10-safety-security-and-performance.md): principles 91-100.

Start with Stage 1. Do not start Stage 2 until the Stage 1 acceptance tests pass on a real Mac.
