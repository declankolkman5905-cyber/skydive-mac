"""The planner keeps useful recent context without bloating small local models."""

from freefall.brain.prompt import build_context, system_prompt
from freefall.elements import MAX_PROMPT_ELEMENTS, ElementTable
from freefall.types import Frame


def _context(**overrides):
    values = {
        "task": "Open Safari and find the latest saved invoice.",
        "frame": Frame(jpeg=b"", width=1280, height=800, t=1.0),
        "turn": 2,
        "max_turns": 6,
        "held": "none",
        "confirmed": [],
        "feedback": [],
    }
    values.update(overrides)
    return build_context(**values)


def test_optional_context_is_bounded_and_keeps_the_newest_items():
    ctx = _context(
        transcript=[f"transcript-{i} " + "t" * 350 for i in range(7)],
        tasks_summary="task-summary " * 500,
        notes=[f"note-{i} " + "n" * 300 for i in range(6)],
        memory=[f"memory-{i} " + "m" * 400 for i in range(5)],
        app_notes=("Safari", [f"app-note-{i} " + "a" * 300 for i in range(6)]),
        feedback=[f"feedback-{i} " + "f" * 350 for i in range(8)],
        hints=[f"hint-{i} " + "h" * 350 for i in range(5)],
    )

    # Current instruction and live screen facts are never shortened.
    assert "Task: Open Safari and find the latest saved invoice." in ctx
    assert "Screenshot: 1280x800 px" in ctx

    # Only the most recent optional context is retained.
    assert "transcript-0" not in ctx and "transcript-6" in ctx
    assert "note-0" not in ctx and "note-5" in ctx
    assert "memory-0" not in ctx and "memory-4" in ctx
    assert "app-note-0" not in ctx and "app-note-5" in ctx
    assert "feedback-0" not in ctx and "feedback-7" in ctx
    assert "hint-0" not in ctx and "hint-4" in ctx

    # Variable context stays comfortably bounded for a compact local planner.
    assert len(ctx) < 10_000


def test_context_budget_does_not_mutate_saved_inputs():
    notes = ["first note " + "x" * 500, "last note " + "y" * 500]
    memory = ["memory " + "z" * 500]
    original_notes = notes.copy()
    original_memory = memory.copy()

    _context(notes=notes, memory=memory)

    assert notes == original_notes
    assert memory == original_memory


def test_planner_element_view_is_smaller_than_the_validated_table():
    assert MAX_PROMPT_ELEMENTS == 80
    table = ElementTable(
        table="table-1",
        frame_seq=1,
        width=1280,
        height=800,
        elements={
            i: {
                "role": "AXButton",
                "title": f"Button {i}",
                "x": i,
                "y": 10,
                "w": 20,
                "h": 20,
                "enabled": True,
            }
            for i in range(1, 101)
        },
    )

    # The complete table still resolves ids; only the model-facing list is capped.
    assert len(table) == 100
    assert table.get(100)["title"] == "Button 100"
    assert len(table.lines(limit=MAX_PROMPT_ELEMENTS)) == MAX_PROMPT_ELEMENTS


def test_small_model_prompt_decomposes_complex_tasks_and_verifies_outcomes():
    prompt = system_prompt("pixels", platform="macos")

    assert "checklist of 2-5 sub-tasks" in prompt
    assert "mark it done only after the screenshot visibly confirms its result" in prompt
    assert "Treat clicks, typing and submits as attempts, not proof" in prompt
    assert "at most 4" in prompt
