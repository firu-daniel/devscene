### 2. Each failed round's fixes reset the dispatch count, so a later round's dispatch-additions block is skipped

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (the opening, before `## Resolved values`) — "The core's `## Setup`, `## Safety contract — applies before EVERY Agent dispatch` and `## What you must NOT do` bind them."
**Class:** Wrong action from operative text
**Failure:** If the session adds a `context_notes:` line to the first fix dispatch of round 1 and to that of round 2, then round 2's block is missing from `<state_dir>/dispatch_additions/<branch>.md`.

The calling command now sends the session into this fork once per failed round, and the fork has the core's `## Setup` bind the fixes each time. Step 5 of that Setup runs `echo 0 > <state_dir>/.dispatch_counter`. Before this branch the session entered the fork once and counted on through every round.

The key of a dispatch-additions block is the heartbeat line, whose only part that differs between rounds is that count. After the reset, the first dispatch of both rounds is `[E · Finding 1 · <layer> · iter 0] → layer-implementer  (#1)` when Finding 1 is first in each list and has the same layer. `plugin/instructions/dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch` tells the session to "skip any block whose `## <dispatch key>` is already present", so round 2's block is never written, and the next lines of the same section ask for each round's blocks to be added to that record.

The reset also discards the count the flow host kept in the same file, so `MAX_TOTAL_DISPATCHES` starts again at every failed round.

This was confirmed by reading the four files named here and `devscene-flow-host/src/devscene_flow_host/host/run_control.py` (`DISPATCH_COUNTER_FILE`), not by running a session.

**Fix:** in the paragraph that opens "**The fixes of one failed round of interactive tests are the whole of this fork.**", add this sentence directly after "bind them.":

```
Skip the reset in step 5 of that `## Setup`: go on from the count `<state_dir>/.dispatch_counter` holds.
```

The safety contract already reads a missing file as `0`, so no other text changes. Leave the core as it is: the semi-autonomous flow still needs the reset.

**Deviations from plan:**

- The fix said no other text changes. The same file's `## What this file does NOT redefine` lists the fork's changes to the core as a closed count ("Four changes apply"), which the new sentence made incomplete. It now says five and names the skipped reset.
