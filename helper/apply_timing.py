"""Build slow-runner timing commits for every branch through the Git Data API."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import urllib.request

API = "https://api.github.com/repos/" + os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GH_TOKEN", "")
PATH = "tests/test_safety_tasks_capture.py"
EXPECTED_BLOB = "dfa14a5695bd3923610b007fcb70afb650cfd080"
MESSAGE = "Raise Windows deny timing bound for slow Intel runners"
BRANCHES = {
    "main": "dc754aa77bf09e3b7a14a7e291a0eef9ef179746",
    "feat/alfred-voice-butler-speed": "af68f0af92c0337cd8cbbccf54bff1990e18a678",
    "feat/freecode-jarvis-extras": "ff8516da73b941a53e9d7d68d88f8c3dc5849d80",
    "feat/personal-agent-brain": "be5495f9d95fa5a66e1006ed6548b260cb82add9",
    "feat/pilot-brain-lite": "daa39f9b1f88b39e5517f9d2af4b2f4f0009d651",
    "feat/pilot-recommend-search": "2e2f621dcbba8911d8e993653920d3134b1af10e",
    "fix/ci-green-matrix": "f31a4e84a6ad75ffbfc8e3a6af27475b7defe009",
    "fix/windows-capture-startup-test": "761e8b98e7b94d66ee5599b22a4409b5c728c340",
}
REPS = [
    (
        "    # Long caret, backtick, quote, backslash and wrapper runs: both Windows\n"
        "    # scans together stay well under 50 ms at MAX_TYPE_CHARS.\n",
        "    # Long caret, backtick, quote, backslash and wrapper runs: the three\n"
        "    # Windows scans together stay under the slow-runner bound at MAX_TYPE_CHARS.\n"
        "    # They take about 70 ms on a loaded Intel CI Mac; a backtracking regression\n"
        "    # is a hundreds-of-milliseconds blowup per scan, so 200 ms still catches it.\n",
    ),
    (
        "        assert raw + normalized + expanded < 0.05, (unit, raw, normalized, expanded)\n",
        "        assert raw + normalized + expanded < SLOW_DENY_S, (unit, raw, normalized, expanded)\n",
    ),
    (
        "        assert raw + normalized + expanded < 0.05, (head, fill, raw, normalized, expanded)\n",
        "        assert raw + normalized + expanded < SLOW_DENY_S, (head, fill, raw, normalized, expanded)\n",
    ),
    (
        "    assert best < 0.05, (shell, best)\n",
        "    assert best < SLOW_DENY_S, (shell, best)\n",
    ),
]


def req(method: str, path: str, data: dict | None = None):
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request(
        API + path,
        method=method,
        data=body,
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/vnd.github+json",
            "User-Agent": "timing-helper",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def fixed_text(path_text: str) -> str:
    for old, new in REPS:
        if old not in path_text:
            raise SystemExit(f"no match for {old[:60]!r}")
        path_text = path_text.replace(old, new)
    data = path_text.encode()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != EXPECTED_BLOB:
        raise SystemExit(f"fixed file hash {blob} != {EXPECTED_BLOB}")
    return path_text


def main() -> None:
    heads = {}
    base_text = None
    for branch, expected in BRANCHES.items():
        head = req("GET", "/git/ref/heads/" + branch)["object"]["sha"]
        if head != expected:
            raise SystemExit(f"{branch}: unexpected head {head}, wanted {expected}")
        heads[branch] = head
        if base_text is None:
            payload = req("GET", "/contents/" + PATH + f"?ref={head}")
            base_text = base64.b64decode(payload["content"]).decode("utf-8")
    fixed = fixed_text(base_text)
    blob = req("POST", "/git/blobs", {"content": fixed, "encoding": "utf-8"})["sha"]
    print("BLOB", blob)
    for branch, head in heads.items():
        tree = req("GET", "/git/commits/" + head)["tree"]["sha"]
        new_tree = req(
            "POST",
            "/git/trees",
            {"base_tree": tree, "tree": [{"path": PATH, "mode": "100644", "type": "blob", "sha": blob}]},
        )["sha"]
        commit = req(
            "POST",
            "/git/commits",
            {"message": MESSAGE, "tree": new_tree, "parents": [head]},
        )["sha"]
        print("NEW_SHA", branch, commit)


if __name__ == "__main__":
    main()
