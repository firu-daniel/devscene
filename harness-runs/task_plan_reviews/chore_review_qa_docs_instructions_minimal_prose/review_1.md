# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`chore_review_qa_docs_instructions_minimal_prose_story_plan.md`, `task_10_plan.md`, `task_16_plan.md` — two cut sentences still have copies the plan does not name**
   D2 was re-run and every file it reaches is a row. It does not reach the copies of two more sentences that tasks cut or reword:
   - **Task 16**, `## Dispositioned units` (b), reduces the sentence on resolving `<default_branch>` before the command is issued to "run the command with `<default_branch>` already filled in". That drops its reason, `so the string that reaches the tool layer carries none of` followed by the list of characters. The same reason is in three other files: `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_core.md`, both in `### D.2 Done summary`'s **Branch delivery** bullet, and `plugin/agents/statistics-plan-writer.md`, in the `<default_branch>` row. The two cores are rows 16 and 17, but for other sentences only. `statistics-plan-writer.md` is not a row.
   - **Task 10**, `## Commit mechanics`, rewrites the spelling rule and drops ``never `"$REPO_ROOT"`, `${branch}` or any other variable``. The same words are in `plugin/instructions/autonomous_pause_and_ledger.md` §1.6, which is not a row.
   **Raised against:** "The sentences Tasks 4 to 17 cut or reword were searched for in the same paths; these are the phrases of those found in a second file."
   **Must hold:** Every sentence a task cuts or rewords has been searched for, every file carrying a copy is a register row, and each copy is in the `### Targets` of the task that makes the cut.
   **Class:** Wrong build
   **Failure:** If the implementer follows Tasks 10 and 16 as written, then the cut wording stays in `autonomous_pause_and_ledger.md`, `statistics-plan-writer.md` and the two cores, and the prompt's condition "Every shared block this branch changes reads the same in every file that carries a copy" is not met.
   **Fix:** In the story index, add `-e 'the tool layer carries none of' -e 'or any other variable'` to D2. Run this round over D2's own paths, the two phrases reach only the four files above and the two files the tasks already edit. Add `plugin/agents/statistics-plan-writer.md` and `plugin/instructions/autonomous_pause_and_ledger.md` as `change` rows, and extend the reasons of rows 16 and 17. In `task_16_plan.md`, add the two cores and `statistics-plan-writer.md` to `### Targets` and to the `**Work:**` bullet that makes the cut. In `task_10_plan.md`, do the same for `autonomous_pause_and_ledger.md`. Where an agent needs one of these sentences, keep it in every copy instead and name that agent in the task's "Kept on purpose" table.

2. **`task_9_plan.md` — a verification that can never pass**
   The first `**Verification:**` bullet searches all of `plugin` for five phrases and expects no output. One of them, `deliberately lean`, is also in `plugin/docs/AUTONOMOUS_FLOW.md` ("launches a deliberately lean sibling of the task flow"). Register row 21 marks that file `no-change`, for that very fact.
   **Raised against:** "`git grep -n -F -e 'Override-A equivalent' -e 'Override-B equivalent' -e 'runaway backstop' -e 'deliberately lean' -e 'docs carry no runtime risk' -- plugin` prints nothing."
   **Must hold:** Each verification command gives its stated result once the task's own edits are made and every `no-change` site is left alone.
   **Class:** Wrong build
   **Failure:** If the implementer runs this bullet after making every edit Task 9 asks for, then it still prints the line in `plugin/docs/AUTONOMOUS_FLOW.md`, so the check fails unless the implementer edits a file the plan says stays as it is.
   **Fix:** In `task_9_plan.md`, limit the command to `-- plugin/instructions`. The other four phrases occur only there.

3. **`task_5_plan.md`, `task_9_plan.md`, `task_14_plan.md` — kept passages still have no named reader**
   The prompt requires, for every sentence kept in a shared block or in a section a task marks as not to be edited, *"the reader who would reach the wrong answer without it"*. These have none:
   - `task_5_plan.md`: "Keep the sentence on task data unchanged." The sentence is a shared block that many plugin files carry. The table has no row for it.
   - `task_9_plan.md`: the same sentence is kept, under the literals and in `## Setup` step 4. The table has no row for it.
   - `task_14_plan.md`: `## The script-driven path — what the run driver writes` is marked "Keep everything." The table covers the two arms of `Do`, the driver's sections, the closing label and ignoring `Do`. It does not cover "Add no entry for an occurrence a driver section already reports", nor the opening sentence saying that the driver creates the file and commits it when each drive ends.
   **Raised against:** "**`## The script-driven path — what the run driver writes`.** Keep everything."
   **Must hold:** Every sentence in a shared block or a section that a task keeps unedited is covered by a row naming the reader who goes wrong without it.
   **Class:** Wrong build
   **Failure:** If the branch ships from these task files, then the prompt's condition that the plan names a reader "for every sentence it keeps in a shared block or in a section a task marks as not to be edited" fails for the passages listed.
   **Fix:** Add the missing rows to the "Kept on purpose, and who needs it" table of each of the three files. Where no reader can be named for a sentence, cut it in that task, and in every copy where it is shared.

## Should Fix
- **`task_8_plan.md`, `## Loop` step 2.** The list of what stays does not name the check of `<state_dir>/STOP` and `<state_dir>/PAUSE` before each dispatch, which sits in the step's opening line. Name it, so that it is not cut with the text around it.
- **`task_18_plan.md`, "Where the cut facts live".** It points at `docs/development.md` → `## 6. The roadmap this tree defers to` for when each part landed, without quoting it. The other tasks quote the statement they rely on. Add a short quotation, or say that nobody needs the fact.
