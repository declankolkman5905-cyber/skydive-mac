# Quality assessment

Date: 2026-12-29
Scope: the `skydive-mac` repository, its macOS app, Python brain, Rust clients and safety system.

## Current estimate: 8.5 / 10

This is an engineering estimate from the code, safety rules, tests and observed checks in this repository. It is not an independent audit, a benchmark, or a claim of 10/10.

| Area | Score | Why |
|---|---:|---|
| Safety and privacy | 9.0/10 | Central safety gate, fail-closed defaults, confirmation flows, Esc-twice stop, owner lock, secret redaction, password-field masking, loopback-only local services and no remote telemetry. An independent penetration test is still missing. |
| Tests and CI | 8.5/10 | Broad Python, Swift and Rust suites; platform matrices; coverage floor; security scans; slow-runner timing guards. The full suite is long on slow Intel runners, and mypy is not yet clean. |
| Core agent | 8.5/10 | Model-agnostic planner, streaming commands, four input modes, live mode, MCP server, local extras, goal and memory features. Real-world task success rates are not yet published. |
| macOS app | 8.0/10 | Native menu-bar app, onboarding, permissions, private one-app and one-window modes, hologram and Pilot Mode work. Real-desktop permission, microphone and browser password-masking checks still need a person at the Mac. |
| Windows and Linux clients | 7.5/10 | Real Rust clients with CI, Windows end-to-end tests and a Linux Xvfb/AppImage job. Drawing feedback and Drive consent are still missing on Windows and Linux. |
| Documentation and repo hygiene | 9.0/10 | Fork guide, attribution, security policy, contribution rules, JARVIS principles/spec and a complete upstream README. The fork notice and stale “not compiled” claims are fixed in this pass and guarded by tests. |
| Release trust and live evidence | 7.0/10 | CI builds artifacts with checksums, SBOM and provenance, but public installs are not signed with an Apple Developer ID and there is no independent security review or recorded real-mic audit yet. |

## What keeps it from 10/10

| Gap | Why it matters | What closes it |
|---|---|---|
| Live desktop proof | Automated tests use fake screens, fake input and synthetic audio. They cannot prove that Screen Recording, Accessibility, microphone capture, browser password masking or a full multi-step task works on a real Mac desktop. | Record a repeatable manual checklist and benchmark on real hardware: microphone enrollment and rejection with real voices, password fields in real browsers, Private mode with real apps, and measured task success rates. |
| Independent security review | The safety gate and owner lock are well tested, but the authors are not independent reviewers. | Commission a third-party penetration test and publish the summary and fixes. |
| Signed and notarized downloads | The Mac app is ad-hoc signed unless release secrets are configured; Windows and Linux artifacts are unsigned. Gatekeeper and trust prompts remain. | Add Apple Developer ID and notary secrets to the `release` environment, verify the signed DMG on a clean Mac, and sign Windows/Linux artifacts where possible. |
| Platform parity and local voice | Windows and Linux do not send drawing capability and still refuse Drive mode; local speech output uses system voices, not a local neural voice. | Implement the documented protocol gaps with tests and add an approved local neural TTS option. |
| Type safety | mypy currently reports 154 errors in `src/` (29 Dec 2026). The new ratchet blocks growth but does not make the codebase type-clean. | Fix the 154 errors, lower `MYPY_MAX_ERRORS` as it drops, and make mypy a normal full gate at zero. |
| Benchmark evidence | `BENCHMARKS.md` does not yet cover every provider and has limited real-task and resource-budget data. | Measure the remaining models and publish task success, latency, memory and energy numbers. |

## What is enforced in this repo now

- `make ci-lint` runs ruff, ruff format check, cargo fmt and a mypy no-regression ratchet (`MYPY_MAX_ERRORS := 154`). New type errors fail the lint job; the count may only go down.
- `tests/test_fork_docs.py` keeps the fork notice, relative docs links, quality limits and mypy ratchet in sync.
- CI runs Python tests with a coverage floor, Rust clippy and client tests (including Windows and Linux end-to-end jobs), Swift build and tests, the install job, MSI build, dependency and secret audits, workflow policy checks and CodeQL.
- The gate backtracking timing tests use the same linear-growth ratio and abort limit as before, with a 60 ms cap for slow Intel runners instead of a fast-Mac cap.

## How to verify

```bash
cd skydive-mac
make ci-lint
make ci-schema
make test-python
make test-swift
make ci-security
```

Live GitHub Actions results are on each branch's commit checks page; this document does not replace that live ledger.
