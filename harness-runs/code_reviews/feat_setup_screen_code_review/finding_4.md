### 4. The plugin says the driver's fail-closed halt is "step 0's park, raised as step 0 raises it", but a failed script call parks as `task_setup <node>`

**File:** `plugin/instructions/prompt_injection_screen.md` (`## Where and when it runs`, the **Under script-driven planning, the run driver's task setup graph runs it again** paragraph) — "Its fail-closed halt is step 0's park, raised as step 0 raises it."

Step 0 of the same file defines the fail-closed halt. It covers an undocumented outcome of a `plan`, `park` or `verdict` call, and a refused or failed `git status` or wrapper call of step 4. The halt is written as a question opening `Raised by: prompt-injection-reviewer (prompt-injection screen)`, and its `## Q1` gives the step-0 remedies.

The driver handles those same outcomes differently:

- A `ScreenCallError`, a `RecordError` or a non-ref-lock `CommitPointError` becomes `Failed("agent")` (`host/screen_functions.py` → `ScreenFunctions.run`).
- The graph routes that to `<ask>` resuming at the node (`cli/templates/scripts/flows/task_setup.graph.json`, every screen function node's `error` edge).
- `host/setup_run.py` → `_park` then writes it raised by `task_setup <node>`, with `call_failures.function_failure_park`'s body.

Only a failed `screen_review` dispatch is written raised by `SCREEN_ORIGIN`, as `SCREEN_HALT_TITLE` / `SCREEN_HALT_BODY` (`host/setup_run.py` → `_screen_halt`). `docs/flow-graph-walker.md` → `### The setup row runs first` already describes this split correctly (**Two interrupt bindings.**). The plugin sentence does not. It tells a reader that every driver-side screen failure parks under the screen's origin, with step 0's question. That is not what the driver writes for a failed script or wrapper call.

**Fix:** in `plugin/instructions/prompt_injection_screen.md`, replace the sentence

```
Its fail-closed halt is step 0's park, raised as step 0 raises it.
```

with

```
A failed reviewer dispatch is its fail-closed halt, raised as step 0 raises it; a step-0 outcome of a script or wrapper call is instead the driver's own park, raised by `task_setup <node>`, and answering it re-runs that node.
```

Leave the rest of the paragraph unchanged. This is a prose-only edit. It creates and edits no test file, so the fix runs no test file of its own, only the tree guards its change selects.
