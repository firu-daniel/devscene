# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 5 misses the nine command files that carry the refused-call sentence** — `task_5_plan.md`, and register rows 35–41, 44 and 45 of `chore_planning_instructions_minimal_prose_story_plan.md`.
   Task 5 rewords the refused-call sentence in the `<test_cmd>` / `<typecheck_cmd>` rows. Nine commands carry the same sentence in their first numbered steps (*"the key holds a raw command line rather than the wrapper invocation, so run `bash <scripts_dir>/<name>.sh`, whose body is the line `init` inlined into it and not necessarily the configured string"*): `branch-implement-plan.md`, `branch-implement-plan-semi-autonomous.md`, `branch-implement-review.md`, `branch-implement-user-review.md`, `branch-implement-user-review-semi-autonomous.md`, `branch-qa-test.md`, `branch-start-user-review-fix-plan.md`, `branch-start-plan-autonomous.md` and `branch-start-user-review-fix-autonomous.md`. None is a Task 5 target. The register reaches all nine through its `not necessarily the configured string` pattern, but their rows say Task 3 (and 7) edits other sentences only. Task 5's own closing search covers all of `plugin`, so it prints these nine files.
   **Raised against:** "`<test_cmd>` / `<typecheck_cmd>` rows, and the same text in FC's autonomous fork's `<app_root>` row"
   **Must hold:** every file that carries the refused-call sentence is a target of the task that rewords it, its register row says so, and that task's closing search can pass once the listed edits are made.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 5's "Apply the edits below and no other" over its listed targets, then nine command files keep the old refused-call sentence, and Task 5's closing `git grep … -e 'not necessarily the configured string' … -- plugin` prints them instead of "only `mode_contract.md`".
   **Fix:** In `task_5_plan.md`, add the nine commands to `### Targets` and to the refused-call Work item, with the wording for the in-sentence form (the two autonomous commands say "so the run uses … and the fork reports"). In the story index, add Task 5 to register rows 35–41, 44 and 45 and correct their "`<repo_root>` sentence only" and "shared sentences only" reasons.

2. **Tasks 8 to 16 cut shared blocks without naming the other files that carry them** — `task_8_plan.md`, `task_9_plan.md`, `task_10_plan.md`, `task_13_plan.md`, `task_14_plan.md`, `task_15_plan.md`, `task_16_plan.md`, and the `## Scope register` of `chore_planning_instructions_minimal_prose_story_plan.md`.
   The prompt says the plan finds every copy before it lists a cut, and each copy is a target of the task that makes the cut. These tasks leave that search to the implementer. Copies found in this checkout that no task edits:
   - `user_review_fixes_instructions_core.md`:
     - `### D.2 Done summary`: *"This is a hand-off line, never a gate: …"* in two bullets, the **Branch delivery** account of which script moves which ref, and *"The three exclusion arms are **not** interchangeable"* (Task 15).
     - `## Phase QA`: **The two skips have different provenances and are reported differently.** (Task 14 merges the orchestration core's).
     - `## Stop conditions`: the STOP entry, word for word the one Tasks 9 and 15 shorten.
     - `## What you must NOT do`: the *"Do NOT execute this file without a fork's binding table"* bullet (Tasks 9 and 15).
     - `## Phase A`: *"Nothing of the loop is restated here."* (Task 13).
   - `user_review_fix_plan_writing_instructions_core.md` → `## Context discipline`: the same binding-table bullet.
   - `unit_loop_core.md` → `## Layer routing table`: **The table is generic because the layer set is adopter-configured** (Task 8 replaces the supervised loop's).
   - `user_review_fixes_instructions_autonomous.md`: *"It is the command the core's STOP messages name"* in the `<reentry_command>` row, and in its Override D **Why a commit is needed here.** and **Interaction with the hard boundary.** (Task 16).
   - `user_review_fixes_instructions_semi_autonomous.md`: *"deliberately leaves commits unpushed"* in the `<commit_call>` row (Task 10).
   The register's shared-sentence command searches for none of these phrases, and rows 11, 12, 13, 15 and 18 assign these files to Tasks 3 to 7 only.
   **Raised against:** "Another plugin copy gets the same edit here, recorded under **Deviations from plan:**."
   **Must hold:** every file carrying a copy of a block that a task cuts or rewords is a target of that task, and the register's derivation command reaches it through that block's own phrase.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 15 over its listed targets, then `plan_orchestration_instructions_core.md` loses the Branch delivery explanation and the hand-off sentences while `user_review_fixes_instructions_core.md` → `### D.2 Done summary` keeps them, so a shared block no longer reads the same in every file that carries it.
   **Fix:** In each task named above, add the files listed as targets for the named block alone. Re-run the search for every other phrase Tasks 8 to 17 cut and add what it finds. Where a similar paragraph is specific to its own flow and not a copy, say so in the task. Then widen the register's shared-sentence command with at least these patterns: `-e 'This is a hand-off line, never a gate' -e 'no shipped script ever fast-forwards the local' -e 'arms are **not** interchangeable' -e 'The two skips have different provenances' -e 'because a STOP file is a user-initiated stop' -e "Do NOT execute this file without a fork's binding table" -e 'Nothing of the loop is restated here' -e 'The table is generic because' -e "It is the command the core's STOP messages name" -e 'Why a commit is needed here' -e 'Interaction with the hard boundary' -e 'deliberately leaves commits unpushed'`. Update the rows' owning tasks to match.

3. **Task 6's closing search cannot come back empty** — `task_6_plan.md`.
   The search covers all of `plugin`, and `plugin/docs/AUTONOMOUS_FLOW.md` carries *"both read orders converge on the same pair"* in its paragraph on the four instruction families. Task 6 neither targets that file nor mentions it. Register row 34 gives it to Task 4 for the lead-in alone.
   **Raised against:** "`git grep -n -F -e 'both read orders converge' -e '**Values only.**' -e '**Ownership.** This fork' -e 'writes no sandbox block' -- plugin` prints nothing."
   **Must hold:** Task 6's verification passes once its listed edits are made, and the sentence in `AUTONOMOUS_FLOW.md` is either edited by a named task or left out of the search with a reason.
   **Class:** Wrong build
   **Failure:** If the implementer runs Task 6's closing `git grep` after making every listed edit, then it still prints `plugin/docs/AUTONOMOUS_FLOW.md`, and the task cannot meet its own verification.
   **Fix:** In `task_6_plan.md`, either add `plugin/docs/AUTONOMOUS_FLOW.md` as a target with the exact cut, or limit the search to `plugin/instructions` and name the reader who needs the sentence in `AUTONOMOUS_FLOW.md`. Correct register row 34 to match.

4. **The two Setup path tables are frozen whole with no reader named** — `task_5_plan.md` and `task_9_plan.md`.
   Both tasks list the tables as byte-identical, but only the path cells are literals another component reads (`devscene-flow-host/tests/core_agreement.py` compares the backticked paths). The rest is prose, such as *"the planning graph's `skipped` gate on `business_parity_review`, which `## The walker` applies"* in the planning core and *"mirroring `review_plan_point_reviews/`"* in the orchestration core. Task 13 freezes only the path column and gives no edit or reader for the Notes column. The prompt requires a named reader for every sentence kept in a section a task marks as not to be edited, and `harness-runs/lessons.md` repeats it: *"A plan that keeps a sentence under the minimal-prose bar names the reader who would reach the wrong answer without it; "shared", "pinned" or "never edit" is not a reason."*
   **Raised against:** "OC's `2. **Establish file paths.**` and PC's `2. **Paths.**` tables."
   **Must hold:** only the path cells and the row keys that other files read are frozen. Every prose sentence in the two tables is either cut by a named task or listed with the reader who needs it.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 9's "Literals that stay byte-identical" list, then the planning core's table keeps "the planning graph's `skipped` gate on `ui_writer`, which `## The walker` applies" with no reader named, which the prompt's last Done-when item forbids.
   **Fix:** In `task_5_plan.md` and `task_9_plan.md`, freeze the placeholder and path cells only. In `task_9_plan.md` for the planning core and `task_13_plan.md` for the orchestration core, list the cuts to the remaining prose and a reader for each sentence kept.

## Should Fix
- `task_13_plan.md`, `task_15_plan.md`: `plugin/docs/AUTONOMOUS_FLOW.md` cites the orchestration core's phase headings as the source for what the run driver does in each phase (its planning-loop routing row and its Run gates row). Once the driver paragraphs are cut, the headings resolve but no longer state that. Repoint the two citations to `docs/flow-graph-walker.md`.
- `task_15_plan.md`: comments in `devscene-flow-host/tests/test_run_gates_drive.py` quote Phase G's "driver paragraph", which this task cuts. Give the comment update to a task in that layer.

## Nice to Have
- `task_8_plan.md`: the first blockquote of `plan_orchestration_instructions.md` is kept because `.claude/context/plugin.md` says the file opens on one. Name the reader it protects instead: an orchestrator that would bind this file as a core.
