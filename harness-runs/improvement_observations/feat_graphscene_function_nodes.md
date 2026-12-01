# Script-driven planning — 2026-12-01T15:23:40Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #1 plan_writer (task-plan-writer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A writer's questions parked script-driven planning
- **category:** flow-efficiency
- **evidence:** task-plan-writer at plan_writer
- **cost this run:** planning parked

## Script-driven planning node sessions (devscene-planning-driver returned 3)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 1 plan_writer task-plan-writer 1/3 questions 433s 4.729340799999999
- **cost this run:** 1 node session(s)

# Script-driven planning — 2026-12-01T20:15:00Z

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #2 plan_writer (task-plan-writer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #3 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #4 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #6 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #7 plan_review (task-plan-reviewer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #8 plan_writer (task-plan-writer): 2 denial(s)
- **cost this run:** 2 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #9 architecture_review (architecture-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## A planning node session met permission denials
- **category:** tooling-gap
- **evidence:** #10 plan_review (task-plan-reviewer): 1 denial(s)
- **cost this run:** 1 refused tool call(s)

## Script-driven planning node sessions (devscene-planning-driver returned 0)
- **category:** flow-efficiency
- **evidence:** seq node agent attempt result duration cost: 2 plan_writer task-plan-writer 1/3 returned 957s 7.489200600000003; 3 architecture_review architecture-reviewer 1/3 FAIL 144s 2.2193956; 4 plan_review task-plan-reviewer 1/3 FAIL 302s 4.050985200000001; 5 plan_writer task-plan-writer 1/3 returned 103s 0.7930743999999998; 6 architecture_review architecture-reviewer 1/3 PASS 117s 1.8120762; 7 plan_review task-plan-reviewer 1/3 FAIL 507s 5.639312800000003; 8 plan_writer task-plan-writer 1/3 returned 260s 1.9535208000000004; 9 architecture_review architecture-reviewer 1/3 PASS 66s 1.4458622; 10 plan_review task-plan-reviewer 1/3 PASS 220s 2.522064600000001
- **cost this run:** 9 node session(s)

# Task run (Phase D)

## The plan needed 3 review rounds
- **category:** optimization
- **evidence:** three distinct round indices (0, 1, 2) across `harness-runs/task_plan_reviews/feat_graphscene_function_nodes/` and `harness-runs/architecture_reviews/feat_graphscene_function_nodes/`; rounds 0 and 1 carry `verdict: FAIL`, round 2 `verdict: PASS`. Task-plan-review root, by finding title: round 0 → 9 findings (3 Must Fix); round 1 vs round 0 → 9 net-new, 1 re-raised (`task_4_plan.md` — undeclared dependency on Task 3's fixture), 4 Must Fix all net-new; round 2 PASS. Architecture-review root: round 0 FAIL (1 Must Fix), rounds 1 and 2 PASS.
- **cost this run:** two extra plan rounds (6 extra gate dispatches and 2 writer revisions in the planning sessions above)

## A unit could not run `graphscene check` on the graph it rewrote
- **category:** tooling-gap
- **evidence:** Task 7's `layer-implementer` returned the flag: "graphscene check on cli/templates/scripts/flows/task_plan_writing.graph.json was refused by the permission layer". The refused command was `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_plan_writing.graph.json`; a `python3` structure check was also refused (session transcript).
- **cost this run:** the format-6 planning graph was verified only by reading at unit time; its first real load was Phase G round 1

## An implementer skipped its tree guard while reporting none was selected
- **category:** agent-contract
- **evidence:** code-review Finding 2's unit changed `graphscene/src/graphscene/engine/run_loop.py` (commit 40e5fd87); its return said "Tree guards: none selected … no `treeGuards` `covers` glob matches a `.py` path", while `devscene.config.json` → `treeGuards` maps `graphscene/src/graphscene/**` to `tests/test_layers.py`.
- **cost this run:** one guard run skipped at unit time; Phase G round 1 passed

## An implementer withheld its deviation note to avoid selecting a guard
- **category:** agent-contract
- **evidence:** Task 5's `layer-implementer` returned: "I did not write a `**Deviations from plan:**` note in the detail file. Editing that `.md` file would have selected the `**/*.md` guard, which is a `cli` test this layer's single-file command cannot run." Other graphscene units ran the same guard through `npm test --workspace cli -- test/no-container-home-paths.test.mjs` (Tasks 1, 2, 4, 6).
- **cost this run:** one plan deviation (a `ValueError` for a `Call` with no function host) is recorded only in the session transcript, not in `harness-runs/task_plans/feat_graphscene_function_nodes/task_5_plan.md`
- **hypothesis:** the implementer read the guard command as layer-bound; a guess
