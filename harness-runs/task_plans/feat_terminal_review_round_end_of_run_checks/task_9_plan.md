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

**Deviations from plan:**

- The second case's *"leaves the file uncommitted"* does not hold. The next command commits the waiting review file together with the cut-short fix. `host/end_of_run_step.py` states this under *"Deliberately not covered"* (an edit made while a record of a fix cut short exists *"counts as the fix's"*), and `test_terminal_closing_users_changes.py` → `test_an_edit_after_a_fix_was_cut_short_is_committed_with_the_fixes` pins it for any file. The new case asserts that behaviour: the fixes' commit holds the fixed file and the review file, round 1 ends first, the note names the waiting file, and the next command starts round 2.
- **Assumption:** the existing rule stands and the step is not changed to leave a newer review file out. Reversible: the file's bytes are kept and its round still waits, and leaving it out later changes the step and this one case's expectation. The documentation tasks (10, 15 and 17) should not say that a waiting review file always stays uncommitted.
