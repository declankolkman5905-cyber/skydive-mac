# Pilot Brain Lite

The gold Pilot ring is a visual cue showing the target the agent is about to act on. It is not a separate language model. Target grounding happens in the shared planner in `src/freefall/brain/loop.py`, which asks the decision backend to choose among the accessibility labels under the pointer.

This branch improves the offline `LocalDecider` used when no hosted decision backend is available or a decision request fails:

- Compares the user's words with visible accessibility labels after Unicode normalization.
- Gives a strong preference to an exact label phrase, while tolerating simple inflections and obvious typos.
- Understands a small, conservative vocabulary of common UI equivalents (Settings/Preferences, Search/Find, Back/Previous, Next/Continue, Close/Dismiss and Refresh/Reload).
- Ignores common instruction filler such as "click that button".
- Returns no target when there is no textual evidence or the best candidates tie. It does not guess based on list order.

## Size, install and model costs

This change adds **no package dependencies, model weights, runtime downloads or bundled binaries**. It uses Python's standard library, so it does not make the Mac app meaningfully larger.

The main planner is model-agnostic, but the default is now local: Ollama `qwen3.5:2b`, a multimodal model that accepts text and images. It is approximately 2.7–3.1 GB. This avoids per-token API charges and keeps screenshots on the Mac when Ollama is running on loopback. Install Ollama and pull the model yourself; the app never downloads it automatically. Hosted providers remain available only when you explicitly select one, and may charge for requests.

The offline matcher is deliberately a small relevance heuristic, not a replacement for a vision-language model. Its synonym vocabulary is intentionally narrow: exact labels remain strongest, aliases are weaker evidence, and ties still return no choice. It does not inspect screenshots itself. The planner prompt now encourages short observe–act–verify checkpoints and refuses to assume that an emitted command succeeded. The existing safety gate remains responsible for deciding whether an action may run, and all sends, deletes, payments and credential actions still follow the existing confirmation rules.

## Relevant code

- `src/freefall/decide/local.py` — local target ranking and the conservative no-match behavior.
- `src/freefall/brain/loop.py` — obtains accessibility candidates and uses the selected label as a grounding hint.
- `tests/test_local_decider.py` — tests exact labels, multi-word labels, normalization, inflections, ambiguity and no-match behavior.
