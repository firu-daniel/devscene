# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`hr_push_held` resolves the push remote a second time** — `task_3_plan.md`. Unchanged since round 1. The new library function is told to *"resolve the remote as `push-branch.sh` does (`branch.<branch>.remote`, else `origin`, a name starting `-` being 1)"*, a rule `cli/templates/scripts/push-branch.sh` holds inline. `.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility that already has a home does not get a second one. Put the resolution in one `harness-run-lib.sh` function that both call, or have each site's comment name the other as its mirror. `push-branch.sh` is Task 1's file, so a shared function would need that task to use it.
2. **The `paused` row of the status table in `docs/watcher.md` has no owner** — `task_14_plan.md`. The round adds the held-push case to the table's `completed` row only. The `paused` row lists the steps that can still be owed over a finished ledger: *"a docs catalog run's closing steps, whatever checks are configured, or, on the other two engines, a configured end-of-run check"*. After Task 3 that list is incomplete, because held commits also pause such a run with no check configured. The register's command does not reach the row. Add the case to that row in the same Work bullet, and give the row a line in the register.
