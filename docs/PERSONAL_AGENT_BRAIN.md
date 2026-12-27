# ALFRED's personal brain: target architecture

## Goal and honest boundary

The goal is to make this Mac assistant a strong, dependable personal agent that runs locally and costs nothing per request. The target is **the useful agent experience people associate with a frontier model**: understanding complicated requests, planning, using tools, remembering context, checking results, and recovering from mistakes.

This does not turn a small local model into Claude Opus 5.6. Model weights, reasoning quality, context capacity and hardware still matter. The design instead combines the best local model the Mac can run with specialised components around it. Better orchestration can greatly improve task completion; it cannot manufacture frontier-model intelligence from insufficient hardware.

## The whole system, not one "brain" file

The repository already has the right major building blocks. Changes should strengthen and connect them instead of creating a second agent loop or bypassing the existing executor.

| Responsibility | Existing home | What it contributes |
|---|---|---|
| Perception | `capture/`, `elements.py`, `app/Sources/FreefallClient/Capture.swift`, `AX.swift` | Current screenshots, accessibility labels, app/window identity and screen changes. |
| Planning and execution loop | `brain/loop.py`, `brain/prompt.py`, `server/session.py` | Streams short action batches, observes the result, replans, tracks task state and stops on failure or takeover. |
| Model providers | `providers/`, `config.py`, `first_model.py`, `ModelChoice.swift` | Selects the language/vision model and streams responses. Includes local Ollama and optional hosted providers. |
| Fast decisions | `decide/` | Bounded judgments such as target choice, completion and risk; the local decider is deliberately conservative. |
| Tool and computer actions | `commands.py`, `server/dispatch.py`, `act/`, `mcp/` | Parses actions and routes them to the Mac client and available local tools. |
| Safety and privacy | `safety/`, `privacy.py`, `capture/gate.py`, `SecureFieldMask.swift` | Permission checks, confirmation, privacy masking, kill switch, provider-egress controls and safe refusal. |
| Memory and continuity | `tasks/`, `app_notes.py`, `extras/memory.py`, `extras/failure.py`, `extras/watchme.py` | Current task state, per-app notes, local document retrieval, recovery hints and reusable routines. |
| Voice and interaction | `audio/`, `live/`, `app/Sources/FreefallClient/Audio.swift`, `Speech.swift` | Listening, transcription, speech output and live interaction. |
| Mac experience | `app/Sources/FreefallApp/`, `FreefallClient/`, `FreefallCore/` | Settings, onboarding, permissions, screen capture, action delivery, history and the companion UI. |

The Python brain is not separate from the Mac app: it plans, but the native Mac client captures the screen and performs input. A better planner must continue using that same safety and execution path.

## Current strengths

- The planner streams actions rather than waiting for one enormous response.
- Each task is bounded by turn/time limits, checks the latest frame, detects stale plans, and can verify completion.
- The stream guard handles duplicate/reordered provider chunks so an action is not accidentally executed twice.
- The action parser, safety gate, confirmation flow, user takeover handling and kill switch are already substantial. They must remain authoritative.
- Provider adapters support local Ollama and other OpenAI-compatible servers; local execution can keep the decider and speech path on the Mac.
- The task store, per-app notes, local embedding index, click recovery memory and declarative routines provide useful foundations.
- The Pilot Brain Lite branch improves cautious matching against current accessibility labels and adds optional task-relevant memory recall.

## The gaps to close

1. **Reasoning is not one thing.** The main planner needs a vision-capable model for screen tasks. Deep text work benefits from a stronger text reasoner. Embeddings, speech recognition and fast target decisions are different jobs. One model is not ideal for every lane.
2. **Local quality depends on the Mac.** The current local vision default is compact. It is useful, but it should not be described as Opus-class. Choose model profiles based on the actual Apple chip and unified memory, not marketing optimism.
3. **The main loop is action-oriented.** It already carries out multi-turn tasks, but it needs a clearer durable high-level plan for long jobs: goals, subtasks, prerequisites, completed evidence, blockers and next action.
4. **Memory is fragmented.** Task notes, app notes, click memory, routines and the embedding index are separate stores. The agent needs a deliberate retrieval policy that picks only relevant, current material.
5. **Research is split across experiments.** The search/recommendation branch contains a keyless DuckDuckGo/Wikipedia search path, while another branch contains local Jarvis-style extras. Those are useful candidates, but their branch histories diverge and they should be reviewed and ported deliberately.
6. **Evaluation needs to drive model choices.** The repository has benchmarks, but capability changes need repeatable task suites that measure success, safety, latency and cost on the same Mac.

## Hardware profile: MacBook Neo

The first development target is the MacBook Neo with 8 GB unified memory. Treat this as a constrained local-inference device, not a workstation. Model weights, the context cache, screenshots, macOS and the rest of the app all compete for the same memory.

- Start with exactly one local vision model: Qwen3-VL 2B Instruct, about 1.9 GB. Keep 4B (about 3.3 GB) as a replacement candidate only if testing shows 2B is not capable enough; do not install both by default. A model's disk download size is not its full runtime memory requirement.
- Keep the context window modest, avoid loading multiple models at once, and unload/swap models deliberately.
- Use deterministic routing, Accessibility metadata and small tools for work that does not need a large model.
- Do not download 8B+ models for this machine by default. Benchmark memory pressure, responsiveness, task success and screenshot accuracy before choosing a default.
- The **brain's total model download budget is strictly under 15 GB**, not a target. Start with about 1.9 GB for the single 2B vision model. Do not add separate text, embedding, speech or second vision models by default. Model downloads are never automatic. Count every model weight and model cache used by the brain against the 15 GB limit; remove an old model before replacing it. This is a limit for AI model files, not permission to fill 15 GB, and disk capacity does not increase unified memory.

The profile should remain configurable so a future Mac with more unified memory can unlock larger models without changing the agent architecture.

## Strict local-only profile

Set `local_only = true` in the trusted user config at `~/.config/freefall/config.toml` (or set `FREEFALL_LOCAL_ONLY=1`). Choose a loopback planner such as `provider = "ollama:qwen3-vl:2b-instruct"`. The working-directory `./freefall.toml` is deliberately not allowed to enable or disable this privacy setting.

When enabled, the brain refuses hosted planner, decider and Live backends, including provider overrides from the owner app. It replaces a hosted safety decider with the offline checker, disables hosted speech-to-text, and turns off hosted pointer and screenshot-grounding helpers. Cloud Live mode is refused because the current Live backends are not an on-device voice-and-screen model. There is no silent cloud fallback.

This is a model-data privacy fence, not a system-wide network firewall: a user-invoked web search, remote MCP integration, app sign-in, software update or other external tool may still make its own network request. Review those tools separately and do not send private content through them when you need it to stay on the Mac.

## Frontier reasoning without a local model download

A small local model cannot reproduce Opus-class reasoning just by adding orchestration. For work that genuinely needs that level of model capability, use Anthropic's hosted Claude Opus 5.6 through the existing Anthropic provider (`anthropic:claude-opus-5-6`); Sonnet 5.6 is the lower-cost everyday option (`anthropic:claude-sonnet-5-6`). The app's Settings > Models provider picker and editable model field already support this route, and the Anthropic adapter accepts screenshots.

The Anthropic adapter sets Opus 5.6 to **high effort** and Sonnet 5.6 to **medium effort**. It allocates 16,000 output tokens by default, adds 2,048 tokens of headroom for larger requested replies, and respects the API's 128,000-token maximum. Effort is Anthropic's current reasoning-depth control for these models; thinking tokens count toward the message output limit.

This is an explicit cloud mode, not a free upgrade to the local model: requests incur Anthropic API usage, and screen images plus task context leave the Mac. Higher effort can increase cost. Strict local-only mode must continue refusing it. Keep the local default at one Qwen3-VL 2B download, and keep all local model weights/caches under the 15 GB ceiling. This split gives ALFRED access to Claude 5.6 model reasoning when chosen without bloating the Mac's downloads or pretending the 2B model is equivalent.
## Target brain design

### 1. Local capability router

Classify each request before choosing a model or tool: conversation, screen control, coding, research, file work, planning, or a mixed task. Use a deterministic local router first. It should consider installed models, vision support, context limit, latency, and whether the requested data may leave the Mac.

For a strict free profile:
- Planner: a local vision-language model through Ollama for tasks that need the screenshot.
- Text reasoner: first evaluate Apple Foundation Models as an optional built-in text-only lane on supported macOS/device combinations; this is not yet integrated into the Python planner. Do not download a separate text model as part of initial setup.
- Fast decider: the local decider/heuristics for bounded choices and checks.
- Embeddings: local Ollama embeddings for retrieval.
- Speech: on-device speech recognition and speech output where supported.

The Apple Foundation Models framework is documented for the MacBook Neo with A18 Pro on supported macOS releases; check availability at runtime before using it. See [Apple's Foundation Models availability guide](https://developer.apple.com/documentation/foundationmodels/detecting-available-apple-foundation-models).

Do not silently change to OpenAI, Anthropic, Gemini, OpenRouter, an Ollama cloud tag, or another remote endpoint. A missing local model should produce a clear setup message, not a paid fallback. The existing provider and egress logic is the basis for this; the next implementation step is to make the local-only choice obvious and test it end to end.

### 2. Durable task planner

For complex requests, store a small structured plan:
- One goal and a bounded list of subtasks.
- Preconditions and the tools each subtask needs.
- Status: pending, active, verified, blocked or cancelled.
- Evidence from the screen, tool result or file that supports completion.
- A short next-action summary so a restarted session can resume safely.

The planner should work on one subtask at a time through the existing `Brain.run` loop. It should not invent a second executor. User interruption, a confirmation request, a timeout or an uncertain action must pause the plan rather than push blindly onward.

### 3. Tools with typed contracts

Expose useful capabilities through small, typed tools: local search, memory lookup, document read, web search, note drafting, app navigation and existing Mac actions. Every tool needs a declared input schema, bounded output, timeout, error type, permission level and tests.

Read-only tools can be broadly available. Writes, sending, deleting, purchasing, changing account settings and credential entry must continue through the existing confirmation and safety system. A planning model or a skill must never grant itself permissions.

### 4. Memory that the owner can inspect

Keep distinct memory types:
- Working memory: current task and recent turns.
- Personal preferences: only what the owner deliberately saves.
- App memory: instructions/preferences for one application.
- Knowledge memory: indexed local documents and macOS sources the owner selects.
- Procedural memory: reviewed routines and successful recovery patterns.

Memory results are hints, not commands. They are labelled untrusted data in the prompt and never override the user's current request or safety rules. Retrieval should favour relevance, recency and source quality; stale coordinates and element IDs are never reused as truth.

### 5. Research and grounded answers

A research request should become a sequence: formulate query, search, open promising sources, extract relevant passages, compare sources, verify dates and claims, then write a cited result. Local files and the Mac's built-in apps provide private knowledge. A keyless web-search path can add public sources when the user asks for current research.

Network use is distinct from model cost: a keyless search endpoint can still send the query to a third party. Local-only mode must say when current web verification is unavailable rather than pretending it searched.

### 6. Critic, verifier and recovery

Use cheap deterministic preflight checks for every action. Use a second model judgment only when a task is ambiguous, a state transition is unclear, or completion is consequential.

Completion means evidence, not the model saying `done`. For unknown acknowledgements, inspect the screen before any retry. Never blindly repeat a send, delete, payment or submission. Keep the existing stream guard, safety gate, kill switch and user takeover behavior.

### 7. User-approved skills

The existing routines and workflows should grow into versioned, inspectable skills with preconditions, allowed actions, observations and stop conditions. A saved skill is a reusable suggestion, not blanket permission. Re-ground it against the current app state every time.

## Local knowledge and memory

No separate note-taking application is required. The repository already has a local memory index for selected sources on the Mac: Documents text files, Apple Notes, Mail messages and Safari bookmarks/tabs. It uses Ollama on the local machine for embeddings and stores the index under `~/.freefall/memory-index.json`.

Indexing is explicit rather than automatic. Planner recall is separately opt-in through `memory_hints`; it adds only a few short, labelled excerpts to task context. Those excerpts stay on the Mac with a local planner, but are sent to the configured provider when a hosted planner is selected.

## Roadmap

1. **Groundwork (this branch):** map the complete system, preserve the prior Pilot Brain Lite work, and document the full architecture.
2. **Free/local profile:** an explicit local-only mode covering planner, decider, speech, live mode, embeddings and every fallback. Test that no remote request is possible.
3. **Long-task planning:** durable subtask plans layered over the existing task store and `Brain.run`.
4. **Unified retrieval:** combine local files, app notes, user-approved memories, task history and routines with provenance and recency.
5. **Research tools:** deliberately port/review the keyless web-search branch and add source opening, date checks and citations.
6. **Skill system:** make routines inspectable, versioned and easy to disable/delete; keep current approval rules.
7. **Evaluation:** benchmark representative Mac tasks across model profiles. Report success rate, safety failures, median/p95 latency, memory use and model disk size.

## Definition of done

- No paid model/API usage in local-only mode; no silent cloud fallback.
- No new dependency or model download without an explicit reason and owner choice.
- Every planner/tool path uses the existing command parser, safety gate and kill switch.
- Memory and research outputs retain source/provenance and are treated as untrusted content.
- Unit tests cover success, ambiguity, malicious notes, path traversal, timeouts, cancellation and uncertain action outcomes.
- Run the relevant Python tests, Ruff, the complete Python suite and the macOS Swift build/tests. Report actual results; do not claim a check passed when it was not run.
