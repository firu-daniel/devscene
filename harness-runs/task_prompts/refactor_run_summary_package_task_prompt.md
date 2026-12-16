## Goal

Move the run summary's `write` verb, with its renderer, its template and the readers only the summary uses, out of `devscene-flow-host` into a new shipped DevScene reporting package, `devscene-run-report`.

The flow host should collect what its launches and agents report and render no run summary. The Done summary on the driver, built after this branch, calls the writer in its new home.

## Decided

- 2026-12-15: the package is named `devscene-run-report`. It may depend on the flow host's `records` and nothing else of the flow host, and on no scene (GraphScene included).
- 2026-12-15: the flow host keeps the `report` verb, under its own console script, `devscene-run-reports`.
- 2026-12-16: the `write` verb keeps the console script name `devscene-run-summary`, now in `devscene-run-report`.
- The plugin's `run-summary.sh write` and `run-summary.sh report` calls do not change.
- The `devscene-flow-host/README.md` → `## What it is` sentence that `feat_run_summary_file` widened to claim run reporting goes back to the flow host's scope without it.
- 2026-12-15: the re-lock and the `scripts/python/` link the new workspace member needs are the maintainer's steps. The run parks for each and names the exact command; that is expected.

## Not this branch's work

- The observations, clarification-digest and statistics rows, which also render: they stay in the flow host.
- Committing the run reports record per review row, and the `D` row on the driver.
- `devscene-run-report`'s conventions document and the `.claude/` context files: the maintainer writes them after the merge.

## Done when

- `run-summary.sh write <branch>` writes the same summary, byte for byte, as before the move from the same records.
- `run-summary.sh report <branch> <agent> <file>` records a report as before.
- The new package's boundary test fails on an import of the flow host outside `records`, of GraphScene or of any other scene.
- The flow host no longer holds the summary's renderer, template or summary-only readers.
- `init` in a fixture ships and provisions `devscene-run-report` with the other shipped packages, and `run-summary.sh write` runs there.
- Gate 13 runs the new package's lint, type check and tests.

