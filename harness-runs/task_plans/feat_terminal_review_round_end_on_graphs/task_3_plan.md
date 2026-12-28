### Task 3 — Run the round's completion row in a typed round

**Goal:** `run_review_complete_row` makes a typed round's completion check, writes the round's section of the run summary and commits it with `R5` ticked. It asks before it writes or commits a change of the user's, and loses no section when a question at its commit was answered.

**Depends on:**

- Task 1: `users_closing_changes(…, review_round=<n>)` counts an uncommitted section of round `<n>` as the run's.
- Task 2: `host/single_row.py` → `answered_before_commit(request, node, entry) -> bool`, true for a walk saved as an answered question at `node` while `entry` is open in `HEAD` and no question of the row is open.

**What is there.**

- `host/review_complete_run.py` runs the row headless. It starts again at `check` for a `Call` saved at `write`, `commit` or `tick` with `R5` open in `HEAD` (`RERUN_LINE`), and for a park whose question is gone (`RECHECK_LINE`).
- The round's number in the section comes from the ledger: `run-summary.sh write-round <branch>` reads it there, so a newer review file does not move it.
- `host/terminal_closing.py` → `closing_functions(request, functions, review_round=<n>)` puts the guard before `write_run_summary` and `commit_run_summary` when the request has a `terminal`.
- A failed check parks with `host/run_complete_templates/incomplete_park.md`. For a round, `round_commit_step.md` is added to it: it tells the reader to commit each correction before answering, because the next launch parks on a modified file. In a typed round no such park follows. There an uncommitted mark of `R3` or a later entry is taken back at the start, so the correction still has to be committed.

**Where this task stops.** The engine does not run the row in a typed round yet: that is Task 4, which passes `round_number`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_complete_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_templates/round_commit_step.md`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_park.py`
- `devscene-flow-host/tests/test_terminal_review_complete_row.py` (new)
- `devscene-flow-host/tests/test_review_complete_run.py`, `devscene-flow-host/tests/test_run_complete_step.py`
- `devscene-flow-host/tests/test_call_failures.py`

**Work:**

- [ ] `run_review_complete_row` takes `round_number: int | None = None`. With a `terminal`, `None` is a `ValueError`, and the functions go through `closing_functions` with that round. Without one it is not read.
- [ ] With a `terminal`, `answered_before_commit(request, "commit", ROUND_COMPLETE_ENTRY)` starts the walk again at `check`, narrated with `RERUN_LINE`. Without one it does so only while the summary on disk is as `HEAD` has it, both absent included. The answer still counts as used.
- [ ] `round_commit_step.md`: keep the instruction and make its reason true on both routes. A headless launch parks on an uncommitted `devscene.config.json`, and a round typed in a terminal takes back an uncommitted ledger mark. Change nothing else in the park.
- **Deviations from plan:** `devscene-flow-host/tests/test_run_complete_step.py` is a target but was not changed: no Work bullet names a change to it, and it holds neither the reworded paragraph nor a claim this task changes.
- [ ] Update the docstrings. In `test_call_failures.py`, bring the literal in `test_a_rounds_failed_completion_check_names_r5_and_the_commit_step` in line with the reworded `round_commit_step.md`: it asserts that paragraph in full, split over several source lines.

**Verification:**

- `test_terminal_review_complete_row.py`, over the real `user_review_run_complete` graph and a planted repository:
  - one commit `chore: Add run summary for feat_x` with `R5` ticked, the earlier sections byte for byte in front;
  - a failed check asks, naming the open entry and `R5`, writes no section, and passes on the answer once the correction is committed;
  - a change of the user's in the summary: asked at `write` and at `commit`, asked again while it stands; then one section in the step's commit;
  - an uncommitted section left with no noted digest: nothing asked, one section committed.
- `test_review_complete_run.py` gains the two headless cases of an answered question at `commit`, with the summary as `HEAD` has it and with an uncommitted one.
- `test_call_failures.py` passes with the new literal, and `test_a_task_runs_failed_completion_check_has_no_commit_step` in it is unchanged.
- `git grep -nE "commit each correction to the branch|next launch parks on the" -- devscene-flow-host`: every hit, read with the lines around it, agrees with the new text. A hit in a file outside the targets is brought in line too and reported as a deviation.
