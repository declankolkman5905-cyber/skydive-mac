# Brain Architecture Roadmap

## Product goal

Make the Mac agent capable, quick and dependable without a large install or paid API usage by default. Fresh installs use one local multimodal model on loopback; hosted providers are available only after the user explicitly selects one and sees the cost and data-sharing disclosure.

This is a design roadmap, not a claim that every feature below exists today.

## Existing architecture to preserve

- `src/freefall/brain/loop.py`: shared planner loop. It streams complete command lines into the existing dispatch/safety path and observes the changed screen between turns.
- `src/freefall/brain/prompt.py`: platform-, mode- and capability-aware planner prompts and per-turn context.
- `src/freefall/decide/base.py`: bounded typed decision interface (predicate, choice and score), including image context where supported.
- `src/freefall/decide/local.py`: offline heuristic decision backend. This branch improves label matching for target grounding.
- `src/freefall/safety/gate.py`: central gate for commands. Preserve its existing refusal and confirmation rules; do not let a new planner, skill or memory system bypass it.
- `src/freefall/providers/`: model-agnostic hosted and local provider adapters.
- `src/freefall/config.py`: provider, decider, endpoint and key-environment configuration. Keys are read from the environment at call time, not stored in TOML.
- `src/freefall/extras/memory.py`: existing optional local document/notes search and embeddings via Ollama on loopback.
- `src/freefall/extras/modes.py`: existing small mode bundles (Normal, Suit up, Study, Red alert).

Do not build a parallel agent loop or a second command executor. Extend the existing interfaces.

## Proposed five-part brain

Treat these as responsibilities, not five heavyweight models:

1. **Perception and grounding** — use current screenshots and accessibility elements; map phrases to current, visible controls. Prefer exact accessibility targets over guessed pixels.
2. **Planner** — decompose a request into small steps and stream only the next few justified commands.
3. **Memory** — retrieve relevant, user-approved facts and successful workflow descriptions.
4. **Critic / verifier** — check whether a plan matches the task, whether the latest observation shows the expected effect, and whether a failed/unknown action may already have happened.
5. **Safety and execution** — the existing safety gate and executor remain authoritative. The critic can request a stop or replan, never grant itself permission.

The "brain" should be a routing and orchestration layer around existing providers, not one new giant model.

## Build sequence

### Phase 0 — finish and verify Pilot Brain Lite

- Keep `feat/pilot-brain-lite` isolated from `main`.
- Run `make ci-lint` and `pytest tests/test_local_decider.py` on a clean checkout.
- Confirm tests for: exact one-word label, multiword label, filler words, Unicode compatibility forms, inflection, obvious typo, no overlap, and tied candidates.
- Confirm no-match/tie returns no choice; callers must not silently select the first accessibility candidate.
- The offline target matcher supports only conservative, one-hop UI equivalents (Settings/Preferences, Search/Find, Back/Previous, Next/Continue, Close/Dismiss, Refresh/Reload); exact wording remains stronger than an alias.
- The planner prompt guides multi-step work through short observe–act–verify checkpoints without expanding the safety gate or assuming a command succeeded.
- Inspect CI failures individually. The dependency-review check can require repository dependency-graph permission; a 403 from that endpoint is not evidence of a dependency vulnerability.
- Do not merge while relevant tests or the Mac build are failing.

### Implemented slice — opt-in local memory in planning

- Set `memory_hints = true` (off by default; a working-folder `./freefall.toml` cannot turn it on) to let the planner prompt include up to three short excerpts from the existing local memory index that match the current task. Preview them with `freefall-extras memory recall "query"`. See [MEMORY_RECALL.md](MEMORY_RECALL.md).
- Excerpts go only to the configured planner provider and stay out of run logs. The safety gate, confirmations and the no-key Demo path are unchanged. No new packages, model weights or downloads.

### Phase 1 — local-first capability router

- Add a small routing decision based on task complexity and available capabilities.
- Common commands and deterministic decisions stay on-device.
- Use the configured vision planner only when the task needs screen understanding or multi-step reasoning.
- Use a hosted specialist only when configured, consented to and within an explicit per-task budget.
- Add an obvious setting for local-only mode and a visible indication when a hosted provider receives screen/audio/task data.
- Never silently switch providers if that would change the company receiving the user's screen.

### Phase 2 — spatial memory (careful, not stale coordinates)

- Store app identity, semantic element role, normalized label, nearby context and last-seen time; do not treat old coordinates or element IDs as permanent.
- At each use, reacquire the element from the current accessibility tree and validate it immediately before action.
- If the target moved, changed label, became covered or is ambiguous, ask or replan rather than reusing stale geometry.
- Keep memory local and opt-in; exclude passwords, secure fields, typed secrets and unnecessary screen text.
- Add tests for renamed controls, duplicate labels, window changes, app version changes and stale-element rejection.

### Phase 3 — critic and prediction / preview

- First implement deterministic preflight checks: command grammar, target still present, coordinate bounds, action class, confirmation requirement and task consistency.
- For risky or hard-to-reverse operations, show a plain-language preview and rely on the existing confirmation callback.
- A model critic may flag uncertainty or request another observation; it must not overrule the safety gate.
- Never retry an action reported as sent without acknowledgement unless the system can prove it did not execute. Unknown outcome means stop and inspect.
- Benchmark the extra latency; skip the critic for simple instant commands.

### Phase 4 — recovery brain

- Classify outcomes as succeeded, refused, failed-before-send, or sent-with-unknown-acknowledgement.
- For failed-before-send, explain the blocker and replan from a fresh screenshot.
- For unknown acknowledgement, observe the UI before deciding what happened. Never blindly repeat a send, delete, payment, submission or other non-idempotent action.
- Add deterministic fault-injection tests for popups, slow pages, stale targets, lost connections, cancellation and app focus changes.

### Phase 5 — user-approved reusable skills

- Store skills as versioned, declarative workflows (intent, preconditions, observations, allowed actions, stop conditions), not arbitrary executable code.
- Ask before saving a skill and let the user inspect, edit, disable and delete it.
- Re-ground every step in the current screen; a skill is a hint/template, not permission to act.
- Risky actions continue to require the existing confirmation rules every time.
- Start with low-risk workflows such as opening apps, arranging windows or preparing a draft without sending it.

## Hosted compute and API-key rules

- Do not ask the user to paste API keys into chat or commit them to the repo.
- Reuse the existing Keychain/environment-variable setup and provider adapters.
- Keep API-key values out of logs, diagnostics, crash messages and prompt context.
- Require explicit provider selection/consent before sending screen, audio or private app text to a hosted service.
- Show which provider receives the data; do not fall back to another provider silently.
- Add opt-in budget limits, request timeouts and clear cost warnings. An API key enables access; it does not make inference free.
- The default local model is Ollama `qwen3.5:2b` (about 2.7–3.1 GB, text and image input). Keep the working context modest on an 8 GB unified-memory Mac. It is the only model ALFRED should recommend by default.
- Do not bundle model weights or download them automatically. The user must install Ollama and explicitly run the one-time model pull.
- Do not install a separate embedding model for memory under the one-model budget; memory hints remain off until a no-extra-model retrieval path is approved.
- A hosted provider can incur charges. Never select one because an API key or CLI login happens to exist; the user must choose it explicitly.
- Keep the no-key Demo / deterministic local path useful and fully offline.

## Lightweight install rules

- Prefer the Python standard library and existing pinned dependencies.
- No new always-on daemon, model server or background download for the first version.
- Make optional heavyweight components opt-in and removable.
- Measure app bundle size, clean-install time, idle memory, per-turn memory and p50/p95 latency before and after each phase.
- Do not advertise that the Mac has more hardware compute than it does. Hosted inference is remote compute; local model inference uses the Mac's actual hardware.

## Definition of done for every phase

- Add offline unit tests and deterministic failure tests first.
- Preserve the existing safety gate and kill switch.
- Verify macOS behavior, then cross-platform compatibility if shared code is touched.
- Run the narrow tests, then the repository's full `make ci` gate.
- Report actual bundle/download-size and latency changes, not estimates presented as measurements.
- Update README/docs only after behavior is implemented and verified.
