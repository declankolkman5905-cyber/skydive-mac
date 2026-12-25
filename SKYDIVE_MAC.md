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

The language data, Python dict and Swift picker are kept in sync by `tests/test_language_catalog.py`. The Python doctor JSON tests and existing doctor tests pass locally in a Python 3.12 virtual environment. Everything else comes from upstream Freefall at commit `3e3ff81`. This fork has not been compiled on a Mac in this environment; run `make app` and `make test` before you rely on it.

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
