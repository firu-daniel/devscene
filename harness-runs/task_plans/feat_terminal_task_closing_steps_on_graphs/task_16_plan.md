### Task 16 — Take the task run's summary heading from the flow host's records

**Goal:** The heading `## Task run` is spelled once in Python.

**Depends on:** Task 4, which put `TASK_RUN_HEADING = "## Task run"` in `devscene_flow_host.records.run_reports`, beside `DOCS_CATALOG_HEADING`, because the flow host now looks for the section at `HEAD` and cannot import this package.

### Targets

- `devscene-run-report/src/devscene_run_report/render/run_summary.py`

**Work:**

- [ ] Import `TASK_RUN_HEADING` from `devscene_flow_host.records.run_reports` and remove the constant's own definition here. The name stays importable from this module only where another module of this package uses it from here; otherwise point that module at the owner too.
- [ ] Where the module's docstring says which headings it owns, it names the owner.

**Verification:**

- `git grep -n '"## Task run"' -- devscene-run-report/src devscene-flow-host/src` finds the one definition.
- The import names `devscene_flow_host.records` alone, the one part of the flow host this package may use, and no expected text of a section changes.
