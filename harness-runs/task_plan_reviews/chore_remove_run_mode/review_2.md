# Task plan review — round 2

verdict: FAIL
review_mode: converging

Round-1 Must Fix 1 (`task_18_plan.md`) is resolved: both **Depends on:** bullets and the `### Item 3a` note now agree with Tasks 1, 13 and 19, and the quoted clause "reads nothing from the ledger but its run-mode block" is real, at `docs/flow-graph-walker.md:74`. In round-1 Must Fix 2 (`task_5_plan.md`), the `<terminal_handoff>` summary variant, the step-5 count and the new **Depends on:** entries are resolved, and the unrequested `## Override 3` restatement is sound. The same section and the next override still enumerate the run-mode terminal state, though. That is the item below.

## Must Fix
1. **The autonomous fork's two convergence-condition enumerations keep the run-mode "recorded skipped ids" state and never gain the seeded `P2`** — `task_5_plan.md`
   Task 5 now replaces the run-mode variant with the seeded-`P2` variant in the `<terminal_handoff>` *summary* bullet (`task_plan_writing_instructions_autonomous.md:54`). It also renames `## Override 3`'s **Run-mode skip** paragraph. The fork enumerates the same UI-test terminal states in two more places, and no Work bullet in Task 5, or in any other task, touches them:
   - `### <terminal_handoff> — no approval gate`, its first bullet (line 53), the bullet directly before the one this round edited: "**or** never ran, because `qa` is among the recorded skipped ids (an authored exclusion rather than a writer's finding — equally not an error)".
   - `## Override 4` → **Trigger (when it fires).** (line 124): "**or** never ran, because `qa` is among the recorded skipped ids — an authored exclusion rather than a writer's finding, equally not an error". Its opening sentence says it fires at "the same single point Override 3 fires at", and this round rewrote Override 3.

   Both lines will print under Task 5's own first Verification grep (`skipped ids`) without naming the `## Run mode` heading, so the task cannot pass as written. If the implementer only deletes the clause, the fork's convergence condition omits the seeded-`P2` state that Task 4 adds to the core and that the edited summary bullet now reports. A resumed run whose ledger held `P2` `[-]` would then reach a summary variant for a state the convergence condition says cannot converge.
   **Raised against:** "or never ran, because `qa` is among the recorded skipped ids (an authored exclusion rather than a writer's finding — equally not an error)"
   **Must hold:** After Task 5, every place in `task_plan_writing_instructions_autonomous.md` that enumerates the UI-test-plan loop's terminal states names the same four states as the core's `## Convergence` after Task 4. That covers `<terminal_handoff>`'s convergence-condition bullet and `## Override 4`'s **Trigger (when it fires).** The four states are `PASS`, `no_ui`, `phases.qa` `false`, and the ledger already holding `P2` `[-]`. None of these places names a recorded skipped id or an authored exclusion.
   **Class:** Wrong build
   **Failure:** If the Task 5 implementer applies the Work list as written, then `task_plan_writing_instructions_autonomous.md` lines 53 and 124 still define planning convergence by "`qa` is among the recorded skipped ids". The task prompt removes that mechanism, and those lines omit the seeded-`P2` state. Task 5's own `skipped ids` Verification grep then fails, or the implementer rewrites the two conditions with no plan text to go on.
   **Fix:** In `task_5_plan.md` → **Autonomous fork, the rest**, add a bullet that edits both enumerations:
   - In `<terminal_handoff>`'s first bullet, "**or** never ran, because `qa` is among the recorded skipped ids (an authored exclusion rather than a writer's finding — equally not an error)" becomes the seeded state: never ran because the ledger already held `P2` `[-]` (the walker's `ui_test seeded-skipped`), a mark recorded before the walk reached the loop rather than a writer's finding, and equally not an error.
   - Make the same change in `## Override 4` → **Trigger (when it fires).**
   - Add a Verification bullet: `git grep -n -F 'recorded skipped ids' -- plugin/instructions/task_plan_writing_instructions_autonomous.md` prints nothing.

## Incidental findings (not gating)
- `task_5_plan.md` → **Semi-autonomous fork**: it deletes the run-mode UI-test variant from hand-off step 2 (`task_plan_writing_instructions_semi_autonomous.md:39`). That step also says "Report exactly one of the four, and keep the fourth distinct from the second". This fork keeps no ledger (line 30), so the seeded `P2` cannot reach it, and three variants remain. No Work bullet corrects that count, and none removes the sentence "Name **the run mode you re-read at the gates** as well …" in the same step. The first Verification grep would catch the second but not the first.
