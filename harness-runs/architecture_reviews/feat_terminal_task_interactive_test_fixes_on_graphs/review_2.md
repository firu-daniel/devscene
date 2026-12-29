# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_6_plan.md` — no suite holds the new graph to the canonical loop block.** Carried over from round 1; the text is unchanged. `devscene-flow-host/tests/test_entry_loop_graph.py` holds the shipped loop graphs equal to their variant of `devscene-flow-host/tests/entry_loop_graph.py`, and Task 1 asks only for a comparison by hand. **Fix:** add `test_entry_loop_graph.py` to Task 6's targets, with one case for the new graph as the variant that closes no row.
2. **`task_18_plan.md` — the departure from the layer rule rests on a run artifact.** Carried over from round 1; the text is unchanged. `.claude/context/conventions.md` → `## Documents of record` says that a rule read off `harness-runs/` describes a run, not this project. **Fix:** cite `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` and the header of `cli/test/main-repo-resolution-corpus.test.mjs` in place of the earlier plan.

## Nice to Have
1. **`task_2_plan.md`, `task_3_plan.md` — the header of each new test file is not called out.** Carried over from round 1. `.claude/context/conventions.md` → `## The testing bar` has a Python test module open its docstring with *"The rule this file exists to enforce"* and name what it leaves uncovered.
2. **`task_5_plan.md` — the docstring of `records/unit_commits.py` is not among the work items.** Carried over from round 1. It says that only `round_unit_commits` keeps a `QA finding`, which `qa_fix_commits` makes false.
