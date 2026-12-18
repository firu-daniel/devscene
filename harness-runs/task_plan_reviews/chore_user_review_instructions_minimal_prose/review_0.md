# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Story index (`chore_user_review_instructions_minimal_prose_story_plan.md`) → `## Scope register`, with Tasks 2, 4, 8, 10, 12 and 13 — derivation entry D2 misses six copies of sentences the tasks cut**
   D1, D2, D3 and D4 were each re-run; every path they print has a row. D2 only carries phrases from the cuts of Tasks 2, 3 and 4, and not all of those. The cuts below have a verbatim or near-verbatim copy in another plugin file. No Work bullet changes that copy, and no row or kept-text table says why it stays. Tasks 8, 10, 12 and 13 do not even tell the implementer to look for copies.
   - `plugin/instructions/code_review_fixes_instructions.md` → `## Phase 1` item 1, "The index carries the Context paragraph + …". Task 4 cuts this list in `user_review_fixes_instructions.md` only, though both files are its targets.
   - `plugin/instructions/task_plan_writing_instructions_autonomous.md` → ``### `<terminal_handoff>` — no approval gate``, "gives it (including its `none` form; `<N>` is your own count …". Task 2 rewrites this clause in seven files and leaves this one in the old wording. Its exact search string, with "which is a normal outcome", does not match here.
   - `plugin/instructions/plan_orchestration_instructions_core.md` → `## Resolved values`, `<scripts_dir>` row, "The QA helper scripts Phase E invokes by path … are **not** under it". Task 10 cuts the copy in `user_review_fixes_instructions_core.md` because Phase E says it at the point of use. Phase E is in this very file, so the same reason applies here. Task 2's kept-text table contradicts Task 10: it keeps the row in both cores for "a QA helper under the repository".
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `<app_root>` row, "Take any other package script the flow needs from its own `commands.*` key …". Task 13 cuts the copy in `user_review_fixes_instructions_autonomous.md`. Setup step 3 of both cores states the rule.
   - `plugin/instructions/plan_orchestration_instructions_core.md` → `## What you must NOT do`, the routing bullet ("routing is an index-only operation. (You still pass …"). Task 12 trims the copy in `user_review_fixes_instructions_core.md`.
   - `plugin/instructions/task_plan_writing_instructions_autonomous.md` → the manual bullet of the reroute, "exactly as a supervised flow does (unchanged)". Task 8 cuts the comparison in the fix-plan fork, and Task 13's rewrite drops it in the fixes fork.
   **Raised against:** "**Derivation entry D2 — copies of the shared text this branch changes (command).**"
   **Must hold:** Every copy of a sentence any task cuts or rewords is reached by a derivation entry, has a register row, and is either changed the same way by the task that makes the cut or kept with a named reader; no task's kept-text table keeps what another task cuts.
   **Class:** Wrong build
   **Failure:** If the implementer does Task 10's "Cut the sentence on the QA helper scripts" (and the five other cuts above) as written, then the same sentence stays in the other file that carries it, and the task prompt's done condition "Every shared block this branch changes reads the same in every file that carries a copy" is not met.
   **Fix:** In the story index, widen D2 by adding these patterns to its command: `-e 'The index carries the Context paragraph' -e 'is your own count of the blocks' -e 'are **not** under it — they are plugin assets' -e 'Take any other package script' -e 'routing is an index-only operation' -e 'exactly as a supervised flow does'`. Then check every other cut in Tasks 5 to 14 the same way and add a pattern for each one that has a copy. The added patterns were run over D2's own path list and reach the six sites above, and also `plugin/instructions/qa_test_instructions.md` (its `<scripts_dir>` row); give that file a row, `change` or `no-change` with a named reader. Then add the edits to the tasks that make the cuts, and correct rows 8, 11, 12 and 15:
     - `task_4_plan.md`: apply the Phase 1 item 1 cut to `code_review_fixes_instructions.md` too.
     - `task_2_plan.md`: add `task_plan_writing_instructions_autonomous.md` to the disclosure-clause edit and to `### Targets`, keeping its definition of `<N>`.
     - `task_10_plan.md` and `task_2_plan.md`: settle the `<scripts_dir>` sentence one way for both cores, and make Task 2's kept-text row say the same.
     - `task_13_plan.md`, `task_12_plan.md`, `task_8_plan.md`: add the matching file to `### Targets` and make the same edit there, or name the reader who needs the sentence in that file alone.

## Should Fix
1. **Story index → `## Scope register`, with Tasks 13, 14 and 15 — documents that describe changed text and have no row**
   - `cli/templates/state-dir/ui_test_plans/README.md` says `user_review_fixes_instructions_core.md` → `### QA.0 …` "states why" an augment is not re-graded. Task 11 moves that reason to `docs/instruction-files.md`, so the sentence becomes false. The file is in the `cli` layer, so the edit needs its own `cli` task.
   - `docs/instruction-files.md` → `### Sanctioned cross-fork anchors`, class (ii), describes the sentences in which the four autonomous forks tell each other which fork owns which ledger range. Task 3 cuts those sentences from all the forks that carry them. Task 15 should say what is left of the class, and square it with the same section's "Do not delete the pointer."
   - `docs/typecheck-key-decision.md` says `user_review_fixes_instructions_autonomous.md` carries the type-check instruction by key name in its `<app_root>` row. Task 13 removes it. Give the file a `no-change` row if it is a dated record, or a `**Changed …**` line.

   Add to D3: `-e 'states why. The tester agent' -e 'which fork owns which commit point or ledger range' -e 'carries the same instruction by key name'`.

2. **`task_2_plan.md`, `task_3_plan.md`, `task_4_plan.md`** — each says "if you find one that does, return a `blocker` naming it" about a test that pins a cut phrase. The task prompt settles that case: the test changes with the cut, in this branch. The search in this review found no such pin, so the sentence should not fire; say what the prompt says instead of stopping the run.

## Nice to Have
1. **`task_12_plan.md`** — the implementer entry of `## Stop conditions` has a near copy in `plan_orchestration_instructions_core.md` (the "**One exclusion:**" entry) with the same repetition. Say in one line whether it is left out because the wording differs.
