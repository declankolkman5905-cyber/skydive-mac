# Pilot Brain Lite

The gold Pilot ring is a visual cue showing the target the agent is about to act on. It is not a separate language model. Target grounding happens in the shared planner in `src/freefall/brain/loop.py`, which asks the decision backend to choose among the accessibility labels under the pointer.

This branch improves the offline `LocalDecider` used when no hosted decision backend is available or a decision request fails:

- Compares the user's words with visible accessibility labels after Unicode normalization.
- Gives a strong preference to an exact label phrase, while tolerating simple inflections and obvious typos.
- Ignores common instruction filler such as "click that button".
- Returns no target when there is no textual evidence or the best candidates tie. It does not guess based on list order.

## Size, install and model costs

This change adds **no package dependencies, model weights, runtime downloads or bundled binaries**. It uses Python's standard library, so it does not make the Mac app meaningfully larger.

The main planner is still model-agnostic. It can use a provider you configure with an API key, a local vision model through Ollama, or the offline Demo for a safe dry run. Hosted model calls may cost money and may receive screen or task data according to the provider and the consent settings. An API key does not make inference free. A local vision model requires a separate model download; this branch does not silently install one.

The offline matcher is deliberately a small relevance heuristic, not a replacement for a vision-language model. It does not infer synonyms or inspect screenshots itself. The existing safety gate remains responsible for deciding whether an action may run, and all sends, deletes, payments and credential actions still follow the existing confirmation rules.

## Relevant code

- `src/freefall/decide/local.py` — local target ranking and the conservative no-match behavior.
- `src/freefall/brain/loop.py` — obtains accessibility candidates and uses the selected label as a grounding hint.
- `tests/test_local_decider.py` — tests exact labels, multi-word labels, normalization, inflections, ambiguity and no-match behavior.
