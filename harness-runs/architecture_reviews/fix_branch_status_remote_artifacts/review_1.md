# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` — "Three consumers" → "Four consumers" miscounts the ledger's consumers** (`.claude/context/plugin.md` → `## Writing agent prose`, *"Never paraphrase a wire literal or a cited anchor"*; the counted set is owned by `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.7 Resume-from-ledger (every fork, on every (re-)entry)`).
   The **Consumer cost of the third marker** paragraph already counts the branch-status command as one of its three consumers. The three are the watcher, the branch-status command ("never opens the ledger at all") and `/devscene:branch-resume`. Task 2 rewrites branch-status's own sentence in place, so the set stays at three. Changing the count to "Four" makes the paragraph claim a consumer it never names.
   **Raised against:** "Change *"Three consumers"* to *"Four consumers"*."
   **Fix:** drop that instruction from the Work bullet and keep "Three consumers". Only the branch-status sentence changes. This is graded Should Fix because a stale count in a sentence that describes the project is never a Must Fix on its own (`finding_grades.md` → `## Never a Must Fix on its own`).
