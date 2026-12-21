# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_10_plan.md` — the new suite `test_review_statistics_run.py` has no header call-out**
   Task 10 creates `devscene-flow-host/tests/test_review_statistics_run.py`. Its `**Work:**` bullet for that file lists how the run is built and the cases, but not the header every new test file must ship with. `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` has the row *A test file*: "The header `.claude/context/conventions.md` → `## The testing bar` requires". That section says: "A test file opens with the rule it exists to enforce, stated in its header before any case, naming any documented behaviour it deliberately leaves uncovered." The sibling new suites call it out: Task 11 ("a source guard with the header rule `tests/test_statistics_agreement.py` uses"), Task 14 ("**The header** states the rule and what it does not cover") and Task 15 ("**The header** states the rule and what it leaves out"). Task 10 is the only new test file in the plan without one.
   **Raised against:** "**`test_review_statistics_run.py`**, over the shipped graph, the real `plugin/`, `fake_planning_agent.py` and stub scripts, as `tests/test_statistics_run.py` builds its run. Set `PD_BACKOFF_SECS=0`. Cases:"
   **Must hold:** every test file a task creates has its required header called out in that task's file: the rule the suite enforces, and what it deliberately leaves uncovered.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 10's `test_review_statistics_run.py` bullet, then the new suite ships without the header that the testing bar requires of every test file, so a mandated accompanying item is missing.
   **Fix:** In `task_10_plan.md`, add to the `test_review_statistics_run.py` bullet a header that opens with the rule the suite enforces. That rule is the row's one drive, its re-entry rule, and `unfinished_statistics_paths`. The header also names what it leaves uncovered: whether the row runs and where the drive hands off (Task 13 / `test_engine_run.py`), the end-to-end drives (Tasks 14 and 15), and a real model session.

## Should Fix
1. **Story index (`feat_user_review_statistics_driver_story_plan.md`) → `## Scope register` — no derivation entry reaches three sites that say which round steps the driver runs (disposition ii)**
   I re-ran D1–D5 verbatim. Every site they reach is a row, so the closure invariant holds for the entries as written. But the scope predicate also covers sentences that list what the driver does in a round and where the engine session takes over, and no entry matches these:
   - `docs/remote-execution.md` → the paragraph opening *"A job takes script-driven planning on the same terms as a local run"* — *"In a round the driver does the start, plans the fixes, implements them, updates the UI-test plan and runs the round's Run gates with their test fixes, and the engine session continues at the ledger's next open entry"*. It then lists, row by row, where a job stops before a step that does not fit its remaining time. The prompt's GitHub-job budget rule for the statistics belongs in that list.
   - `docs/watcher.md` → **Where it runs, by execution mode.** — *"on a user-review round it does the start, the fix planning, the fixes, the UI-test plan update and the Run gates as far as the test fixes"*.
   - `cli/src/config/model.ts` → `scriptDrivenPlanningEnabled`'s doc comment — *"its Run gates with their test fixes, by script? The round's closing steps stay the engine session's"*. This is a source doc comment rather than corpus, but it is the twin of row 39, and Task 3 edits only `ExecutionConfig.scriptDrivenPlanning`'s comment.

   Corrected derivation entry, strictly wider than D4, re-run and confirmed to reach exactly these three sites beyond D4's set: D4's command with `-e "Run gates as far as the test fixes" -e "Run gates with their test fixes" -e "In a round the driver does"` added. Give each site a row and an owning task (Task 18 for the two documents, Task 3 for the doc comment).
2. **`task_12_plan.md` / `task_14_plan.md` — the planted round ledgers keep `R5d` open under a recorded `docs=false`**
   `review_gates_drive_run.py`'s planted template records `- phases: parity=false, qa=false, docs=false`. Task 12 adds `plant_round(…, docs_mark=" ")`, which defaults `R5d` to open. Then every Run gates drive suite, and Task 14's "`R5d` open" case, assert a hand-off at `R5d` for a ledger that the rule "`phases.docs` `false` seeds `R5d` `[-]`" (Task 4, Task 8's `SEEDED_BY_PHASE`) can never produce. Have an open `docs_mark` also record `docs=true` on the planted `phases:` line, for example by deriving the line from `docs_mark`, so each fixture is a ledger the setup row could write.
3. **`task_8_plan.md` — `test_ledger_creation.py`'s header rule becomes false**
   The suite's header states that §1.3's switches seed *"`phases.docs` reaching `Dd` alone"*. After Task 8, `phases.docs` also reaches `R5d` in a round ledger, and the docstring of `ledger_creation.py` is updated, but the test header is not. Add that header to Task 8's `test_ledger_creation.py` bullet.
