### 1. The task-plan writer's new bullet bars script facts that its own first sentence allows

**File:** `plugin/agents/task-plan-writer.md` → `## Process` step 5, the **Agent, command and instruction files:** bullet — "State how a script or another component behaves as background for the implementer, never as text the file must carry."

The bullet's first sentence lets a task plan "the facts it needs to do that" as the file's text. Its second sentence then says how a script behaves is "never" text the file must carry, with no exception. Some script behaviour is a fact the reader needs. For example, `plugin/instructions/plan_orchestration_instructions_core.md` tells the orchestrator "A commit call exits 1 or 2 (its `error:` line) — `<escalate>`. Exit 3 (`error: nothing to commit`) is no stop", and the orchestrator routes on those exit codes.

A writer that applies the second sentence as written puts such exit codes in the background. `plugin/agents/layer-implementer.md` then keeps them out of the file, because "Background in the detail file is not text to copy into the file". The task prompt requires the opposite: "Facts a reader needs to apply an instruction correctly stay". The other three definitions have no such absolute bar, so the writer also disagrees with them on what may stay.

This is a Should Fix because the first sentence still allows a reading that keeps the needed facts. The conflict was confirmed by reading the definitions, not by running the agents.

**Fix:** in that bullet, replace

```
State how a script or another component behaves as background for the implementer, never as text the file must carry.
```

with

```
State any other behaviour of a script or another component as background for the implementer, never as text the file must carry.
```

Change nothing else in the bullet. Its first sentence is held by `cli/test/direct-instruction-corpus.test.mjs` and must stay as it is.
