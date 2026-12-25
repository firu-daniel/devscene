### Task 2 — Pass the leave-out list with a review's commits

**Goal:** The flow host can hand the commit script a leave-out list for a review's own commit and for the commit of a review's finding, and passes none unless a caller gives one.

**Depends on:** Task 1. `commit-on-branch.sh` takes `--leave-out <repo-relative file under the state directory>` for `--unit task`, `--unit review_item` and `--unit review_plan_file`; the file is NUL-separated repo-relative paths.

**Where this task stops.** Who builds the list, and what is in it, is Task 3's. Which calls pass one is Task 6's. Every caller of today passes none.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_entry_loop.py`

**Work:**

- [ ] `commit_points.py`: `commit_unit` takes `leave_out` for both of its `UNIT_KINDS`; `LEAVE_OUT_UNIT` and its `ValueError` go. `commit_review_file` gains `leave_out: str | None = None`, passed as `--leave-out <file>` only when given.
- [ ] `entry_loop.py`: `EntryLoopFunctions` asks its `leave_out` callable once, right before each `commit_review` and `commit_questions` call too, and passes the answer on, as `commit_entry` does today. The default stays the callable that answers `None`.
- [ ] Both module docstrings state the new rule in place of the old one, `leave_out` for a task alone.

**Verification:**

- `test_commit_points.py`: the exact argument vector of `commit_unit` for `review_item` and of `commit_review_file`, each with and without a list.
- `test_entry_loop.py`: `commit_review`, `commit_questions` and a review row's `commit_entry` pass what the callable answers, ask it once per call, and pass no flag when it answers `None`.
- The argument vectors of every existing case are unchanged.
