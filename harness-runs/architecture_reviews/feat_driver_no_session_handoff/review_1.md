# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_9_plan.md` and `task_10_plan.md` do not call out the new modules' docstrings** — `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, the row for a module under `devscene-flow-host/src/devscene_flow_host/`, requires *"a docstring stating its rule and what it leaves out"*. Task 7 names it for `ledger_skips.py`; Task 9 does not for `docs_phase_off.py`, nor Task 10 for `docs_phase_off_park.py`. Task 15 then tells its implementer to write the README from those docstrings. Add one clause to each task.
2. **`task_9_plan.md` gives `settle_docs_phase_off` an owed park on `phase_off` only** — the function also makes a pushed `ledger-flip` commit, and `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, the row for a function node, asks for a commit function's park edges under check 14 `function-park-resumes`. `devscene-flow-host/tests/core_agreement.py` → `_OWED_PARK` maps each function to one outcome, so with `phase_off` there, a graph that dropped the node's `landed_wrong` edge, or routed it to a node, would pass the check. Task 1's graphs do carry the edge, so nothing breaks now. Have Task 9 hold both outcomes, for example by letting a row name more than one, with a planted case for each. (Confirmed by reading `_function_park_violations`; no probe was run.)

## Nice to Have
1. **`task_7_plan.md` spells the ledger's literals without naming their owner** — `ledger_skips.py` rewrites marks and the `- phases:` / `- remote-skipped:` lines. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` has other modules import such literals from the module that owns them. Name `records/ledger.py` → `OPEN_MARK`, `SKIPPED_MARK`, `RUN_MODE_HEADING`, `PHASES_PREFIX`, `REMOTE_SKIPPED_PREFIX` and `NO_REMOTE_SKIP`.
