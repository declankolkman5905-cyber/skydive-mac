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
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [licenses/Opensky-MIT.txt](licenses/Opensky-MIT.txt): attribution and license texts.
- `freefall doctor --json` prints a machine-readable setup report (`healthy`, checks with `ok`, `missing` or `warn`, and fixes), with tests in `tests/test_doctor_json.py`. openSkydive's voice-intent protocol is still a next step. No openSkydive files are copied yet.

The language data, Python dict and Swift picker are kept in sync by `tests/test_language_catalog.py`. On Apple silicon, `make app` builds `Freefall.app`, and the Python tests and targeted Swift tests pass locally. Live desktop use (permission prompts, overlay rings, pointer control) still needs a check by hand before you rely on it.

## Free extras built into this fork

These extras add no paid service, key or subscription. They use macOS Accessibility, AppleScript, local files, **local Ollama** and free keyless HTTPS web search (DuckDuckGo and Wikipedia) only. Remote Ollama URLs are refused before any request is sent.

```bash
ollama pull llama3.2               # free local brain for homework and memory search
ollama pull nomic-embed-text        # free local embeddings
.venv/bin/python -m freefall.extras mode suit
.venv/bin/python -m freefall.extras homework "Explain fractions"
.venv/bin/python -m freefall.extras memory index
.venv/bin/python -m freefall.extras memory search tax receipt
.venv/bin/python -m freefall.extras routine teach Invoices --seconds 20
.venv/bin/python -m freefall.extras heartbeat --allow battery,meetings --save
.venv/bin/python -m freefall.extras call Maya        # add --call to open FaceTime
.venv/bin/python -m freefall.extras workflow save email 'open "Mail"' 'type "Hello {value}"'
.venv/bin/python -m freefall.extras workflow run email --value Maya
.venv/bin/python -m freefall.extras search "best pizza dough"
.venv/bin/python -m freefall.extras recommend "a movie"
.venv/bin/python -m freefall.extras research "local voice agents" --web
.venv/bin/python -m freefall.extras diag
.venv/bin/python -m freefall.extras lang fr
```

After `make app`, `freefall-extras` is the same command.

- **On-screen rings.** Before a piloted click, double-click, drag or pointer preview, the overlay draws a short glowing gold ring over the real control and keeps flying the pointer to it. Frames come from the Accessibility snapshot; code is in `app/Sources/FreefallClient/ClientSession.swift` and `UI/Overlay.swift`.
- **Watch me once.** `routine teach NAME --seconds 20` records clicks with a Quartz event tap and Accessibility hit-testing, then saves a named routine in the existing routine format (no typed text or secrets are stored). Review it with `routine show NAME`, remove it with `routine delete NAME`. In the app, say or type `run my NAME routine` (or `run NAME`) to replay a saved routine through the normal pilot and safety gate without a model.
- **Proactive heartbeat.** Battery-only by default. Meetings and unread mail are checked only after you allow them and save the rules with `heartbeat --allow battery,meetings --save` (or `--allow all --save`). It never opens Calendar or Mail and never reads the frontmost app. It respects quiet hours (default 22:00-08:00) and cooldowns; `heartbeat --off` saves an off state. Use `--watch 60` to check every minute. The Mac app's owner session runs it in the background with the saved rules; study mode silences it on its own.
- **Homework critic loop.** Outline, draft, self-critique and revise with local Ollama; the saved Markdown file includes a `## Teacher's notes` section in `~/.freefall/homework`.
- **Local memory search.** Indexes `~/Documents` text files, Apple Notes, Mail (`.emlx`) and Safari bookmarks/tabs with `nomic-embed-text`, then ranks results offline in `~/.freefall/memory-index.json`. In the app, say `search memory for ...` or `what was that file about ...` for a spoken local answer.
- **Failure replay.** Records which control worked for a click in `~/.freefall/click-memory.json` and gives the pilot a one-time retry hint (fresh screenshot, re-inspect, use the known control) only after safe failures such as `stale_target` or `no_target_app`.
- **Call mode.** `call NAME` builds a brief from your local memory index, finds a phone or email in Contacts, and opens a `facetime://` link only when you pass `--call`. In the app, say `brief me on NAME` for the local card, or `call NAME` to hear the brief and open the FaceTime app (no paid calling service).
- **Mode switches.** `mode suit`, `mode study`, `mode red alert` and `mode normal` save the active mode and print the HUD colour, spoken line, app list and rules; `study` sets quiet hours so proactive speech stays off on its own. In the app, say `suit up`, `study mode`, `red alert` or `normal` to switch the HUD accent and mode title, save `~/.freefall/mode.json` and run the mode's app actions.
- **Named workflows.** `workflow save NAME 'command' ['command', ...]` stores a short list of ordinary command lines (`open`, `type`, `press`, `say`, `wait`, `note`) in `~/.freefall/workflows.json`; put `{value}` inside a double-quoted argument to make the workflow take a value. `workflow run NAME --value Maya` prints the lines with the value filled in (`list`, `show NAME` and `delete NAME` manage them; the command line never runs anything itself). In the app, type or say `save workflow mail ["open \"Mail\"", "type \"Hi {value}\""]`, then `run workflow mail with Maya`, `list workflows` or `delete workflow mail`. The value is escaped for the quoted argument it goes into, so it stays literal text and can never add a command or a line; the rendered lines then go through the same parser and safety gate as any other command. A malformed save or an unknown verb is refused when saving, and is never saved half-checked.
- **Free web search and recommendations.** `search "query"` (also `websearch`) asks DuckDuckGo's HTML results page and falls back to the Wikipedia search API when there are no hits. `recommend "topic"` searches for the best picks on that topic. Both need no API key, no account and no paid service; they use HTTPS only, cap the reply size and time, and print title, site and snippet. In the app, say or type `search the web for ...`, `look up ... online`, `google ...` or `recommend ...` for a short spoken answer (the app only speaks; these run no command lines). `research TOPIC --web` adds the top web results to an offline research dossier. Code is in `src/freefall/extras/websearch.py`, with offline tests in `tests/test_extras_search.py`.
- **Jarvis-style extras.** `lang` picks or lists the talk-back language, `talkback "text"` plans a reply (`--speak` uses macOS `say`), `wake` stores wake phrases and tests a transcript, `home` bridges an allowlisted macOS Shortcut (`home run NAME --confirm` runs it; the default is a dry run), `draft email` and `draft event` save local reviewable drafts (never sent or added to Calendar), `research` builds an offline dossier, `diag` reports basic local health, and `control` looks up remembered pilot controls. They come from the `feat/freecode-jarvis-extras` branch, merged here; tests are in `tests/test_extras_jarvis.py`.
- **Pilot mode kept.** This branch keeps all original pilot-mode code (piloted click and pointer preview rings, on-screen targets, retry hint after safe failures, watch-me routines) in `app/Sources/FreefallClient/ClientSession.swift`, `src/freefall/server/dispatch.py`, `src/freefall/extras/failure.py` and `src/freefall/extras/watchme.py`; the web search and recommendation work does not change those files.
- **Barge-in.** The talk shortcut already stops the current narration before it listens, so you can cut the companion off and speak at any time.

Live permission prompts (Accessibility, Automation, Calendar, Contacts) and the overlay ring still need a quick check on a real Mac desktop. The Python extras have offline tests in `tests/test_extras_*.py` (including `tests/test_extras_wiring.py`), and the ring and mode skins have Swift tests in `app/Tests/FreefallClientTests/PilotRingTests.swift` and `ModeSkinTests.swift`.

## Models and cost

Freefall works with any model: OpenAI, Anthropic, Gemini, OpenRouter, your ChatGPT plan through Codex CLI, Ollama, LM Studio, vLLM or an OpenAI-compatible server. You can try it with the scripted demo model and no key:

```bash
make demo
```

Hosted models can cost money; local models do not. Read [README.md](README.md#what-leaves-your-computer) and [SECURITY.md](SECURITY.md) before you give it access to your screen or accounts.

## Sources

| Project | Use here | License |
| --- | --- | --- |
| [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall) | Base app and brain (fork) | MIT, see [LICENSE](LICENSE) |
| [saadkamal/opensky](https://github.com/saadkamal/opensky) | Language catalogue data and recommendations | MIT, see [licenses/Opensky-MIT.txt](licenses/Opensky-MIT.txt) |
| [ThinkFlowLab/openSkydive](https://github.com/ThinkFlowLab/openSkydive) | Ideas and paths for recommendations only | Apache-2.0, [upstream](https://github.com/ThinkFlowLab/openSkydive/blob/main/LICENSE) |
| OpenAI Skydive | Product this class of app is compared with; no OpenAI code or model is included | Proprietary |
