### Task 22 — Remove the no-file pass from the entry loop's host functions

**Goal:** `commit_review` is the one way a review's generating entry is ticked, and a resolved review with no index is an error instead of a clean pass.

**Depends on:** Tasks 20 and 21, which removed the last uses of `PASS_QUESTIONS_OUTCOME` and `FLIP_REVIEW_ENTRY` outside `host/entry_loop.py` and `tests/test_entry_loop.py`. Task 34, which planted a clean index for each ticked review in `tests/test_run_driver_command.py`, `tests/test_run_driver_walk.py` and `tests/test_run_driver_control.py`; those three suites drive the whole table, are that task's files, and need no edit here.

**No fallback for an older run.** The task prompt states that the graph-driven phases are released to no adopter and that a run paused before this change needs no fallback or migration. So the rule *"a row whose rendered index is not a file, while the ledger marks `review_entry` resolved, has no open entry"* is deleted, not kept beside the new one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` — its module docstring only.
- `devscene-flow-host/tests/test_entry_loop.py`
- `devscene-flow-host/tests/test_loop_entry.py`

**Work:**

- [ ] `entry_loop.py`: delete `FLIP_REVIEW_ENTRY`, `PASS_QUESTIONS_OUTCOME`, the `FUNCTIONS` row and the `flip_review_entry` half of `_review`. `_flip`'s `label` parameter loses its last caller; remove it with its `on_committed` branch. `commit_review`'s missing-index failure reads `commit_review at '<node>': the review wrote no <index>`, since either verdict reaches it.
- [ ] `open_unit`: delete the generator branch, so it is `first_open_unit(read_readiness(<index>))` for every row. `read_readiness` raises for an absent index, and an index with no entry has no open unit. Update the docstring's rules for `open_unit`, `commit_review` and `commit_questions`: both commits run on a review with or without a finding.
- [ ] `loop_entry.py`: the decision order does not change. Update the docstring's sentences on a reviewer's `PASS` carrying questions, which now parks at `questions_push` after a commit, and check that a resolved generating entry with a clean index and an open fix entry is `StartLoop("pick")`. `engine_run.py`: the docstring's *"so a pair a resolved generating entry consumed with no index is never held"* drops *"with no index"*.
- [ ] `test_entry_loop.py`: delete the two `flip_review_entry` cases and the half of the no-generator case that calls it. The clean-pass case plants an index with no entry: `pick` is `done` and `flip_row_entry` ticks `A2f`. Add: the same ledger with no index fails `pick` with `the readiness index '<path>' does not exist`; `commit_review` over an index with no entry commits it with `--flip A2g`.
- [ ] `test_loop_entry.py`: the cases named `…_with_no_index_…` plant a clean index and keep their results; add one with no index and both entries ticked, a `RecordError`. The `[-]` cases stay unedited: a skipped row is decided before the index is read.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop.py` and the same with `tests/test_loop_entry.py` pass.
- `git grep -nE "flip_review_entry|FLIP_REVIEW_ENTRY|pass_questions|PASS_QUESTIONS" -- devscene-flow-host/src devscene-flow-host/tests/test_entry_loop.py` returns no hit.
