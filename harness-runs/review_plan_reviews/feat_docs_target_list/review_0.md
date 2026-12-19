# Review plan meta-review — iteration 0

## Should Fix
1. **Finding 2's fix makes the nothing-to-survey ending strand open targets more often** — refers to review finding #2. File: `harness-runs/code_reviews/feat_docs_target_list_code_review/finding_2.md`.
   In `plugin/instructions/docs_phase_instructions.md`, the **Nothing to survey.** paragraph writes `result: none` and ends the phase without running **Carry open entries over.** Take a docs phase that was stopped after committing some documents and left `[ ]` entries. Today its `docs: ` commits make the next round survey, and that survey moves the open entries into the new section. With `<docs_root>/` treated as non-product, the same round ends at once and the entries stay open in the old section. Task 2 accepted that an early ending carries nothing over ("stay there until a later run surveys"), so this is a delay, not a lost target, but the finding does not mention that its fix widens the case. Confirmed by reading the instruction file and `task_2_plan.md`, not by running the phase.
   **Fix:** in `finding_2.md`, either state that the longer delay is accepted, or extend the replacement text so that the early ending applies only when no earlier section holds a `[ ]` entry.

## Nice to Have
1. **Finding 5 lists a file that declares no binding under a heading for files that do** — refers to review finding #5. File: `harness-runs/code_reviews/feat_docs_target_list_code_review/finding_5.md`.
   The proposed bullet goes under `### Files that declare bindings` in `docs/instruction-files.md` and says the file "has no binding table". The bullet's wording is accurate, so nothing breaks.
   **Fix:** in `finding_5.md`, have the bullet open by saying the file uses a binding without declaring it.
