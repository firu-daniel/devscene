### 1. The writer's questions park and not-done park say an uncommitted plan edit "is dropped", but the next launch parks on it instead

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_templates/questions.md`, the line `Commit any edit you make to the UI-test plan before you answer: an uncommitted one is dropped.`
- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_templates/not_done.md`, the same line.

**Problem.** Both parks tell the person answering that an uncommitted edit of the UI-test plan "is dropped". For an edit to a plan file `HEAD` already holds, that is false. By the time either park is written, the record of the started update has been cleared. So on the next launch the working-tree check does not leave the plan's paths out: it parks the round again, on a modified tracked file. Nothing is lost, but the person gets a second park that the first one told them would not come. Only an uncommitted **new** file under the per-test folder is actually dropped. `UiTestPlanExecutor._start` removes it through `restore_to_head` before the writer's next run, and `check_tree` never sees it because it reads only `modified_tracked_files`.

The plan-changed park (`plan_changed.md`) is accurate and is not part of this finding. Its record is kept, because `REDO_OUTCOME` keeps it, so the next launch does leave the plan's paths out and drops the edit.

**Why it is reachable — the proof, path by path.**

- **The record is cleared before either park is written.**
  - Questions park: the graph routes the writer's `questions` outcome to `commit_questions`. `UiTestPlanFunctions.run` (`host/ui_test_plan_step.py`) clears the record on `COMMITTED_OUTCOME`: `if result.outcome in (COMMITTED_OUTCOME, NOTHING_OUTCOME): await asyncio.to_thread(self._clear)`. `commit_ui_test_questions` returns that outcome, a nothing-to-commit included. The walk then parks on `<writer_ask>`.
  - Not-done park: a writer `blocker` or `Failed` reaches the tail of `UiTestPlanExecutor._finish` (`host/ui_test_plan_dispatch.py`), `self._restore()` then `self._updates.clear()`. The walk then parks on `<writer_ask>` at `ui_tests_writer`.
- **With no record, the next launch excludes no plan path.** `host/open_ui_test_update.py` → `unfinished_update_paths` returns `()` when `started is None`. `host/engine_run.py` → `_left_by_an_earlier_drive` returns that `()` as the interrupted paths it hands the setup row.
- **The working-tree check then parks on the edit.** `host/setup_functions.py` → `_check_tree` lists every `modified_tracked_files` entry that `_left_by_an_interrupted_drive` does not cover. With `()` it covers none, so it answers `MODIFIED_OUTCOME` and the round parks on the modified tracked file. The rule the task prompt keeps, "With no unfinished work, a modified tracked file still parks the round at its start", is exactly this.

**Runtime symptom.** A person answers a writer's questions, leaves an edit to `<state_dir>/ui_test_plans/<branch>_ui_test_plan.md` uncommitted because the park said it would be dropped, and relaunches. The round parks again at its start, on a modified tracked file, and the writer does not run until they commit or revert the edit and answer a second question.

**Fix.**

1. In both `questions.md` and `not_done.md`, replace the sentence
   `Commit any edit you make to the UI-test plan before you answer: an uncommitted one is dropped.`
   with
   `Commit or revert any edit you make to the UI-test plan before you answer: an uncommitted change to a plan file already committed parks the round again at its next start, and an uncommitted new file is removed.`
2. Change the expected park body in every test that asserts either template's text byte for byte to the new sentence, written as a literal: `devscene-flow-host/tests/test_ui_test_plan_exits.py`, and any whole-drive case in `devscene-flow-host/tests/test_user_review_ui_test_plan_drive.py` or `devscene-flow-host/tests/test_user_review_ui_test_plan_interruptions.py` that compares a questions or not-done park body. Find them with `grep -rn "an uncommitted one is dropped" devscene-flow-host/tests/`, and leave the `plan_changed.md` expectations alone.
3. In `docs/flow-graph-walker.md` → `### A user-review round's UI-test plan update`, the bullet **An unfinished update is done again from `HEAD`.** says the questions of "a writer's stop and the plan-changed stop … say to commit such an edit first". That sentence stays true and needs no edit.
