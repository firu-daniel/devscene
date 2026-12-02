# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`finding_4.md` — the fallback route edits files outside the layer its readiness tag names.** The fix plan index tags Finding 4 `_(layer: devscene-flow-host)_`, but the fallback in `finding_4.md` ("route `push_refused` on all five push nodes … in both `cli/templates/scripts/flows/task_plan_writing.graph.json` and its byte-identical copy `scripts/flows/task_plan_writing.graph.json`") edits a `cli` file and a `general` file. Under `devscene.config.json` → `layers`, those paths belong to `cli` (`.claude/context/cli.md` → `## What this layer owns`) and `general` (`.claude/context/conventions.md` → `## The layers`). If the fallback were taken, the fix loop would send a `devscene-flow-host` implementer and reviewer to those files. This is not graded Must Fix because the condition that triggers the fallback was checked and does not hold. `graphscene/src/graphscene/engine/run_loop.py` (module docstring: "an exception out of `Executor.run` or `FunctionHost.run` propagate[s]") confirms the primary route, so the fallback is dead text and the failure sentence cannot be completed. Fix: drop the fallback paragraph. If it stays, widen the tag to `_(layer: devscene-flow-host, cli, general)_` for that branch.

## Nice to Have

None.
