# Review plan meta-review — iteration 0

## Should Fix
1. **The index gives no clean-pass rationale for the `cli` layer** — refers to "Structure". File: `harness-runs/skeptic_reviews/chore_review_qa_docs_instructions_minimal_prose_skeptic_review.md`, `## Context`.
   The diff edits `cli/test/review-files-corpus.test.mjs` and `cli/test/untrusted-input-corpus.test.mjs`. The review names `cli` in its scope, but it has no `cli` finding and no line saying which `cli` rules it checked. This is not a Must Fix, because no defect was missed: read against `.claude/context/cli.md` and `.claude/context/conventions.md` → `## The testing bar`, both suites keep a header stating their rule, plant no fixture in the checkout, and reject a missing roster section with the exact message. `devscene.config.json` → `treeGuards` has an entry for `docs/instruction-files.md` for each. This was confirmed by reading; neither suite was run.
   **Fix:** add one bullet to the "Checked by reading" list in the index that states the `cli` clean pass and the rules it was checked against.
