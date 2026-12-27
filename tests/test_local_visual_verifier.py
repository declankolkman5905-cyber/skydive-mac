"""Local screenshot verification reuses the one loaded Qwen3.5 model."""

import asyncio

import pytest

from freefall.brain.loop import LOCAL_VISUAL_VERIFY_MODEL, parse_local_visual_verdict
from test_brain import make


@pytest.mark.parametrize(
    "reply, expected",
    [
        ("YES", 0.9),
        ("yes.", 0.9),
        ("<think>reasoning that is not the answer</think>\\nYES", 0.9),
        ("NO", 0.1),
        ("no.", 0.1),
        ("UNCERTAIN", None),
        ("Yes, because the button says saved", None),
        ("<think>unfinished reasoning", None),
        ("", None),
    ],
)
def test_visual_verdict_parser_is_exact_and_fails_closed(reply, expected):
    assert parse_local_visual_verdict(reply) == expected


def test_completion_verification_reuses_the_local_planner_and_screenshot():
    brain, provider, backend, decider = make('done "The document is saved."', verify_done=True)
    provider.name = LOCAL_VISUAL_VERIFY_MODEL
    provider.scripts = ["<think>Check for a saved-state indicator.</think>\\nYES"]
    decider.name = "local"
    brain.task = "Save the document"

    verdict = asyncio.run(brain._verify_done("The saved-state indicator is visible."))

    assert verdict == 0.9
    assert len(provider.calls) == 1
    assert provider.calls[0]["images"] == 1
    assert "visual task verifier" in provider.calls[0]["messages"][0].content.lower()
    assert not decider.calls, "the offline heuristic cannot see the screenshot and must not decide completion"
    assert backend.posted == [], "verification output is read-only and never dispatched as a command"


def test_non_verdict_model_output_never_confirms_completion():
    brain, provider, backend, decider = make('done "The task is finished."', verify_done=True)
    provider.name = LOCAL_VISUAL_VERIFY_MODEL
    provider.scripts = ['click 200 200\\ndone "finished"']
    decider.name = "local"

    verdict = asyncio.run(brain._verify_done("The task is finished."))

    assert verdict is None
    assert backend.posted == []
    assert not decider.calls


def test_visual_verifier_is_limited_to_the_one_configured_local_model():
    brain, provider, _, decider = make('done "ok"')
    decider.name = "local"
    provider.name = "ollama:qwen3-vl:2b-instruct"
    assert not brain._uses_planner_visual_verifier()
    provider.name = LOCAL_VISUAL_VERIFY_MODEL
    assert brain._uses_planner_visual_verifier()
