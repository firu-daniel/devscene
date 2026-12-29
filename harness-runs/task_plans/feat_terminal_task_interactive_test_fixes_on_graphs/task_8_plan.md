### Task 8 — Play the fixes' implementers in the planted runs

**Goal:** Have the stand-in session of the test suites start the implementers the flow host names, instead of making and committing the fixes itself.

**Depends on:** Task 7, after which a typed task run answers a failed round with `action: dispatch` for `layer-implementer` at node `implement`, one per finding and layer, and commits each finding itself with `--unit review_item --plan <the round's merged list>`.

**Where this task stops.** The suites that use these helpers get their new cases in Tasks 9 to 13.

### Targets

- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/test_task_planning_run.py`

**Work:**

- [ ] `terminal_docs_run.py`: `drive_session` keeps its `fixes` parameter, but plays it differently. Each item is the files the next implementer of a finding writes before it returns `implemented`, in the order the findings are met, and is taken only for an implementer whose prompt names a file under the `qa_reviews` folder. Remove `_fixes_all`, `_commit_fix`, the branch of `_Session.drive` for a hand-over at `E`, `Action.findings` and what only these used. The branch for a round's `R4` stays.
- [ ] A finding for which `fixes` holds nothing takes the implementer's next scripted answer from `answers`, so that a case can give a blocker, a `prohibited` return or an overload there.
- [ ] `task_planning_run.py`: correct the docstring where it says that the session itself fixes and commits a finding of the interactive tests. The planted wrapper already takes `--unit review_item` over such a list; have it read the recorded cause from the file the list points at, as `ucl_detail_file` does, if it does not yet. `kill_at_commit` can name a finding of a round's list by its round and number.
- [ ] `test_task_planning_run.py`: one case for the cause of such a finding, and one for a kill at its commit.

**Verification:**

- `test_task_planning_run.py` passes.
- `git grep -n "_commit_fix\|_fixes_all" -- devscene-flow-host/tests` prints nothing.
