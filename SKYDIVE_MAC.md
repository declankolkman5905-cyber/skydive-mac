# skydive-mac: a macOS Skydive-style desktop agent

This repo is a macOS voice-and-screen desktop agent: tell it what to do by voice or text, and watch it click, type and scroll in your apps. It is an open-source alternative to OpenAI Skydive, which runs only in ChatGPT on macOS.

It is a fork of [Freefall](https://github.com/walidboulanouar/freefall) (MIT), a native Swift menu-bar app with a Python brain. This fork adds notes, data and improvements from [Opensky](https://github.com/saadkamal/opensky) (MIT) and references ideas from [openSkydive](https://github.com/ThinkFlowLab/openSkydive) (Apache-2.0). It is not affiliated with OpenAI, Freefall, Opensky or openSkydive.

The app keeps its upstream name `Freefall.app` in the source code and build output. Only the repository is named `skydive-mac`.

The original Freefall README is [README.md](README.md). It covers features, models, voice, safety, MCP and the command line in full.

## Run it on a Mac

Needs macOS 14 or later on Apple silicon, the Command Line Tools (`xcode-select --install`, no Xcode needed) and Python 3.11+ or [uv](https://docs.astral.sh/uv/).

```bash
xcode-select --install
git clone https://github.com/declankolkman5905-cyber/skydive-mac && cd skydive-mac
make app
open app/build/Freefall.app
```

`make app` puts the Python brain in `.venv`, builds `app/build/Freefall.app`, and signs it with a stable local identity so macOS keeps your permissions when you rebuild. If something is missing, run `make doctor` for plain-word fixes.

On first open, macOS asks for Screen Recording, Accessibility and Microphone access. Allow what you want; the app can point and explain with fewer permissions, and it can only click and type with Accessibility.

## What is different in this fork

- The Settings > Voice picker and the Python brain now offer **99 spoken languages** from Opensky plus **Detect automatically** (see [docs/LANGUAGES.md](docs/LANGUAGES.md) and [docs/languages-opensky.json](docs/languages-opensky.json)).
- [docs/RECOMMENDATIONS.md](docs/RECOMMENDATIONS.md): recommendations from comparing the three projects, with exact upstream paths.
- [docs/PERSONAL_AGENT_BRAIN.md](docs/PERSONAL_AGENT_BRAIN.md): the whole-agent architecture, honest local-model boundary and staged roadmap.
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [licenses/Opensky-MIT.txt](licenses/Opensky-MIT.txt): attribution and license texts.
- `freefall doctor --json` prints a machine-readable setup report (`healthy`, checks with `ok`, `missing` or `warn`, and fixes), with tests in `tests/test_doctor_json.py`. openSkydive's voice-intent protocol is still a next step. No openSkydive files are copied yet.

The language data, Python dict and Swift picker are kept in sync by `tests/test_language_catalog.py`. The Python doctor JSON tests and existing doctor tests pass locally in a Python 3.12 virtual environment. Everything else comes from upstream Freefall at commit `3e3ff81`. This fork has not been compiled on a Mac in this environment; run `make app` and `make test` before you rely on it.

## Optional free extras (not required for the core assistant)

These are add-ons, not requirements for the core voice-and-screen assistant. They add no paid service, key or subscription and use macOS Accessibility, AppleScript, local files and **local Ollama only**. Remote Ollama URLs are refused before any request is sent. On the 8 GB MacBook Neo, skip the extra model downloads below during initial setup: they are only needed for the optional homework and memory features. Each model adds disk use and may compete for unified memory when loaded.

```bash
# Optional only: install these if you decide to use homework drafting or memory search.
ollama pull llama3.2               # separate text model for the homework critic
ollama pull nomic-embed-text        # separate embedding model for local memory search
.venv/bin/python -m freefall.extras mode suit
.venv/bin/python -m freefall.extras homework "Explain fractions"
.venv/bin/python -m freefall.extras memory index
.venv/bin/python -m freefall.extras memory search tax receipt
.venv/bin/python -m freefall.extras routine teach Invoices --seconds 20
.venv/bin/python -m freefall.extras heartbeat --allow meetings,battery,mail
.venv/bin/python -m freefall.extras call Maya        # add --call to open FaceTime
.venv/bin/python -m freefall.extras workflow save email 'open "Mail"' 'type "Hello {value}"'
.venv/bin/python -m freefall.extras workflow run email --value Maya
```

After `make app`, `freefall-extras` is the same command.

- **On-screen rings.** Before a piloted click, double-click, drag or pointer preview, the overlay draws a short glowing gold ring over the real control and keeps flying the pointer to it. Frames come from the Accessibility snapshot; code is in `app/Sources/FreefallClient/ClientSession.swift` and `UI/Overlay.swift`.
- **Watch me once.** `routine teach NAME --seconds 20` records clicks with a Quartz event tap and Accessibility hit-testing, then saves a named routine in the existing routine format (no typed text or secrets are stored). Review it with `routine show NAME`, remove it with `routine delete NAME`. In the app, say or type `run my NAME routine` (or `run NAME`) to replay a saved routine through the normal pilot and safety gate without a model.
- **Proactive heartbeat.** Checks frontmost app, battery, next calendar event and unread mail, speaks only for what you allow, and respects quiet hours (default 22:00-08:00) and cooldowns. Use `--watch 60` to check every minute. The Mac app's owner session runs it every minute in the background; the current mode's quiet hours (study 08:00-23:59) also silence it.
- **Homework critic loop.** Optional; requires the separate `llama3.2` text model. Outline, draft, self-critique and revise with local Ollama; the saved Markdown file includes a `## Teacher's notes` section in `~/.freefall/homework`.
- **Local memory search.** Optional; requires the separate `nomic-embed-text` embedding model. Indexes `~/Documents` text files, Apple Notes, Mail (`.emlx`) and Safari bookmarks/tabs, then ranks results offline in `~/.freefall/memory-index.json`. In the app, say `search memory for ...` or `what was that file about ...` for a spoken local answer. Optional planner recall is off by default: set `memory_hints = true` in your config to add up to three matching excerpts to the planner prompt for each task, and preview them first with `.venv/bin/freefall-extras memory recall "query"`. See [docs/MEMORY_RECALL.md](docs/MEMORY_RECALL.md).
- **Failure replay.** Records which control worked for a click in `~/.freefall/click-memory.json` and gives the pilot a one-time retry hint (fresh screenshot, re-inspect, use the known control) only after safe failures such as `stale_target` or `no_target_app`.
- **Call mode.** `call NAME` builds a brief from your local memory index, finds a phone or email in Contacts, and opens a `facetime://` link only when you pass `--call`. In the app, say `brief me on NAME` for the local card, or `call NAME` to hear the brief and open the FaceTime app (no paid calling service).
- **Mode switches.** `mode suit`, `mode study`, `mode red alert` and `mode normal` save the active mode and print the HUD colour, spoken line, app list and rules; `study` also lists a blocklist and quiet hours. In the app, say `suit up`, `study mode`, `red alert` or `normal` to switch the HUD accent and mode title, save `~/.freefall/mode.json` and run the mode's app actions.
- **Named workflows.** `workflow save NAME 'command' ['command', ...]` stores a short list of ordinary command lines (`open`, `type`, `press`, `say`, `wait`, `note`) in `~/.freefall/workflows.json`; put `{value}` inside a double-quoted argument to make the workflow take a value. `workflow run NAME --value Maya` prints the lines with the value filled in (`list`, `show NAME` and `delete NAME` manage them; the command line never runs anything itself). In the app, type or say `save workflow mail ["open \"Mail\"", "type \"Hi {value}\""]`, then `run workflow mail with Maya`, `list workflows` or `delete workflow mail`. The value is escaped for the quoted argument it goes into, so it stays literal text and can never add a command or a line; the rendered lines then go through the same parser and safety gate as any other command. A malformed save or an unknown verb is refused when saving, and is never saved half-checked.
- **Barge-in.** The talk shortcut already stops the current narration before it listens, so you can cut the companion off and speak at any time.

Live permission prompts (Accessibility, Automation, Calendar, Contacts) and the overlay ring still need a quick check on a real Mac desktop. The Python extras have offline tests in `tests/test_extras_*.py` (including `tests/test_extras_wiring.py`), and the ring and mode skins have Swift tests in `app/Tests/FreefallClientTests/PilotRingTests.swift` and `ModeSkinTests.swift`.

## Models and cost

Freefall works with any model: OpenAI, Anthropic, Gemini, OpenRouter, your ChatGPT plan through Codex CLI, Ollama, LM Studio, vLLM or an OpenAI-compatible server. You can try it with the scripted demo model and no key:

```bash
make demo
```

Hosted models can cost money; local models do not. Read [README.md](README.md#what-leaves-your-computer) and [SECURITY.md](SECURITY.md) before you give it access to your screen or accounts.

### Lightweight, free local setup for MacBook Neo

The stronger local default is [Qwen3.5 2B Q4_K_M](https://ollama.com/library/qwen3.5:2b-q4_K_M), an open-weight multimodal reasoning model with vision, tool-use and built-in thinking. The quantized Ollama download is about **1.9 GB** and is Apache 2.0 licensed. It runs locally through Ollama; after the one-time download, inference does not require a paid API or send prompts to a model company.

Install Ollama, then pull this one model only when you are ready:

```bash
ollama pull qwen3.5:2b-q4_K_M
```

Qwen3.5 thinking is enabled by default in the brain for this model. The planner understands its `<think>...</think>` reasoning blocks and only executes commands from the final answer, not draft actions in the thinking. Other Ollama models keep the existing fast default unless the user opts in to thinking.

For the Neo's 8 GB unified memory, keep Ollama at **4K context and one request at a time**, and turn its cloud features off. In Terminal, run these once, then quit and reopen Ollama:

```bash
launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
launchctl setenv OLLAMA_NUM_PARALLEL 1
launchctl setenv OLLAMA_NO_CLOUD 1
```

Ollama already defaults to 4K on low-memory GPUs, but this pins the setting. ALFRED itself also starts with strict local-only routing: its planner, safety checker, speech and screen grounding do not silently call a paid service. These settings do not stop you from manually running the one `ollama pull` command above.

The Neo has 8 GB of unified memory, so a 2B model is a more comfortable fit. Ollama's small-memory default context is deliberately conservative; long-context work will be more limited than on a machine with more RAM. Keep only one main model loaded, leave optional Llama and embedding downloads off, and remove replaced weights rather than collecting models. The brain's total model-download budget is strictly **under 15 GB**; this is a ceiling, not a target. The model file size is not the same as its full runtime memory use.

ALFRED's local model provides useful reasoning and computer vision, but it does not become Claude Opus/Sonnet 5.6 just because the agent wrapper is better. The brain improves reliability with bounded context, tool contracts, fresh screen observations, safety checks, and verification. No paid API key is needed for this local profile.

## Sources

| Project | Use here | License |
| --- | --- | --- |
| [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall) | Base app and brain (fork) | MIT, see [LICENSE](LICENSE) |
| [saadkamal/opensky](https://github.com/saadkamal/opensky) | Language catalogue data and recommendations | MIT, see [licenses/Opensky-MIT.txt](licenses/Opensky-MIT.txt) |
| [ThinkFlowLab/openSkydive](https://github.com/ThinkFlowLab/openSkydive) | Ideas and paths for recommendations only | Apache-2.0, [upstream](https://github.com/ThinkFlowLab/openSkydive/blob/main/LICENSE) |
| OpenAI Skydive | Product this class of app is compared with; no OpenAI code or model is included | Proprietary |
