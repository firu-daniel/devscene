# Story: GraphScene's docstrings cite nothing outside the package

## Context

GraphScene (`graphscene/`) is to be extracted into a repository of its own by moving that one directory. Some docstrings in its source and tests cite files that stay behind: `docs/flow-graph-walker.md`, `.claude/context/graphscene.md` and a retired `cli` test suite. This story rewrites those docstrings so each one stands on its own, stating the reason itself where the citation carried one, and adds a test that fails when such a citation is added again.

Constraints on the whole story:

- GraphScene's behaviour does not change: under `graphscene/src/`, only docstring text changes.
- A citation of a file inside the package (`graphscene/README.md`, `graphscene/tests/engine/walk_support.py`) stays legal, with or without the leading `graphscene/`.
- Naming DevScene or its harness in prose is not a citation of a document and is left alone.

**Top risks:** a check that is too broad would flag file names used as test data or citations inside the package, and one that is too narrow would miss a comment or a file type; Task 1 guards both with one planted case per clause, a clean case and a run over the real tree. The second risk is the check not running when a later unit edits only a docstring, which Task 2 guards by registering it as a tree guard.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** Entries are walked top to bottom. Only the committing role flips a marker to `[x]` — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere (sub-step bullets in per-task files) are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_graphscene_docstring_outside_citations/task_<K>_plan.md`.

1. [ ] **Task 1** — Make GraphScene's docstrings self-contained and test for outside citations _(layer: graphscene)_ _(points: 20)_
2. [ ] **Task 2** — Register the outside-citation test as a tree guard _(layer: general)_ _(points: 5)_

## Scope register

The corpus target is `graphscene/README.md`, which lists the package-wide tests that Task 1 adds to. The docstrings are source text and owe no row.

**Scope predicate**, quoted verbatim from the task prompt: *"A test fails when a citation of a document outside the package is added to GraphScene's source or tests."*

**Derivation entry — statements naming a package's boundary and layer tests together (command).** `git grep -nE 'test_boundary\.py.*test_layers\.py' -- '*.md' ':!harness-runs'`

**Closure invariant:** every site the derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `graphscene/README.md` → `## What it is`, the `tests/` row | — | lists the package-wide tests by name | `change` | Task 1 |
| 2 | `graphscene/README.md` → `## The boundary`, "so both rules travel with the library" | — | names the tests that hold the library's rules | `change` | Task 1 |
| 3 | `docs/development.md` → **Gate 13 — the Python packages.** | — | "which includes its import-boundary test" | `no-change` | says what the suite includes, not a full list; stays true |
| 4 | `.claude/context/graphscene.md` → `## What it may depend on`, "The gate does not see every import" | — | cites both tests on imports | `no-change` | conventions document; about imports only, stays true |
| 5 | `.claude/context/graphscene.md` → `## Tests`, "A rule enforced by a scanner or a contract" | — | cites both tests as examples | `no-change` | conventions document; stays true |
| 6 | `.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here`, "A scanner or contract is tested" | — | the flow host's own tests | `no-change` | conventions document; another package |
| 7 | `.claude/context/devscene-run-report.md` → `## Tests — what "done" means here`, "A scanner or contract is tested" | — | the reporting package's own tests | `no-change` | conventions document; another package |
| 8 | `.claude/review-sweep.md` → the "GraphScene imported by the reporting package" row | — | the reporting package's own tests | `no-change` | another package |
| 9 | `.claude/review-sweep.md` → the "GraphScene imported by the reporting package" exemption | — | the reporting package's own tests | `no-change` | another package |
| 10 | `devscene-flow-host/README.md` → "enforce these rules for the package" | — | the flow host's own tests | `no-change` | another package |
| 11 | `.claude/context/graphscene.md` → `## Tests`, "Plain `pytest` test functions annotated `-> None`" | — | cites both tests as examples of substitutes | `no-change` | conventions document; stays true |
