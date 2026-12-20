# Review plan meta-review — iteration 1

## Must Fix
1. **The withdrawn Finding 3 still has a detail file** — refers to "Correspondence". Offending file: `harness-runs/code_reviews/feat_user_review_fix_plan_driver_code_review/finding_3.md`.
   The index no longer lists Finding 3, in the readiness list or under a severity section, which is right. Its detail file is still in the findings folder, holding a withdrawal note that says "this file is to be deleted". The folder therefore holds four finding files against three readiness entries and three pointers. Every `finding_<N>.md` must map to exactly one readiness entry and one pointer, whatever it says.
   **Class:** Broken contract
   **Failure:** If the orchestrator commits the review as it stands, "`finding_3.md`" included, then the branch carries a finding file that no readiness entry and no index pointer resolves to.
   **Fix:** Delete `finding_3.md` from the findings folder. If the review's author has no tool that deletes a file, its return must say so, so that the orchestrator deletes it. Change nothing in the index: its three entries, its three pointers and the `## Context` sentence about the twelve constants are correct, and Findings 1, 2 and 4 keep their numbers.
