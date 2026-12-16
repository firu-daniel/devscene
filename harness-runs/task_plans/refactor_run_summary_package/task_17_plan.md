### Task 17 — Point the developer documents at the summary writer's and the helpers' new homes

**Goal:** Five developer documents name a home this branch emptied or a layout it widened. Re-point each to where the code now lives, so a reader who follows a citation lands on a file that exists. These are the story index's `## Scope register` rows owned by Task 17.

**Depends on:**

- **Task 1** — `devscene-flow-host/src/devscene_flow_host/records/machine_paths.py` → `scrub_absolute_paths`.
- **Task 2** — `devscene-run-reports` (`devscene-flow-host/src/devscene_flow_host/commands/run_reports.py`) records an agent's report.
- **Task 7** — `_common` and `_owed_before` are in `devscene-run-report/src/devscene_run_report/render/run_summary.py`.
- **Task 8** — `devscene-run-summary` (`devscene-run-report/src/devscene_run_report/commands/run_summary.py`) writes the summary.
- **Task 12** — `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` lists `graphscene`, `devscene-flow-host` and `devscene-run-report`, and `run-summary.sh` routes `write` to `devscene-run-summary` and `report` to `devscene-run-reports`.

**Where this layer stops.**

- Gate 13's text is Task 16's.
- The research records under `docs/*-research/` are dated records and are not edited.
- Write no sentence that says a name or a home changed. Each edit replaces the citation in place.

### Targets

- `docs/cli.md`, `docs/flow-graph-walker.md`, `docs/remote-execution.md`, `docs/structured-agent-returns.md`, `docs/watcher.md`.

**Work:**

- [ ] `docs/cli.md`, the re-run-contract table's row for the shipped Python tree: *"beside the members `graphscene/` and `devscene-flow-host/`"* becomes *"beside the members `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` lists: `graphscene/`, `devscene-flow-host/` and `devscene-run-report/`"*.
- [ ] `docs/flow-graph-walker.md`, **Only this machine's paths are rewritten.**: `host/machine_paths.py` → `scrub_absolute_paths` becomes `records/machine_paths.py` → `scrub_absolute_paths`.
- [ ] `docs/remote-execution.md`, the task run's Done summary bullet: *"both worded by `devscene-flow-host/src/devscene_flow_host/host/run_summary.py` (`_common`, `_owed_before`)"* becomes `devscene-run-report/src/devscene_run_report/render/run_summary.py` (`_common`, `_owed_before`).
- [ ] `docs/structured-agent-returns.md`, the **Added 2026-12-15 (`feat_run_summary_file`).** paragraph: *"hands an agent's report to `devscene-run-summary` (`devscene-flow-host/src/devscene_flow_host/commands/run_summary.py`)"* becomes *"hands an agent's report to `devscene-run-reports` (`devscene-flow-host/src/devscene_flow_host/commands/run_reports.py`)"*.
- [ ] `docs/watcher.md`, the scripts table's `run-summary.sh` row: *"A hand-off to `devscene-run-summary` through `hr_flow_host_exec`"* becomes *"A hand-off through `hr_flow_host_exec`: `write` to `devscene-run-summary` (`devscene-run-report`), `report` to `devscene-run-reports` (`devscene-flow-host`)"*. The row's exit sentences stay.

**Verification:**

- Re-run the story index's `## Scope register` command entry. Each of its hits in these five files is a row whose disposition is `no-change`, which leaves only `docs/remote-execution.md` → **On a self-hosted runner**.
- Every path the edits cite exists: `git ls-files` lists `devscene-flow-host/src/devscene_flow_host/records/machine_paths.py`, `devscene-flow-host/src/devscene_flow_host/commands/run_reports.py`, `devscene-run-report/src/devscene_run_report/render/run_summary.py` and `devscene-run-report/src/devscene_run_report/commands/run_summary.py`.

**Deviations from plan:**

- `docs/cli.md`, same row, later sentence: *"`uv.lock` and both members live at its root"* became *"`uv.lock` and every member live at its root"*. With three members listed, "both" would have been false.
- Verification, the scope register command: once the edits land, it hits three lines in the five files, not only `docs/remote-execution.md` → **On a self-hosted runner**. The other two are the new citations this task wrote. `docs/remote-execution.md` → the Done summary bullet now cites `devscene-run-report/src/devscene_run_report/render/run_summary.py`, which matches `run_summary\.py`. `docs/watcher.md` → the `run-summary.sh` row now names `devscene-run-summary` (`devscene-run-report`), which matches `devscene-run-summary`. Both are the target text the Work bullets specify, and both point at a home that exists, so neither is stale. Command run: the register's `git grep` restricted to the five target files.
