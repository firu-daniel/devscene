### Task 10 — Prove the update through whole drives

**Goal:** Drive `devscene-run-driver --engine user_review` over the real graphs and plugin, with fake agents and real git commits, and check what the update leaves on the branch and in the history.

**Depends on:** Task 9, after which a drive runs the row `user_review_ui_test_plan` after the fixes, narrates it `[uitests-drive] `, and hands off at the ledger's next open entry.

`tests/fix_item_drive_run.py` → `FixItemRun` plants a round whose fix plan is committed, with `phases.qa` off and `RU` `[-]`. Its wrapper already makes `ui-test-plan` and `ledger-flip` commits through the real `unit-commit-lib.sh`, with `--flip`.

**Where this task stops.** Drives that nothing interrupts, and parks. Stops, kills and fresh clones are Task 11's, over the fixture this task writes.

### Targets

- `devscene-flow-host/tests/ui_test_plan_drive_run.py` (new)
- `devscene-flow-host/tests/fix_item_drive_run.py`
- `devscene-flow-host/tests/test_user_review_ui_test_plan_drive.py` (new)

**Work:**

- [ ] `ui_test_plan_drive_run.py`: `UiTestPlanRun`, built on `FixItemRun`, with `phases.qa` on, `RU` open and `R4` `[-]`, and an optional committed UI-test plan. `ui-tests-plan-writer` is scripted per drive, in `drive` and in `killed_drive`. `FixItemRun` gains only the parameter this needs.
- [ ] The endings, each after one landed fix: an updated plan is one `chore: Add UI-test plan for feat_x` commit holding the plan files and the `RU` tick; a branch with no plan gets one; nothing to add, and no UI, each leave one `chore: Flow progress RU for feat_x` commit and the plan byte-identical or absent. Every drive answers `next: RG`.
- [ ] What the Done summary reads: a helper applies Override L's rule of `plugin/instructions/user_review_fixes_instructions_autonomous.md` to `git log --format=%s`, and gives updated, nothing to add, or no UI for those endings. Round 2, with nothing to add after a round 1 that updated the plan, gives nothing to add, and its prompt names round 2's fix plan.
- [ ] The parks: two questions after an edit commit that edit without ticking `RU` and park with both; the answer reaches the next launch's writer, whose update lands, and is then printed as consumed. A `blocker` parks with its reason, and the launch after its answer runs the writer. A pair raised by another round, by `user_review_fixes` and by an engine session each appear in no writer's prompt, stay at the top level and are never printed as consumed.
- [ ] `phases.qa` off goes from the fixes to `RG` with no writer started.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_ui_test_plan_drive.py` passes.
- By reading: the parameter `FixItemRun` gains has a default that plants the same round as before, so every existing caller is unchanged.
- Every expected subject, prompt and question is a literal written from this plan and QA.0's block.

**Deviations from plan:**

- The planted ledger with `phases.qa` on also records `remote-skipped: qa`, which is what a headless round with `RU` open and `R4` `[-]` records.
- The pair raised by `user_review_fixes` is planted after a first drive has landed the fixes and parked at the writer. In a drive where the fix row runs, `FixItemAnswers.consumed` uses up a pair of its own flow once its fix has landed, so such a pair would rightly be printed as consumed there.
- `UiTestPlanRun.killed_drive` is type-checked but no case of this task runs it; Task 11 does.
- The suites that import the edited `tests/fix_item_drive_run.py` (`tests/test_user_review_fixes_drive.py`, `tests/test_user_review_fixes_interruptions.py`) were not run, since this unit did not edit them. That the default plants the same round rests on reading, and on this task's `phases.qa` off case; their run is deferred to the Run gates phase.
