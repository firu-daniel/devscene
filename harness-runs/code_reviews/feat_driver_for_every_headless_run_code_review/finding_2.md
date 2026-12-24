### 2. The flow-graph document still says a cost comparison will judge the pilot

**File:** `docs/flow-graph-walker.md` (`### What the follow-up measures`) — "the pilot ends with a cost comparison against the orchestrated path, which decides whether the unit loop follows"
**File:** `docs/flow-graph-walker.md` (`## 4. What a second flow would need before it adopts the walker`) — "none is a candidate until the pilot is judged"

Neither sentence is a dated entry, so the new "How to read the other entries" note does not cover them, and both are now false:

- This branch rewrote the `ROADMAP.md` row the first one cites. `Script-driven planning pilot` is `Done` and no longer plans a cost comparison.
- The unit loop has been on the driver since `feat_phase_a_implementation` (2026-12-07), and the other loops followed.

The task prompt allows pilot wording only in a dated record of an earlier decision.

**Fix:** follow the document's own convention: keep the old text and add a dated entry after it.

1. At the end of `### What the follow-up measures`, after the "Changed 2026-11-27" paragraph, add:

   > **Changed 2026-12-24 (`feat_driver_for_every_headless_run`).** The pilot has ended and its `ROADMAP.md` row is **Done**; that row no longer plans a cost comparison. The unit loop runs on the driver since 2026-12-07 (`### Phase A — the implementation row`, below), and every headless run takes the driver by the decisions in `### Which runs when`, above. The last sentence of the first paragraph stands: no figure taken under the stub suites is evidence of a saving.

2. In `## 4. What a second flow would need before it adopts the walker`, directly before the sentence "A flow that adopts the walker would need:", end the current paragraph and start a new one, so that the section reads:

   > **Changed 2026-12-24 (`feat_driver_for_every_headless_run`).** The pilot has ended. The task run, the user-review round and the docs catalog run each have their own graphs, walked by the run driver (`## 5. The two drivers`). The list below is what any further flow needs.
   >
   > A flow that adopts the walker would need:
