### Task 11 — Run one drive of a round's fixes

**Goal:** Let `run_entry_loop` run the fix row: with the review limit, the fix answers, and a start that undoes only an interrupted fix.

**Depends on:**

- Task 5: `EntryLoopFunctions(review_limit=…)`.
- Task 7: `LayerReviews(row, *, repo_root, state_dir, branch, cap, answered_after)`, with `spent` as that callable and `last_failed`, a `FailedReview(unit, layer, file)` or `None`.
- Task 8: `LoopPromptBuilder(reviews=…)` and `EntryLoopExecutor(reviews=…)`.
- Task 9: `FixItemAnswers(graph, row, *, repo_root, state_dir, branch)`, with `notes_for`, `unit_committed`, `answered_after` and `consumed(pending_nodes)`.
- Task 10: `restore_fix_files(repo_root, state_dir, branch)`, and `host/open_fix.py` → `OpenFixStore(repo_root, state_dir, branch)` with `write(unit)` and `clear()`, each called while `RefusalStore`'s lock is held. The next launch reads that record to tell whether a fix was started and has not landed.
- Task 6, which last changed `host/entry_loop.py`.

`run_entry_loop` (`host/loop_run.py`) restores the run copy at every start, which removes every untracked file outside the state directory. In a user-review round such a file may be a person's, so this row restores only after an interrupted fix. Today's engine session does not remove them either.

An answered park at a function node is normally continued at that node, over the files as they are. At `limit` and `advance` that is unsafe. On a fix's second layer, the first layer's edits exist only in the working tree, and a new GitHub job or a launch made before the answer has removed them while the saved walk stays. The walk would then implement the second layer alone and commit it. So a fix parked at one of these two nodes runs again whole. A park at `commit` is safe: over an emptied tree the commit answers `no_work`, which leads back to `pick`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`, `host/entry_loop.py`
- `devscene-flow-host/tests/test_loop_run.py`, `test_entry_loop.py`

**Work:**

- [ ] `LoopRequest` gets `fix_items: FixItems | None = None`, a frozen dataclass here with one field, `unfinished: bool`. With `None`, everything behaves as today.
- [ ] The start, with `fix_items` set:
  - an answered park (`planning_entry.answered_park`) at `pick`, `commit`, `push`, `close` or `close_push`: publish only, and leave every file as it is, since the call runs again over them;
  - otherwise, when `unfinished`, which an answered park at `limit` or `advance` always is: `prepare_drive` with `keep_walk=False`, then `restore_fix_files`, narrating `restored <n> file(s) an interrupted fix left under <state_dir>` when it changed any;
  - otherwise: `drive_start.publish_landed` and `Observations.note_restore(None)`.

  Then `decide_loop_entry` decides, as for every row, with one exception: where it answers `ContinueLoop` for a park at `limit` or `advance`, the drive runs `StartLoop(PICK_NODE)` instead, which discards the saved walk. An unanswered park still answers `LoopStillParked`. `loop_run.py`'s docstring states the three starts and this exception.
- [ ] The parts, with `fix_items` set: one `FixItemAnswers` in place of `UnitAnswers` and one `LayerReviews`, its `cap` read from `graph.counters["iteration"].cap` and its `answered_after` from the answers. They go to the prompt builder, the executor and the functions.
  - The record of the started fix: `EntryLoopFunctions` gets `on_picked: Callable[[str], None]`, a no-op by default like `on_committed`. `pick_entry` calls it with the entry's `park_unit` just before it answers `next`, so before any agent of the fix starts. This row's `on_picked` calls `OpenFixStore.write`, and its `on_committed` also calls `OpenFixStore.clear`. Nothing else clears the record: not a restore, a park or a commit that answers `no_work`.
- [ ] `LoopOutcome` gets `failed_review: FailedReview | None = None`, the drive's `LayerReviews.last_failed`. `consumed` is the answers' `consumed(pending_nodes)` after the walk, and `()` when no walk ran.
- [ ] Tests with the suite's planted loop: each of the three starts, with and without the restore script having run; an answered commit park that keeps the tree; a two-layer fix with an answered park on its second layer, at `limit` and at `advance`, each resumed over a clean tree and over a tree still holding the first layer's edits, where both layers are implemented again before the one commit; the same park relaunched before its answer, which starts no agent, and then answered, with the same result; the cap taken from the graph; the record on disk when the fix's first agent starts, gone once the fix landed, and kept after a park and after `no_work`; `on_picked` called on `next` alone; `consumed` after a landed fix and after a halt before the failed call ran again; a task row's outcome and calls unchanged.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py`, and the same for `tests/test_entry_loop.py`, pass.
- No resume commits or ticks a fix while the edits of one of its layers are missing from the working tree.
- The existing boundary rule needs no change: a row with a findings folder already counts a review for each layer, and stops for a pause or the job's time only at `pick`.
