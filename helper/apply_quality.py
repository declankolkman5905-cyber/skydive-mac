"""Apply the quality-baseline commit to main from the temporary helper branch."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

API = "https://api.github.com/repos/" + os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GH_TOKEN", "")
EXPECTED_HEAD = "4e4543650183f580fac548efe539679870d3ce82"

README_REPS = [
    (
        "https://github.com/walidboulanouar/freefall/actions/workflows/ci.yml",
        "https://github.com/declankolkman5905-cyber/skydive-mac/actions/workflows/ci.yml",
    ),
    (
        '<p align="center"><b>The #1 open-source alternative to OpenAI Skydive. Talk, it clicks.</b></p>',
        "> **This is the `skydive-mac` fork of Freefall.** Start with [SKYDIVE_MAC.md](SKYDIVE_MAC.md) for the fork "
        "guide, local extras, JARVIS work and verified status ([docs/QUALITY.md](docs/QUALITY.md)). The Freefall "
        "README below is kept from upstream for reference: its download buttons, release and setup links, and issue "
        "links go to the upstream `walidboulanouar/freefall` project, not to this fork. To run this fork from source, "
        "use `git clone https://github.com/declankolkman5905-cyber/skydive-mac && cd skydive-mac`, then `make app`.\n\n"
        '<p align="center"><b>The #1 open-source alternative to OpenAI Skydive. Talk, it clicks.</b></p>',
    ),
    (
        "git clone https://github.com/walidboulanouar/freefall && cd freefall",
        "git clone https://github.com/declankolkman5905-cyber/skydive-mac && cd skydive-mac",
    ),
]

SKYDIVE_REPS = [
    (
        "The original Freefall README is [README.md](README.md). It covers features, models, voice, safety, MCP and "
        "the command line in full.",
        "The root [README.md](README.md) is kept from upstream Freefall, with a fork notice at the top. It covers "
        "features, models, voice, safety, MCP and the command line in full.",
    ),
    (
        "- [docs/RECOMMENDATIONS.md](docs/RECOMMENDATIONS.md): recommendations from comparing the three projects, "
        "with exact upstream paths.",
        "- [docs/RECOMMENDATIONS.md](docs/RECOMMENDATIONS.md): recommendations from comparing the three projects, "
        "with exact upstream paths.\n"
        "- [docs/QUALITY.md](docs/QUALITY.md): the current quality estimate, observed evidence and the remaining gaps "
        "to a 10/10.",
    ),
    (
        "The language data, Python dict and Swift picker are kept in sync by `tests/test_language_catalog.py`. The "
        "Python doctor JSON tests and existing doctor tests pass locally in a Python 3.12 virtual environment. "
        "Everything else comes from upstream Freefall at commit `3e3ff81`. This fork has not been compiled on a Mac "
        "in this environment; run `make app` and `make test` before you rely on it.",
        "The language data, Python dict and Swift picker are kept in sync by `tests/test_language_catalog.py`. "
        "Everything else comes from upstream Freefall at commit `3e3ff81`, plus the changes listed in this guide. The "
        "fork builds and runs its Swift and Python tests on macOS and in GitHub Actions; see "
        "[docs/QUALITY.md](docs/QUALITY.md) for the current estimate, evidence and limits. Run `make app`, `make test` "
        "and `make ci` for current results. Real-desktop permission prompts, microphone quality and browser password "
        "masking still need a person at the Mac before a release is shared.",
    ),
]

RECOMMENDATIONS_REPS = [
    (
        "\n\n## Next steps, highest value first",
        "\n7. A checked quality baseline ([QUALITY.md](QUALITY.md)) with the current estimate and limits, a fork-first "
        "README, a mypy no-regression ratchet (154 errors max, from 154 on 29 Dec 2026), and doc consistency tests in "
        "`tests/test_fork_docs.py`.\n\n## Next steps, highest value first",
    ),
    (
        "8. **Test on a real Mac before sharing builds.** This fork has not been compiled here. Run `make app`, "
        "`make test` and a short dry-run on Apple silicon first. Also measure more models in `BENCHMARKS.md`; the "
        "Anthropic, Gemini, ChatGPT and Ollama routes are not measured yet.",
        "8. **Live desktop verification before sharing builds.** The fork builds and its automated tests run on macOS "
        "and in GitHub Actions (29 Dec 2026). Still needed: real microphone and voice-quality checks, real-desktop "
        "permission prompts, browser password-masking checks and end-to-end control runs. Also measure more models in "
        "`BENCHMARKS.md`; the Anthropic, Gemini, ChatGPT and Ollama routes are not measured yet.",
    ),
]

CONTRIBUTING_REPS = [
    (
        "; mypy prints its error count (report only for now) |",
        "; mypy enforces a no-regression ratchet (154 errors max on 29 Dec 2026; lower it as errors are fixed, and "
        "make it a full gate at zero) |",
    ),
]

MAKEFILE_REPS = [
    (
        "COV_FAIL_UNDER := 0\nendif\n",
        "COV_FAIL_UNDER := 0\nendif\n"
        "# Type-checking ratchet: mypy 2.4.1 (pinned in requirements-tools.txt)\n"
        "# reported 154 errors in src/ on Linux and macOS on 29 Dec 2026. New errors\n"
        "# fail the gate; lower this number as errors are fixed. At zero it becomes a\n"
        "# normal full gate.\n"
        "MYPY_MAX_ERRORS := 154\n",
    ),
    (
        "# Lint: ruff (rules in pyproject.toml), ruff format, cargo fmt; mypy reports only.",
        "# Lint: ruff (rules in pyproject.toml), ruff format, cargo fmt; mypy no-regression ratchet.",
    ),
    (
        """ci-types: tools-python venv
\t@n=$$($(TPY)/mypy --python-executable $(PY) 2>&1 | grep -c ': error:' || true); \\
\t\techo "mypy (report only, not a gate yet): $$n error(s) in src/"
""",
        """ci-types: tools-python venv
\t@out=$$($(TPY)/mypy --python-executable $(PY) 2>&1); code=$$?; \\
\t\tn=$$(printf '%s\\n' "$$out" | grep -c ': error:' || true); \\
\t\techo "mypy errors: $$n (max $(MYPY_MAX_ERRORS); lower the baseline when this drops)"; \\
\t\tif [ "$$code" -ne 0 ] && [ "$$code" -ne 1 ]; then printf '%s\\n' "$$out" | tail -20; echo "mypy did not run cleanly (exit $$code)"; exit 1; fi; \\
\t\tif [ "$$n" -gt "$(MYPY_MAX_ERRORS)" ]; then printf '%s\\n' "$$out" | grep ': error:' | head -20; echo "mypy error ratchet failed: $$n > $(MYPY_MAX_ERRORS)"; exit 1; fi
""",
    ),
]

CI_REPS = [
    (
        "- name: ruff, ruff format, cargo fmt; mypy count (report only)",
        "- name: ruff, ruff format, cargo fmt; mypy error-count ratchet",
    ),
]

RUST_REPS = [
    (
        "/// Release build on an M-series Mac: the slowest unit takes about 5 ms.\nconst CAP_MS: f64 = 15.0;",
        "/// Release build on an M-series Mac: the slowest unit takes about 5 ms. Slow\n"
        "/// Intel CI runners take about 4-6x that; the linear growth ratio and\n"
        "/// ABORT_MS still catch non-linear slowdowns.\nconst CAP_MS: f64 = 60.0;",
    ),
]

REPLACEMENTS = {
    "README.md": README_REPS,
    "SKYDIVE_MAC.md": SKYDIVE_REPS,
    "docs/RECOMMENDATIONS.md": RECOMMENDATIONS_REPS,
    "CONTRIBUTING.md": CONTRIBUTING_REPS,
    "Makefile": MAKEFILE_REPS,
    ".github/workflows/ci.yml": CI_REPS,
    "clients/brain/gate/tests/backtracking.rs": RUST_REPS,
}
NEW_FILES = {
    "docs/QUALITY.md": "helper/QUALITY.md",
    "tests/test_fork_docs.py": "helper/test_fork_docs.py",
}
MESSAGE = "Raise quality baseline: fork docs, mypy ratchet and slow-runner gate timing"


def apply_replacements(path: str, text: str, reps: list[tuple[str, str]]) -> str:
    for old, new in reps:
        count = text.count(old)
        if count < 1:
            raise SystemExit(f"{path}: no match for {old[:60]!r}")
        text = text.replace(old, new)
    return text


def req(method: str, path: str, data: dict | None = None):
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request(
        API + path,
        method=method,
        data=body,
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/vnd.github+json",
            "User-Agent": "quality-helper",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def main_text(path: str) -> str:
    payload = req("GET", "/contents/" + path + "?ref=main")
    return base64.b64decode(payload["content"]).decode("utf-8")


def local_check() -> None:
    for path, reps in REPLACEMENTS.items():
        base = subprocess.check_output(["git", "show", "origin/main:" + path], text=True)
        got = apply_replacements(path, base, reps)
        want = Path(path).read_text(encoding="utf-8")
        if got != want:
            raise SystemExit(f"local mismatch: {path}")
    for dest, src in NEW_FILES.items():
        if Path(dest).read_text(encoding="utf-8") != Path(src).read_text(encoding="utf-8"):
            raise SystemExit(f"local mismatch: {dest}")
    print("LOCAL_OK")


def main() -> None:
    ref = req("GET", "/git/ref/heads/main")
    head = ref["object"]["sha"]
    if head != EXPECTED_HEAD:
        raise SystemExit(f"unexpected main head {head}; not touching main")
    tree = req("GET", "/git/commits/" + head)["tree"]["sha"]
    files = {path: apply_replacements(path, main_text(path), reps) for path, reps in REPLACEMENTS.items()}
    for dest, src in NEW_FILES.items():
        files[dest] = Path(src).read_text(encoding="utf-8")
    entries = []
    for path, text in files.items():
        blob = req("POST", "/git/blobs", {"content": text, "encoding": "utf-8"})
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    new_tree = req("POST", "/git/trees", {"base_tree": tree, "tree": entries})
    commit = req("POST", "/git/commits", {"message": MESSAGE, "tree": new_tree["sha"], "parents": [head]})
    print("NEW_MAIN", commit["sha"])
    print("TREE", new_tree["sha"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--local":
        local_check()
    else:
        main()
