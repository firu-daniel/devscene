# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_10_plan.md`: `unfinished_statistics_paths` names the Run gates entry by its id, not its constant.** The bullet says the function answers the statistics path "when the ledger `HEAD` holds has `RG` resolved and `R5s` open". `.claude/context/devscene-flow-host.md` → `## Shared code and constants` requires ledger entry ids to be `Final`s in `records/ledger.py`, and a predicate to be built from those constants, never from a second list. The task's own **Depends on** names `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`), and the runner already takes `REVIEW_STATISTICS_ENTRY`. State in the bullet that both ids are read through `USER_REVIEW_RUN_GATES_ENTRY` and `REVIEW_STATISTICS_ENTRY`, imported from `records/ledger.py`, so the implementer does not spell `"RG"` as a literal in `host/review_statistics_run.py`.
