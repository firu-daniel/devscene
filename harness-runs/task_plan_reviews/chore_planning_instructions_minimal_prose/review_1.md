# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **Four cuts leave `## Resolved values` rows for tokens the file no longer uses** — `task_9_plan.md`, `task_14_plan.md`, `task_16_plan.md`, and the kept-text table of `task_5_plan.md`.
   Each token below has its last use outside its own table row in text the named task cuts, and no task drops the row:
   - `task_plan_writing_instructions_core.md`, `<layer_names>`: its only other mention is the paragraph after the binding table, which Task 9 reduces to `<branch>` and `<prompt_path>`. Task 3 trims a sentence of the row and keeps the rest.
   - `plan_orchestration_instructions_core.md`, `<worktree_glob>`: its only use is the E.0 paragraph opening `**Do NOT** start the server with a raw package-manager invocation`, which Task 14 reduces to one sentence forbidding a raw start.
   - `plan_orchestration_instructions_core.md`, `<qa_creds_path>`: its only use is the E.1 paragraph on `test_credentials`, which Task 14 reduces to "never read, check or pass them". Task 5 keeps the row for an orchestrator "that guesses the path", but after Task 14 no orchestrator step uses that path.
   - `qa_test_instructions.md`, `<worktree_glob>`: its only use is step 2's copy of the same raw-start paragraph, which Task 14 also cuts.
   - `plan_orchestration_instructions_autonomous.md`, `<worktree_glob>` and `<qa_creds_path>`: the uses are the `<repo_root>` row and the first bullet of Override A. Task 16 cuts both down to text that names neither token, yet folds `<project_name>` into the `<worktree_glob>` row to keep it.
   `harness-runs/lessons.md` already records this mistake: *"Never declare a `## Resolved values` token the file's body does not use: drop the row instead of adding a sentence saying it is unused."* Task 11 does it correctly for the planning fork's `<app_dir>`.
   **Raised against:** "In this file alone, delete the `<project_name>` row, folding its source into the `<worktree_glob>` row."
   **Must hold:** after each task's cuts, every token declared in the `## Resolved values` table of a file it edits is used in that file outside its own row, or the task that removes the last use drops the row.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 16's "Apply the edits below and no other", then `plan_orchestration_instructions_autonomous.md` keeps a `<worktree_glob>` row that no other line of the file uses, which the lessons ledger forbids.
   **Fix:** In `task_9_plan.md`, `task_14_plan.md` and `task_16_plan.md`, add the row deletions above to the Work item that removes each last use, with a search of the file for the token first. In Task 16 drop `<project_name>` and `<worktree_glob>` together. In `task_5_plan.md`, take `<qa_creds_path>` out of the kept-text table, or name the orchestrator step that still uses it. Add to each of these tasks' Verification a check that every declared token appears outside its own row.

2. **Task 14 empties a passage that the user-review core tells its reader to follow verbatim** — `task_14_plan.md`.
   Task 14 reduces the orchestration core's E.1 credentials paragraph to "never read, check or pass them; absent or empty credentials return `blocked`". The source file it names, `<repo_root>/<qa_creds_path>`, goes. `user_review_fixes_instructions_core.md` → `### QA.1+ Run the QA loop (Phase E, E.0–E.4)` points at exactly that: *"`test_credentials` handling (Phase E.1 names the concrete gitignored source `<repo_root>/<qa_creds_path>` — follow it verbatim; do not restate the parsing here)"*. Task 14 leaves QA.1+ alone as "that flow's own". The same claim stands in the `<repo_root>` row of both cores' binding tables (*"E.1, where the QA credentials file lives"*), in the `<repo_root>` row of `user_review_fixes_instructions_autonomous.md` (*"the cited Phase E.1 name"*), and in the `<repo_root>` row of `user_review_fixes_instructions_semi_autonomous.md`, which takes the path from the QA.1+ clause.
   **Raised against:** "FC's QA.0 and QA.1+ are that flow's own."
   **Must hold:** every sentence that sends a reader to Phase E.1 for the credentials source is true of the text Task 14 leaves in E.1.
   **Class:** Broken contract
   **Failure:** If the user-review orchestrator follows QA.1+'s "Phase E.1 names the concrete gitignored source … follow it verbatim" after Task 14, then it finds no source named in Phase E.1.
   **Fix:** In `task_14_plan.md`, add the dependent sentences as edits: in FC's QA.1+, replace the `test_credentials` clause with a plain pointer to E.1's rule; correct the `<repo_root>` row in the binding tables of OC and FC, and in the two user-review-fixes forks. Add `user_review_fixes_instructions_semi_autonomous.md` to Targets and Task 14 to its register row. Otherwise keep the source file's path in E.1 and name its reader.

3. **Task 15 never reads G.0 and G.2 to G.4 against the bar** — `task_15_plan.md`.
   Task 15 owns the orchestration core "from `## Phase G — Run gates` to the end". Its Work items edit the phase opening, G.1 and G.5 only. G.0, G.2, G.2.1, G.2.2, G.3 and G.4 have no edit and no statement that they were read and kept, and "Apply the edits below and no other" stops the implementer from cutting them. They carry the kind of text Task 13 cuts from its parallel sections:
   - G.3: *"its `Park answer consumed:` line guarantees it differs from its commit, so this path cannot yield `error: nothing to commit`"*, and the account of what `--extra` commits, which Task 13 cuts from B.3 and C2.3.
   - G.2.1: *"A draft round re-entered from **G.0** therefore adds files beside the earlier attempt's instead of rewriting `review_0.md`"*, the explanation Task 13 cuts from B.2 and C2.2 step 1.
   **Raised against:** "Cut the run driver's behaviour, the reasons behind the wait rules, the repeated explanations in the Done summary's bullets, and list entries that restate a phase."
   **Must hold:** every section of Phase G is either given its cuts or listed as read and kept, with the reader who needs what stays.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 15's "Apply the edits below and no other", then G.3 keeps "so this path cannot yield `error: nothing to commit`", which changes nothing its orchestrator does, and the prompt's requirement to cut every line no named reader needs is not met.
   **Fix:** In `task_15_plan.md`, add to the **Phase G** Work item the cuts for G.0, G.2, G.2.1, G.2.2, G.3 and G.4, matching what Task 13 does in B.2, B.3, C2.2 and C2.3. Keep the literals the task already lists. For each of these sections with no cut, add a line naming the reader who needs it, as Task 13 does for `## Review questions — every one parks`.

## Should Fix
- **Scope register, pins procedure** — `chore_planning_instructions_minimal_prose_story_plan.md`. Comments in `devscene-flow-host/tests/test_run_gates_drive.py` quote Phase G's "driver paragraph", which Task 15 cuts. No derivation entry reaches that file and it has no row. A wider entry: run `git grep -n -E -e "three cap|two descriptions|cap phrases|step-4|_STEP4_PHRASE|caps at|driver paragraph" -- devscene-flow-host docs/development.md docs/flow-graph-walker.md`, and make a file a site when a printed line names a phrase of step 4 or cites a driver paragraph of either core. Give the comment update to a task in the `devscene-flow-host` layer.
- `task_13_plan.md`, `task_15_plan.md`: `plugin/docs/AUTONOMOUS_FLOW.md` still cites the orchestration core's phase headings as the source for what the run driver does in each phase. Once the driver paragraphs go, those headings no longer state it. Point the citations at `docs/flow-graph-walker.md`.
- `task_16_plan.md`: the `Bg`, `C2g` and `G` bullets of Override G cite the core for the script-driven path. The task cuts "every sentence opening `On the opt-in script-driven path`"; say that the citation at the end of each goes with its sentence.

## Nice to Have
- `task_8_plan.md`: the first blockquote of `plan_orchestration_instructions.md` is kept because `.claude/context/plugin.md` says the file opens on one. Name the reader it protects: an orchestrator that would bind this file as a core.
