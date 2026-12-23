### Task 10 — Describe the section's steps in the flow host's README and driver docstrings

**Goal:** Have the package's own text say that the docs catalog row ends by writing and committing the run's section, before the end-of-run checks.

**Depends on:** Task 6 (`host/catalog_summary.py` → `CatalogSummary`, functions `write_catalog_summary` and `commit_catalog_summary`, `host/summary_script.py` → `WRITE_DOCS_VERB`) and Task 7 (graph nodes `write_summary` and `commit_summary`).

**The facts to state:** the row writes the section only when no entry is open, `phases.docs` is on and `HEAD`'s summary has no `## Docs catalog run` section; it commits it as `chore: Add run summary for <branch>` and pushes it; a failed write or commit is logged and the drive still hands off `done`; the end-of-run step runs after it; a drive stopped before it leaves it to the next launch.

### Targets

- `devscene-flow-host/README.md`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` — module docstring only.
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` — module docstring only.
- `devscene-flow-host/src/devscene_flow_host/host/phases.py` — module docstring only.
- `devscene-flow-host/tests/core_agreement.py` — module docstring only.

**Work:**

- [ ] `README.md` → `## The layers`: name `host/catalog_summary.py` among the row's modules, and `write-docs` among the verbs `write_summary` runs.
- [ ] `README.md` → **A docs catalog run's documents.**: add a bullet on the section, and correct **How the run ends.** so the section comes before the end-of-run step.
- [ ] `README.md`: add the two functions where it lists what `CATALOG_FUNCTIONS` binds, and the summary file where it lists what the driver writes on the `docs` engine.
- [ ] Docstrings: `engine_run.py`, in its `docs`-engine steps, and `phases.py`, in its `docs` bullet, say that the row ends with the section; `run_driver.py` says that the end-of-run checks cover it; `core_agreement.py`'s check 14 names `commit_catalog_summary` among the commits that owe no park, because a refused one is `not_committed` and ends the walk.

**Verification:**

- Every module, function and constant the README names exists under that name.
- No sentence in these files says the docs row ends with its documents or its `INDEX`.
- No line of code outside a docstring changed, and no docstring line is longer than 100 characters.
