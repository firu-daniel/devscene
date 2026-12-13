# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`feat_phase_d_statistics_driver_story_plan.md` and `task_17_plan.md` — derivation entry D4 reaches a site that is not a row.** Walking D4 reaches the **Not yet run.** paragraph under `### Phases B and C — the branch review row` in `docs/flow-graph-walker.md`. Its sentence "Still unwalked, each to be recorded here when a real run shows it" lists "A2's `FAIL` path", which the `fix_run_analytics_driver_time` run walked. The register's D4 rows cover only the Phase G and the A1.5/A2 paragraphs, and Task 17 edits only those two. The document would then say in one place that the path was walked and in another that it was not. Add the row, and have Task 17 remove that item too. The sentence is descriptive and no step fails on it, so this is not a Must Fix. D1, D2 and D3 were re-run, and every site they reach is a row.
- **`feat_phase_d_statistics_driver_story_plan.md` — Task 6's third target has no register row.** Task 6 changes `plugin/instructions/docs_phase_instructions.md` → `## Where it runs & the non-blocking rule`, and no derivation entry reaches that file. Add a row and widen a derivation, for example with `-e "start of Phase D"` in D3. Task 6's goal also says all three modules state today that their step has no ledger entry; the docs module makes no such statement.
- **`task_1_plan.md` — the second Verification bullet runs the schema validator directly.** `node schemas/validate.mjs validate …` over the new graph is the check gate leg `3g` makes once Task 16 lands. It runs on the task's own file only and is a validator, not a gate script, so it is not graded as a forbidden test run. Leaving it to the Run gates phase, as Task 16 now does, would be consistent.
- **`task_10_plan.md` — a nothing-to-commit result has no sha or subject to log.** The plan logs both "a commit as asked" and "the wrapper's nothing-to-commit" as `D: branch statistics committed: <sha> <subject>`. On exit `3`, `CommitResult` carries neither value. State the text for that case, as `host/run_gates.py` → `_flip` does with its not-reported fallback.

## Nice to Have
- **`task_16_plan.md`** — a blank line is missing between the last `**Work:**` bullet and `**Verification:**`.
