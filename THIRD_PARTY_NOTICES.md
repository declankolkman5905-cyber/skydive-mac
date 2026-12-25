# Third-party notices

This repository is a fork of Freefall. It also includes data derived from Opensky. It refers to openSkydive for ideas only. It is independent and is not affiliated with or endorsed by any of these projects or by OpenAI.

## Freefall (base repository)

- Source: https://github.com/walidboulanouar/freefall
- Copyright: Copyright (c) 2026 Freefall contributors
- License: MIT. Full text in [LICENSE](LICENSE).
- Use: this repository is a fork of Freefall commit `3e3ff81`, including its Swift app and Python brain. Changes in this fork are listed in [SKYDIVE_MAC.md](SKYDIVE_MAC.md).

## Opensky

- Source: https://github.com/saadkamal/opensky
- Copyright: Copyright (c) 2026 Saad Kamal and Opensky contributors
- License: MIT. Full text in [licenses/Opensky-MIT.txt](licenses/Opensky-MIT.txt).
- Files used:
  - `docs/languages-opensky.json`: derived from `app/languages.js` in Opensky. Changed: the Whisper language codes and their English display names were extracted into a JSON list. No other code was copied.
  - `docs/LANGUAGES.md`: new notes that link to Opensky's language guides.

## openSkydive

- Source: https://github.com/ThinkFlowLab/openSkydive
- Copyright: ThinkFlowLab and openSkydive contributors
- License: Apache License 2.0. Full text: https://github.com/ThinkFlowLab/openSkydive/blob/main/LICENSE
- Use: no openSkydive files are copied into this repository. Its voice-intent protocol and `--doctor --json` check are named as recommendations in [docs/RECOMMENDATIONS.md](docs/RECOMMENDATIONS.md). If files are copied later, add the Apache-2.0 license text to `licenses/` and keep the upstream notices.

## OpenAI Skydive

OpenAI Skydive is a product of OpenAI. This repository contains no OpenAI code, model weights or assets. The name is used only to describe what kind of app this is.
