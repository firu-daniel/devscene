### 1. `PlanningExecutor`'s docstring still names `host/planning_run.py` as the module that clears a closed round's kept findings

**File:** `devscene-flow-host/src/devscene_flow_host/host/planning_executor.py` (module docstring, *"Deliberately not covered"*) — "Closing a round: its `clear_revision_findings` call is `host/planning_run.py`'s."

This branch removed the only `clear_revision_findings` call from `host/planning_run.py`, along with `_DrivenHooks`. The call now lives in `host/planning_functions.py` → `commit_round`. `PlanningFunctions` runs `commit_round` for `commit_plan_round`, and `host/run_exits.py` → `_escalate` runs it for a capped round. `planning_executor.py` was not edited, so its docstring still sends a reader to `host/planning_run.py`. That module no longer imports `clear_revision_findings`.

The layer's rule is that a module states what it deliberately leaves out, and which module owns it, under *"Deliberately not covered"* (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`). A maintainer who follows this pointer to change when the kept findings are cleared will look in the wrong module and find nothing there. This is a stale code comment, so it is graded Should Fix.

**Fix:** in the module docstring of `devscene-flow-host/src/devscene_flow_host/host/planning_executor.py`, replace this line:

```
- Closing a round: its `clear_revision_findings` call is `host/planning_run.py`'s.
```

with these lines:

```
- Closing a round: its `clear_revision_findings` call is `host/planning_functions.py` →
  `commit_round`'s, run by `PlanningFunctions` for `commit_plan_round` and by
  `host/run_exits.py` for a capped round.
```

Keep every line within the layer's 100-character limit. No test file changes, so this fix runs no test.
