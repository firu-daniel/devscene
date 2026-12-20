# Review plan meta-review — iteration 3

## Must Fix
1. **The withdrawn Finding 3 still has a detail file** — refers to "Correspondence". Offending file: `harness-runs/code_reviews/feat_user_review_fix_plan_driver_code_review/finding_3.md`.
   Iterations 1 and 2 raised this, and it is still open. The index lists Findings 1, 2 and 4 in its readiness list and under its severity sections, which is right. The findings folder still holds four files. The fourth, `finding_3.md`, is a withdrawal note saying "this file is to be deleted". Every `finding_<N>.md` must map to exactly one readiness entry and one pointer, whatever it says.
   **Class:** Broken contract
   **Failure:** If the orchestrator commits the review as it stands, "`finding_3.md`" included, then the branch carries a finding file that no readiness entry and no index pointer resolves to.
   **Fix:** Delete the one file `harness-runs/code_reviews/feat_user_review_fix_plan_driver_code_review/finding_3.md`. Two rounds sent back to the review's author have not removed it, and rewriting its text does not resolve this. If the author has no tool that deletes a file, its return must say so, so that the orchestrator deletes the file. Change nothing in the index or in `finding_1.md`, `finding_2.md` and `finding_4.md`, and keep their numbers.
