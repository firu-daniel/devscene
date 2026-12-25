# Review plan meta-review — iteration 1

## Should Fix
1. **Finding 2's fix leaves the sentence that still sends the excluded pairs to Override 2(a)** — refers to review finding #2. File: `harness-runs/skeptic_reviews/refactor_remove_engine_session_skeptic_review/finding_2.md`, `**Fix.**`.

   `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)` lists who reads a pair by its origin, and says "**Any other origin, task flow** — read through Override 2(a) above." After the fix, case (a) leaves out the run driver's own step origins, so no step reads those pairs, and the list says otherwise. The fix edits case (a) and the paragraph in `plan_orchestration_instructions_autonomous.md`, but not this list. It is not a Must Fix: a session that follows the line reaches case (a), which excludes the pair.

   Confirmed by reading; no probe or live session was run.
   **Fix:** In `finding_2.md`, add a step to `**Fix.**`: in that list, change "**Any other origin, task flow** — read through Override 2(a) above." to "**Any other origin, task flow** — read through Override 2(a) above, except the run driver's own step origins that case leaves out, which no step of a flow typed in a terminal reads."
