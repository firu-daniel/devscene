# Code Review: feat_user_review_docs_driver

## Context

**Branch:** `feat_user_review_docs_driver`
**Date:** 2026-12-23
**Reviewed:** the whole branch diff against `origin/dev`, 65 files: the `user_review_docs_survey` graph and its `OUTER_LOOP_SCRIPTS` row, the round's docs row and the docs modules it shares with the task run, the working tree check and the put-back of an unfinished docs step, the test suites, and the documents, schema text and READMEs. 34 run-artifact files excluded from the reviewed diff.

The branch does what the task prompt asks, and one finding is left: a module docstring that still names the task run's ledger entry alone. This review ran no test suite, probe or gate; every conclusion here comes from reading the diff, the modules it calls and the suites. The mechanical sweep ran and had 0 hits, so none became a finding. Every new exported symbol has a caller outside its defining file, or is the return type of one that has. No implementer recorded an assumption, the planning rounds left no incidental finding, and the branch has no per-unit review folder, so nothing was carried over.

One accepted limit, already recorded in `docs/flow-graph-walker.md` → `### A user-review round's docs phase` and held by `test_a_closed_target_whose_mark_never_lands_is_taken_over_by_the_next_round`: when the commit that closes a target is refused every time, the list goes back to `HEAD`'s, so a later round tries that target again. Keeping the list modified instead would park the next launch.

Layers with no finding, and what came back clean:

- `cli`: the graph has its row in the shipped table with `agentInvocable: false`, its case in `cli/test/outer-loop-scripts.test.mjs`, and equals the task run's graph but for `flow` and `description`; the model's description matches the schema's.
- `plugin`: the new park origin is in both lists that keep a driver's answers from the agents, no line was added that its reader does not act on, and no heading or wire literal changed.
- `devscene-run-report`: the one added test writes its expected values as literals, and no import or reader changed.
- `general`: the schema, `docs/config.md` and the model state the same behaviour, the graph is in `validate:graphscene-schema`, the renumbered steps of `docs/watcher.md` are cited correctly within it, and no tree-reading test was added that needs a `treeGuards` entry.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Name the entry a round ticks in the `DocsDocumentCommits` docstring _(layer: devscene-flow-host)_

## Should Fix

### 1. Name the entry a round ticks in the `DocsDocumentCommits` docstring

→ [finding_1.md](feat_user_review_docs_driver_code_review/finding_1.md)
