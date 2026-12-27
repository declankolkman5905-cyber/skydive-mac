# Local memory in task planning (opt-in)

`memory_hints` connects the existing local memory index (`freefall-extras memory index`) to the planner. It is off by default, so tasks never include local notes unless you turn it on.

## How to use it

1. Build the local index once (needs Ollama on this Mac with `nomic-embed-text`). The default command indexes Documents, Notes, Mail and Safari:

   ```bash
   .venv/bin/freefall-extras memory index
   ```

   To include an Obsidian vault, pass its folder explicitly and add `obsidian` to `--include`:

   ```bash
   .venv/bin/freefall-extras memory index --include documents,notes,mail,safari,obsidian --obsidian-vault "$HOME/Documents/Obsidian/Personal"
   ```

   Replace the example path with your actual vault folder. ALFRED does not search for vaults or scan one unless you name it.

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

At the start of each task, the brain asks local Ollama for one embedding of the task text, takes up to three matching chunks from `~/.freefall/memory-index.json`, and adds them to the planner prompt. Each excerpt shows its title, source (`documents`, `notes`, `mail`, `safari` or `obsidian`) and up to 240 characters of text. The block is labelled as private excerpts and as data, not instructions: the planner is told they never override the safety rules, and sends, deletes, payments and credentials still need confirmation. Format markers and line breaks are removed from excerpts.

The Obsidian collector is read-only. It indexes Markdown files from the selected vault, skips hidden files/folders, `.obsidian`, `.trash`, `.git`, symlinks and non-Markdown attachments, and stores only vault-relative note paths. It does not execute community plugins or edit notes. Re-run `memory index` when you want to refresh the index.

The excerpts never go into run logs. The existing safety gate and executor are unchanged.

## Privacy and cost

- Excerpts go only to the planner model you configured. If your planner is a hosted provider with an API key, the excerpts are sent to that provider, like your task and screenshots. With a local planner (Ollama or Demo), they stay on this Mac.
- Nothing is uploaded just by enabling the setting. No index is built automatically, no model is downloaded, and no packages or model weights are added. Embeddings are requested from Ollama on loopback only.
- If there is no index, nothing matches, or local Ollama is not running, the task runs with no memory hints.
- `freefall-extras memory clear` deletes the local index, and `memory_hints = false` turns the feature off again.

## Relevant code

- `src/freefall/extras/memory.py` — `collect_obsidian`, `recall` and `format_hits` reuse the saved index and local Ollama embeddings.
- `src/freefall/brain/loop.py` — `Brain` calls `memory_recall` at the start of a run and keeps the excerpts out of logs.
- `src/freefall/brain/prompt.py` — `build_context(memory=...)` adds the labelled, sanitized memory block.
- `src/freefall/config.py` and `src/freefall/server/session.py` — `memory_hints` opt-in setting and wiring.
- `src/freefall/extras/__main__.py` — `memory recall` preview command.
- `tests/test_memory_recall.py` — tests for recall, prompt safety, log privacy, config opt-in and the CLI preview.
