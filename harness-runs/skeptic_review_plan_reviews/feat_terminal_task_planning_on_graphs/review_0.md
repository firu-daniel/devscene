# Review plan meta-review — iteration 0

## Should Fix

1. **The index gives no clean-pass rationale for the `cli` layer** — refers to "Structure". File: `harness-runs/skeptic_reviews/feat_terminal_task_planning_on_graphs_skeptic_review.md` (`## Context`).
   The diff changes `cli/templates/scripts/`, `cli/templates/state-dir/` and six suites under `cli/test/`. The **Reviewed** line names the flow host, the planning instructions, the ledger and pause rules, the user documentation and "the new test suites", but nothing of the shipped scripts and graphs, and no finding touches them. This is not a Must Fix: reading the `cli/templates` hunks (comments, `description` strings and README text) showed no defect the review missed, so no failure sentence can be completed.
   **Fix:** in the index's `## Context`, say whether the `cli/templates` and `cli/test` hunks were read, and with what result.

2. **Step 5 of the fix adds a case that the test file's header does not list** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_task_planning_on_graphs_skeptic_review/finding_1.md` (**Fix:**, step 5).
   The module docstring of `devscene-flow-host/tests/test_terminal_task_users_changes.py` enumerates the user's changes the file covers, under "The user has, one at a time:". The new case, an edit made before a call that is then killed, is none of them, and the header names killed calls only under "What cannot be told apart". Step 6 brings the other texts in line but not this one.
   **Fix:** add to step 5 that the docstring's list gains the item "a story index edited while the UI-test plan's writer or its reviewer is out, before a call that is killed right after that plan's commit: the next run asks before the commit".
