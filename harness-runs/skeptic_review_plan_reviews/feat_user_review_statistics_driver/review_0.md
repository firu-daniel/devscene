# Review plan meta-review — iteration 0

## Should Fix
1. **The Context gives no clean-pass line for the `general` segment it says it reviewed.** Refers to "Structure". File: `harness-runs/skeptic_reviews/feat_user_review_statistics_driver_skeptic_review.md`.
   The diff touches the `cli`, `plugin`, `devscene-flow-host` and `general` layers. In `general` it touches `.claude/context/devscene-flow-host.md`, `docs/instruction-files.md`, `docs/flow-graph-walker.md`, `docs/watcher.md`, `docs/config.md`, `schemas/` and `package.json`. **Reviewed:** lists "the `general` docs" as a segment. But **Verified, not findings** covers only the runtime path, the `cli` wiring and the Done summary. Nothing in it covers the `general` layer: not the conventions-document edit (whether the extended `row_ran` rule and its provenance line are rule text and not non-rule prose), and not the new `docs/instruction-files.md` D.1 bullet. The only clean pass is implied by the headline, "Three net-new prose defects remain in the `plugin` layer". Nothing in the diff suggests a missed defect, so this is not a Must Fix.
   **Fix:** In the index's **Verified, not findings** list, add a `general` bullet. It should say what was checked against `.claude/context/conventions.md` and `.claude/context/devscene-flow-host.md`, and that it found nothing. For example: the conventions-document edit adds only a rule-list member and a cited anchor, and the docs name each closing entry as the scope predicate requires.

## Nice to Have
1. **The index has no intentional-divergence call-out section.** Refers to "Structure". File: `harness-runs/skeptic_reviews/feat_user_review_statistics_driver_skeptic_review.md`.
   The fixture's index format (`sample_code_review.md`) ends with `## Out of scope / verified-OK (intentional divergences / call-outs)`. This index stops after `## Should Fix`. With `phases.parity` `false`, the fixture says that section is empty, and no loop reads it.
   **Fix:** In the index, after `## Should Fix`, add the call-out heading with one line saying it is empty because `phases.parity` is `false`. Or leave it out, if this family drops an empty section.

Checked and found sound:
- **Structure and correspondence.** The index has Context, then the readiness list, then Must Fix and Should Fix. The readiness list has three entries, and there are three pointers and three files, `finding_1.md`–`finding_3.md`. The folder name matches the index name, which has no round suffix.
- **Must Fix entries.** Findings 1 and 2 both carry **Class:** Broken contract and a **Failure:** sentence in the form `finding_grades.md` → `## Calibration` gives for added instruction or command text. Each quoted step is in the diff:
  - `improvement_observations_instructions.md`: "The driver runs this step for no round."
  - `clarification_digest_instructions.md`: "It writes no digest for a user-review-fix round."
  - `branch-start-user-review-fix-autonomous.md`: "Phase D starts at its first open closing entry: …"

  The redundancy each finding claims holds. The sentence before each module's entry rule already decides the session's action by entry. Override G **Resume-from-ledger.**, Override H **Ledger / resume**, Override D **Trigger / ordering.** and core `## Phase D` say what Finding 2 quotes.
- **Finding 3** (Should Fix) cites rules that exist:
  - Override H opens with "Skip this phase unless `phases.docs` is `true`".
  - §1.5 says "Never write `[x]` over an entry whose phase never ran — not for a `phases.*` flag that is `false`".
  - The task fork's `Dd` bullet reads "the end where nothing needed a survey included".
- **No forbidden test run, and no gate that cannot be met.** Every fix states that it runs no test, and none waits on a later phase.
- **Missed-check table.** The per-layer table is unfilled, so only the general rule applied. `phases.parity` is `false`, so the parity spot-check was skipped.
