# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **Story index (`feat_user_review_statistics_driver_story_plan.md`) → `## Scope register`: no derivation entry reaches three sites that list the round steps the driver runs (disposition ii)**
   I re-ran D1–D5 verbatim. Every site they reach is a row, so the closure invariant holds for the entries as written. No entry reaches the sites below, though. Each lists what the driver does in a round and where the engine session takes over, and each becomes incomplete once the driver also runs the statistics:
   - `docs/remote-execution.md` → the paragraph opening *"A job takes script-driven planning on the same terms as a local run"*. It says *"In a round the driver does the start, plans the fixes, implements them, updates the UI-test plan and runs the round's Run gates with their test fixes, and the engine session continues at the ledger's next open entry"*. It then lists, step by step, where a job stops before a step that does not fit its remaining time. The prompt's GitHub-job budget stop for the statistics belongs in that list.
   - `docs/watcher.md` → **Where it runs, by execution mode.**: *"on a user-review round it does the start, the fix planning, the fixes, the UI-test plan update and the Run gates as far as the test fixes"*.
   - `cli/src/config/model.ts` → `scriptDrivenPlanningEnabled`'s doc comment: *"and its Run gates with their test fixes, by script? The round's closing steps stay the engine session's"*. This is a source doc comment, not corpus, but it is the twin of row 39, and Task 3 edits only `ExecutionConfig.scriptDrivenPlanning`'s comment.

   Corrected derivation entry, strictly wider than D4: D4's command with `-e "Run gates as far as the test fixes" -e "Run gates with their test fixes" -e "In a round the driver does"` added. I re-ran it, and it reaches exactly these three sites beyond D4's set. Give each site a row and an owner: Task 18 for the two documents, Task 3 for the doc comment.
2. **`task_12_plan.md`: the planted round ledgers keep `R5d` open under a recorded `docs=false`**
   Both harness templates record `- phases: … docs=false` (`review_gates_drive_run.py`, `fix_item_drive_run.py`). Task 12 plants `R5d` `[ ]` in `fix_item_drive_run.py`, and `plant_round(…, docs_mark=" ")` defaults it open in `review_gates_drive_run.py`. Every Run gates drive suite then asserts a hand-off at `R5d`, and so does Task 14's "`R5d` open" case. But the rule "`phases.docs` `false` seeds `R5d` `[-]`" (Task 4; Task 8's `SEEDED_BY_PHASE`) can never produce such a ledger. Derive the planted `phases:` line's `docs=` value from `docs_mark`, so each fixture is a ledger the setup row could write.
3. **`task_8_plan.md`: `test_ledger_creation.py`'s header rule goes stale**
   The suite's header states that §1.3's switches seed *"`phases.docs` reaching `Dd` alone"*, and that the user-review template's `phases.qa` reaches `RU` and `R4`. After Task 8, `phases.docs` also reaches `R5d` in a round ledger, and Task 8 adds a case for it. Task 8 updates the docstring of `ledger_creation.py` but not this test header. Add the header edit to Task 8's `test_ledger_creation.py` bullet, the way Task 2 extends `ledger-phases.test.mjs`'s header.
