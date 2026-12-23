# Code Review: feat_docs_catalog_index_driver

## Context

**Branch:** `feat_docs_catalog_index_driver`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev`: the watcher's classification and the removed hand-off, the shipped templates and the config model (Tasks 1 to 3), the plugin's index blocks and the docs command (Tasks 4 and 5), the flow host's `INDEX` recognition, prompts, commit and `done` ending with their suites (Tasks 6 to 14), and the documents and the schema (Tasks 15 to 17). 31 run-artifact files excluded from the reviewed diff.

The change does what the task prompt asks. The `INDEX` is taken last, through the documents graph's own nodes, and only a strictly recognised final entry is ticked. The drive ends at `done`, the end-of-run step then runs, and no path starts an engine session. No Must Fix was found. No suite was run by this review: whether the tests pass is the Run gates phase's to establish, and every finding below was confirmed by reading alone. The Pass 0 sweep exited 0 with no hit, and every new exported symbol has a caller outside its module or is a constant its own module uses. The planning rounds recorded no incidental finding, the per-task files carry no `**Assumption:**` line, and no per-unit review file exists for this branch, so nothing was carried over. The self-adopted copies under `scripts/` are left as they are on purpose, as the story index states.

- `cli`: no finding. Clean checks: `cli/templates` and `cli/src` kept apart, the schema's shape mirrored in `cli/src/config/model.ts`, the watcher's classification arms each held by a case, no mocking framework, and assertions on literal contracts.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Add the new decision section to the pointer in `docs/watcher.md` _(layer: general)_
2. [x] **Finding 1** — Give `/devscene:branch-status` a case for `stopped: unfinished` over a finished checklist _(layer: plugin)_
3. [x] **Finding 3** — Import `index_path` where two modules still build the index's path _(layer: devscene-flow-host)_

---

## Should Fix

### 1. `/devscene:branch-status` names a `[ ]` entry that does not exist after a driver's `stopped: unfinished` over a finished checklist
→ [finding_1.md](feat_docs_catalog_index_driver_code_review/finding_1.md)

---

## Nice to Have

### 2. `docs/watcher.md` points to two decision sections for a docs catalog run and leaves out the new third one
→ [finding_2.md](feat_docs_catalog_index_driver_code_review/finding_2.md)

### 3. Two modules still build the index's path themselves beside the now public `index_path`
→ [finding_3.md](feat_docs_catalog_index_driver_code_review/finding_3.md)
