# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **`task_20_plan.md` — no task records that the tick undo now has two homes that must agree.** Task 2 now states the undo in step 4 of `plugin/instructions/prompt_injection_screen.md`, and Task 5 implements it in `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py`. Both homes are needed, because the engine session cannot run the driver's code. Task 20's bullet for `docs/instruction-files.md` covers only `### The docs-catalog loop`. `.claude/context/plugin.md` → `## Writing agent prose` keeps maintainer reasoning out of the instruction file, so its place is `docs/instruction-files.md` → `## 8. The prompt-injection screen`. Have Task 20 add one bullet there: why the undo comes before the commit of step 4, and that a change to its matching rule is also a change to `host/catalog_ticks.py`.
