# Review plan meta-review — iteration 0

## Must Fix
1. **The test Finding 1 prescribes fails with Finding 1's own fix applied** — refers to review finding #1. File: `harness-runs/code_reviews/feat_terminal_task_interactive_test_fixes_on_graphs_code_review/finding_1.md`, **Fix** step 3, the last line of the snippet: `assert _implementers(run) == 1`.
   The case starts with `_to_the_fixes(run, _FAILS_TWICE)`, which stops at the first hand-out: its docstring says the implementer "does not start", and `devscene-flow-host/tests/terminal_docs_run.py` says of `until` that "no agent of that action starts, so none is in the run's `started`". `_implementers` counts `run.started`. The user then ticks and commits every finding, so no implementer ever starts and the count is 0.
   Confirmed by a probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_fix1_probe.py`, which applied step 1's code to `loop_run.py` in memory and ran the prescribed case:
   - As written, it raised `AssertionError` at that last line. Every earlier assertion held.
   - With the count changed to `0`, it passed. The commits after the user's own were the answer's screen, round 2's pass, `E` and `G`, with nothing uncommitted and no copies.
   - Without step 1's code, the case failed with the message Finding 1 quotes, so the defect is real and the code in step 1 repairs it.
   - The two existing cases on an edit in the round's list passed with step 1's code.
   **Class:** Wrong build
   **Failure:** If the implementer adds the case from `finding_1.md` step 3 as written, then `test_a_rounds_list_ticked_whole_and_edited_is_asked_about` fails with an `AssertionError` at `assert _implementers(run) == 1`.
   **Fix:** In `finding_1.md`, step 3, change the last line of the snippet to `assert _implementers(run) == 0`. Keep steps 1, 2 and 4, the index pointer and the readiness entry as they are.
