# Architecture review — round 1

verdict: PASS
review_mode: full

Every file each of the nine tasks targets sits under the `layers[].path` its `_(layer: …)_` tag names:

- Tasks 1–6 target `plugin/agents/` and `plugin/instructions/` → `plugin`.
- Task 7 targets `cli/test/workflow-park-point-corpus.test.mjs` → `cli`, kebab-case per `.claude/CLAUDE.md` → `## File naming conventions`.
- Task 8 targets `devscene.config.json` → `general`.
- Task 9 targets two files under `docs/` → `general`.

No task targets a conventions document. The `general` layer's own document is recorded as `no-change` / `stale-rule` (Scope register row 23).

Placement and boundaries:

- The headless park behaviour stays in the autonomous fork, per `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, rule 3.
- No plugin target is told to execute or source a `cli/` file. The `cli` suite reads plugin files only as read-only text, which `.claude/context/conventions.md` → `## The testing bar` permits.
- The new suite carries what must accompany it: its rule header (`.claude/context/conventions.md` → `## The testing bar`), and a registering task named in its own file (Task 8), per `unit_loop_core.md` → `## The test-run rule` point 8.
- No plan names a test run it may not. Task 7 runs only its own new file, through the layer's single-file command.

The plan has no `## Rejected findings` section to test.

## Should Fix

1. **`task_4_plan.md` and `task_5_plan.md` — a citation of this repository's `stateDir` value is still inside text that will be written into `plugin/`.** This was raised in round 0 and is unchanged.
   - Task 4's third Work bullet, which describes the `## Q1` text the target receives, carries *"per `harness-runs/lessons.md` → `## Adopter-facing documentation`"*.
   - Task 5's **What this task defines** → *what the rule says* carries the same citation. Its third Work bullet then tells the implementer to state "the four parts listed under **What this task defines** above".
   - Rules: `.claude/context/plugin.md` → `## What this layer is` (*"No adopter's value is ever a literal here"*) and `.claude/context/conventions.md` → `## Configuration is the source of truth, and it is read at run time`.
   - If the implementer carries the citation across, the plugin gets the literal `harness-runs/`.
   - **Fix:** mark each citation as plan rationale that must not be copied into the target. Otherwise, say that any pointer the target keeps is spelled `<state_dir>/lessons.md`.

2. **`task_2_plan.md` / `task_3_plan.md` — the park point's ordering still conflicts with the bottom-up rule.** This was raised in round 0 and is unchanged.
   - The `**Workflow edits:**` item tags a park point with the layer whose `path` is the longest of `.github/workflows`, `.github` and `"."`. In this repository, and in any adopter without a `.github` layer, that layer is the catch-all.
   - The same item orders the park point *"before every task that needs the change"*.
   - `plugin/agents/task-plan-reviewer.md` → **Tasks sequence bottom-up** requires the catch-all layer last, and Task 3 adds no exception.
   - This is plan ordering, outside this lens.
   - **Fix:** decide which rule wins. Either Task 2 orders the park point within the layer order, or Task 3 extends the bottom-up bullet.

3. **`task_4_plan.md` — the reroute's opening sentence still says "one exception".** This was raised in round 0 and is unchanged.
   - `` ### `<escalate>` — the clarification reroute `` opens *"… with one exception, the Phase-D completion check … which is unconditional and escalates without consulting the policy"*.
   - Task 4's paragraph adds a second unconditional park (*"the ask-vs-assume policy is not consulted"*) and does not edit that sentence.
   - **Fix:** add a Work bullet that makes the opening sentence name both exceptions, or point it at the new paragraph.

4. **Story index — the `cli` Task 7 is placed after the `plugin` tasks, which is a stated exception to the configured layer order.**
   - The configured order is `cli`, `plugin`, …. The plan justifies the exception (*"its suite reads the text Tasks 1–4 write"*).
   - `plugin/agents/task-plan-reviewer.md` → **Tasks sequence bottom-up** has no clause that admits it.
   - This is plan structure and is `task-plan-reviewer`'s call. It is recorded here only because it bears on layer order.
   - **Fix:** none from this lens. If the bottom-up grading would otherwise reject the plan, record the exception where that reviewer reads it.
