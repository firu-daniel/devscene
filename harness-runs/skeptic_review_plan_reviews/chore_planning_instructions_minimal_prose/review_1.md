# Review plan meta-review — iteration 1

## Should Fix
1. **The index gives no clean-pass rationale for the `cli` and `devscene-flow-host` layers** — refers to "Structure". File: `harness-runs/skeptic_reviews/chore_planning_instructions_minimal_prose_skeptic_review.md`.
   The diff changes two files under `cli/test/` and three under `devscene-flow-host/tests/`. The index's `## Context` names "the loosened test pins" as reviewed, but states no result for them against either layer's conventions document, and no finding covers them. Reading those diffs showed no defect the review missed: the loosened `cap-matches-core` check still compares the graph's cap with the halt message and still refuses a missing phrase, and the Phase G no-read pin keeps its prohibition sentence. No required work is left out, so this is not a Must Fix. Confirmed by reading the diffs; no test was run.
   **Fix:** In the index's `## Context`, add one sentence stating that the `cli` and `devscene-flow-host` test changes were checked against `.claude/context/cli.md` and `.claude/context/devscene-flow-host.md` and raised no finding.
