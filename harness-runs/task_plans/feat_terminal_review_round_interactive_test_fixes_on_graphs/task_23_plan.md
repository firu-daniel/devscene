### Task 23 — Correct the maintainer notes and the gate's list of graphs

**Goal:** Tell whoever edits the instruction files that no session of an autonomous flow orchestrates anything any more, and name the new graph where the documentation lists what Gate 3 validates.

**Depends on:** Tasks 19 to 21, which hold the instructions these notes describe; Task 22, which deleted `plugin/instructions/user_review_fixes_instructions_autonomous.md` and `plugin/instructions/improvement_observations_instructions.md` and took them out of the lists.

### Targets

- `docs/instruction-files.md`
- `docs/development.md`

**Work:**

- [ ] `## 2. The mode contract`: no autonomous fork is left. Family 3 is a core with one fork, the semi-autonomous one, and `user_review_fix_plan_writing_instructions_autonomous.md` holds the session's part of the whole typed round. The orchestration core's `### E.3 Fix loop` serves the semi-autonomous forks as steps; the flow host makes these fixes itself, with the prompts row `E.3` states and, in a round, the review it states. In **Sanctioned cross-fork anchors**, correct class (i)'s note on who cites the ask-vs-assume policy and class (ii), and drop the sweep for `overrides? [ei]`, whose anchors are gone.
- [ ] The ledger and the pause protocol: remove the rule that a session's commit is a commit point, since no session of an autonomous flow commits, and the notes on the pause steps that `autonomous_pause_and_ledger.md` no longer holds. What the notes say of the files and of who parses the templates stays.
- [ ] `## 7`, `## 9` and `## 10`: remove the note on the session's report file. `## 9` says that the flow host derives every entry of a round, that no instruction file governs a session's notes, that `records/session_notes.py` reads both notes files only for what a session of an earlier version left, and that the entry's format is described in `cli/templates/state-dir/improvement_observations/README.md`, with its copy under `harness-runs/`. In `## 10`, remove the bullet on `next:` with `findings:`: no call prints either.
- [ ] `docs/development.md` → **Gate 3**: add the round's graph of the test fixes after the one of its interactive tests. The two graphs of a task run's interactive tests and their fixes are missing from that list too; add them, so that it names every graph the command validates.

**Verification:**

- `git grep -nE "user_review_fixes_instructions_autonomous|improvement_observations_instructions|session_report|next: R4" -- docs/instruction-files.md docs/development.md` prints nothing.
- Every `-d cli/templates/scripts/flows/…` path of `package.json` → `validate:graphscene-schema` is named under **Gate 3**.
- Every heading and file the changed notes name exists.
