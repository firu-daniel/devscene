### Task 1 — Move replace_file and the machine-path functions down into the flow host's records layer

**Goal:** Move `host/atomic_file.py` (`replace_file`) and `host/machine_paths.py` (`Needle`, `machine_needles`, `rewrite_machine_paths`, `scrub_absolute_paths` and their constants) from the flow host's `host` layer into its `records` layer, unchanged. Then re-point every importer. The run summary's writer is leaving for a new package, `devscene-run-report`, that may import the flow host's `records` and nothing else of it. These two helpers are the only flow host code outside `records` that the writer needs, apart from the two-line `one_line`, which the new package copies (Task 7). Both modules import only the standard library, so `records`' import rule admits them: *"this layer imports the standard library and `devscene_flow_host.records` only, never `graphscene`"* (`devscene-flow-host/src/devscene_flow_host/records/__init__.py`).

**Where this layer stops.** No behaviour changes. The flow host's README rows that name the two modules (`## The layers`, `## What it reads, answers and keeps`) are Task 11's. `docs/flow-graph-walker.md` is Task 17's. The new package's import of `devscene_flow_host.records.atomic_file` and `devscene_flow_host.records.machine_paths` is Tasks 7 and 8's. This task leaves `host/observations.py` → `one_line` where it is.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/atomic_file.py` → `devscene-flow-host/src/devscene_flow_host/records/atomic_file.py` (moved).
- `devscene-flow-host/src/devscene_flow_host/host/machine_paths.py` → `devscene-flow-host/src/devscene_flow_host/records/machine_paths.py` (moved).
- `devscene-flow-host/src/devscene_flow_host/records/__init__.py` — docstring.
- Every flow host module and test that imports either helper, derived below. Expected: `host/observations.py`, `host/run_reports.py`, `host/run_summary.py`, `host/clarification_digest_step.py`, `host/node_sessions.py`, `commands/run_summary.py`, `commands/run_driver.py`, `tests/test_machine_paths.py`, `tests/test_run_summary.py` and `tests/test_run_reports.py`.

**Work:**

- [ ] `git mv` each of the two modules from `host/` to `records/`. Keep every line of both bodies. The only change is in `atomic_file.py`'s first docstring line, which names its writers by kind rather than by file: *"`replace_file`, the whole-file write that a record writer uses, in this package and in `devscene-run-report`."*
- [ ] `records/__init__.py` docstring: after *"into plain values."* add one sentence: *"It also holds the two standard-library helpers that a writer of such a record applies before it writes: `replace_file` (`records/atomic_file.py`) and the machine-path rewrite (`records/machine_paths.py`)."* The `The rule:` line is unchanged.
- [ ] Derive the importers with `git grep -n -E 'atomic_file|machine_paths' -- devscene-flow-host/src devscene-flow-host/tests`. In each hit, change `devscene_flow_host.host.atomic_file` to `devscene_flow_host.records.atomic_file` and `devscene_flow_host.host.machine_paths` to `devscene_flow_host.records.machine_paths`, and keep the import block in `ruff`'s `I` order. A docstring that cites `host/machine_paths.py` or `host/atomic_file.py` by path is re-pointed to `records/` in the same pass.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_machine_paths.py`, then `… test tests/test_run_summary.py` and `… test tests/test_run_reports.py` pass. These are the test files this task edits.
- `git grep -n -E 'host[./](atomic_file|machine_paths)' -- devscene-flow-host/src devscene-flow-host/tests` finds nothing.
- `git diff -M --stat` shows both modules as renames, and `git diff -M` shows no changed line in either body other than `atomic_file.py`'s first docstring line.
