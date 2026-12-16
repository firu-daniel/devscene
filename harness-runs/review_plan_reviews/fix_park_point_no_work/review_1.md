# Review plan meta-review — iteration 1

## Nice to Have
1. **The index has no intentional-divergence call-out section** — refers to "Structure". File: `harness-runs/code_reviews/fix_park_point_no_work_code_review.md`.
   The index ends after `## Should Fix`. The format specification (`plugin/samples/sample_code_review.md`) closes with the `## Out of scope / verified-OK (intentional divergences / call-outs)` section, and earlier code reviews in this repository keep it (for example `fix_planning_driver_park_handoff_code_review.md`, `fix_review_questions_park_code_review.md`, `fix_stall_stub_release_marker_code_review.md`). `phases.parity` is `false`, so the section would be empty. The Context paragraph already says "Parity is not reviewed: `phases.parity` is `false`", and no loop or commit step reads this section, so nothing fails without it.
   **Fix:** in the index, add an empty `## Out of scope / verified-OK (intentional divergences / call-outs)` section after `## Should Fix`, saying that the parity phase is off. Alternatively, leave the index as it is.
