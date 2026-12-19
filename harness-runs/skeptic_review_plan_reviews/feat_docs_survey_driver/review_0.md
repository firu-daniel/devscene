# Review plan meta-review — iteration 0

## Should Fix
1. **The index gives no clean-pass rationale for the `cli`, `plugin` and `devscene-run-report` layers** — refers to "Structure" (missed checks). File: `harness-runs/skeptic_reviews/feat_docs_survey_driver_skeptic_review.md` → `## Context`.
   The branch changes files under all three paths, among them `cli/templates/scripts/autonomous-watcher.sh`, `plugin/instructions/docs_phase_instructions.md` and `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`. Both findings are tagged `devscene-flow-host` and `general` only. The Context says the row is wired from the watcher's entry list, but names no rule of `.claude/context/cli.md`, `.claude/context/plugin.md` or `.claude/context/devscene-run-report.md` that was checked.
   This is not a Must Fix: this meta-review read the `plugin/instructions/`, watcher-template and run-report source diffs and found no missed defect there, so no failure sentence can be completed.
   **Fix:** In the index's `## Context`, add one line for each of the three layers, naming what was checked and held.

2. **Finding 2 overstates what the run log lacks** — refers to review finding #2. File: `harness-runs/skeptic_reviews/feat_docs_survey_driver_skeptic_review/finding_2.md`, "a reader of the log cannot tell that the docs phase ended with nothing to write".
   The driver also sends each session's stream through the formatter into the same log (`devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` → `_format_live`), and `cli/templates/scripts/autonomous-format-stream.sh` keeps assistant text, clipped to 300 characters. A short `targets_none` return therefore normally appears there as the agent's own text. The finding's probe used a stub inner executor, which has no session stream, so it could not show this. Confirmed by reading those two files, not by running a session.
   The finding still stands: `plugin/instructions/docs_phase_instructions.md` → `## Loop` step 1 requires the reason to be logged, the driver logs no line of its own, and the clipped text is no substitute. The fix is correct as written.
   **Fix:** In `finding_2.md`, say that the driver writes no line of its own with the reason and that only the agent's clipped session text may show it. Keep the grade and the fix.
