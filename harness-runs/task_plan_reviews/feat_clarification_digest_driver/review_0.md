# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_4_plan.md` — the core gains driver behaviour its reader does not act on**
   The third `**Work:**` bullet adds a walk-through of the driver's digest step to `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase D — Done`. That file's reader is the engine session. It acts on two facts only: it enters at `D` when `Dd` is resolved, and it skips the digest when `Dc` is resolved. How the driver walks its graph, and in which cases it ticks `Dc` alone, changes neither. The flow document (the same task's last bullet), `devscene-flow-host/README.md` (Task 14) and `docs/flow-graph-walker.md` (Task 16) are the places that record it. The similar statistics and observations sentences already in that paragraph do not license adding more.
   **Raised against:** "add that the driver then walks the digest graph, dispatching no agent: it writes the digest and commits and pushes it with `Dc` ticked; a branch that never parked, or a failed write or commit, has `Dc` ticked alone."
   **Must hold:** The task asks the core for only what the engine session must do, or needs to know to do it, after this branch: which steps the driver has already run, and at which entry the session enters.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 4's core bullet, then `plan_orchestration_instructions_core.md` gains "a branch that never parked, or a failed write or commit, has `Dc` ticked alone" and the graph walk-through, which change nothing the engine session does.
   **Fix:** In `task_4_plan.md`, cut the core bullet to the **`Dd` resolved** bullet's change: the driver runs the statistics, observations and digest steps, and the engine session enters at `D`. Keep the driver's write, commit and tick behaviour as background in the task file, and leave its record to the flow document bullet.
