"""The heightened hard rules and stricter safety checks stay in place."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

REQUIRED_RULES = [
    "Safety, honesty and the user's control come before task completion.",
    "## 1. Fail closed",
    "## 2. Least permission",
    "## 3. Approval for high-impact actions",
    "## 4. Instant stop and user sovereignty",
    "## 5. Honest reporting",
    "## 6. Secret protection",
    "## 7. Local first and clear data sharing",
    "## 8. Approved and isolated memory",
    "## 9. Bounded autonomy",
    "## 10. Verification and audit",
    "## 11. Protected behaviours",
    "## 12. Kind, clear communication",
    "## Enforcement",
]


def test_hard_rules_doc_keeps_the_heightened_controls() -> None:
    text = (DOCS / "JARVIS_HARD_RULES.md").read_text(encoding="utf-8")
    for heading in REQUIRED_RULES:
        assert heading in text, f"hard rules missing: {heading}"
    for phrase in (
        "central safety gate",
        "No feature, background worker, retry, plugin or script may bypass the gate.",
        "within one second",
        "Never auto-resume.",
        "Never claim that an action, build, test or visual check passed unless it was observed.",
        "Keychain or the environment",
        "Hosted AI is opt-in.",
        "No telemetry",
        "Never retain secrets, credentials or unrelated private data.",
        "No hidden loops, background agents or self-expanding permissions.",
        "append-only audit trail",
    ):
        assert phrase in text, f"hard rules missing control: {phrase}"


def test_safety_spec_has_the_stricter_checks() -> None:
    path = DOCS / "jarvis-spec" / "10-safety-security-and-performance.md"
    text = path.read_text(encoding="utf-8")
    for phrase in (
        "cannot be bypassed by a feature, background worker, retry or plugin",
        "any gate error gives deny or needs approval, never allow",
        "A denied permission is never requested again until the user asks.",
        "Closing or ignoring the approval card counts as denied.",
        "Consent is per provider and off by default.",
        "No new action starts after a stop until the user resumes.",
        "Audit entries cannot be edited in place",
        "A failed or offline check never turns into a failed-open permission decision.",
        "No permission or capability expands without the user's action.",
    ):
        assert phrase in text, f"safety spec missing stricter check: {phrase}"


def test_brain_spec_has_the_stricter_checks() -> None:
    path = DOCS / "jarvis-spec" / "06-the-intelligence-engine.md"
    text = path.read_text(encoding="utf-8")
    for phrase in (
        "no feature may run its own reasoning loop",
        "A local failure never falls back to cloud without consent.",
        "A user override always wins.",
        "A plan cannot grant itself new permissions or raise its own limits.",
        "A model cannot approve its own unsupported conclusion.",
        "Unknown tools and invalid arguments are rejected before any action.",
        "Shared state and files stay read-only in parallel groups.",
    ):
        assert phrase in text, f"brain spec missing stricter check: {phrase}"
