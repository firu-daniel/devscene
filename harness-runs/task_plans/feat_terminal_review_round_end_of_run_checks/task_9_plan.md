### Task 9 — Prove that a newer review file waits for the checks

**Goal:** A review file that arrives before the older round's checks have passed starts no round until they have, and the command typed after that starts it.

**Depends on:**

- Task 4: the ledger's round stays at work while the record says its checks are owed. That is written before the completion row runs, and *passed* only after the checks and the push of their fixes.
- Task 6: `RoundPlanningRun(…, checks=[PlantedCheck(name, check, fix)])`, whose wrapper takes the commit kind `end-of-run-fixes`, which can be killed and have its push held.

**What is there.** `tests/test_terminal_round_starts.py` holds which round goes on beside a newer review file, for every earlier part of a round. Its helpers `_drop`, `_assert_round_1_over_beside_the_newer_file` and `_assert_the_run_after_the_end_starts_round_2` say what the end looks like. The waiting file is uncommitted. It is a change of the user's, so a first fix that is due asks about it like any other.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] The file is dropped while a question of the checks is open: the answer, in the same session and at a fresh `run`, ends round 1, the note names the waiting file, and the command after that starts round 2.
- [ ] The file is dropped after a call was cut off between a fix and its commit: the next command commits the fix, ends round 1 and leaves the file uncommitted.
- [ ] The file is dropped after a headless run parked at a check: a session goes on with round 1.
- [ ] The file is dropped before a first fix is due: the question names the review file. Once the user has committed it, the answer lets the fix run, and round 1 still ends first.
- [ ] The file is dropped beside the question about a held push of the fixes' commit: the answer ends round 1. The existing case in which a push was of a commit made after the round's end still starts round 2, since its checks had passed. Update the module docstring.

**Verification:**

- `test_terminal_round_starts.py` passes. Every new case ends by showing that the next command starts round 2, through the existing helper.
- `test_a_headless_run_beside_the_newer_file_starts_its_round_with_the_older_ones_questions` still passes unchanged: a headless run does not wait.
- `test_a_second_round_over_a_finished_first_one` still passes unchanged. Its planted round has its walks at their ends and no record, so a round finished in another checkout holds nothing up.
