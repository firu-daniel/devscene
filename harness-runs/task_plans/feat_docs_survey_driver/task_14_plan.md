### Task 14 — Read the run summary's docs line through the shared target-list reader

**Goal:** Make the run summary read the target list with `devscene_flow_host.records.docs_targets`, the module the run driver writes it with, and prove that a list the driver committed gives the same docs line as one an engine session committed.

**Depends on:** Task 5, whose module holds `DocsTargets(written, skipped, open)`, `SkippedTarget(slug, cause)`, `NothingToDocument(reason)`, `NoDocsTargetList()` and `read_docs_targets(repo_root, state_dir, branch)`, the same names, behaviour and messages as this package's own reader; and the builders `SurveyTarget(action, slug, output_path, reason, hints)`, `targets_section(surveyed, targets)`, `nothing_section(surveyed, reason)` and `with_section(text, branch, section)`.

**Why the reader moves.** A reader a second consumer needs belongs in `devscene_flow_host.records` (`.claude/context/devscene-run-report.md` → `## What this layer is, and what it is not`).

### Targets

- `devscene-run-report/src/devscene_run_report/records/docs_targets.py` (deleted)
- `devscene-run-report/src/devscene_run_report/records/task_run_phases.py`
- `devscene-run-report/src/devscene_run_report/render/run_summary.py`
- `devscene-run-report/tests/test_docs_targets.py` (deleted)
- `devscene-run-report/tests/test_run_summary.py`
- `devscene-run-report/tests/test_task_run_phases.py`

**Work:**

- [ ] Delete this package's reader and its suite, whose cases Task 5 ported to `devscene-flow-host/tests/test_docs_targets.py`. Check that each case has its counterpart there before deleting; a missing one is a blocker to report, not a case to drop.
- [ ] Import the four classes and `read_docs_targets` from `devscene_flow_host.records.docs_targets` in the two source modules and the two suites, and correct `task_run_phases.py`'s docstring, which names `docs_targets.py` as a module of this package.
- [ ] `test_task_run_phases.py`: add two cases over a committed list built with the flow host's builders, as the driver builds it. Two open targets read as `DocsTargets(written=0, skipped=(), open=2)`, and an empty survey as `NothingToDocument("no product-code changes")`. Beside each, commit the same list as literal text, as an engine session writes it, and assert the same value.
- [ ] Leave every rendered wording as it is.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_task_run_phases.py` passes.
- `bash scripts/python-service.sh --package devscene-run-report test tests/test_run_summary.py` passes.
- `grep -rn "devscene_run_report.records.docs_targets" devscene-run-report/src devscene-run-report/tests` prints nothing.
