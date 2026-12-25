# Recommendations for skydive-mac

These come from comparing [Freefall](https://github.com/walidboulanouar/freefall), [Opensky](https://github.com/saadkamal/opensky) and [openSkydive](https://github.com/ThinkFlowLab/openSkydive), and from Freefall's own roadmap. Paths written as `app/...` or `bridge/...` are in those upstream repos, not in this fork.

## Added in this fork

1. Third-party notices and the Opensky MIT license text.
2. A 99-code Whisper language catalogue from Opensky in [languages-opensky.json](languages-opensky.json), wired into the Mac app picker and the Python brain, with a parity test in `tests/test_language_catalog.py`.
3. This recommendation list.
4. A root guide ([SKYDIVE_MAC.md](../SKYDIVE_MAC.md)) and a clearer repo description so the macOS purpose is obvious.
5. `freefall doctor --json`: one JSON object with `healthy`, `checks` (`name`, `status` is `ok`, `missing` or `warn`, `text`, `fix`), `fixes` and `notes`. It works with `--ping` and exits 1 when a fix is needed. The code is in `src/freefall/doctor_json.py`, with tests in `tests/test_doctor_json.py`.
6. Free local extras in `src/freefall/extras/` (`python -m freefall.extras`, console script `freefall-extras`): gold on-screen target rings, "watch me once" routines, proactive heartbeat, homework critic loop, local Ollama memory search, failure replay memory, call mode and mode switches. They use only macOS frameworks and local Ollama (remote URLs are refused), with tests in `tests/test_extras_*.py` and `app/Tests/FreefallClientTests/PilotRingTests.swift`. See [SKYDIVE_MAC.md](../SKYDIVE_MAC.md#free-extras-built-into-this-fork).

## Next steps, highest value first

1. **Translated setup guides.** Pick the 74 translated Opensky guides under `docs/languages/` that match the new picker, and adapt them to the Freefall setup steps.
2. **Named workflows with variables.** Type `save workflow NAME ["command", ...]`, then `run workflow NAME with value` and `list workflows` / `delete workflow NAME`. Opensky has the implementation and tests in `app/workflows.js`, `app/workflow-learning.js` and `docs/commands.md`. Inputs must stay literal, never treated as commands.
3. **One-window-only private mode.** Lock work to one selected window so other windows stay private. Source: `app/window-only.js` and `test/window-only.test.js` in Opensky.
4. **In-app "Check my computer" diagnostics.** A screen that runs the same checks as `make doctor` with buttons to open the right macOS settings pane. Source: `app/diagnostics.js` in Opensky, plus openSkydive's doctor UI (`src-tauri/src/doctor.rs`).
5. **Voice intent classifier for live speech.** Classify pause, resume, change, allow/deny, cancel queued and questions while a task runs. Source: `protocol/voice_intent_tool.json` and 101 examples in `protocol/fixtures.jsonl` from openSkydive. Freefall currently handles stop natively; this would add the rest.
6. **Static guard on model-written Python in private mode.** openSkydive's `openskydive_bridge/scope.py` blocks unsafe imports and file access with an AST check, with tests in `bridge/tests/test_scope.py`.
7. **Signed and notarized downloads.** Freefall's roadmap lists this first. It needs a paid Apple Developer account, so it is not free.
8. **More MCP tools and remote brains.** Freefall's roadmap item; expose more local tools and allow a remote brain with clear consent.
9. **Test on a real Mac before sharing builds.** This fork has not been compiled here. Run `make app`, `make test` and a short dry-run on Apple silicon first. Also measure more models in `BENCHMARKS.md`; the Anthropic, Gemini, ChatGPT and Ollama routes are not measured yet.

## License notes for anyone porting these

- Opensky and Freefall are MIT. Keep the copyright notice and license text.
- openSkydive is Apache-2.0. If you copy any of its files, add the full Apache-2.0 text under `licenses/`, keep copyright notices, and state in changed files that you changed them. No openSkydive files are copied yet.
- Do not use the Freefall, Opensky or openSkydive names or logos as the branding of a new product.
