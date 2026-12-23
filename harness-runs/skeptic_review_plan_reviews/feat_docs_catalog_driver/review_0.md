# Review plan meta-review — iteration 0

## Should Fix
1. **The index states no clean pass for the `general` layer** — refers to "Structure". File: the index, `harness-runs/skeptic_reviews/feat_docs_catalog_driver_skeptic_review.md`, `## Context`.
   The diff touches `docs/`, `schemas/` and `package.json`. The Context gives a clean-pass reason for the flow host and the watcher, and finding 1 covers `plugin`, but nothing says the `general` files were checked or against which rule. This is not a Must Fix: reading that part of the diff turned up no missed defect. The schema, `cli/src/config/model.ts` and the `docs/config.md` row agree, and the new graph is in the `package.json` validation script.
   **Fix:** add one sentence to the index's `## Context` saying what was checked in the `general` layer and that it holds.

## Nice to Have
1. **The fix leaves a maintainer note that names one listing command** — refers to review finding #1. File: `finding_1.md`.
   `docs/instruction-files.md` → `### The docs-catalog loop` says a change to the checklist entry format also reaches "the listing command in `plugin/instructions/prompt_injection_screen.md`". After the fix, step 4 has two such calls.
   **Fix:** add a step to `finding_1.md` that changes "the listing command" there to "the two listing commands".
