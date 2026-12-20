### Task 11 — Run one drive of a round's fixes

**Goal:** Let `run_entry_loop` run the fix row: with the review limit, the fix answers, and a start that undoes only an interrupted fix.

**Depends on:**

- Task 5: `EntryLoopFunctions(review_limit=…)`.
- Task 7: `LayerReviews(row, *, repo_root, state_dir, branch, cap, answered_after)`, with `spent` as that callable and `last_failed`, a `FailedReview(unit, layer, file)` or `None`.
- Task 8: `LoopPromptBuilder(reviews=…)` and `EntryLoopExecutor(reviews=…)`.
- Task 9: `FixItemAnswers(graph, row, *, repo_root, state_dir, branch)`, with `notes_for`, `unit_committed`, `answered_after` and `consumed(pending_nodes)`.
- Task 10: `restore_fix_files(repo_root, state_dir, branch)`.

`run_entry_loop` (`host/loop_run.py`) restores the run copy at every start, which removes every untracked file outside the state directory. In a user-review round such a file may be a person's, so this row restores only after an interrupted fix. Today's engine session does not remove them either.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/tests/test_loop_run.py`

**Work:**

- [ ] `LoopRequest` gets `fix_items: FixItems | None = None`, a frozen dataclass here with one field, `unfinished: bool`. With `None`, everything behaves as today.
- [ ] The start, with `fix_items` set:
  - a saved park at a function node that has been answered (`answered_function_park`): publish only, and leave every file as it is, since the call runs again over them;
  - otherwise, when `unfinished`: `prepare_drive` with `keep_walk=False`, then `restore_fix_files`, narrating `restored <n> file(s) an interrupted fix left under <state_dir>` when it changed any;
  - otherwise: `drive_start.publish_landed` and `Observations.note_restore(None)`.
  Then `decide_loop_entry` decides, as for every row.
- [ ] The parts, with `fix_items` set: one `FixItemAnswers` in place of `UnitAnswers` and one `LayerReviews`, its `cap` read from `graph.counters["iteration"].cap` and its `answered_after` from the answers. They go to the prompt builder, the executor and the functions.
- [ ] `LoopOutcome` gets `failed_review: FailedReview | None = None`, the drive's `LayerReviews.last_failed`. `consumed` is the answers' `consumed(pending_nodes)` after the walk, and `()` when no walk ran.
- [ ] Tests with the suite's planted loop: each of the three starts, with and without the restore script having run; an answered commit park that keeps the tree; the cap taken from the graph; `consumed` after a landed fix and after a halt before the failed call ran again; a task row's outcome and calls unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py` passes.
- The existing boundary rule needs no change: a row with a findings folder already counts a review for each layer, and stops for a pause or the job's time only at `pick`.
