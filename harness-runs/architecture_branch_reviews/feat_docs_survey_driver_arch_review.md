# Architecture review — feat_docs_survey_driver

## Context

Branch `feat_docs_survey_driver`, reviewed 2026-12-19 against `origin/dev` (60 files in the reviewed diff). 25 run-artifact files excluded from the reviewed diff. The review covered the new `task_docs_survey` graph and its shipped-script row, the watcher's entry list, the plugin's docs-phase instructions, the flow host's new `host/docs_*` modules and `records/docs_targets.py`, the run report's switch to the shared reader, and the documents, schema and self-adopted copies. The layering holds: imports point down only, `devscene-run-report` reaches the flow host through `devscene_flow_host.records` alone, the target-list reader moved to the layer two packages share, the list's text is in `.md` templates, and the graph, its function table, its phase row and its runner landed with the registrations their conventions documents require. There is no Must Fix. Two placement points remain inside the flow host: a git reader that sits in `host`, and a second copy of the machine-path cleaner. This review read the code and ran no test.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Share one machine-path cleaner between the digest and docs-survey steps _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Move the survey range's git reader into the records layer _(layer: devscene-flow-host, general)_

## Should Fix

### 1. Move the survey range's git reader into the records layer

→ [finding_1.md](feat_docs_survey_driver_arch_review/finding_1.md)

### 2. Share one machine-path cleaner between the digest and docs-survey steps

→ [finding_2.md](feat_docs_survey_driver_arch_review/finding_2.md)
