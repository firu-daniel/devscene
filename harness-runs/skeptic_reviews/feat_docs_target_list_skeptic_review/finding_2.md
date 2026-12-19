### 2. A round with no product change leaves an earlier run's open targets unwritten

**File:** `plugin/instructions/docs_phase_instructions.md` (`## What to survey`, the **Nothing to survey.** paragraph) — "write this run's section with `result: none` and the reason `no product-code changes`"

`## Loop` step 1 moves every `[ ]` entry of an earlier section into the new one (**Carry open entries over.**). The **Nothing to survey.** paragraph ends the phase before that step, so the move never happens there.

It is reached like this: a run is stopped partway through the docs phase, which leaves its open entries `[ ]` as the **Ledger.** bullet requires. The next user-review round changes only tests, configuration or other non-product paths. Its name list then holds only non-product paths, the phase records `result: none`, and the stopped run's documents are not written. They stay `[ ]` until some later round happens to change product code. If none does, the branch finishes without them, and the new section says there was nothing to document.

This was confirmed by reading the file. `harness-runs/task_plans/feat_docs_target_list/task_2_plan.md` → "carries no open entry over" records the behaviour as planned. The task prompt does not ask for it, and no committed review raised it. It is a Should Fix because the entries stay in the list and a later product change recovers them.

**Fix:** in `plugin/instructions/docs_phase_instructions.md`, add this sentence at the end of the **Nothing to survey.** paragraph:

```markdown
Where an earlier section holds a `[ ]` entry, do this instead: dispatch no survey, add this run's section by `## Loop` step 1's **Carry open entries over.**, commit it as that step states, and go to step 2.
```

No other edit is needed. The carry rule already gives the section `result: targets`, and each moved entry is already a carried target, so its dispatches get the whole-branch pair.
