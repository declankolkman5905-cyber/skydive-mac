# Part 2B: Memory architecture (principles 61-70)

Stage 2 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 61. Working memory

- **Feature:** Each task has a scratch store for the request, context, open questions and tool outputs, with size limits and a clear end-of-task lifecycle.
- **Acceptance criteria:**
  - [ ] The scratch store is available to every step of the task.
  - [ ] It is cleared or archived at task end.
  - [ ] It never stores secrets.
  - [ ] Byte and token limits are enforced, and two tasks can run without sharing state.
- **Dependencies:** 51
- **Tests:** `tests/test_jarvis_working_memory.py` with lifecycle, limit and isolation cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 62. Persistent memory

- **Feature:** A long-term store keeps approved information with a schema, migrations, restricted file permissions and export and import.
- **Acceptance criteria:**
  - [ ] Writes go through the memory API with an approval flag.
  - [ ] Data survives restart and schema upgrade.
  - [ ] The store file is readable only by the user.
  - [ ] Export and import round-trip without loss, and corruption is detected.
- **Dependencies:** 51
- **Tests:** `tests/test_jarvis_memory_store.py` with restart, migration, permission, round-trip and corruption cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 63. Semantic memory search

- **Feature:** A local index finds relevant memory and allowed documents by meaning, with keyword search as fallback. It works offline.
- **Acceptance criteria:**
  - [ ] A paraphrased query finds the right stored item.
  - [ ] Search works with no network access.
  - [ ] The index rebuilds when entries change.
  - [ ] Results show a score and source, and a fixture corpus passes.
- **Dependencies:** 62, 53
- **Tests:** `tests/test_jarvis_memory_search.py` with the fixture corpus and rebuild case.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 64. Episodic memory

- **Feature:** Completed tasks are recorded as episodes with goal, plan, actions, outcome, time and lessons, when the user allows history.
- **Acceptance criteria:**
  - [ ] An enabled episode is stored at task end.
  - [ ] The user can read a short episode summary.
  - [ ] Deleting an episode removes it from search and storage.
  - [ ] Storage has a size cap and rotation rule.
- **Dependencies:** 62, 42
- **Tests:** `tests/test_jarvis_episodes.py` with store, recall, delete and rotation cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 65. Preference memory

- **Feature:** Preferences are stored as typed key, value, source, confidence and confirmation state, separate from facts.
- **Acceptance criteria:**
  - [ ] An explicit preference is saved after confirmation.
  - [ ] The newest confirmed value wins over an older one.
  - [ ] Invalid values are rejected with a plain reason.
  - [ ] Preferences are visible in the export.
- **Dependencies:** 62
- **Tests:** `tests/test_jarvis_preferences.py` with type, conflict and export cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 66. Memory prioritisation

- **Feature:** Each memory gets a score from recency, relevance, use count, importance and user pin. Retrieval uses the score and caps the result count.
- **Acceptance criteria:**
  - [ ] A pinned item ranks first.
  - [ ] Stale low-score items drop out.
  - [ ] The score has a plain explanation in the trace.
  - [ ] Fixture tests produce the same order every run.
- **Dependencies:** 63, 61
- **Tests:** `tests/test_jarvis_memory_rank.py` with pin, stale and ordering fixtures.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 67. Memory expiration

- **Feature:** Temporary memory and episodes can have a time to live. Expired items are hidden and then purged.
- **Acceptance criteria:**
  - [ ] A time-limited item is gone after the clock advances past its time to live.
  - [ ] Pinned or approved items are exempt until the user removes them.
  - [ ] Purges are written to the audit log.
  - [ ] Tests use a fake clock.
- **Dependencies:** 62, 66
- **Tests:** `tests/test_jarvis_memory_expiry.py` with fake-clock, exemption and purge-log cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 68. Memory correction

- **Feature:** The user can correct or replace a stored fact or preference. The new value is used at once and the old value is kept only in a change record.
- **Acceptance criteria:**
  - [ ] A correction replaces the value used by later answers.
  - [ ] Search returns the corrected value.
  - [ ] The change record shows what changed and when.
  - [ ] Tests cover fact and preference corrections.
- **Dependencies:** 62, 69
- **Tests:** `tests/test_jarvis_memory_fix.py` with fact, preference and history cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 69. Memory controls

- **Feature:** A UI and CLI list, search, edit, forget one, forget all, export and pause memory, with a plain label of what is stored and why.
- **Acceptance criteria:**
  - [ ] The list shows source and date for each item.
  - [ ] Forget removes the item from the store, index and episodes.
  - [ ] Forget all asks for confirmation and completes.
  - [ ] Pause stops new writes, and no hidden memory files remain.
- **Dependencies:** 62
- **Tests:** `tests/test_jarvis_memory_controls.py` and a view test in `app/Tests/FreefallClientTests/`.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 70. Memory isolation

- **Feature:** Namespaces separate tasks, apps, private mode and other profiles. Every read and write checks access to the namespace.
- **Acceptance criteria:**
  - [ ] Private-mode entries never appear in normal search.
  - [ ] Cross-namespace access is denied and logged.
  - [ ] Optional at-rest encryption uses a local key.
  - [ ] Isolation and denial tests pass.
- **Dependencies:** 62, 91
- **Tests:** `tests/test_jarvis_memory_isolation.py` with private-mode, cross-namespace and encryption cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M
