# Architecture review — iteration 0

## Should Fix
1. **`finding_1.md` — "Apply the fix even if the named test passes before it" conflicts with the implementer's row-`G.4` check, so the fix can go unapplied, in full or in one layer only.**
   The implementer's contract (`plugin/agents/layer-implementer.md` → **The row-`G.4` check, before any edit.**) edits no code file and returns `already_passing` when the named test passes. That is how the earlier occurrence, `harness-runs/test_fix_plans/feat_user_review_run_summary_task_round_2/finding_1.md`, was closed. The finding spans `cli` and `general`: once the `cli` layer has landed, the named test exercises the fixed template and passes, so the `general` layer could close without editing `scripts/run-test-suite.sh`. The two copies would then differ, and I found no test under `cli/test/` that compares them. The bullet is right about the intermittent failure, and round 1's unit followed the same sentence, so this does not block. Say in the bullet that it binds both layers. Whoever runs the loop should check that the unit's commit changes both copies of `run-test-suite.sh`.

2. **`finding_1.md` — neither new case exercises the `git rev-parse` retry.**
   The finding adds a retry to two git calls, but its fake `git` fails only calls whose arguments include `status`. Dropping the `rev-parse` retry would fail no test. `.claude/context/cli.md` → `## What "done" means here` requires a case for a changed command or generator, not one per branch of a shipped script, so this does not block. Add a case in which the fake exits 128 on the first call whose arguments include `--verify -q HEAD`, and assert that `.commit` names HEAD.

## Nice to Have
1. **`finding_1.md` — the earlier occurrence is cited by a log this checkout does not hold.**
   `harness-runs/test_run_logs/feat_user_review_run_summary/task_round_2.log` is ignored by git and absent here. Cite the tracked record instead: `harness-runs/test_fix_plans/feat_user_review_run_summary_task_round_2/finding_1.md`, which quotes the same failure and its closure.
