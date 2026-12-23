# Code Review: feat_docs_catalog_driver

## Context

**Branch:** `feat_docs_catalog_driver`
**Date:** 2026-12-23
**Reviewed:** the whole branch diff against `origin/dev`, 61 changed files: the catalog row of the run driver (checklist reader, ticks, prompts, next step, commits, engine table), the parts of the docs phase it now shares, the `docs-catalog-document` commit kind, the `docs_catalog_documents` graph, the watcher's `unfinished` stop, the three dispatch blocks and the screen's undo step in the plugin, the schema and the documentation. 38 run-artifact files excluded from the reviewed diff.

The resume and commit rules hold on reading: a tick no commit holds is opened before the start can commit it, each step is chosen from the files on disk, a refused commit opens its box again and keeps the document, and the saved walk is never continued. One defect was found, in how an entry's `existing:` token is read. No test suite was run here; that is the Run gates phase's. `npm run validate:graphscene-schema` was run and passes with the new graph, so architecture finding 1's fix holds. The Pass 0 sweep exited 0 with no hit, and every new public symbol has a caller. There were no per-unit review files to reconcile. The assumptions the implementers recorded match the diff, and none settles a high-stakes choice. `phases.parity` is off, so there is no reference to compare with.

- **`cli`**, no finding: the new graph has its `OUTER_LOOP_SCRIPTS` row, the commit kind is in the artifact table and both header contracts, the model field follows the schema, and nothing under `cli/src` writes or prints outside its owners.
- **`plugin`**, no finding: every new token is defined where it is used, the blocks keep the marker lines byte for byte, citations are rooted, and the added text is all instruction.
- **`general`**, no finding: the schema comes first and its model and `docs/config.md` row agree, the graph is in the validation script, and the documents say where the engine session takes over.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Keep an entry's other text out of the `existing:` paths _(layer: devscene-flow-host)_

---

## Must Fix

### 1. Text after an `existing:` path reaches the docs agents as part of the path, outside the untrusted-data markers
→ [finding_1.md](feat_docs_catalog_driver_code_review/finding_1.md)
