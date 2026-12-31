# Code Review: fix_graphscene_neutral_route_label_name

## Context

Branch `fix_graphscene_neutral_route_label_name`, reviewed 2026-12-31: the whole diff against `origin/dev`, which renames GraphScene's route label to `milestone`, raises the graph format to 7 and the walk-state document to version 4, and moves the shipped graphs, the flow host, the self-adopted copies and the documentation over. 18 run-artifact files excluded from the reviewed diff. The rename is complete in code: no `ledger` name is left under `graphscene/`, no alias remains, a graph carrying the old key is refused at the schema stage, and `flow-walker.sh`'s `ledger: <id>` line and the host's printed-reads record keep their form. What is left is two documents that still name the old route attribute.

Checks run in this review: `ruff` and `mypy` pass for `graphscene` and `devscene-flow-host`; eight `graphscene` test files (289 tests) and six `devscene-flow-host` test files (372 tests) pass; `npm run validate:graphscene-schema` finds every graph and fixture it lists valid. The rest of both suites and the `cli` suite were not run here. The Pass 0 sweep exited 0 with no hits, and the one new exported symbol, `MilestonePassage`, has callers in the flow host. No per-unit findings existed to reconcile.

- `cli`, no finding: the graphs differ only in `formatVersion`, the three renamed route keys and their descriptions, and the header of `flow-walker.sh` names format 7.
- `graphscene`, no finding: layer imports, the public surface lists and their test, the codec's version raise with its round-trip and refusal cases, and the schema's freedom from harness vocabulary.

`.claude/context/graphscene.md` still states format 6 and walk-state version 3; that is reported as corpus staleness, not as a finding.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Name `RouteEdge.milestone` in the flow host README's check 15 _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Name the milestone in the two setup-graph bullets of `docs/flow-graph-walker.md` _(layer: general)_

## Should Fix

### 1. The flow host README's check 15 names `RouteEdge.ledger`, which no longer exists

→ [finding_1.md](fix_graphscene_neutral_route_label_name_code_review/finding_1.md)

### 2. `docs/flow-graph-walker.md` still describes the setup graph by the old route key

→ [finding_2.md](fix_graphscene_neutral_route_label_name_code_review/finding_2.md)
