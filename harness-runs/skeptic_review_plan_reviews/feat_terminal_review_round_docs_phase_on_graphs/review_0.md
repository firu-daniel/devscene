# Review plan meta-review — iteration 0

## Should Fix
1. **The index gives no clean-pass rationale per touched layer** — refers to "Structure", in `harness-runs/skeptic_reviews/feat_terminal_review_round_docs_phase_on_graphs_skeptic_review.md`.
   The diff touches `cli`, `plugin`, `devscene-flow-host`, `devscene-run-report` and `general`. The only finding is in `general`. The `## Context` paragraph says what was read, but not which rules of the other four layers were checked and found clean, and it does not name the changed `cli/templates/` files or the `devscene-run-report` docstring at all. This is not a Must Fix: the committed code review, which the index says it de-duplicated against, states a clean pass for `cli`, `devscene-flow-host` and `devscene-run-report` and has findings in `plugin`, so no wrong result follows.
   **Fix:** in the index's `## Context`, add one line per layer without a finding, naming what was checked, or state that the layer was not read again and the code review's result stands.

## Nice to Have
1. **The replacement bullet leaves out one case** — refers to review finding #1, in `finding_1.md`.
   The replacement says that, with `R5d` marked skipped, the round "first asks again whether the phase was meant to be off". When the user has set `phases.docs` to `true` before answering the failed call, `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py` (`_settle`) takes that answer as unused and returns `PHASE_ON_OUTCOME` without asking. Confirmed by reading only; no probe was run for this case. The finding itself was confirmed by running its probe again: typed and headless rounds both ask the phase question a second time while `phases.docs` stays `false`.
   **Fix:** in the replacement text, write "With `R5d` marked skipped and `phases.docs` still `false`, it first asks again …".
