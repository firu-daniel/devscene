### Task 4 — Run the round's observations row in a typed round

**Goal:** `run_review_observations_row` writes and commits a typed round's improvement observations with `R5o` ticked: what the flow host noticed, what it derives from the round's committed files, and what the session noted of the interactive tests.

**Depends on:**

- Task 1: `ObservationsFunctions` with a `review_round` releases the file and takes over the round's notes.
- Task 2: `guarded_functions(request, functions, review_round=<n>)` asks before the write and before the commit, and recognises an uncommitted block of the round as the run's.

**What is there.**

- The row takes the newest review file's round from `active_review_round`.
- The entries under the round's label live only in the drive that wrote them. So the row discards a walk saved as a `Call` at `commit` while `R5o` is open in `HEAD`, and starts again at `write`.
- A question asked at `commit` saves the walk as an interrupt there. Its answer is read by a new process, which has no such entries, so continuing at `commit` would commit the file without them.
- `closing_functions` in `host/terminal_closing.py` puts the guard before a row's functions only with a `terminal`.

**Where this task stops.** The engine does not run the row in a typed round yet: that is Task 5.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_closing.py`
- `devscene-flow-host/tests/test_terminal_review_observations_row.py` (new)

**Work:**

- [ ] The row takes `round_number: int | None = None`. With a `terminal` it is the round, also beside a newer review file, and `None` is a `ValueError`. Without one it is not read and the active round stays the rule.
- [ ] With a `terminal`, the guard stands before the functions; `closing_functions` takes the round and hands it on.
- [ ] With a `terminal`, an answered question at `commit` with `R5o` open in `HEAD` also starts the walk again at `write`. The answer still counts as used. A headless row is unchanged.
- [ ] Update the module docstring.

**Verification:**

- `test_terminal_review_observations_row.py`, over the real `user_review_improvement_observations` graph and a planted repository:
  - one commit `chore: Log improvement observations for feat_x` with `R5o` ticked, whose file holds, in order, the recorded entries of an earlier call, the notes, and the round's block;
  - a newer review file on disk changes neither the label nor the derived entries;
  - a walk saved at `commit`, a `Call` and an answered interrupt: the block is in the commit once, and nothing is asked about it;
  - a change of the user's in the file: asked at `write`, asked again while it stands, committed by the user, then the step;
  - a refused commit: a note, `R5o` ticked alone, the file back at `HEAD`, the recorded entries still in the record.
- Which conditions are derived is proved by `test_round_closing_observations.py`; add no case for that.
- Without a `terminal` the row behaves as before, so `test_review_observations_run.py` needs no edit.

**Deviations from plan:**

- That `test_review_observations_run.py` and `test_terminal_closing.py` still pass unedited rests on reading the code: this unit did not run them. Deferred to the Run gates phase.
