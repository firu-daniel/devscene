### Task 5 — Commit the update, the questions' changes and the tick

**Goal:** Provide the three functions of the graph `user_review_ui_test_plan`, so that a changed plan and its `RU` tick land in one commit and an unchanged plan never looks updated.

**Depends on:**

- Task 1: the functions `commit_ui_test_update` (`committed`, `nothing`, `redo`, `landed_wrong`, `error`), `commit_ui_test_questions` and `tick_ui_test_update` (both `committed`, `landed_wrong`, `error`).
- Task 2: `UI_TEST_PLAN_ENTRY` (`"RU"`), and `tick_entry` and `report_push` with their keyword `phase`.
- Task 3: `UiTestUpdateStore`, whose record holds `round` and `written`, and `plan_changes`.
- Task 4: the writer's run leaves `written` set after `returned`, and the changed files in place after `questions`.

**What the Done summary reads.** The engine session looks for `chore: Add UI-test plan for <branch>` after the round's `chore: Flow progress R3 for <branch>`. Finding it means "updated". So the artifact `ui-test-plan` is committed with `--flip RU` only when the plan changed: with `--flip` the ledger alone would be enough to make that commit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_step.py` (new)
- `devscene-flow-host/tests/test_ui_test_plan_step.py` (new)

**Work:**

- [ ] `UiTestPlanFunctions`, a `FunctionHost` for one round, and `UI_TEST_PLAN_FUNCTIONS`, its table of step-mode outcomes, as `host/statistics_step.py` has them. The wrapper comes from the main checkout through `commit_wrapper_path`. Errors map through `host/planning_functions.py` → `commit_failure` and `commit_outcome`, and an unknown function is a `LookupError`.
- [ ] `commit_ui_test_update`, the first that holds: `RU` resolved in `HEAD`'s ledger → `committed`; no record of this round, `written` `null`, or `written` unequal to `plan_changes` now → `redo`; both empty → `nothing`; otherwise one pushed `ui-test-plan` commit with `--flip RU` → `committed` or `landed_wrong`. An undecodable record is `redo`. Every `redo` is a `Completed` whose `detail` names its cause on one line: no record, one that cannot be read, a writer that never finished, or the repo-relative plan paths that differ. The function counts nothing: Task 1's graph stops the walk at its second `redo`, and Task 6's park quotes the `detail`.
- [ ] `commit_ui_test_questions`: one pushed `ui-test-plan` commit without a flip. Nothing to commit is `committed`.
- [ ] `tick_ui_test_update`: `tick_entry` over `RU`. After each commit, `report_push`. Both take `phase` `QA`. `committed` and `nothing` clear the record; a failed or wrong commit keeps it, so the answered park runs that commit again alone.
- [ ] The suite, over a real git repository and a planted wrapper: the exact wrapper call of each case; every `redo` case with its exact `detail`, a plan mixed from two versions included; a commit that landed although the walk did not move on; a person's edit after the writer returned is `redo`; one narrated line each for updated and for nothing to add.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ui_test_plan_step.py` passes.
- No case with an unchanged plan calls the wrapper with `--artifact ui-test-plan --flip RU`.
