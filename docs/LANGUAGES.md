# Languages

The Freefall app offers 11 languages plus **Detect automatically** in Settings > Voice (`app/Sources/FreefallCore/BrainLaunch.swift`). The Python brain has 16 display names in `LANGUAGES` (`src/freefall/audio/stt.py`), and `--stt-language` accepts any ISO 639-1 code.

Opensky supports a wider Whisper set of 99 language codes. We extracted those codes and their English display names into [languages-opensky.json](languages-opensky.json). The data comes from `app/languages.js` in [saadkamal/opensky](https://github.com/saadkamal/opensky); see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

Opensky also publishes 74 translated guides, one per language: https://github.com/saadkamal/opensky/tree/main/docs/languages

## How to wire the wider list in

1. Python: load the entries from `languages-opensky.json` into `LANGUAGES` in `src/freefall/audio/stt.py` (or copy them in as a dict).
2. Swift: add the same entries to `LocalSpeechModel.languages` in `app/Sources/FreefallCore/BrainLaunch.swift`, keeping `("", "Detect automatically")` first.
3. Keep region variants collapsed to the base code, as `normalize_language` already does. For example, `pt-BR` becomes `pt`.
4. Add one test for a few new codes (`nl`, `it`, `pl`, `uk`) and run `make test-python` and `make test-swift` on a Mac.

This data is added but not wired into the picker yet. Until then, use `--stt-language nl` (for example) on the command line.
