# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`chore_review_qa_docs_instructions_minimal_prose_story_plan.md`, `task_6_plan.md`, `task_10_plan.md` — copies of cut sentences are missing from the plan**
   The task prompt requires the plan to find every copy before it lists a cut, over *"every sentence a task cuts or rewords, not a selection of them"*, and to make each copy a target of the task that makes the cut. Derivation entry D2 holds ten phrases. Two further cut texts have copies that no task changes:
   - **Task 6**, step 1 item 4, cuts the `no_ui` parenthesis `(the writer wrote no plan because the branch renders no interactively-testable UI)`. The same words are in `plugin/instructions/task_plan_writing_instructions_core.md` → **No-UI short-circuit.** No derivation entry reaches that file and it is not a register row.
   - **Task 10** cuts "the parentheses on why" in `## Honoring a PAUSE`, which include `(the watcher owns its lifecycle)`. The same sentence is in `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Honoring a PAUSE.** (row 18, whose reason reads `Task 17 — the exit list only`), and in the form `(the watcher owns it)` in `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → **PAUSE check.**, which is not a row.
   The clause "If a search finds another plugin copy … give it the same edit" does not close this: the prompt puts the search on the plan, and Task 17 limits its edit of row 18's file to the exit list.
   **Raised against:** "**Derivation entry D2 — copies of the shared text this branch changes (command).**"
   **Must hold:** Every sentence a task cuts or rewords has been searched for, every file carrying a copy is a register row, and each copy is in the `### Targets` of the task that makes the cut.
   **Class:** Wrong build
   **Failure:** If the implementer follows Tasks 6 and 10 as written, then the cut text stays in `task_plan_writing_instructions_core.md`, `plan_orchestration_instructions_autonomous.md` and `user_review_fix_plan_writing_instructions_autonomous.md`, and the prompt's condition "Every shared block this branch changes reads the same in every file that carries a copy" is not met.
   **Fix:** In the story index, widen D2 with at least `-e 'the watcher owns it' -e 'because the branch renders no interactively-testable UI' -e 'normally point'` (run this round: the widened command reaches every file D2 reaches now, plus the two missing files), then run the same search for every other sentence Tasks 4 to 17 cut or reword and add the phrases that have copies. Add the two files as `change` rows and correct row 18's reason. Add the copies to the `### Targets` and `**Work:**` of `task_6_plan.md` and `task_10_plan.md`, or name in the task the reader who needs the sentence and keep it everywhere.

2. **`task_4_plan.md` to `task_11_plan.md` and `task_13_plan.md` to `task_17_plan.md` — cuts that rely on another file do not quote it, and two of the pointers are wrong**
   The prompt's `## Decided` says a sentence cut because another file states the same fact is cut *"only where that other file does state it, and the plan quotes the statement"*. The "Where the cut facts live" paragraphs of these tasks name files and sections without quoting them; `task_12_plan.md` is the one that quotes. Two pointers in `task_8_plan.md` do not hold:
   - *"Why docs ship on the same branch, and that the phase is no gate: `plugin/docs/AUTONOMOUS_FLOW.md`"*: that file says the docs phase brings `<docs_root>` "back in step on the same branch", gives no reason, and never says the docs phase is no gate. Its "never a gate" lines are about the observations, the digest and the dispatch additions.
   - *"Why an index is never reused, with the example: `cli/templates/state-dir/docs_catalog/README.md`"*: that file gives the rule and the example. It does not say that writing to an occupied index destroys the earlier review. Task 9 cites it for the same reason.
   **Raised against:** "Why docs ship on the same branch, and that the phase is no gate: `plugin/docs/AUTONOMOUS_FLOW.md`."
   **Must hold:** For every sentence cut because another file states the fact, the task quotes that file's statement. Where no file states it, the task adds the fact where its reader needs it, or says that nobody needs it.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 8, then it deletes the reason an occupied review index must not be written to, on the strength of a README that does not state it, and the requirement that the plan quote the other file's statement is not met.
   **Fix:** In each named task, put a short verbatim quotation beside each pointer in "Where the cut facts live", checked against the file. In `task_8_plan.md` and `task_9_plan.md`, correct the pointers above: say nobody needs the fact, or name a home that states it.

3. **`task_4_plan.md`, `task_11_plan.md`, `task_12_plan.md` — text marked as not to be edited has no named reader**
   The prompt requires, for every sentence kept in a section a task marks as not to be edited, *"the reader who would reach the wrong answer without it"*. These have none:
   - `task_11_plan.md`: "Steps 1 and 2: change nothing." The table covers only step 2's `discarded:` line. Step 1 (the exits of `plan`) and step 2's `park` with no agent dispatched have no row.
   - `task_12_plan.md`: "Step 6: change nothing." The table covers only the manual entry point, not the headless `PARKED:` line and ending the session.
   - `task_4_plan.md`: "Change nothing else in either file." The table has no row for these parts of `finding_grades.md`: `### Checklist triggers`, the bullets of `## Never a Must Fix on its own` other than the non-rule-prose paragraph, `## Should Fix` and `## Nice to Have`.
   **Raised against:** "Steps 1 and 2: change nothing."
   **Must hold:** Every sentence in a passage a task leaves unedited on purpose is covered by a row naming the reader who goes wrong without it.
   **Class:** Wrong build
   **Failure:** If the branch ships from these task files, then the prompt's condition that the plan names a reader "for every sentence it keeps in a shared block or in a section a task marks as not to be edited" fails for the passages listed.
   **Fix:** Add the missing rows to the "Kept on purpose, and who needs it" table of each of the three files. Where no reader can be named for a sentence, cut it in that task.

4. **`chore_review_qa_docs_instructions_minimal_prose_story_plan.md` — the Context carries one task's exit codes**
   `task-plan-writer.md` → `## Process` → step 7 (a) sends one task's own work, "its flags, exit codes, return values", to the owning per-task file. The paragraph quoted below is Task 17's work, and `task_17_plan.md` → **The wrong exit.** already states it in full. The word count, 434, is within the limit.
   **Raised against:** "a front-end call of the commit wrapper returns exit 4, not exit 1, when the branch moved under it."
   **Must hold:** `## Context` holds story-level background only, with no exit code or other detail that belongs to one task.
   **Class:** Broken contract
   **Failure:** If `task-plan-writer` revises Task 17's exit handling in `task_17_plan.md`, then the index's `## Context` still states the earlier exit codes, a second copy the step 7 (a) contract forbids.
   **Fix:** Delete the paragraph opening "One stated fact is wrong" from the story index's `## Context`. `task_17_plan.md` needs no change.

## Should Fix
- **`task_6_plan.md`, the `<scripts_dir>` row.** Task 6 cuts the tail `the one the configured … string in the next row normally points into`. Near-copies of that tail, in slightly different words, are in the `<scripts_dir>` rows of `plan_orchestration_instructions_core.md`, `user_review_fixes_instructions_core.md` and `user_review_fixes_instructions_autonomous.md`. Cut them too, or say in the register why they stay.
- **`task_8_plan.md`, the `<state_dir>` pathspec sentence.** Task 8 drops the reason that `devscene//*` matches no path. Five reviewer definitions (`architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md`) state the same rule with that reason, in their own wording. Record in the register whether they change.
