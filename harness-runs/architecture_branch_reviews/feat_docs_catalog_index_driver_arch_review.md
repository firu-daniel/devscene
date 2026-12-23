# Architecture review — feat_docs_catalog_index_driver

## Context

Branch `feat_docs_catalog_index_driver`, reviewed 2026-12-23 against `origin/dev`: 47 changed files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers, which move a docs catalog run's `INDEX` and its end into the run driver. 29 run-artifact files excluded from the reviewed diff. The layering holds. The configuration reader stays in `records`, the index rules, prompts and routing are in `host`, and the exit contract stays in `commands`; `graphscene` is reached only through its public surface. The new module `host/catalog_index.py` has its own suite, the schema, the config model and `docs/config.md` moved together, and the hand-off literal is gone from the shipped watcher, the plugin command and the maintainer documents. The copy under `scripts/` still carries it, as the story plan states. One Should Fix: a prompt-block reader was written a second time beside the one its module already imports.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Read the index's prompt blocks through the shared one-block reader _(layer: devscene-flow-host)_

## Should Fix

### 1. Read the index's prompt blocks through the shared one-block reader

→ [finding_1.md](feat_docs_catalog_index_driver_arch_review/finding_1.md)
