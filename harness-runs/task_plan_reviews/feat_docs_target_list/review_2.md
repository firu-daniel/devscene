# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_2_plan.md` — a missed document the section already holds can miss a carried target's change.** **Missed documents** adds nothing when "the section already has that slug". When the review that reports it belongs to a carried target, the entry already there was surveyed from this section's range and is dispatched with that range, so its writer does not see the earlier change the reviewer reported. An entry already `[x]` is not written again either. State what happens here: for example, dispatch an open entry with the whole-branch pair, and say how a resumed session recognises it. Found by reading the changed rules against each other; no probe was run.
2. **Round 1's Should Fix 1 to 5 still describe the current text** (`review_1.md`, `## Should Fix`): the `git merge-base` allow-list question, the `no product-code changes` exit that passes over an earlier section's open entries, the working tree after a refused document commit, the title of a re-issued document commit, and Task 6's verification step that needs the story index.

## Nice to Have
1. **`task_1_plan.md` — "a skipped one is not retried"** does not hold for an entry whose cause is `moved to <run>`, which is open again in the later section. The README text could name that case.
