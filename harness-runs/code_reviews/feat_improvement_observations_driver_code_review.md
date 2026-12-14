# Code Review: feat_improvement_observations_driver

## Context

Branch `feat_improvement_observations_driver`, reviewed 2026-12-14 against `origin/dev`: the whole diff, covering the observations graph, commit wrapper, watcher and templates in `cli`, the instruction changes in `plugin`, the observations file, closing step, single-row runner and record readers in `devscene-flow-host`, and the schema, manifest and documents in `general`. 37 run-artifact files excluded from the reviewed diff. The driver creates the file before the first agent, writes each entry at once, keeps uncommitted entries in a record outside the run copy, and commits on every exit the suite drives. One stated requirement is not met: a machine path written as a `file://` URL reaches the committed file (Finding 1).

**Tests.** Each new module ships with its own suite or is exercised by a row or drive suite. This review ran four flow-host files, all passing: `tests/test_observations.py` (45), `tests/test_observations_drive.py` with `tests/test_observations_kill.py` (15), and `tests/test_closing_observations.py` (27). The package's `lint` and `typecheck` also passed. The other flow-host suites and the `cli` suite were read, not run; the full run is the Run gates phase's.

**Review sweep.** One hit, which became no finding: `devscene-flow-host/tests/test_observations_drive.py` composes its path from `tmp_path`, so it names no real machine location. The caller check found a caller under the layer paths for every new runtime entry point. No per-unit findings existed to carry over.

**Layers with no finding.**

- `cli`: the new graph has its `OUTER_LOOP_SCRIPTS` row and its line in the verbatim-copy test; the sourced library still sets no shell option; staging stays an explicit path set; the watcher's entry list matches its owner's and is held by a test.
- `plugin`: references use the plugin-root token; no adopter value appears as a literal; the driver's rule is stated in one section and cited from the others.
- `general`: the schema, model and `docs/config.md` descriptions agree; the new graph is in the `validate:graphscene-schema` list and named in `docs/development.md`; the 2026-12-14 gate rounds are recorded with no figure.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Scrub the path of a `file://` URL before it is committed _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Remove the unread `NodeSessions.rows` copy of the session table _(layer: devscene-flow-host)_

## Must Fix

### 1. A machine path written as a `file://` URL is committed unchanged

→ [finding_1.md](feat_improvement_observations_driver_code_review/finding_1.md)

## Nice to Have

### 2. `NodeSessions.rows` has no reader left outside the tests

→ [finding_2.md](feat_improvement_observations_driver_code_review/finding_2.md)
