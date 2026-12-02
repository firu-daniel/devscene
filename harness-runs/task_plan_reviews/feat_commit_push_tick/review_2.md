# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **Scope register (`feat_commit_push_tick_story_plan.md` → `## Scope register`): disposition (ii). No derivation entry reaches these sites.** This round's change to Task 3's target set re-ran the duty in full. C1–C5 re-run verbatim from the checkout root, and every file they list is a row, so the closure invariant holds for C1–C5. Round 1's Should Fix 1 still stands against the unchanged register. Round 1's wider probe, re-run now, lists these sites with no row:
   - `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/instructions/user_review_fixes_instructions_core.md` say "prints 5 lines (incl. `pushed:`)". Task 1 adds `ledger_flipped:` to that output.
   - `docs/remote-execution.md`, in its "Workflow edits are supervised-only" bullets, and `docs/github-run-control.md` step 9 ("workflow edits are supervised-only, refused by `push-branch.sh` in every unattended run"). Under this branch, the planning driver's push node parks before the refusal. The `github-run-control.md` sentence stays true, because the guard is unchanged, so it is likely a `no-change` row. Round 1 did not list it.
   - `.claude/context/graphscene.md` ("checks 1, 2, 3, 8 and 9"). This is a conventions document: `no-change`, plus a `stale-rule` entry in `corpus_staleness`.
   - `docs/github-issue-trigger.md` and `docs/work-report-research/reviews/user-review-fix-plan-writer.md`: `no-change` candidates.

   Corrected derivation entry, strictly wider than C1–C5. Add C6: `git grep -lE 'prints 5 lines|commits to send|checks 1, 2, 3, 8 and 9|supervised-only' -- '*.md' ':!docs/run-phases-graph-research/**' ':!harness-runs/**' ':!examples/**'`. Every file it lists becomes a row.

## Incidental findings (not gating)
1. Round 1's Should Fix 2 (`task_12_plan.md`: the existing `flip_p3` planted cases in `test_core_agreement.py`) and Should Fix 3 (`task_11_plan.md`: the `CALL_FAILURE_PROBLEM` label on the new parks) were not acted on, which is correct for Should Fix items. They are outside this round's changed text and were not re-checked.
