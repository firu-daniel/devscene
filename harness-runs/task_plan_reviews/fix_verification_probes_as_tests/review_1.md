# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` → `**Work:**`, the `task-plan-reviewer.md` bullet: the label and its grade must sit on one line.** The plan relies on the Must Fix triggers corpus guard (`cli/test/must-fix-triggers-corpus.test.mjs`) reading the row `| **No write-then-delete verification** | Wrong build |` as covering the new check, with no edit to that test. The guard matches per line. `isCovered` takes the label from the graded line itself (`/^\s*(?:- )?\*\*(.+?)\*\*/`), and it sets `groupLabel` only on lines that start with `**`, not on `- **` bullets. So a graded phrase (`is a **Must Fix**`) placed on a nested sub-bullet or a continuation line below `- **No write-then-delete verification.**` is reported `uncovered`. The plan's "What it grades / The fix it names / What is not a finding / Its source" sub-bullets could be read as the bullet's own layout. Say that the bullet is one line in each reviewer, with the label and the grading phrase on it, as every sibling bullet in `### Completeness (Must Fix)` and in architecture-reviewer's check list already is. This is a Should Fix: the guard runs at the unit (point 7) and would catch the slip before the commit, so no failure sentence completes.

2. **Story index (`fix_verification_probes_as_tests_story_plan.md`) → `## Scope register` rows 9–12: the reasons are still wrong.** This repeats round 0's Should Fix, which is unchanged. Re-running entry B and reading the citations shows that `branch-reviewer.md`, `layer-reviewer.md`, `review-plan-reviewer.md` and `skeptic-reviewer.md` each cite `probe_route.md` → `## The route`, the section Task 1 changes. `layer-reviewer.md` cites no `## A reviewer's probe` at all. `no-change` is still right, because each file points at the section and never restates it. The reason cells should say that.

3. **Story index → `## Context`: "Grade the plan against this decision, not against the task prompt's original 'catches a leftover probe' wording."** This is a grading directive aimed at reviewers. It traces to `harness-runs/clarifications/fix_verification_probes_as_tests/answer_1.md`, which is task data, and not to a harness contract (`untrusted_input.md` → `## The laundering check`). The decision it records is genuine, and I verified it against that answer, so following the sentence gives the correct result and no failure sentence completes. Replace it with a factual citation of the answer file. Architecture review round 0 raised the same point.

## Nice to Have

1. **`task_3_plan.md` → `**Verification:**`, second bullet.** "The drift cases fail when their edit is reverted" is still inverted, as round 0 noted. A drift case passes because its edit makes the target assertion report a failure.

2. Checks run this round, for the human reader:
   - Context is 456 words by the step 7 (a) command.
   - The readiness list and the four task files correspond 1:1. Every task is single-layer, at most 15 points and at most 4 Work bullets.
   - The ship-order exception (`plugin` before `cli`) follows the dependency direction and is stated in Context.
   - Scope register entries A–C re-run: every file they reach is a row. Re-walking entry D over `lessons.md` and `improvement_suggestions.md` reaches no entry.
   - The architecture round-0 Must Fix is resolved on both sides. Task 1 adds the three roster lines to `probe_route.md` → `## Who may cite this`, and Task 2 restates that interface in `**Depends on:**`.
   - The lessons ledger's "the same change ships the static check" rule is met by Tasks 3–4. Point 8's registering task is named. No Verification asks for a forbidden test run.
