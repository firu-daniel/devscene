### Task 10 — Prove the run summary counts targets taken over

**Goal:** Hold the run summary's docs line to counting the targets a run took over from an earlier survey, and to counting each once.

**Depends on:** Task 6, whose driver commits a list of this shape: each target taken over is an entry of this run's `## Survey — task` section, and stays in the earlier section as `[-]` with the cause `moved to task`.

The summary reads this run's section alone, through `devscene_flow_host.records.docs_targets` → `read_docs_targets`, so the targets taken over are already in its written, skipped and open counts, and the moved entries of the earlier section are not. No source file changes.

### Targets

- `devscene-run-report/tests/test_task_run_phases.py`

**Work:**

- [ ] Add a list literal beside `_DRIVER_WORKED_LIST`: a `## Survey — user_review round 1` section with one `[x]` entry and three entries `[-]` with the cause `moved to task`, then the task's section with those three as one `[x]`, one `[-]` with a cause of its own and one `[ ]`, and one `[x]` entry of this run's own survey.
- [ ] Add it as a case of the parametrized test that reads the driver's lists, expecting `DocsTargets(written=2, skipped=(…the one skip with its own cause…,), open=1)`.

**Verification:**

- `tests/test_task_run_phases.py` passes.
- The new case fails when `moved to task` entries of the earlier section are counted: its expected `skipped` holds one target.
