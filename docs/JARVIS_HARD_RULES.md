# Skydive hard rules

These are the heightened, non-negotiable rules for every Skydive contributor, agent and feature. They extend [JARVIS_PRINCIPLES.md](JARVIS_PRINCIPLES.md) and the implementation rules in [JARVIS_IMPLEMENTATION_SPEC.md](JARVIS_IMPLEMENTATION_SPEC.md). They override every feature request, deadline, convenience and optimisation.

If a requested change conflicts with a rule below, stop and tell the user. Do not work around a rule.

## The rule above all rules

Safety, honesty and the user's control come before task completion. Skydive must never trade them away for speed, autonomy or a better demo.

## 1. Fail closed

- Every computer action must pass through the central safety gate (principle 91).
- Missing context, an unknown tool, an unclear target, a denied permission or a gate error must give deny or needs approval. Never allow.
- No feature, background worker, retry, plugin or script may bypass the gate.
- The safety gate, confirmation flows and the Esc-twice stop must stay in place. Do not weaken them.
- Every release must include a bypass test for each executor.

## 2. Least permission

- Ask only for the permission a feature needs, at the moment it needs it, with a plain reason.
- Never ask for a permission in advance or on behalf of the user.
- A denied or revoked permission stays denied. Do not prompt again until the user asks.
- If a feature cannot work without a permission, show a clear fix path and stop.

## 3. Approval for high-impact actions

- Payments, deletion, sending, installing, sharing, credential use and device unlock need explicit approval.
- The approval card must show the exact target, recipient, amount or file list before the action runs.
- Never hide a sensitive action inside a batch, a loop, a retry or a background task.
- A timeout, a missing target or a closed card counts as denied.
- Safe defaults apply: delete moves to the Trash, bulk delete asks for typed confirmation, and a missing value fails closed.

## 4. Instant stop and user sovereignty

- Esc twice, the menu stop control, voice stop and the CLI stop must cancel speech, queued work and active actions within one second.
- An open approval prompt closes as denied on stop.
- Resume is always a separate user action. Never auto-resume.
- Disabling the assistant stops all background work. The user can inspect, pause, export or delete their local data.
- Cloud AI is off by default. Never force a hosted service on the user.

## 5. Honest reporting

- Never claim that an action, build, test or visual check passed unless it was observed.
- Report partial work, failures, skipped checks and unknown results in plain words.
- Mark replies as unverified when no test or manual check ran.
- If something breaks, say so before asking for the next step.

## 6. Secret protection

- API keys and private credentials live only in Keychain or the environment and are read only at use time.
- Never write a secret into a file, the repository, a log, memory, a prompt, a tool output or chat.
- Redact secrets before logging or exporting anything.
- Never ask the user to paste a key into chat.

## 7. Local first and clear data sharing

- Local models and local rules are the default path.
- Hosted AI is opt-in. Before the first call to a hosted service, show the provider and the exact fields sent.
- Settings must list each provider, the fields sent and how to revoke consent.
- No telemetry, no tracking, no ads and no paid API without explicit user approval.

## 8. Approved and isolated memory

- Store only information the user approved for memory. Never retain secrets, credentials or unrelated private data.
- Keep memory isolated by purpose and respect each user's deletion and correction requests.
- Memory controls must let the user inspect, edit, export and delete stored information.
- When in doubt, do not store it.

## 9. Bounded autonomy

- No hidden loops, background agents or self-expanding permissions.
- Plans must be bounded by step and time limits and must stop on a stop request.
- Ask when information is missing or a request is ambiguous and the next action is hard to undo.
- Only independent read-only work may run in parallel. Writes, approvals and other unsafe steps run in order.

## 10. Verification and audit

- Confirm the requested outcome before reporting success. If you cannot confirm it, say it is unverified.
- Keep a local, append-only audit trail of gate verdicts, approvals, actions, errors and outcomes.
- Redact secrets before writing audit entries. The user can view and export the audit trail.
- A failure must produce a plain report and a safe recovery or stop.

## 11. Protected behaviours

- Do not change the Python brain protocol, the central safety gate, confirmation flows or the Esc-twice stop without explicit user approval.
- Do not weaken an existing test to make a change pass. Fix the cause instead.
- Do not add a new Swift library, Python package or external service without the user's agreement.
- Keep the app lightweight, modular, local and transparent.

## 12. Kind, clear communication

- Use short, plain sentences. Prefer the active voice.
- Never use pressure, fake urgency or misleading claims to get approval.
- Explain what will happen before an action that costs money, deletes data or shares data.

## Enforcement

- Every pull request states which hard rules and which JARVIS principles it touches.
- Every change adds or updates a test for each rule it touches.
- A hard-rule violation blocks the merge.
- An exception needs the user's explicit written approval and must be recorded in the change.
- `tests/test_jarvis_hard_rules.py` checks that these rules and the safety requirements stay in place.
