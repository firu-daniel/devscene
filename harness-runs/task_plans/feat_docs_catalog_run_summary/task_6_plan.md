### Task 6 — Write and commit the section from the docs catalog row's function host

**Goal:** Give the run driver's docs catalog row two functions, one that writes the run's section and one that commits it, neither of which can stop or park the run.

**Depends on:** Task 1, which provides `DOCS_CATALOG_HEADING` and `holds_section(text, heading)` in `devscene_flow_host.records.run_reports`. Task 5, which provides `run-summary.sh write-docs <branch>`: exit `0` with `written: <path>` or `unchanged: <path>` and then the section; exit `2` while an entry is open or `phases.docs` is not `true`.

**Where this task stops.** The functions are bound here and named by no graph node yet. Task 7 adds the nodes, which call `write_catalog_summary` (outcomes `written`, `nothing`, `not_written`) and `commit_catalog_summary` (outcomes `committed`, `not_committed`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_summary.py` (new) — `CatalogSummary`.
- `devscene-flow-host/src/devscene_flow_host/host/summary_script.py` — `WRITE_DOCS_VERB`.
- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py` — the two functions in `CatalogFunctions` and `CATALOG_FUNCTIONS`.
- `devscene-flow-host/tests/test_catalog_summary.py` (new), `devscene-flow-host/tests/test_summary_script.py`, `devscene-flow-host/tests/test_catalog_run.py` — their cases.

**Work:**

- [ ] `summary_script.py`: add `WRITE_DOCS_VERB: Final = "write-docs"` and name the verb in the docstring. `write_summary` already takes a `verb`.
- [ ] `catalog_summary.py` → `CatalogSummary.write()` answers only `Completed`. `nothing`, with no script call, when `phases.docs` is not `True` in the run copy or `HEAD`'s summary already holds the section. Otherwise it runs `write_summary` with the verb, narrates each line of the section, and answers `written`. Any `Exception` is one `docs: the run summary section was not written: <cause>` line, the summary put back as below, and `not_written`.
- [ ] `CatalogSummary.commit()` answers only `Completed`. It calls `host/commit_points.py` → `commit_artifact_twice` with kind `run-summary`, `push=True` and `landed` being that `HEAD`'s summary holds the section. When `HEAD` holds it afterwards the answer is `committed`, with the landed line narrated and the push reported through `host/entry_ticks.py` → `report_push` (`RUN_COMPLETE_ENTRY`, `phase=CATALOG_PHASE`). Anything else is one `docs: the run summary section was not committed: <cause>` line, the summary put back, and `not_committed`.
- [ ] Putting back: `host/put_back.py` → `put_back_to_head`, then `host/docs_files.py` → `unstage` of the path. A summary `HEAD` does not hold stays on disk, untracked, and the next launch commits it. A failure to put back is one log line. Every cause is one line, free of this machine's paths, as `host/catalog_commits.py` → `_cause` makes one. The script and the wrapper come from the main checkout.
- [ ] `catalog_run.py`: `CatalogFunctions` takes `environ` and routes the two names; `run_catalog_row` passes `request.environ`. `CATALOG_FUNCTIONS` maps `write_catalog_summary` to `written` and `commit_catalog_summary` to `committed`.

**Verification:**

- `tests/test_catalog_summary.py`, `tests/test_summary_script.py` and `tests/test_catalog_run.py` pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- The cases show: docs phase off, and a section at `HEAD`, each with no script call; a section on disk alone, committed; a script that exits `2`, one that is missing, and a commit refused twice, each one line and no raised error; a refused commit leaving a committed summary at its `HEAD` bytes with nothing staged; and a commit that landed although the wrapper reported an error.
- No case adds a clarification question or a ledger file.
