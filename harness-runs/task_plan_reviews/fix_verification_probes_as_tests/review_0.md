# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **Story index (`fix_verification_probes_as_tests_story_plan.md`) — `## Scope register` rows 9–12 give a wrong reason for `no-change`.** Disposition (iii): the sites are rows, but the reasons do not match the tree. Re-running derivation entry B and following the citations shows:
   - Row 10, `plugin/agents/layer-reviewer.md`, says "Same as row 9", which means it cites `## A reviewer's probe`. It does not. It cites `probe_route.md` → `## The route` and `## A confirmation you did not execute`.
   - Rows 9, 11 and 12 (`branch-reviewer.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md`) say only that each cites `## A reviewer's probe`. Each also cites `## The route`, which is the section Task 1 changes.

   `no-change` is still the right disposition: these files point at the section and never restate it, as row 7 already argues for `layer-implementer.md`. Only the stated reason is wrong. Rewrite the four reason cells to say that each file cites `## The route` by pointer, so it inherits Task 1's sentence without an edit. No failure sentence can be completed, because no task's work changes, so this is a Should Fix.

## Nice to Have

1. **`task_3_plan.md` → `**Verification:**`, the second bullet.** "The drift cases fail when their edit is reverted" has the logic backwards. A drift case passes when its in-memory edit makes the assertion under test report a failure. Without the edit, that assertion would find nothing to report, and the drift case would fail. Suggested wording: "each drift case passes only because its edit makes the corresponding assertion report a failure. Check this by reading the cases."
