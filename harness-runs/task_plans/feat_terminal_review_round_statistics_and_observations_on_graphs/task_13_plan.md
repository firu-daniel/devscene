### Task 13 — Prove the user's changes survive the two steps

**Goal:** Prove, in a run copy and in the main checkout, that no change of the user's is discarded or committed during a typed round's statistics and observations, but for the cases the documentation names.

**Depends on:** Task 6's planted round with `main_checkout`, its stand-in session and its kills. Tasks 2, 3, 4 and 5, which own the source modules under `### Targets` and the rules this suite proves. The rules, restated:

- Before the writer goes out and before the statistics' commit the run looks at the statistics file alone; before the observations are written and before their commit, at the observations file alone. A change of the user's there is asked about with nothing touched, for as long as it stands.
- Any other file is neither named nor touched.
- Once `R5o` is resolved, the run asks about nothing.
- An edited review file or task prompt is screened before the writer goes out, then committed alone. An owed return is taken first.

**The model to follow** is `test_terminal_closing_users_changes.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_closing_users_changes.py` (new)
- Only where a case shows that a rule above does not hold:
  - `devscene-flow-host/src/devscene_flow_host/host/closing_files.py`, `devscene-flow-host/src/devscene_flow_host/host/observations.py` (Task 2)
  - `devscene-flow-host/src/devscene_flow_host/host/terminal_closing.py` (Tasks 2 and 4)
  - `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py`, `devscene-flow-host/src/devscene_flow_host/host/review_statistics_run.py` (Task 3)
  - `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py` (Task 4)
  - `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (Task 5)

**Work:**

- [ ] One round in which a modified, a new, a deleted, a staged and an ignored file the steps have no business with stand from before the statistics to the hand-over. Each is at the end as the user left it and in no commit.
- [ ] A change of the user's in each of the two files, before its step and at its commit. Each is asked about, stays asked about when the answer changes nothing, and lets the round go on once the user committed it or moved it away. For the observations, one change is inside an uncommitted block under the round's label.
- [ ] An edit of a review file while the writer is out, and one of the task prompt before it goes out. An unsafe edit ends the round.
- [ ] Each case that cannot be told apart, with what happens to the edit: those the docstrings of `host/closing_files.py` and `host/statistics_run.py` list for a round, a tick of `R5s` the user committed, and a headless run that takes over in a run copy, which asks about neither file.

**Verification:**

- Every case runs in both kinds of checkout, by parametrization, but for those a headless drive starts or ends, which happen in a run copy.
- A file's bytes, mode and index state are compared, not only its presence.
- In every asked case the question names the path, and no commit was made between the question and the answer.
- The module docstring names what `test_terminal_closing_users_changes.py` already proves through the same guard and this suite leaves out.
- Where a case shows that a rule above does not hold, the fix is in the source modules `### Targets` lists and in no other source file, and it is recorded under `**Deviations from plan:**`. Where every case passes, the new suite is the task's only change.

**Deviations from plan:**

- The plan says the run asks about nothing once `R5o` is resolved. That holds after a hand-over. A call killed right after the observations' commit landed leaves the row's walk at `commit`, and an edit of the observations made then is asked about once. `host/engine_run.py` documents that a mark counts as the step being done "unless a walk of the row is saved at a function node", so no source was changed. The edit is neither lost nor committed by the run, and `test_an_edit_after_a_call_that_died_at_its_landed_commit_is_asked_about` holds this.
- **Assumption:** the ordinary at-the-commit cases reach that point by a process killed at the commit, since the row leaves no other moment between a write and its commit for the user to act in. Reversible: it is a choice of test setup alone.
