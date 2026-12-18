# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **The refusal sentence points at a README, not at an agent, command or instruction file — `task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md`**
   Tasks 2 and 3 place the refusal sentence directly after the definition, whose last sentence is `A README in the plugin's directories is written for people, so this definition does not apply to it.` The file that "such a file" then names is the README. Read literally, the pair refuses a maintainer as the reader of a README, which the task prompt exempts, and never refuses one for an agent, command or instruction file, which the task prompt requires (*"naming a maintainer as its reader does not clear it"*). In `plugin/instructions/finding_grades.md` the pair stands alone above the table, so no earlier sentence corrects the reading. Task 4 then pins the wording in the suite.
   **Raised against:** "Naming a maintainer as the reader of such a file's text never clears it."
   **Must hold:** The refusal sentence, read directly after the definition, refuses a maintainer as the reader of text in an agent, command or instruction file and cannot be read as applying to a README. It is the same string in Tasks 2, 3 and 4.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 2's "the definition, one space, then the refusal sentence", then `finding_grades.md` and the three diff reviewers gain a refusal whose "such a file" is the README just named, so the required refusal for agent, command and instruction files is not stated and the exempt README is refused instead.
   **Fix:** In `task_2_plan.md`, `task_3_plan.md` and `task_4_plan.md`, replace the refusal sentence with one that names its files, for example `Naming a maintainer as the reader of text in an agent, command or instruction file never clears that text.` Change it in every place each file quotes it, including the `git grep -nF` command in Task 2's `**Verification:**`.

## Nice to Have
1. **`task_3_plan.md`, the plan reviewer's bullet** — the insertion separates `Its fix drops that text` from the Must Fix that "Its" refers to. Inserting the definition and the refusal sentence after the sentence that ends `or the code.` would keep the two together.
