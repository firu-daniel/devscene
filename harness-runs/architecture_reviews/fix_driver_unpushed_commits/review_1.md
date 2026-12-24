# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`hr_push_held` resolves the push remote a second time** — `task_3_plan.md`. The new library function is told to *"resolve the remote as `push-branch.sh` does (`branch.<branch>.remote`, else `origin`, a name starting `-` being 1)"*. `cli/templates/scripts/push-branch.sh` holds that rule inline and is its only holder today. `.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility that already has a home does not get a second one. Put the resolution in one `harness-run-lib.sh` function that both call, or have each site's comment name the other as its mirror. `push-branch.sh` is Task 1's file, so a shared function would need that task to use it.
