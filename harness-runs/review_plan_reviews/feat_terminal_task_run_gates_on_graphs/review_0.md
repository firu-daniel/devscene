# Review plan meta-review — iteration 0

## Nice to Have
1. **Finding 2's replacement text breaks a cited heading across two lines** — refers to review finding #2. File: `harness-runs/code_reviews/feat_terminal_task_run_gates_on_graphs_code_review/finding_2.md`.
   Both replacement docstrings wrap `## Mode contract — bindings` after the dash, so a grep for the heading does not find either citation. Confirmed by reading the finding; no command was run on the replaced text.
   **Fix:** in `finding_2.md`, rewrap both replacement blocks so that `## Mode contract — bindings` stands on one line, within the 100-column limit.

2. **A formatting slip in the test file that finding 1 edits is not mentioned** — refers to review finding #1. File: `harness-runs/code_reviews/feat_terminal_task_run_gates_on_graphs_code_review/finding_1.md`.
   The branch changed `const PLANNING_CARRIER = '## Override 2 — resumability';` in `cli/test/run-gates-park-answer.test.mjs` to `const PLANNING_CARRIER ='## Override 2 — resumability';`, losing the space after `=`. Confirmed by reading the diff and the file.
   **Fix:** in `finding_1.md`, add to step 2 that the space after `=` is restored on that line.
