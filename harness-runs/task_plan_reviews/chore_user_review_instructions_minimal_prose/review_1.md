# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_13_plan.md` — the `<escalate>` row of the fixes fork keeps pointing at a closed list that the same task deletes**
   `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Mode contract — bindings`, `<escalate>` row, ends: "Stated in full in … below, together with the closed list of the sites it covers — and the one halt it never covers." Task 13 replaces the two paragraphs that hold that closed list with five rules, one of which is "every other point where the core, or a section it cites, names it, and nothing else". Its **Tables.** bullet edits or names the `<repo_root>`, `<app_root>`, `<per_unit_review>` and `<reentry_command>` rows, and says nothing about the `<escalate>` row. `git grep -n -F 'closed list' -- plugin` prints two lines, both in this fork: this row and the paragraph the task deletes.
   **Raised against:** "Replace the first two paragraphs with these rules:"
   **Must hold:** After Task 13, no row of the fork's binding table describes content that the reroute subsection no longer carries.
   **Class:** Broken contract
   **Failure:** If the implementer does Task 13's "Replace the first two paragraphs with these rules", then the fork's `<escalate>` row sends the unattended orchestrator to a "closed list of the sites it covers" that is not in the subsection it names.
   **Fix:** In `task_13_plan.md`, **Tables.** bullet, add an edit for the `<escalate>` row: end it after ``### `<escalate>` / `<ask>` — the park-and-yield clarification reroute`` below`, cutting `, together with the closed list of the sites it covers — and the one halt it never covers`. Add `closed list of the sites it covers` to the task's first `git grep` in **Verification:**.

2. **`task_7_plan.md`, `task_8_plan.md` and `task_13_plan.md` — binding rows marked "change nothing" with no reader named**
   The task prompt requires every section a task marks as not to be edited to be listed with the reader who would reach the wrong answer without each sentence it keeps. These rows are marked and are in no kept-text table:
   - Task 7: `<existing_artifact_decision>` in `user_review_fix_plan_writing_instructions.md`.
   - Task 8: `<escalate>` and `<ask>` in `user_review_fix_plan_writing_instructions_autonomous.md`. The `<escalate>` row does not pass the bar as it stands. Its last two sentences, "It also covers this fork's own `MAX_TOTAL_DISPATCHES` cap hit …" and "It does **not** reach a `STOP`-file halt.", repeat what Task 8 keeps in the subsection the row points to: ``**Neither binding reaches a `STOP`-file halt.** The `MAX_TOTAL_DISPATCHES` cap hit does go through `<escalate>`.``
   - Task 13: `<reentry_command>` in `user_review_fixes_instructions_autonomous.md`. (`<per_unit_review>`, marked in the same sentence, does have a table entry.)
   **Raised against:** "`<escalate>` and `<ask>`: change nothing."
   **Must hold:** Every passage a task marks as not to be edited is either cut to the bar or listed in that task's kept-text table with a named reader for each sentence kept, and no rule is kept twice in one file.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 8's "`<escalate>` and `<ask>`: change nothing", then the fork keeps the cap and STOP sentences in the row as well as in the subsection, and the task prompt's done condition "names, for every sentence it keeps … in a section a task marks as not to be edited, the reader who would reach the wrong answer without it" is not met.
   **Fix:**
     - `task_8_plan.md`: replace "change nothing" for `<escalate>` with an edit that cuts its last two sentences, and add a table row naming the reader of what is left of `<escalate>` and `<ask>` (for example, an unattended orchestrator that meets the binding in the core and does not know to park or which subsection to read).
     - `task_7_plan.md`: add a table row for `<existing_artifact_decision>` with the reader who needs the question and the mapping of each answer to a core step, or cut what nobody needs.
     - `task_13_plan.md`: add a table row for `<reentry_command>`. Read its second clause ("also the command the core's `## Setup (once per session)` step 2 calls "the calling command"") against the bar: Task 10 rewrites that step's notes.

## Should Fix
1. **`task_15_plan.md` and the story index → `## Scope register` — two documents still describe text this branch cuts** (one finding, disposition (ii); no derivation entry reaches these two sites for this reason)
   - `docs/instruction-files.md` → `### Sanctioned cross-fork anchors`, class (ii), lists "The sentences in which the four autonomous forks tell each other which fork owns which commit point or ledger range." Task 3 cuts the ledger-range sentences from the openings of the ledger overrides, and Task 9 cuts `**One owner.**`. The section also says "Do not delete the pointer." Task 15 edits class (i) only. It should say what is left of class (ii).
   - `docs/typecheck-key-decision.md` (§2, and two later mentions) says `user_review_fixes_instructions_autonomous.md` carries the type-check instruction by key name in its `<app_root>` row. Task 13 removes it. Give the file a `no-change` row if it is a dated record, or a `**Changed …**` line.

   Wider D3: add `-e 'which fork owns which commit point or ledger range' -e 'carries the same instruction by key name'` to its command.
2. **`task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md`** — each says of a test that pins a cut phrase: "if you find one that does, return a `blocker` naming it." The task prompt settles that case: the test changes with the cut, in this branch. The test files searched in this review showed no such pin, so the sentence should not fire. Say what the prompt says instead.
3. **`task_9_plan.md`** — the cut paragraph after Override 3's staging list holds "Files under `<state_dir>/user_review_fix_plan_point_reviews/` are never committed." `task_plan_writing_instructions_autonomous.md` → `## Override 4` has a near copy, "`<state_dir>/*_point_reviews/` files are never committed." The table explains why that file's staging list stays, but not why this sentence does.

## Nice to Have
1. **`task_3_plan.md`** — the two commands' step lists still call Override A "the residual worktree-relative reads" after its reads are cut. One line saying whether that label stays would save the implementer the question.
