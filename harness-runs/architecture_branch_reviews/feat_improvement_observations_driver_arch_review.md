# Architecture review — feat_improvement_observations_driver

## Context

Branch `feat_improvement_observations_driver`, reviewed 2026-12-14 against `origin/dev`. The review covers the implemented diff: the `task_improvement_observations` graph, the commit wrapper and watcher changes and the templates in `cli`; the instruction changes in `plugin`; the observations file, closing step, shared single-row runner, record readers and phase row in `devscene-flow-host`; and the schema, manifest and documents in `general`. 35 run-artifact files excluded from the reviewed diff. The layering holds: new modules sit in the layer their work belongs to, imports point down only, `graphscene` is reached through its public surface, and the new graph, phase row and modules land with their required registrations and tests. One Should Fix remains: the unit-commit label words are spelled in two modules.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Import the unit-commit label words from their record module _(layer: devscene-flow-host)_

## Should Fix

### 1. The unit-commit label words are spelled in two modules

→ [finding_1.md](feat_improvement_observations_driver_arch_review/finding_1.md)
