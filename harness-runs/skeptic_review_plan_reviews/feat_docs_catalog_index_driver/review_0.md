# Review plan meta-review — iteration 0

## Must Fix
1. **The fix makes STOP and the kill switch fault when the branch or the checklist cannot be read** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_docs_catalog_index_driver_skeptic_review/finding_1.md` (**Fix.**, steps 1 to 3).
   The defect the finding reports is real, and its Must Fix grade holds. Its remedy breaks a case that works today. `_reopen_docs_ticks` runs before both signal checks, and it calls `read_current_branch`, `unfinished_docs_end_of_run` and `reopen_uncommitted_ticks`. Each of them can raise a `RecordError`: for a detached `HEAD`, or for a checklist that is not UTF-8. The finding says "The branch test in the helper leaves a checkout on another branch untouched", but on a detached `HEAD` that test raises instead of comparing. Today `_drive` answers both signals before any of these reads, as step 1 of the `engine_run.py` module docstring states.

   Run as a probe, with steps 1 and 2 of the fix applied to `_drive` in memory:

   ```
   bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_stop_fix.py
   before | STOP | detached HEAD: (3, 'stopped: stop\n', '')
   before | STOP | checklist not UTF-8: (3, 'stopped: stop\n', '')
   after | STOP | uncommitted tick: (3, 'stopped: stop\n', '')   (open on disk: 1; the next launch makes the one commit)
   after | STOP | detached HEAD: (2, '', 'run-driver: <copy>: HEAD is detached; no current branch\n')
   after | STOP | checklist not UTF-8: (2, '', 'run-driver: <copy>/state/docs_catalog/feat_x_docs.md: not UTF-8 text\n')
   ```

   `AUTONOMOUS_STOP` changes in the same way, from `(3, 'stopped: kill-switch\n', '')` to exit `2`. Confirmed by reading, not run: `cli/templates/scripts/autonomous-watcher.sh` → `classify_run_exit` records a non-zero exit as `failed`.
   **Class:** Wrong build
   **Failure:** If the implementer follows steps 1 and 2 of `finding_1.md`, then a docs launch that finds `<state_dir>/STOP` on a detached `HEAD`, or over a checklist that is not UTF-8, exits `2` with a `run-driver:` fault instead of answering `stopped: stop`.
   **Fix:** in `finding_1.md`, rewrite the remedy so that a repair which cannot be made never replaces the signal's answer:
   - Steps 1 and 2: on the `docs` engine, try the repair only once the kill switch or STOP has been found, directly before `_act_before_rows`. There, catch `RecordError`, `OSError` and `ValueError`, narrate the cause as one line with `DRIVE_NARRATION`, and go on to the signal's answer. Keep the existing `elif request.engine == DOCS_ENGINE and not unfinished_docs_end_of_run(…)` branch for a launch with no signal, so its errors still propagate as they do today. Drop the instruction to delete it.
   - Step 3: have the docstring say that a signal's exit on the `docs` engine first tries `reopen_uncommitted_ticks`, and that a failure there is narrated and never changes the answer.
   - Step 4: add a case for each signal on a detached `HEAD`, asserting `(3, "stopped: stop\n", "")` and `(3, "stopped: kill-switch\n", "")`.

## Should Fix
1. **Step 4 leaves the test file's header false** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_docs_catalog_index_driver_skeptic_review/finding_1.md` (**Fix.**, step 4).
   The step adds a kill-switch case to `devscene-flow-host/tests/test_docs_catalog_index_interruptions.py`, whose module docstring lists "The kill switch, which is read alike for every entry" under "Deliberately not covered".
   **Fix:** in step 4, also tell the implementer to add the new rule to that docstring's list and to narrow or remove the kill-switch line under "Deliberately not covered".
