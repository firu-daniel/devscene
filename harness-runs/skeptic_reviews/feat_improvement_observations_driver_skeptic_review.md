# Skeptic Review: feat_improvement_observations_driver

## Context

Branch `feat_improvement_observations_driver`, reviewed 2026-12-14 against `origin/dev`: the observations graph, commit wrapper, watcher and templates in `cli`; the instruction changes in `plugin`; the observations file, its record, the closing step, the single-row runner and the record readers in `devscene-flow-host`; and the schema, manifest and documents in `general`. 41 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (2 findings) and architecture review (1 finding); no parity review exists, because that phase is off. One net-new Must Fix: the record of uncommitted observations is keyed on the branch name alone and outlives its run, so a new run that reuses the name commits the old run's entries.

What was checked and held: every new entry point has a caller, down to the engine's row runners and the watcher's entry list; the per-row restore leaves the state directory alone, so it neither discards the uncommitted file nor reports it as redone work; the round counts follow the rule the observations module already states (distinct plan rounds, and failed reviews elsewhere); and each recorded plan assumption is implemented as written. `closing_entries` was run over this branch's own history through the probe route: it read all 27 unit commits and returned two entries, for the plan's three review rounds and for the code review's meta-review. No test suite was run.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Remove a leftover observations record when the watcher cuts a fresh task branch _(layer: cli, devscene-flow-host)_

## Must Fix

### 1. A new run on a reused branch name commits the abandoned run's observations

→ [finding_1.md](feat_improvement_observations_driver_skeptic_review/finding_1.md)
