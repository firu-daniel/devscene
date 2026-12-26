# Review plan meta-review — iteration 0

## Must Fix

1. **Finding 1 rests its grade and its docs-only fix on a false claim, so the fix would document a regression instead of repairing it** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_review_round_planning_on_graphs_skeptic_review/finding_1.md`; the index `harness-runs/skeptic_reviews/feat_terminal_review_round_planning_on_graphs_skeptic_review.md` changes with it.

   The finding says: "This is a Should Fix and not a Must Fix: the behaviour matches what a typed round did before, and what is wrong is the description." From that it concludes "Change no code."

   The claim is wrong for the improvement observations and the run reports record:

   - Before this branch, the typed command stopped on both. `git show origin/dev:plugin/commands/branch-start-user-review-fix-autonomous.md` → step 5, **Tree-state precondition.**: "Halt if any **tracked** file is modified — i.e. any `git status --short` line **not** beginning with `??`". Its one exception is `<state_dir>/run_summaries/<branch>.md`, which is neither file.
   - This branch replaced that step with the setup row, whose `_check_tree` (`devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`, "committed_by_the_drive") leaves both files out.

   The task prompt requires that a change of the user's "is neither discarded nor committed, in the files these steps write, the lessons ledger included, as in any other file". The documentation may list only "the cases in which the run cannot tell the user's change from its own". For the observations file the run can tell: `Observations.users_edit` exists for that (`devscene-flow-host/src/devscene_flow_host/host/observations.py`), and the finding itself says `hand_over` never asks it. The finding's own probe shows the user's line in `HEAD` with no question asked. That is a stated requirement not met, which `finding_grades.md` classes as **Wrong behaviour**.

   Confirmed by reading the old command, the task prompt and the current code. I ran no probe; the committed edit is the review's own probe result.

   **Class:** Wrong build
   **Failure:** If the implementer follows "edit `docs/cli.md` only … Change no code", then a typed round still commits the user's uncommitted edit of `<stateDir>/improvement_observations/<branch>.md` without a question, which the task prompt forbids and the command on `origin/dev` prevented.
   **Fix:** The review's author changes both files.

   - In `finding_1.md`:
     - Remove the "matches what a typed round did before" paragraph and state the regression, citing the old step 5.
     - Add, directly after the site anchor, `**Class:** Wrong behaviour` and a `**Failure:**` line for the committed observations edit.
     - Add `_check_tree` and its caller as sites.
     - Replace the docs-only fix with a code fix for a user-review round typed in a terminal: the check of uncommitted changes also names the observations file when `users_edit()` says the edit is the user's. State what happens to an edit made after that check and before `R5o`, where `hand_over` and the session's commit take the file. A headless run keeps its behaviour, and no graph file changes.
     - Name the test to add, in `devscene-flow-host/tests/test_terminal_round_users_changes.py`: a tracked observations file with a user's line is asked about and not committed.
     - For the run reports record and the flow-progress ledger, say for each whether the run can tell the user's edit from its own. Fix the ones it can, and keep a `docs/cli.md` item only for the ones it cannot.
     - Keep the site A correction. Reword sites B and C to match the behaviour after the code fix.
   - In the index:
     - Move the pointer from `## Should Fix` to `## Must Fix`, and drop the `## Should Fix` heading if nothing is left under it.
     - Retitle the finding and its readiness entry after the behaviour, and add the flow host to the tag: `_(layer: devscene-flow-host, general)_`.
     - Correct "a Should Fix in the operator documentation. No fault was proven in the code."

## Should Fix

1. **The index gives no clean-pass rationale for two touched layers** — refers to "Structure", the Context of the index.
   The diff touches `cli` (templates, `outerLoopScripts.ts` and four corpus suites) and `devscene-run-report` (`render/review_round.py`). The Conclusion names no check drawn from `.claude/context/cli.md` or `.claude/context/devscene-run-report.md`. No missed defect was found there, so this is not a Must Fix.
   **Fix:** Add one sentence per layer to the index's Context, naming what was checked and that it was clean. Name only checks that were really made.

## Nice to Have

1. **The new site A sentence says "on its own"** — refers to review finding #1, `finding_1.md`, fix step 1.
   `_commit_rescreened` commits every changed tracked input in one call, so an edited task prompt and an edited review file land together in one commit.
   **Fix:** Reword the replacement, for example: "Files that are already committed are then committed again at once, apart from the plan."
