# Review plan meta-review — iteration 0

## Should Fix

1. **No test exercises the `parked=False` rewrite in `_record_once`** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_docs_run_on_graphs_skeptic_review/finding_1.md`.
   The fix has `_record_once` rewrite a parked record with `parked=False` before a headless fix starts. The test meant to cover this, "a fix cut short in a headless step that resumed from its park, planted as a record with `parked=False` and a changed file", plants the state the rewrite should produce. It passes even when the rewrite is left out, and then a terminal step would drop the record of a headless fix cut short.
   **Fix:** in `finding_1.md`, change that case so the code writes the record: park with `step()`, answer, then run `step()` in a forked child whose commit wrapper kills its caller, as `test_a_fix_cut_short_before_its_commit_is_committed_by_the_next_call` does. The first park needs a fix that repairs nothing, and the resumed step one that repairs the file. Assert that the record reads `parked=False`, then that `step(users_checkout=True)` commits the fixed file.

2. **The fix leaves a docstring line that it makes false** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_docs_run_on_graphs_skeptic_review/finding_1.md`.
   The `end_of_run_step.py` docstring says under "Deliberately not covered": "With `users_checkout` set, an edit the user makes while a record exists: it counts as the fix's." After the fix, an edit made while a headless park's record exists is the user's. The finding rewrites only the "A record found at the start …" line.
   **Fix:** add a step to `finding_1.md` that changes the line to "With `users_checkout` set, an edit the user makes while the record of an unfinished fix exists: it counts as the fix's."

3. **Four touched layers have neither a finding nor a clean-pass rationale** — refers to "Structure". File: `harness-runs/skeptic_reviews/feat_terminal_docs_run_on_graphs_skeptic_review.md`.
   The diff touches `cli`, `plugin`, `devscene-run-report` and `general` as well as `devscene-flow-host`. Both findings are in `devscene-flow-host`, and the Context paragraph names what was read in the other layers without saying which of their conventions were checked and held. This is not a Must Fix: the parts of the `cli`, `plugin` and `general` changes read for this meta-review showed no missed defect.
   **Fix:** in the index's Context section, add one line per layer without a finding, naming the rules of its conventions document that were checked and their result.
