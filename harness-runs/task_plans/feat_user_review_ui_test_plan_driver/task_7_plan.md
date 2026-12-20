### Task 7 — Run one drive of the update

**Goal:** `run_ui_test_plan_row(request, *, worked_in_this_drive)` takes the active round's update from wherever an earlier drive left it to its end, a park or a pause, and reports which answers it used up.

**Depends on:**

- Task 1: the graph and its node ids. `host/fix_plan_graph.py` → `bind_review_round` binds it to the round.
- Task 2: `read_update_pairs` and `read_open_update_parks`, which return this round's pairs and open parks of this flow.
- Task 4: `UiTestPlanPromptBuilder` (takes the pairs) and `UiTestPlanExecutor`.
- Task 5: `UiTestPlanFunctions`. `commit_ui_test_update` answers `redo` by itself when the files on disk are not what the writer left, so continuing at that node is always safe. Task 1's counter `redo` (cap 2) ends the walk in a `Stop` at `commit_update`, reason `plan_changed`, on its second `redo`.
- Task 6: `act_on_ui_test_plan_exit`, which turns that `Stop` into one park raised by `user_review_ui_test_plan commit_update`.

**Where this task stops.** Task 9 registers the row and passes `worked_in_this_drive`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_run.py` (new)
- `devscene-flow-host/tests/test_ui_test_plan_run.py` (new)

**Work:**

- [ ] The entry, first match wins. An open park of this round is `park`: narrate `STILL_PARKED_LINE`, run and write nothing. A saved `Call` at `commit_update` or `tick`, or a saved park at one of them resuming at itself, continues there. Everything else starts at the writer: no walk, one that cannot be read, a saved dispatch, a writer's park, a walk ended by the `plan_changed` `Stop` once its park is answered, and `commit_questions`, whose questions lived only in the drive that asked them. A start uses `start_run`, so `redo` counts from 0 again; a continued walk keeps its count.
- [ ] The run, built as `host/fix_plan_run.py` builds its own: `ClaudeExecutor` inside `UiTestPlanExecutor`, built at the first dispatch; `KillSwitchSignals` over `FileRunSignals`; the dispatch counter created when absent and never reset; `planning_limits`; `FAILURE_OUTCOME`; the sessions closed in a `finally`.
- [ ] `UiTestPlanBoundary`: `None` for a set of calls, so no pause or time stop falls between the writer and its commit; for the writer, `set_seconds` plus two `CALL_SECONDS`. `FileRunSignals` exempts a drive's first set from the time check, and the writer is this row's first set, so pass `first_exempt=not worked_in_this_drive`. A fresh job that starts with the update always runs it.
- [ ] The answers. The writer gets every pair of this round raised by the writer node, archived ones included, since a stopped run's watcher archives an answer the update has not used. `consumed` is top-level indices only, ascending: the pairs of this flow raised by a function node whenever a walk ran, and those raised by the writer only once `RU` is resolved in `HEAD`. Pairs of another flow or of the engine session are never in it.
- [ ] The suite, with `tests/fake_planning_agent.py`: every entry above; a pair of another round, flow and phase in no prompt and not consumed; a second round of questions, after which the writer gets both answers; a deadline too near, with and without earlier work in the drive; a PAUSE that appears while the writer runs waits until its commit has landed. For the limit, replace this module's `UiTestPlanFunctions` with a subclass that edits a plan file before `commit_ui_test_update` runs. Edited once, the writer runs twice and one update lands. Edited every time, the writer runs twice, nothing is committed and one question is written; a launch before the answer runs no writer and writes no second question; the launch after it starts the writer, whose prompt does not hold that answer, and prints the pair as consumed.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ui_test_plan_run.py` passes.
- No case asserts a duration or sleeps out a backoff (`PD_BACKOFF_SECS` is `0`).
