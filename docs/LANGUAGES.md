# Languages

The Freefall app and Python brain now offer 99 spoken languages plus **Detect automatically**.

- Settings > Voice shows the full list (`app/Sources/FreefallCore/BrainLaunch.swift`, `BrainLaunch.Voice.languages`).
- `--stt-language` passes any chosen code to the speech service and names it in logs (`src/freefall/audio/stt.py`, `LANGUAGES`).
- Region variants collapse to the base code, as `normalize_language` does. For example, `pt-BR` becomes `pt`.

The list comes from Opensky's `app/languages.js` in [saadkamal/opensky](https://github.com/saadkamal/opensky), saved as [languages-opensky.json](languages-opensky.json); see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). The same codes and names are copied into both source files, and `tests/test_language_catalog.py` fails if the three lists drift apart.

Opensky also publishes 74 translated guides, one per language: https://github.com/saadkamal/opensky/tree/main/docs/languages

These changes were checked with Python syntax and data tests here, not with a Mac build. Run `make test-python` and `make test-swift` on a Mac.
