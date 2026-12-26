### Task 17 — Let the park-answer check admit a fork that reads no pair

**Goal:** `run-gates-park-answer.test.mjs` holds the rule that the task fork's session reads no question and answer pair, without requiring the exception for a digest the session no longer writes.

**Why it is needed.** Case (g) looks for the whole sentence *"No step of this fork but `## Override J`'s digest reads a question and answer pair under `<state_dir>/clarifications/<branch>/`, whatever origin its question names."* Task 20 removes `## Override J` from `plugin/instructions/plan_orchestration_instructions_autonomous.md` and writes *"No step of this fork reads a question and answer pair under `<state_dir>/clarifications/<branch>/`, whatever origin its question names."* The check has to pass before and after that change.

### Targets

- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] Case (g): the task fork's sentence opens `No step of this fork` and goes on, in the same sentence, to `reads a question and answer pair under` the clarifications path, `whatever origin its question names.` What stands between the two parts is free. The user-review forks' half of the case stays as it is.
- [ ] Planted samples, as the file has them for the lookup row: both sentences above pass; a sentence without the opening, one naming another directory, and one whose ending is cut fail.

**Verification:**

- The suite passes over the fork as it stands, and the planted new sentence passes too.
- The failing samples fail with the message that names both files searched.
