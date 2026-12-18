# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **The definition exempts a README by name but not the project's root instruction file — `task_1_plan.md`, `task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md`.** The task prompt keeps the current test for "the project's root instruction file", and the section the definition joins calls that file "the adopter's auto-loaded root instruction file". The definition speaks of "an agent, command or instruction file" and says nothing about the root one. In `plugin/instructions/finding_grades.md` the paragraph stands alone, with no scope paragraph that lists the root instruction file separately. The existing bar has the same ambiguity, and nobody "runs" the root file, so no wrong result is shown. A clause in the definition's last sentence saying that it does not apply to the project's root instruction file either would settle it, changed identically in all four task files.

## Nice to Have
1. **`task_3_plan.md`, the plan reviewer's bullet** — the insertion separates `Its fix drops that text` from the Must Fix that "Its" refers to. Inserting the definition and the refusal sentence after the sentence that ends `or the code.` would keep the two together.
