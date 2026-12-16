# Review plan meta-review — iteration 0

## Should Fix
1. **The index has no clean-pass rationale for the ledger's park-on-failed-commit lesson** — refers to "Structure". The file to change is the index, `harness-runs/code_reviews/feat_run_reports_row_commit_code_review.md`.
   The diff adds a commit point, `run_engine` → `_committing_reports` → `commit_row_reports`, whose refusal is narrated and never parks. That is the category of `harness-runs/lessons.md` → `## Unattended control loops`, *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"*. The story index settles it: *"The *Done when* clause holds over the ledger's park-on-failed-commit rule, which covers flow commit points rather than this record."* The review does check the behaviour: Context → *"A refused row commit is narrated, and the drive carries on"*. But it never names the lesson, and it never says why the lesson does not bind here. No defect is missed, so no failure sentence can be completed. This is therefore a Should Fix, not a Must Fix.
   **Fix:** in the index's Context → **Leads and corpus.** bullet, add one sentence. It should say that the lessons-ledger rule on parking at a failed commit was checked, and that it does not bind this best-effort record commit, per the story's constraint and the task prompt's *Decided*.

## Nice to Have
1. **Finding 1 is graded as style, but it is a real coverage gap** — refers to review finding #1. The file to change is the index, which points at `finding_1.md`.
   `finding_grades.md` keeps Nice to Have for style, wording or ordering. Finding 1 is a real gap: the drive-level suite claims to prove the story's constraint (*"even when an earlier refused commit left the record dirty"*), and no case can tell the snapshot rule from a compare-to-`HEAD` rule. The finding cannot complete a failure sentence, because the rule is pinned at function level in `test_run_reports.py` → `test_an_unchanged_dirty_record_makes_no_wrapper_call`. That makes it a Should Fix, not a Nice to Have. The finding itself holds up when read:
   - `host/run_reports.py` → `commit_row_reports` compares with `before`.
   - The existing suite shows that a refused branch-row commit leaves the untracked record in place: `test_a_refused_row_commit_does_not_stop_the_drive` still ends at `_BOTH_REVIEWERS`.
   - The skeptic blocker row leaves the record unchanged: `test_a_row_that_leaves_the_record_unchanged_makes_no_record_commit`.
   - On every ending, the drive end runs `Observations.finish` and then `commit_run_reports` (`commands/run_driver.py`).

   Every helper and literal the proposed case uses already exists in `test_run_reports_row_commit.py`. Its one test run is the file it edits, which `## The test-run rule` point 4 allows. All of this was confirmed by reading only, and the proposed case was not run.
   **Fix:** optionally, move the pointer `### 1.` from `## Nice to Have` to `## Should Fix` in the index. The fix loop runs every branch-review finding either way, so this changes no work.
