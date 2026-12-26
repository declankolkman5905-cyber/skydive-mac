# Part 1B: Memory and personality (principles 11-20)

Stage 2 principles. [Back to the index](../JARVIS_IMPLEMENTATION_SPEC.md).

## 11. Long-term memory

- **Feature:** A persistent store keeps approved facts and preferences with a source, date and confidence. It uses a local file or SQLite database in the app data folder.
- **Acceptance criteria:**
  - [ ] Approved items survive a restart.
  - [ ] Nothing is stored without approval or an explicit remember request.
  - [ ] The user can list, edit and delete every stored item.
  - [ ] The store refuses secrets and writes only to a local path.
- **Dependencies:** 62, 68, 69
- **Tests:** `tests/test_jarvis_memory.py` with restart, approval and deletion cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 12. Short-term memory

- **Feature:** A bounded working context holds the current task, recent turns and scratch notes. A policy drops old items when the budget is full.
- **Acceptance criteria:**
  - [ ] The active task is kept across steps in one session.
  - [ ] Old turns are dropped by the documented policy when the budget is reached.
  - [ ] A new session clears short-term state.
  - [ ] Tests show the budget is never exceeded.
- **Dependencies:** 61
- **Tests:** `tests/test_jarvis_working_memory.py` with budget, eviction and reset cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 13. Personal preferences

- **Feature:** A preference store records how the user likes things done: answer length, tone, language, time zone, favourite apps and approval habits. It learns from explicit statements and confirmable suggestions.
- **Acceptance criteria:**
  - [ ] Keep replies short persists after a restart.
  - [ ] A suggested preference needs user confirmation before it is saved.
  - [ ] A new confirmed value replaces the old one and keeps a change record.
  - [ ] Preferences are visible and editable in Settings and CLI.
- **Dependencies:** 11, 65
- **Tests:** `tests/test_jarvis_preferences.py` with explicit, suggested and conflicting preference cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 14. Personalisation

- **Feature:** The response writer and planner read preferences and the personality profile to adjust wording, format, language and default choices.
- **Acceptance criteria:**
  - [ ] The same request gives a short or detailed answer based on the verbosity preference.
  - [ ] Date, time and number formats follow the user locale.
  - [ ] Personalisation never weakens safety, honesty or permission rules.
  - [ ] Fixture answers show the effect of each preference.
- **Dependencies:** 13, 18, 65
- **Tests:** `tests/test_jarvis_personalisation.py` with profile fixtures and safety-invariant checks.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 15. Relationship context

- **Feature:** Entity records hold recurring people, projects, roles and links between them. The user builds them from chat or Settings with approval.
- **Acceptance criteria:**
  - [ ] A person record can be created, updated and deleted.
  - [ ] Asking what is linked to a project returns its people and tasks.
  - [ ] Contact data is never imported without permission.
  - [ ] Deleting an entity removes its links.
- **Dependencies:** 11, 64, 70
- **Tests:** `tests/test_jarvis_relationships.py` with create, link, lookup and delete cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 16. Historical recall

- **Feature:** The user can search past episodes, tasks and outcomes by date, person or topic.
- **Acceptance criteria:**
  - [ ] What did we do last Tuesday returns matching episodes with date and outcome.
  - [ ] Search returns results in under one second on a 10,000-entry fixture store.
  - [ ] An empty result gets an honest no match answer.
  - [ ] The user can delete a past session from history.
- **Dependencies:** 63, 64, 68
- **Tests:** `tests/test_jarvis_recall.py` with date, topic and empty-result cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 17. Learning from corrections

- **Feature:** When the user corrects an answer or action, the agent stores the correction as a rule or preference and checks later plans and replies for the same mistake.
- **Acceptance criteria:**
  - [ ] No, call me Declan changes later replies in this and the next session.
  - [ ] The correction is applied to later plans.
  - [ ] The user can list and remove learned rules.
  - [ ] A regression test shows the earlier wrong answer is not repeated.
- **Dependencies:** 13, 66, 68
- **Tests:** `tests/test_jarvis_corrections.py` with correction, reuse and removal cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 18. Personality consistency

- **Feature:** One personality profile (name, tone, phrase style, honesty rules) defines how text and voice outputs speak.
- **Acceptance criteria:**
  - [ ] The profile loads on start and is the only source for style prompts.
  - [ ] Changing the tone preset changes text output in fixture tests.
  - [ ] Three tone presets pass offline tests.
  - [ ] The profile cannot turn off honesty or safety rules.
- **Dependencies:** 13, 51
- **Tests:** `tests/test_jarvis_personality.py` with three presets and a safety check.
- **Stage:** 2 - Memory and personalisation
- **Size:** S

## 19. Proactive assistance

- **Feature:** Optional suggestions appear from local context, such as an unfinished task or a repeated routine. Suggestions have a reason, rate limits and quiet hours.
- **Acceptance criteria:**
  - [ ] Proactive suggestions are off by default and can be turned off per category.
  - [ ] Each suggestion states why it was offered.
  - [ ] At most the configured number of suggestions appear per hour.
  - [ ] Quiet hours and Do not suggest this again work.
- **Dependencies:** 38, 46, 66
- **Tests:** `tests/test_jarvis_proactive.py` with rate limit, quiet hours, opt-out and reason cases.
- **Stage:** 2 - Memory and personalisation
- **Size:** M

## 20. Privacy awareness

- **Feature:** Data is labelled private, sensitive or normal before it is stored, sent to a model or shown in a log. Secrets and private fields are redacted or refused.
- **Acceptance criteria:**
  - [ ] Seeded API keys, passwords and private identifiers are never written to memory or logs.
  - [ ] Cloud request builders include only approved and redacted fields.
  - [ ] Memory views show a privacy label for each item.
  - [ ] Redaction tests cover keys, tokens, email addresses and health text.
- **Dependencies:** 62, 69, 95
- **Tests:** `tests/test_jarvis_privacy.py` with seeded sensitive strings and redaction checks.
- **Stage:** 2 - Memory and personalisation
- **Size:** M
