# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_4_plan.md` still does not say that its opening edit departs from a conventions rule.** `.claude/context/plugin.md` → `## Naming` says the two supervised item-loop files are "each opening on a blockquote saying so". Task 4 replaces that blockquote with a title line in both files. The story index declares the departure under **Owed after the merge, by hand**, and the task prompt's `## Decided` allows that route. An implementer or a per-unit reviewer who works from the task file and `plugin.md` alone meets a contradiction. Add one line to the **Openings and one row.** bullet that points to that paragraph of the story index.
2. **`task_8_plan.md` and `task_9_plan.md` do not say whether the fix-plan fork keeps its citations of two shared modules that list it.** `.claude/context/plugin.md` → `## Registries — a name routed to an implementation` makes each module's `## Who may cite this` the single list of its citers. `plugin/instructions/plan_review_rounds.md` and `plugin/instructions/prompt_injection_screen.md` both list `user_review_fix_plan_writing_instructions_autonomous.md`.
   - The fork cites `plan_review_rounds.md` in three places: `## Override 2` case (d), `## Override 3`'s staging list and `## Override 6`. Task 9 cuts the staging list. Neither task says that the citation in case (d) or in Override 6 stays.
   - The fork cites `prompt_injection_screen.md` once, in case (a). Task 8 keeps the exclusion for a screen park but does not mention the pointer.

   If every citation of a module goes, its list names a file that no longer cites it. No test checks either list; this was confirmed by a search of `cli/test` and `devscene-flow-host/tests`, not by running a suite. Add one line to each task: keep the pointer to `prompt_injection_screen.md` → `## Edit and resume` in case (a), and at least one pointer to `plan_review_rounds.md`.
