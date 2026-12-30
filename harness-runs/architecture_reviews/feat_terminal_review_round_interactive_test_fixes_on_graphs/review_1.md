# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_4_plan.md` — adding the flow to `LOOP_FLOWS` breaks two cases of a suite no task edits.** This is outside the layering lens, so it is not graded Must Fix here, but it needs a fix before the gates.
   `devscene-flow-host/tests/test_run_gates_agreement.py` builds its `routes` maps from `LOOP_FLOWS` and compares each with a literal map of seven flows: the case on `already_passing`, whose assertion follows `escalates = …`, and `test_a_landed_park_point_advances_in_every_loop_flow_and_here`. An eighth flow makes both comparisons fail. A search of the story index and all 25 task files finds no mention of that suite. Confirmed by reading the two cases, not by running them.
   **Fix:** add the suite to Task 4's `### Targets`, with one Work bullet that adds `"user_review_interactive_test_fixes": escalates` and `"user_review_interactive_test_fixes": advances` to the two maps, and name it in the Verification.
2. **`task_1_plan.md`, `task_4_plan.md` — no suite holds the new graph to the canonical loop block.** `devscene-flow-host/tests/entry_loop_graph.py` says that a shipped loop graph is a variant of the block it builds, and `devscene-flow-host/tests/test_entry_loop_graph.py` holds `user_review_fixes.graph.json` equal to its variant. Task 1 asks only for a comparison by hand, so a later change to the block could leave this graph behind unnoticed.
   **Fix:** in Task 4, add `test_entry_loop_graph.py` to the targets, with one case that holds the shipped graph equal to `entry_loop_document(review=True, already_passing_closes=False, limited=True)` with its own `flow` and `description`, and name the graph in the module docstring. If the generator orders a key differently from Task 1's derived file, the generator's order decides.
3. **`task_22_plan.md` — the departure from the layer rule still rests on a run artifact.** Carried over from round 0; the text is unchanged. The departure itself holds: the main-checkout resolution suite and the review-files suite compare the plugin files with the lists in `docs/instruction-files.md` in both directions, so splitting the deletions from the list entries leaves a registered guard failing. But `.claude/context/conventions.md` → `## Documents of record` says that a rule read off `harness-runs/` describes a run, not this project, so the cited `task_18_plan.md` licenses nothing.
   **Fix:** cite `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` (a citer list changes in the same change as its citers) and `plugin/agents/layer-implementer.md` → `## Catch-all layer additions` (a catch-all dispatch reads every layer's rules and applies each to that layer's files) in place of the earlier plan.

## Nice to Have
1. **`task_6_plan.md` — the header of the new suite is not called out.** `.claude/context/conventions.md` → `## The testing bar` has `test_open_test_round_fix.py` open with a module docstring beginning *"The rule this file exists to enforce"* and name what it leaves uncovered. The task states this only for the new source module.
