# Recommendations for skydive-mac

These come from comparing [Freefall](https://github.com/walidboulanouar/freefall), [Opensky](https://github.com/saadkamal/opensky) and [openSkydive](https://github.com/ThinkFlowLab/openSkydive), and from Freefall's own roadmap. Paths written as `app/...` or `bridge/...` are in those upstream repos, not in this fork.

## Added in this fork

1. Third-party notices and the Opensky MIT license text.
2. A 99-code Whisper language catalogue from Opensky in [languages-opensky.json](languages-opensky.json), wired into the Mac app picker and the Python brain, with a parity test in `tests/test_language_catalog.py`.
3. This recommendation list.
4. A root guide ([SKYDIVE_MAC.md](../SKYDIVE_MAC.md)) and a clearer repo description so the macOS purpose is obvious.
5. `freefall doctor --json`: one JSON object with `healthy`, `checks` (`name`, `status` is `ok`, `missing` or `warn`, `text`, `fix`), `fixes` and `notes`. It works with `--ping` and exits 1 when a fix is needed. The code is in `src/freefall/doctor_json.py`, with tests in `tests/test_doctor_json.py`.
6. Free local extras in `src/freefall/extras/` (`python -m freefall.extras`, console script `freefall-extras`): gold on-screen target rings, "watch me once" routines, proactive heartbeat, homework critic loop, local Ollama memory search, failure replay memory, call mode, mode switches and named workflows with one literal value (`save workflow NAME [...]`, `run workflow NAME with value`, `list workflows`, `delete workflow NAME`; code in `src/freefall/extras/workflows.py`, tests in `tests/test_extras_workflows.py` and the session wiring test in `tests/test_extras_wiring.py`). They use only macOS frameworks and local Ollama (remote URLs are refused), with tests in `tests/test_extras_*.py` and `app/Tests/FreefallClientTests/PilotRingTests.swift`. See [SKYDIVE_MAC.md](../SKYDIVE_MAC.md#free-extras-built-into-this-fork).
7. Free web search and spoken recommendations, plus the merged Jarvis-style extras on branch `feat/pilot-recommend-search`: `src/freefall/extras/websearch.py` uses DuckDuckGo's HTML results with Wikipedia as a keyless fallback (`search`/`websearch` and `recommend` commands; say `search the web for ...`, `look up ... online`, or `recommend ...` in the app, with or without a wake prefix such as `Jarvis,`; the hands-free `converse` flow routes the same phrases). HTTPS only, with size, timeout and query limits; `research --web` adds web results to a dossier and keeps the local dossier with a clear warning if the web lookup fails. The branch also merges `feat/freecode-jarvis-extras` (language talk-back, wake phrases, allowlisted smart-home Shortcuts, local email and `.ics` drafts, offline research dossiers, diagnostics `diag`) and keeps all original pilot-mode code. Tests are in `tests/test_extras_search.py`, `tests/test_extras_voice.py`, `tests/test_extras_wiring.py` and `tests/test_extras_jarvis.py`.

## Next steps, highest value first

1. **Translated setup guides.** Pick the 74 translated Opensky guides under `docs/languages/` that match the new picker, and adapt them to the Freefall setup steps.
2. **One-window-only private mode.** Lock work to one selected window so other windows stay private. Source: `app/window-only.js` and `test/window-only.test.js` in Opensky.
3. **In-app "Check my computer" diagnostics.** A screen that runs the same checks as `make doctor` with buttons to open the right macOS settings pane. Source: `app/diagnostics.js` in Opensky, plus openSkydive's doctor UI (`src-tauri/src/doctor.rs`). The `diag` extra in item 7 covers the command-line checks; the screen is still open.
4. **Voice intent classifier for live speech.** Classify pause, resume, change, allow/deny, cancel queued and questions while a task runs. Source: `protocol/voice_intent_tool.json` and 101 examples in `protocol/fixtures.jsonl` from openSkydive. Freefall currently handles stop natively; this would add the rest.
5. **Static guard on model-written Python in private mode.** openSkydive's `openskydive_bridge/scope.py` blocks unsafe imports and file access with an AST check, with tests in `bridge/tests/test_scope.py`.
6. **Signed and notarized downloads.** Freefall's roadmap lists this first. It needs a paid Apple Developer account, so it is not free.
7. **More MCP tools and remote brains.** Freefall's roadmap item; expose more local tools and allow a remote brain with clear consent.
8. **Check on a real desktop before sharing builds.** This fork builds `Freefall.app` with `make app` on Apple silicon, and the Python tests and targeted Swift tests pass locally; real permission prompts, overlay rings and hand-driven pilot sessions still need a check by hand. Also measure more models in `BENCHMARKS.md`; the Anthropic, Gemini, ChatGPT and Ollama routes are not measured yet.

## License notes for anyone porting these

- Opensky and Freefall are MIT. Keep the copyright notice and license text.
- openSkydive is Apache-2.0. If you copy any of its files, add the full Apache-2.0 text under `licenses/`, keep copyright notices, and state in changed files that you changed them. No openSkydive files are copied yet.
- Do not use the Freefall, Opensky or openSkydive names or logos as the branding of a new product.
