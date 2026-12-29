### Task 16 — Update the configuration, watcher and maintainer references

**Goal:** `docs/config.md`, `docs/watcher.md` and `docs/instruction-files.md` say that a user-review round typed in a terminal gets the end-of-run checks, and what a change to them reaches.

**Depends on:** Tasks 1 to 4 for the behaviour, Tasks 6 to 9 for the suites named here, and Task 15, which documents the user's view in `docs/cli.md` §5, **A user-review round typed in a terminal.**

### Targets

- `docs/config.md`
- `docs/watcher.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `docs/config.md`: the row of `endOfRunChecks` and the paragraph **What an `endOfRunChecks` entry's scripts must do.** say that all three kinds of run get the checks on both routes. The part on a run typed in a terminal covers a round too, its own leftovers included. The paragraph that begins *"On a user-review round, what to do before answering"* tells a headless round's user that an uncommitted correction is committed. Say which route it means, because in a terminal such a correction stays uncommitted.
- [ ] `docs/watcher.md`: the row of `flow-walker.sh`, and **Where it runs, by execution mode.**, whose last sentence says that a typed round gets no checks. A headless round's own steps keep their text.
- [ ] `docs/instruction-files.md`, section 7: in the item on who completes a round, add that the flow host then runs the checks, and correct **Which round is at work** to the record of `host/round_at_work.py`, with the engine and `host/drive_end.py` as its writers and `test_round_at_work.py`, `test_drive_end.py` and `test_terminal_round_starts.py` as its holders.
- [ ] The same section gets one item on what a change to a round's checks reaches: `host/drive_end.py`, `host/closing_files.py` → `runs_closing_changes`, and the suites `test_terminal_review_checks_agreement.py`, `test_terminal_review_checks_interruptions.py` and `test_terminal_review_checks_users_changes.py` under `devscene-flow-host/tests/`. A change to the lines the step prints also reaches `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## The session's part`.
- [ ] In the two paragraphs of `docs/instruction-files.md` that list what the flow host does after the interactive tests, and in the one on `next:`, name the checks for a round as for a task run.

**Verification:**

- `git grep -nE "gets no(ne)?( end-of-run)? ?checks?|and none when typed|gets none" -- docs/config.md docs/watcher.md docs/instruction-files.md` finds no sentence about a round.
- Every suite, module and heading the changed text names exists.
