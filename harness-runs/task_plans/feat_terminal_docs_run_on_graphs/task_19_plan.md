### Task 19 — Update this repository's own copies of the shipped scripts

**Goal:** This repository runs the harness on itself from the copies under `scripts/`. Bring the copies of the files Tasks 12 and 13 changed up to date, so that the docs flow works here too.

**Depends on:** Task 12 (`cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/lib/harness-run-lib.sh`) and Task 13 (the two docs catalog graphs, `run-summary.sh` and `cli/templates/state-dir/run_summaries/README.md`).

### Targets

- `scripts/flow-walker.sh`
- `scripts/lib/harness-run-lib.sh`
- `scripts/run-summary.sh`
- `scripts/flows/docs_catalog_setup.graph.json`, `scripts/flows/docs_catalog_documents.graph.json`
- `harness-runs/run_summaries/README.md`

**Work:**

- [ ] Make each file byte-identical to its template, the executable bit kept. `scripts/python/` needs nothing: its members are links to this repository's packages.
- [ ] `harness-runs/run_summaries/README.md`: carry over the changed sentences alone when the file differs from its template in anything else.

**Verification:**

- `diff` of each script and graph against its file under `cli/templates/scripts/` prints nothing.
- `scripts/flow-walker.sh` and `scripts/run-summary.sh` are still executable.
