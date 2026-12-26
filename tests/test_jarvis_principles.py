"""The JARVIS principles and their implementation spec stay complete and in sync."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SPEC = DOCS / "jarvis-spec"

SECTIONS = [
    "01-intelligence-and-reasoning.md",
    "02-memory-and-personality.md",
    "03-computer-and-digital-control.md",
    "04-communication-and-interaction.md",
    "05-autonomy-and-reliability.md",
    "06-the-intelligence-engine.md",
    "07-memory-architecture.md",
    "08-computer-intelligence.md",
    "09-autonomous-agent-capabilities.md",
    "10-safety-security-and-performance.md",
]

NAMES = [
    "Natural understanding",
    "Context awareness",
    "Complex reasoning",
    "Task decomposition",
    "Independent planning",
    "Situational awareness",
    "Common-sense reasoning",
    "Decision-making",
    "Uncertainty awareness",
    "Continuous improvement",
    "Long-term memory",
    "Short-term memory",
    "Personal preferences",
    "Personalisation",
    "Relationship context",
    "Historical recall",
    "Learning from corrections",
    "Personality consistency",
    "Proactive assistance",
    "Privacy awareness",
    "Computer vision",
    "Application awareness",
    "UI understanding",
    "Mouse control",
    "Keyboard control",
    "Multitasking",
    "File management",
    "Browser control",
    "System awareness",
    "Workflow automation",
    "Natural voice interaction",
    "Natural speech generation",
    "Conversational continuity",
    "Interruptibility",
    "Status communication",
    "Concise communication",
    "Adaptive communication",
    "Proactive notifications",
    "Multiple input methods",
    "Multiple output methods",
    "Goal orientation",
    "Self-monitoring",
    "Error detection",
    "Self-correction",
    "Adaptive behaviour",
    "Predictive assistance",
    "Environmental awareness",
    "Security awareness",
    "Trustworthiness",
    "Human partnership",
    "Central brain architecture",
    "Model independence",
    "Local-first intelligence",
    "Cloud intelligence",
    "Intelligent model routing",
    "Task planning engine",
    "Dynamic replanning",
    "Reasoning verification",
    "Tool selection",
    "Parallel reasoning",
    "Working memory",
    "Persistent memory",
    "Semantic memory search",
    "Episodic memory",
    "Preference memory",
    "Memory prioritisation",
    "Memory expiration",
    "Memory correction",
    "Memory controls",
    "Memory isolation",
    "Advanced screen perception",
    "Accessibility integration",
    "Semantic targeting",
    "Spatial awareness",
    "Application identification",
    "Multi-application orchestration",
    "Browser intelligence",
    "File intelligence",
    "System diagnostics",
    "Live state tracking",
    "Multi-step execution",
    "Task queues",
    "Task prioritisation",
    "Background processing",
    "Event-driven intelligence",
    "Workflow learning",
    "Workflow execution",
    "Failure recovery",
    "Outcome verification",
    "Human approval checkpoints",
    "Central safety gate",
    "Permission management",
    "Sensitive action protection",
    "Credential protection",
    "Data-sharing transparency",
    "Kill switch",
    "Action audit trail",
    "Resource optimisation",
    "Reliability testing",
    "User sovereignty",
]

STAGE_NAMES = {
    1: "Core intelligence and planning",
    2: "Memory and personalisation",
    3: "Computer and visual intelligence",
    4: "Voice and communication",
    5: "Autonomous workflows",
    6: "Safety and security",
    7: "Performance and reliability",
}

STAGES = {
    1: [*range(1, 11), *range(51, 61)],
    2: [*range(11, 21), *range(61, 71)],
    3: [*range(21, 31), *range(71, 81)],
    4: list(range(31, 41)),
    5: [*range(41, 51), *range(81, 91)],
    6: [*range(91, 98), 100],
    7: [98, 99],
}
STAGE_OF = {number: stage for stage, numbers in STAGES.items() for number in numbers}

HEADING = re.compile(r"^## (\d+)\. ([^\n]+)$", re.MULTILINE)
ROW = re.compile(r"^\| (\d+) \| [^|]+ \| (\d) \| ([SML]) \| ([^|]+) \|", re.MULTILINE)


def spec_entries() -> list[tuple[int, str, str, str]]:
    entries: list[tuple[int, str, str, str]] = []
    for filename in SECTIONS:
        text = (SPEC / filename).read_text(encoding="utf-8")
        headings = list(HEADING.finditer(text))
        assert headings, f"{filename}: no numbered principle headings"
        for index, heading in enumerate(headings):
            end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
            entries.append((int(heading.group(1)), heading.group(2), text[heading.end() : end], filename))
    return entries


def field(entry: str, label: str) -> str:
    match = re.search(rf"^- \*\*{label}:\*\*(.*)$", entry, re.MULTILINE)
    assert match, f"missing {label} field in entry: {entry.splitlines()[0]}"
    return match.group(1).strip()


def dependencies() -> dict[int, list[int]]:
    result: dict[int, list[int]] = {}
    for number, _name, entry, _filename in spec_entries():
        raw = field(entry, "Dependencies")
        assert re.fullmatch(r"None|\d+(?:, \d+)*", raw), f"principle {number}: bad dependencies {raw!r}"
        result[number] = [] if raw == "None" else [int(part) for part in raw.split(", ")]
    return result


def test_principles_doc_lists_all_100_and_the_rule() -> None:
    text = (DOCS / "JARVIS_PRINCIPLES.md").read_text(encoding="utf-8")
    assert "preserve the user's ultimate control" in text
    for number, name in enumerate(NAMES, start=1):
        assert f"{number}. **{name}**" in text


def test_spec_has_one_complete_entry_for_each_principle() -> None:
    entries = spec_entries()
    assert [number for number, *_ in entries] == list(range(1, 101))
    assert [name for _, name, *_ in entries] == NAMES
    for number, _name, entry, filename in entries:
        assert filename in SECTIONS
        assert field(entry, "Feature"), f"principle {number}: missing feature"
        assert "- **Acceptance criteria:**" in entry, f"principle {number}: missing acceptance criteria"
        assert entry.count("- [ ]") >= 2, f"principle {number}: needs at least 2 acceptance checks"
        tests = field(entry, "Tests")
        assert "`" in tests and "/" in tests, f"principle {number}: tests need a file path"
        assert field(entry, "Stage") == f"{STAGE_OF[number]} - {STAGE_NAMES[STAGE_OF[number]]}"
        assert field(entry, "Size") in {"S", "M", "L"}


def test_dependencies_form_an_acyclic_graph() -> None:
    graph = dependencies()
    assert sorted(graph) == list(range(1, 101))
    state: dict[int, int] = {}

    def visit(node: int, trail: list[int]) -> None:
        if state.get(node) == 2:
            return
        path = " -> ".join(str(item) for item in [*trail, node])
        assert state.get(node) != 1, f"dependency cycle: {path}"
        state[node] = 1
        for dep in graph[node]:
            visit(dep, [*trail, node])
        state[node] = 2

    for number, deps in graph.items():
        for dep in deps:
            assert 1 <= dep <= 100, f"principle {number}: dependency {dep} is out of range"
            assert dep != number, f"principle {number}: depends on itself"
        visit(number, [])


def test_index_matches_every_entry() -> None:
    index = (DOCS / "JARVIS_IMPLEMENTATION_SPEC.md").read_text(encoding="utf-8")
    rows = {int(number): (int(stage), size, deps.strip()) for number, stage, size, deps in ROW.findall(index)}
    assert sorted(rows) == list(range(1, 101))
    for filename in SECTIONS:
        assert f"jarvis-spec/{filename}" in index
    for stage in range(1, 9):
        assert f"| Stage {stage} |" in index
    for number, _name, entry, _filename in spec_entries():
        stage, size, deps = rows[number]
        assert stage == STAGE_OF[number], f"principle {number}: index stage does not match the spec"
        assert size == field(entry, "Size"), f"principle {number}: index size does not match the spec"
        assert deps == field(entry, "Dependencies"), f"principle {number}: index dependencies do not match the spec"
