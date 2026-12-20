# Review plan meta-review — iteration 0

## Should Fix
1. **The index gives no clean-pass rationale for the `general` layer, and only a thin one for `cli`** — refers to "Structure" (`harness-runs/skeptic_reviews/feat_end_of_run_checks_skeptic_review.md`, `## Context`).
   The diff touches `docs/`, `schemas/` and the self-adopted copies under `scripts/`, all in the `general` layer, but the index closes them with "The rest of the diff raised nothing new". For `cli` it names only the two callers of the new library function. No missed defect was found behind this: the copies of `autonomous-watcher.sh`, `commit-on-branch.sh`, `lib/harness-run-lib.sh` and `lib/unit-commit-lib.sh` match their templates (`git diff --no-index`), and the changed text of `docs/config.md`, `docs/watcher.md`, `docs/flow-graph-walker.md` and the schema was read against the changed watcher, library and driver code with no contradiction found.
   **Fix:** in the index's Context, add one sentence per layer saying what was checked: for `general`, that the script copies match their templates and that the documents agree with the code; for `cli`, that the new artifact kind is in both the wrapper and `ucl_artifact`.
