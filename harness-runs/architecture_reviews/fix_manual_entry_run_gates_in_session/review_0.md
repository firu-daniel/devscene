# Architecture review — round 0

verdict: PASS
review_mode: full

## Nice to Have
1. **`task_2_plan.md` — consider a `treeGuards` entry for the new source guard, so a later edit to either fork row reruns it inside the unit loop.** The plan is right that `cli/test/gate-launcher-entry-points.test.mjs` reads five fixed files. That makes it no tree guard, and it owes no entry (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 8's boundary). The suite guards prose in two plugin forks, though. Without an entry that covers those two files, a later unit that edits either `<gate_launcher>` row first meets this guard at the Phase G whole-suite round, not in its own unit run. `devscene.config.json` already has entries that cover single plugin files (`test/workflow-park-point-corpus.test.mjs` over `plugin/agents/layer-implementer.md` and others). If the writer wants that earlier signal, adding two entries is optional: `covers` `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md`. They would go in a catch-all-layer task, because `devscene.config.json` sits in `general`. Not required by any rule.
