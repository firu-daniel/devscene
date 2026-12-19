# Review plan meta-review — iteration 0

## Should Fix
1. **The index has no intentional-divergence call-out section** — refers to "Structure". File: `harness-runs/code_reviews/chore_review_qa_docs_instructions_minimal_prose_code_review.md`.
   `plugin/agents/branch-reviewer.md` asks for an explicit call-out section in the index, and `plugin/samples/sample_code_review.md` closes with `## Out of scope / verified-OK (intentional divergences / call-outs)`. The index ends after `## Should Fix`. With `phases.parity` `false` the section would be empty, and no fix step reads it, so nothing fails without it.
   **Fix:** add that heading at the end of the index, with one line saying that parity is off and there is no divergence to confirm. Add no readiness entry for it.
