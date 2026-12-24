### 1. A held push leaves a function node as an exception, which GraphScene's node contract reserves for a defect

**Grade:** Should Fix
**Layer:** devscene-flow-host

**Site:** `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py` → `raise_held_push`, at `raise HeldPushError()`, reached from inside `FunctionHost.run` through:

- `report_push`, called by `tick_entry` and by the function hosts in `host/statistics_step.py`, `host/observations_step.py`, `host/clarification_digest_step.py`, `host/run_complete_step.py`, `host/ui_test_plan_step.py`, `host/docs_survey_step.py`, `host/docs_phase_off.py`, `host/docs_document_commits.py`, `host/catalog_commits.py` and `host/catalog_summary.py`;
- `host/screen_functions.py` → `_commit_rescreened`, at `raise_held_push(result)`.

**Rule:**

- `.claude/context/devscene-flow-host.md` → `## Errors`: *"A function in a flow's function table keeps GraphScene's node contract"*.
- That contract is `graphscene/src/graphscene/model/execution.py` → `FunctionHost`, point 8: *"An exception out of `run` is a defect and propagates."*
- `.claude/context/graphscene.md` → `## Execution and run mode`: *"An anticipated failure of a run is a returned `Failed`, never raised; an exception out of `Executor.run`, `FunctionHost.run` or a hook is a defect"*.

**Problem.** A held push is an anticipated state with its own planned stop, not a defect. The step has already settled its outcome (`outcome = Completed(COMMITTED_OUTCOME)` in `statistics_step.py` → `_commit`), but the raise discards it. The host then uses GraphScene's defect path as ordinary control flow: the exception crosses `execute_set`, no `CallRun` row reaches the `CallSink`, and the saved walk stays at a call that succeeded.

The cost shows in `docs_document_commits.py`: `close` has to catch the error, finish its work and re-raise it, and `finish` needs an `except HeldPushError: raise` ahead of its `except Exception`. Any later step with a broad `except` around such a call needs the same care.

The justification in `harness-runs/task_plans/fix_driver_unpushed_commits/task_8_plan.md` (*"GraphScene lets a function's exception through, as it does `PushPointError` today"*) does not license this. `PushPointError` on a refused push is a driver fault that ends the drive with exit `2` (`host/planning_functions.py` module docstring: *"a driver fault that fails the run"*), which is what point 8 describes. A held push parks and resumes.

It is a Should Fix because no wrong result was found: every one of these calls is repeatable, and the next drive re-runs it and finds the commit landed.

**Not in scope.** `host/drive_start.py` → `publish_landed` and `host/engine_run.py` → `_raise_on_held_push` raise outside any function node. They break no contract and stay as they are.

**Fix.** Return the settled outcome from the function, and stop the row at its next set through the row's signals.

- [ ] Add a small per-row latch in `host/push_points.py`, beside `HeldPushError`: `HeldPushLatch`, with `note()` and a read-only `held`. The row runner creates one and hands it to its function host and its signals.
- [ ] In `host/entry_ticks.py`, replace `raise_held_push` with a function that calls `latch.note()` under the same condition (`pushed` is `held` and `landed_wrong_reason(result, flip=None)` is `None`) and raises nothing. `report_push` and `tick_entry` take the latch. The function hosts listed above accept it in their constructors, pass it on, and return the outcome they settled.
- [ ] In `host/docs_document_commits.py`, remove the `held_push` variable and re-raise from `close`, and the `except HeldPushError: raise` from `finish`.
- [ ] In the three runners whose functions make these commits, `host/single_row.py` → `run_single_row`, `host/setup_run.py` → `run_setup` and `host/ui_test_plan_run.py`, wrap the signals so that `pause_requested` is `True` once the latch is set. STOP is still asked first. GraphScene never asks PAUSE before an `atomicWithPredecessor` node, so such a node still runs and the row stops at the set after it.
- [ ] When the run returns a pause `Halt` and the latch is set, the runner raises `HeldPushError()` itself, before `act_on_halt` or `act_on_exit` writes any pause file. This is outside `FunctionHost.run`, and `run_engine` handles it as it does now, so the kill switch, STOP and PAUSE keep their order over the park.
- [ ] A row that reaches its `End` with the latch set needs nothing more: `run_engine` already calls `_raise_on_held_push` after a setup row passes and after a table row hands off.
- [ ] Update the docstrings that name the raise in each changed module, and `devscene-flow-host/README.md` → **A held push.**, bullet **Where it stops a drive.** The bullet **What the stop leaves.** changes too: after a commit the walk is saved past the finished call, so the next drive goes on from the following step.
- [ ] Update the tests that assert the raise from a function: `tests/test_entry_ticks.py`, `tests/test_screen_functions.py` and `tests/test_docs_document_commits.py` assert the returned outcome and the set latch. The three drive suites, `tests/test_held_push_drive.py`, `tests/test_held_push_round_drive.py` and `tests/test_held_push_docs_drive.py`, keep their park, resume and no-repeated-work assertions; change only an expectation of where the walk stopped.

**Deviations from plan:**

- `host/setup_run.py` → `run_setup` now starts the graph again for a saved `Call` at a node of `AFTER_SCREEN_NODES` on every engine; it did so on `user_review` alone. With the walk saved past `commit_rescreened`, a `task` run would have continued at `mark_screened` after the held push's answer and skipped the screen of that answer and of any edit made meanwhile; the raise used to leave it at `commit_rescreened`, which plans the screen again. A PAUSE at the same nodes of a `task` run now screens again too. An answered park at those nodes keeps its engine rule.
- A held push of `commit_ui_test_questions` ends the row in the writer's `<writer_ask>` park, not a pause: its next step is an interrupt. That park is written first, because the questions live only in that drive, and the check at the next drive's start finds the held push. The raise used to discard the questions and run the writer again.
- `latch` is a required parameter of `run_single_row` and of every function host, so a caller cannot leave it out. The suites that build a host pass one, which is their only change: `test_catalog_commits.py`, `test_catalog_run.py`, `test_catalog_summary.py`, `test_clarification_digest_step.py`, `test_docs_phase_off.py`, `test_docs_survey_step.py`, `test_observations_step.py`, `test_run_complete_step.py`, `test_setup_functions.py`, `test_statistics_step.py` and `test_ui_test_plan_step.py`.
- New cases beyond the three named suites are in `test_row_walk.py`, `test_single_row.py`, `test_setup_run.py` and `test_ui_test_plan_run.py`.
- `test_held_push_round_drive.py`: the `observations` case's resumed commits moved, since the resumed drive no longer enters the finished step again.
