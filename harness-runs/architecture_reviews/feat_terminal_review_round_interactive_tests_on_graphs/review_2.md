# Architecture review — round 2

verdict: FAIL
review_mode: converging

## Must Fix
1. **`task_23_plan.md` — a shared module still cites the paragraph Task 22 now removes whole.** Rules: `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` ("A rename in `plugin/` is an edit to every file that quotes the string.") and `.claude/context/plugin.md` → `## Writing agent prose` → **Never paraphrase a wire literal or a cited anchor.**
   This round, Task 22 changed from keeping one sentence of the fork's **On resume** paragraph to removing the whole paragraph. `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`, bullet **Any other origin, user-review-fix flow**, points at that paragraph by name: "a Phase `QA` pair is read by the session, only when it reaches the blocked item or phase (`${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions_autonomous.md`, its **On resume** paragraph)". The same clause gives the session a pair to read, while Task 22 says "no step reads a pair".
   Task 23 owns that module, but its bullet covers only who writes the question files, not who reads the pairs. Task 22's Verification does not cover it either: its last-but-one bullet checks headings cited by `docs/instruction-files.md` and `plugin/docs/AUTONOMOUS_FLOW.md`, and **On resume** is not a heading and is cited from neither. Confirmed by reading the module, the fork and Tasks 21 to 23.
   **Raised against:** "the flow host writes the question files of a user-review round's interactive tests too. What it does not write are the questions the session raises in the fixes, which have no file."
   **Must hold:** After Task 23, no plugin file cites the fork's **On resume** paragraph, and the clarification channel names the flow host, not the session, as the reader of the pairs of a user-review round's interactive tests.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 22's "The whole **On resume** paragraph goes" and Task 23's clarification-channel bullet as written, then `task_plan_writing_instructions_autonomous.md` keeps a pointer to "its **On resume** paragraph" that resolves to nothing, and still says a Phase `QA` pair "is read by the session", which no step of the fork does.
   **Fix:** In `task_23_plan.md`, extend the `task_plan_writing_instructions_autonomous.md` bullet: under **Any other origin, user-review-fix flow**, the pairs of the interactive tests join the list the flow host reads, and the clause on a Phase `QA` pair goes, its pointer to the fork's **On resume** paragraph included. Add a Verification bullet: `grep -rn "On resume" plugin` finds no citation of the fixes fork.
