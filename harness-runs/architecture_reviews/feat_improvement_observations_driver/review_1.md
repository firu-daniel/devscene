# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_1_plan.md`, the `node schemas/validate.mjs validate …` verification bullet** — this runs the driver of gate leg `3g` directly (`docs/development.md` → `## 5. Verifying a change`, Gate 3; `package.json` → `validate:graphscene-schema`). `plugin/instructions/unit_loop_core.md` → `## The test-run rule` bars "a gate script", and does not settle whether a one-file call of that driver counts as one. Task 23 wires the graph into `validate:graphscene-schema`, so Phase G checks it either way. A `jq empty` parse check plus a read against `task_branch_statistics.graph.json` would avoid the question. Carried over from round 0.
