### Task 15 — Correct who writes the docs run's records in the run-report docstrings

**Goal:** Two readers of the run summary name the terminal session as a second writer of the docs run's commits and registers. The flow host now writes them on both routes, so the docstrings must say so.

**Depends on:** Task 13, which moved the checklist's format to `cli/templates/state-dir/docs_catalog/README.md` → `## Checklist entry format (parse contract)`.

### Targets

- `devscene-run-report/src/devscene_run_report/records/docs_catalog_run.py`
- `devscene-run-report/src/devscene_run_report/records/docs_catalog_scope.py`

**Work:**

- [ ] `docs_catalog_run.py`, docstring only: the format's new home; `host/catalog_commits.py` ticks the entry and `host/docs_files.py` writes the two registers, on a headless run and on one typed in a terminal. A dispatch addition is found only on a branch whose docs run was made before this change, since the session now adds nothing to a prompt. Take out the note about an entry a terminal session wrapped over several lines.
- [ ] `docs_catalog_scope.py`, docstring only: one writer commits the checklist with every entry, the flow host's `docs-catalog-document` commit, on both routes.

**Verification:**

- `git diff` of the two files touches docstrings alone.
- `git grep -n 'docs_orchestration_instructions_autonomous' -- devscene-run-report/src` has no hit.
