# Code Review: feat_user_review_fix_plan_driver

## Context

Branch `feat_user_review_fix_plan_driver`, reviewed 2026-12-20 against `origin/dev`. The whole branch diff was reviewed: the fix-planning row, its records, prompts, parks and entry decision in `devscene-flow-host/`, the writer-chain rule in `graphscene/`, the new graph and the watcher hand-off in `cli/`, the dispatch blocks and hand-off text in `plugin/`, and the developer documents, schema text and self-adopted script copies in the `general` layer. 34 run-artifact files excluded from the reviewed diff.

The accompanying tests the touched layers require are present. This review ran no suite, so whether they pass is the Run gates phase's to establish. The Pass 0 sweep ran clean: exit 0, no hits, so none became a finding. The new-export caller check found twelve constants in `devscene-flow-host/src/devscene_flow_host/host/fix_plan_graph.py` that no module imports; `devscene-flow-host/tests/test_fix_plan_graph.py` → `test_every_owned_name_is_the_shipped_graphs` holds them to the shipped graph, so none became a finding. `phases.parity` is `false`, so no parity check ran. No per-unit findings exist for this branch, so nothing was carried over. One probe, run in the flow host's environment, confirmed Findings 1 and 2; each quotes what it showed.

- `cli`: clean on the shipped-script table row and its test entry, the watcher's readiness list and launch prompt, the self-adopted copies of the watcher and the graphs (byte-identical to the templates), and the configuration model's description matching the schema.
- `plugin`: clean on the rename rule for the moved dispatch blocks and their citers, the unchanged step numbers, the core's freedom from mode literals, citation form, and prose volume.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries top to bottom, and only the committing role flips one to `[x]`. Each entry resolves to `harness-runs/code_reviews/feat_user_review_fix_plan_driver_code_review/finding_<K>.md`.

1. [ ] **Finding 4** — Restore two missing spaces in the agreement checks' docstring _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Tell a person to commit a plan edit before answering an agent-failure park _(layer: devscene-flow-host, general)_
3. [ ] **Finding 2** — Refuse a function node's skip into a review loop's round _(layer: graphscene)_

## Must Fix

### 1. Tell a person to commit a plan edit before answering an agent-failure park

→ [finding_1.md](feat_user_review_fix_plan_driver_code_review/finding_1.md)

## Should Fix

### 2. Refuse a function node's skip into a review loop's round

→ [finding_2.md](feat_user_review_fix_plan_driver_code_review/finding_2.md)

## Nice to Have

### 4. Restore two missing spaces in the agreement checks' docstring

→ [finding_4.md](feat_user_review_fix_plan_driver_code_review/finding_4.md)
