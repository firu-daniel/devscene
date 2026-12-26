# Review plan meta-review — iteration 1

## Should Fix
1. **The "no `docs:` commit" assertion does not say from when it counts** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_terminal_task_docs_phase_on_graphs_skeptic_review/finding_1.md`.
   Step 3 has each of the three new cases in `devscene-flow-host/tests/test_terminal_docs_phase_users_changes.py` assert "no docs agent after the tick, no `docs:` commit". When `phases.docs` is turned off while the reviewer of `guide` is out, as the finding's own probe does, `save` commits `guide` before `next` finds the phase off. A `docs: new Guide` commit then exists before the tick, and the assertion read literally fails on correct code. This is not a Must Fix: the case can be built with the phase turned off while the survey is out, and the implementer runs the test they write.
   What was run: `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_dd_tick_fix.py`. With step 1's rule patched in memory, its switched-off cases end with no uncommitted document, although the writer of `guide` had written one. That `save` made the commit is read from `cli/templates/scripts/flows/task_docs_survey.graph.json` (`save` → `next` → `switched_off`), not printed by the probe.
   **Fix:** in step 3, write "no `docs:` commit after the tick".
