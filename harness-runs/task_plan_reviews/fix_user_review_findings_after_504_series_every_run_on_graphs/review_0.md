# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_7_plan.md` — the fallback for a round leaves out the observations of earlier user-review rounds.** Item 3 of *Where a cause is looked for* tries every other merged index, then *"the entry of the task run"*. An entry headed `UI test <T> was blocked in user-review round <j>`, with `<j>` an earlier round, is never read. The task's goal says that no cause is recorded *"only when no committed file holds one"*. Every round that runs its tests writes its own entry for a blocked test (`devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py` → `_judge`), so I found no ordinary run that reaches this gap; that is why it is not a Must Fix.
   **Fix:** let the fallback also try the entries of the earlier rounds, newest first, before the task run's, with one case in `test_blocked_causes.py`.

2. **`task_11_plan.md` — `docs/watcher.md` lists who calls `push-branch.sh`, and Task 3 adds a caller.** The `push-branch.sh` row of the script table names the run driver's calls: each `push_branch` node, a row's publish of landed commits, and each check for a held push. Task 3's push before the summary is none of these, so the list becomes incomplete. The story index's `## Scope register` has no row for this site either: derivation entry 4 walks `docs/watcher.md`, but its decision rule does not select a list of callers.
   **Fix:** add the row to Task 11's `docs/watcher.md` work and to the register.

3. **`task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md` — the names table in `devscene-flow-host/README.md` is not extended.** The `records` and `host` rows of `## The layers` list the package's names by module. The plan adds `read_workflow_change`, `has_unpushed_commits`, `push_waiting_commits`, `unit_detail_file` and the three functions of `records/blocked_tests.py`. Only Task 4 names its module in the README, and only as the owner of the wording.
   **Fix:** have Tasks 3 and 4, which already edit the README, add these names to the two rows. Task 2's names can go with Task 3's.

## Nice to Have

1. **`task_5_plan.md` — "records a disposition of it" can be read two ways.** `UnitCommit.disposition` is also set for an `already passing` record. The module's own docstring excludes those from its dispositions. Say which reading condition 2 takes.
