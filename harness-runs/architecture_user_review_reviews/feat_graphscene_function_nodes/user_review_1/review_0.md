# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`feat_graphscene_function_nodes_fix_plan/finding_1.md` — the new `host` module is not added to `devscene-flow-host/README.md` → `## The layers`.** Every module under `host/` is listed by its names in that table's `host` row, for example "`write_park` and `write_pause` (`host/run_records.py`)". `.claude/context/devscene-flow-host.md` → `## The internal layers` cites that README section as the place a new module's layer is stated. The finding's README sub-step names the new module only under `## The planning functions`. Add the module's names (`FAILURE_OUTCOME` and the park and predicate functions, `host/call_failures.py`) to the `host` row. No conventions rule makes this listing mandatory (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, the module row, says nothing has to be registered), so this is not a Must Fix.

2. **`feat_graphscene_function_nodes_fix_plan/finding_1.md` — `devscene-flow-host/README.md` → `## Where a planning walk enters` is left describing the old entry rules.** Step 2 ("minus a `Phase G` origin and a prompt-injection screen origin") and step 3 ("A usable saved `Interrupt` is `ContinueWalk` … only when there are writer pairs") become false once the planning-wiring sub-step drops function-node origins and adds the saved-function-node-`Interrupt` rule. The finding updates only the `planning_entry.py` docstring. Also, the **A function's result.** paragraph cites "`host/planning_run.py` → `FAILURE_OUTCOME`", so its rewrite should repoint that citation to the new owner module. This is prose that describes the project, which `/Users/daniel/Work/devscene/plugin/instructions/finding_grades.md` → `## Never a Must Fix on its own` never grades Must Fix.

## Nice to Have

1. **`feat_graphscene_function_nodes_fix_plan/finding_1.md` — check 12's real-tree coverage is one fixed graph.** `devscene-flow-host/tests/test_core_agreement.py` → `_GRAPH` loads only `cli/templates/scripts/flows/task_plan_writing.graph.json`. The finding says this is "today the only graph in `scripts/flows/`", so the check holds for the current tree. A future graph would need its own real-graph case. Making the test read the whole directory would turn it into a tree-reading test, which `harness-runs/lessons.md` → `## Tests and tree guards` advises against registering as a guard over another runner's paths. Either way is acceptable; a sentence in the check's docstring saying which graphs it is run against would make this visible.
