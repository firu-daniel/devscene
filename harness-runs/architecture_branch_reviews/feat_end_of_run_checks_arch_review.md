# Architecture review — feat_end_of_run_checks

## Context

Branch `feat_end_of_run_checks`, reviewed 2026-12-20 against `origin/dev`: the end-of-run step in `devscene-flow-host/`, the watcher, commit-wrapper and run-library templates under `cli/templates/scripts/` with their self-adopted copies under `scripts/`, the `cli/src/config/model.ts` comment, the schema description, the documents and the tests. 17 run-artifact files excluded from the reviewed diff. The architecture holds: reading the configured checks and the working copy is in `records`, the step and its parks are in `host`, the exit answer stays in `commands`, imports point down only, no shipped half reaches into the other, the commit goes through the main checkout's wrapper by artifact kind, and the script copies match their templates. There is no Must Fix. Two Should Fix findings concern shared constants copied without their owner's declaration or import. Not raised as a finding, because no run edits a conventions document: the fixed-form subject list in `.claude/context/conventions.md` → `## Commit-message policy` does not yet hold `chore: Apply end-of-run fixes for <branch>`; the plan's scope register, row 16, leaves it to a supervised follow-up.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Declare the Python copy of the workflows directory in its owner's mirror list _(layer: cli, devscene-flow-host)_
2. [ ] **Finding 2** — Give git's file modes one owner in the flow host _(layer: devscene-flow-host)_

## Should Fix

### 1. Declare the Python copy of the workflows directory in its owner's mirror list

→ [finding_1.md](feat_end_of_run_checks_arch_review/finding_1.md)

### 2. Give git's file modes one owner in the flow host

→ [finding_2.md](feat_end_of_run_checks_arch_review/finding_2.md)
