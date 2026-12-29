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

**Deviations from plan:**

- The `git grep` of the verification prints one line, which is no use of the removed helpers: the name of `test_fix_plan_functions.py` → `test_commit_fix_plan_commits_the_plan_with_its_flip` contains `_commit_fix`. Neither removed name is left anywhere under `devscene-flow-host/tests`.
- The planted wrapper already read the recorded cause from the file the list points at, through `ucl_detail_file`, so only its docstring changed. The new case proves it.
- Removing `Action.findings` broke the typecheck of five suites that are no targets here: `test_terminal_tests_agreement.py`, `test_terminal_tests_interruptions.py`, `test_terminal_tests_server.py`, `test_terminal_tests_takeover.py` and `test_terminal_tests_users_changes.py`. Their checks of that field are removed, and nothing else in them is changed.
- 18 cases of those five suites fail, each with `no answer is scripted for devscene:layer-implementer at implement`: they still expect the hand-over at `E` that Task 7 removed, or script too few fixes for the implementers that now go out. Tasks 10 to 13 own the suites and bring those cases in line.
