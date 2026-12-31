# Story: A neutral name for GraphScene's route label

## Context

A route in a GraphScene graph can carry a label, and the walk lists that label among the passages of the next step it returns. GraphScene does nothing else with it, yet the key, its description, the public passage type and the saved-walk encoding are all named after DevScene's flow-progress ledger. This story renames the label to `milestone` throughout GraphScene and moves every user of it over: the shipped graphs, the flow host, the documentation and this repository's own copies of the shipped scripts. The mechanism and its behaviour do not change.

Two documented GraphScene rules set the version numbers. The schema says a change to the key set raises `formatVersion`, so the graph format goes from 6 to 7. The saved-walk codec says a change to the document's shape raises its version, so that document goes from 3 to 4. An older graph or saved walk is refused, never migrated.

DevScene's own ledger keeps its name: the ledger files and their entry ids, the `ledger: <id>` line `flow-walker.sh` prints, and the flow host's own printed-reads record, whose `["ledger", <entry>]` tag is DevScene's format and not GraphScene's.

**Ship order.** The `graphscene` tasks ship before the `cli` and `devscene-flow-host` tasks, although `cli` comes first in the configured layer order, because the shipped graphs and the host follow the schema and types GraphScene defines. One `graphscene` task ships after the host: every unit runs the type check over the whole tree, so GraphScene keeps the old Python names as typed aliases until the host no longer uses them, and Task 6 then removes them. The finished branch carries no alias and no compatibility path.

Between the first task and the last host task, the flow host's suite does not pass as a whole, because schema, graphs and planted test graphs move in separate commits. The Run gates phase judges the finished branch.

**Top risks:** The likeliest failure is a changed resume or a changed printed line, because the host decides whether a saved planning walk is usable from this label; Tasks 4 and 5 guard both, and leave every expected output line in the tests untouched. The second is an alias left behind in the public API, which Task 6 guards. The third is a shipped graph and its copy under `scripts/flows/` drifting apart, which Task 7 guards.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`** — the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_graphscene_neutral_route_label_name/task_<K>_plan.md`.

1. [x] **Task 1** — Rename the route key to `milestone` in graph format 7 _(layer: graphscene)_ _(points: 20)_
2. [x] **Task 2** — Rename the passage to `MilestonePassage` and save it in walk-state version 4 _(layer: graphscene)_ _(points: 20)_
3. [x] **Task 3** — Move the shipped graphs to format 7 and the `milestone` key _(layer: cli)_ _(points: 10)_
4. [ ] **Task 4** — Read the milestone in the flow host with its output unchanged _(layer: devscene-flow-host)_ _(points: 10)_
5. [ ] **Task 5** — Move the flow host's tests to the milestone names and pin the resume _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Remove GraphScene's temporary aliases for the old names _(layer: graphscene)_ _(points: 5)_
7. [ ] **Task 7** — Update the self-adopted copies and the root documentation _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"GraphScene's graph format, public API, saved-walk and step documents, documentation and tests use the neutral name, and none of them describes the label as a ledger entry."*

**Derivation entry — corpus files that name the old key or type, or state a version this story raises (command).** Re-run verbatim from the repository root:

```
git grep -lE 'LedgerPassage|"ledger":|graphs. `ledger` values|edge `ledger` field|ledger passage|format-6|[Ff]ormat 6|formatVersion|walk-state document is version|walk-state version 3|"version": 3' -- '*.md' '*.sh' ':!harness-runs' ':!examples'
```

`harness-runs/` holds records of runs and `examples/` a frozen capture, so both are outside the search. No standing matrix is tracked under `harness-runs/`, so no second entry is owed.

**Closure invariant:** every site the derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/graphscene.md` → `## What this layer owns, and what it is not` ("format-6 flow-graph schema"), its opening banner, and `## The model and its wire forms` (`"version": 3`) | — | `format-6`, `"version": 3` | `no-change` | conventions document; the branch falsifies both version statements, recorded in `corpus_staleness` |
| 2 | `ROADMAP.md` → the GraphScene row | — | `format 6`, `walk-state version 3` | `change` | Task 7 |
| 3 | `cli/templates/scripts/flow-walker.sh` → header, "formatVersion 6" | shipped template | `formatVersion` | `change` | Task 3 |
| 4 | `scripts/flow-walker.sh` → header, "formatVersion 6" | self-adopted copy of row 3 | `formatVersion` | `change` | Task 7 |
| 5 | `scripts/run-gates.sh` → the labels of legs `3g` and `3h` | — | `format-6` | `change` | Task 7 |
| 6 | `graphscene/README.md` → `## What it is`, `## The function node` | — | `LedgerPassage`, `format 6`, `walk-state document is version` | `change` | Task 2 |
| 7 | `devscene-flow-host/README.md` → the usable-step paragraph and `## Differences from flow-walker.sh` → **The graph.** | — | `LedgerPassage`, `format 6` | `change` | Task 4 |
| 8 | `docs/development.md` → `## 5. Verifying a change`, **Gate 3** and **Gate 13** | — | `format 6`, `format-6` | `change` | Task 7 |
| 9 | `docs/flow-graph-walker.md` → `### Format 4 — the graph declares its vocabulary, and format 3 is generated from it` (a new dated entry) and "The loop's shape and routes" | — | `formatVersion`, `format 6` | `change` | Task 7; the existing dated entries stay as the record of their dates |
| 10 | `docs/instruction-files.md` → the `devscene-flow-host/tests/core_agreement.py` row | — | "graphs' `ledger` values" | `change` | Task 7 |
| 11 | `schemas/README.md` → the flow-graph paragraph | — | `format 6` | `change` | Task 7 |
| 12 | `docs/converging-plan-reviews.md` | — | `formatVersion` | `no-change` | names the format 2 and 3 bumps of earlier work |
| 13 | `docs/run-phases-graph-research/02-function-nodes.md` | — | `"ledger":`, `formatVersion` | `no-change` | dated research record of the tree it read |
| 14 | `docs/run-phases-graph-research/03-commit-push-tick.md` | — | `ledger passage` | `no-change` | dated research record |
| 15 | `docs/run-phases-graph-research/05-runtime-sized-sets.md` | — | `LedgerPassage`, `"version": 3` | `no-change` | dated research record |
| 16 | `docs/run-phases-graph-research/README.md` | — | `formatVersion` | `no-change` | dated research record |
| 17 | `docs/run-phases-graph-research/reviews/02-function-nodes.md` | — | `formatVersion` | `no-change` | dated review record |
| 18 | `docs/run-phases-graph-research/reviews/05-runtime-sized-sets.md` | — | `"ledger":` | `no-change` | dated review record |
| 19 | `docs/run-phases-graph-research/reviews/README.md` | — | `formatVersion` | `no-change` | dated review record |
| 20 | `docs/run-state-record-research/reviews/02-record-shape.md` | — | command entry | `no-change` | dated review record |
| 21 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` | — | `LedgerPassage` | `no-change` | dated research record |
| 22 | `docs/scene-integration-layer-research/reviews/01-graphscene-comparison.md` | — | `formatVersion` | `no-change` | dated review record |
| 23 | `docs/scene-integration-layer-research/reviews/05-free-paid-lines.md` | — | `formatVersion` | `no-change` | dated review record |
| 24 | `docs/tracescene-research/02-graphscene-emission.md` | — | `LedgerPassage` | `no-change` | dated research record |
| 25 | `docs/tracescene-research/reviews/02-graphscene-emission.md` | — | `LedgerPassage` | `no-change` | dated review record |
