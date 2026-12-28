# Local memory in task planning (opt-in)

`memory_hints` connects the existing local memory index (`freefall-extras memory index`) to the planner. It is off by default, so tasks never include local notes unless you turn it on.

## How to use it

1. Build the local index once (needs Ollama on this Mac with `nomic-embed-text`):

   ```bash
   .venv/bin/freefall-extras memory index
   ```

2. Preview the exact excerpts a planner would get:

   ```bash
   .venv/bin/freefall-extras memory recall "tax receipt"
   ```

3. Turn it on in your own config, `~/.config/freefall/config.toml` (or the environment variable `FREEFALL_MEMORY_HINTS=1`):

   ```toml
   memory_hints = true
   ```

   A `./freefall.toml` file in a cloned repository cannot turn this on.

## What the planner gets

At the start of each task, the brain asks local Ollama for one embedding of the task text, takes up to three matching chunks from `~/.freefall/memory-index.json`, and adds them to the planner prompt. Each excerpt shows its title, source (`documents`, `notes`, `mail` or `safari`) and up to 240 characters of text. The block is labelled as private excerpts and as data, not instructions: the planner is told they never override the safety rules, and sends, deletes, payments and credentials still need confirmation. Format markers and line breaks are removed from excerpts.

The excerpts never go into run logs. The existing safety gate and executor are unchanged.

## Spatial workflow memory

The Mac app can also remember successful workflows without an embedding model. When Memory is enabled, only a completed task explicitly started by the user may teach a routine. Each saved routine contains the target app, task label, and safe accessibility action/role/label references. It never saves screen coordinates, screenshots, control values or arbitrary typed text.

The file is `~/.freefall/spatial-memory.json`, stored in the same private folder as the other memory files (folder 0700, file 0600). At most 16 routines are kept; a short summary of the three newest is shared with the selected planner. These hints are stale references, not commands: ALFRED must find controls again in the current screenshot/accessibility tree, and plan normally if a control moved, changed or is ambiguous. The ordinary safety gate and confirmation rules still apply.

Turning Memory off stops learning and sharing workflow hints. **Clear memory** deletes both ordinary memory and spatial workflow memory. No embedding model, extra model download, package or cloud service is required.

## Privacy and cost

- Excerpts go only to the planner model you configured. If your planner is a hosted provider, the excerpts are sent to that provider, like your task and screenshots. With the local Ollama planner, they stay on this Mac.
- This embedding-based memory index requires a separate local embedding model (`nomic-embed-text`). It is optional and is **not** part of ALFRED's one-model default. Do not install it under the 15 GB model budget unless the user explicitly approves the extra model.
- Nothing is uploaded just by enabling the setting. No index is built automatically, no model is downloaded, and no packages or model weights are added.
- If there is no index, nothing matches, or local Ollama is not running, the task runs with no memory hints.
- `freefall-extras memory clear` deletes the local index, and `memory_hints = false` turns the feature off again.

## Relevant code

- `src/freefall/extras/memory.py` — `recall` and `format_hits` reuse the saved index and local Ollama embeddings.
- `src/freefall/brain/loop.py` — `Brain` calls `memory_recall` at the start of a run and keeps the excerpts out of logs.
- `src/freefall/brain/prompt.py` — `build_context(memory=...)` adds the labelled, sanitized memory block.
- `src/freefall/config.py` and `src/freefall/server/session.py` — `memory_hints` opt-in setting and wiring.
- `src/freefall/extras/__main__.py` — `memory recall` preview command.
- `tests/test_memory_recall.py` — tests for recall, prompt safety, log privacy, config opt-in and the CLI preview.
