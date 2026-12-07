# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 3's fix names two tree guards it neither creates nor edits** — refers to review finding #3. File: `harness-runs/code_reviews/feat_implemented_branch_reviews_code_review/finding_3.md`.
   The fix's closing paragraph reads: "The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so also run the tree guards `tests/test_boundary.py` and `tests/test_layers.py` the same way." The fix creates or edits neither file. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 4 says: "No plan names a tree guard the task neither creates nor edits … the guard run is the loop's, never the plan's". Under that rule every reviewer raises a breach as a Must Fix. Naming `tests/test_loop_prompts.py`, which the fix does edit, is allowed.
   **Class:** Wrong build
   **Failure:** If the implementer follows finding_3.md's verification paragraph as written, then they run `tests/test_boundary.py` and `tests/test_layers.py` on the finding's instruction, a test run the test-run rule forbids a plan or finding to ask for.
   **Fix:** In `finding_3.md`, delete the sentence "The change reaches `devscene-flow-host/src/devscene_flow_host/**`, so also run the tree guards `tests/test_boundary.py` and `tests/test_layers.py` the same way." Keep the single-file run of `tests/test_loop_prompts.py`. The loop picks the guards itself, under point 7.

2. **The `plugin` layer was touched, but the review shows no check drawn from `.claude/context/plugin.md`** — "Structure". File: `harness-runs/code_reviews/feat_implemented_branch_reviews_code_review.md`.
   The diff changes `plugin/instructions/plan_orchestration_instructions_core.md` (two new script-driven-path paragraphs under `### A1.5.3 Fix loop` and `### A2.3 Fix loop`, and the A1.5.1 / A2.1 heartbeats moved out of their fenced blocks) and `plugin/docs/AUTONOMOUS_FLOW.md` (the routing row). The index's Context only lists this segment as reviewed. No finding and no clean-pass rationale draws on the plugin layer's own rules: cited headings and quoted literals are wires; a core is literal-free and uses only declared tokens; narration surfaces are prescribed. The index covers each of the other three touched layers (`cli`, `devscene-flow-host`, `general`) with a finding. My own reading found nothing wrong here:
   - `<commit_call>`, `<scripts_dir>`, `<parity_review_path>` and `<arch_review_path>` are all declared.
   - No heading changed.
   - The heartbeat literals survive byte-for-byte, and `devscene-flow-host/tests/test_loop_prompts.py` and `test_engine_run.py` still quote them.

   So what is missing is the rationale, not a finding.
   **Class:** Wrong build
   **Failure:** If the fix loop and the meta-review take this index as the review of record, then the plugin-layer half of the diff ships with no check against `.claude/context/plugin.md` on record. The `### Missed checks` general rule requires one for every touched layer.
   **Fix:** In the index's `## Context`, add a clean-pass sentence for `plugin` that names the plugin.md rules it checked and the evidence:
   - The two new paragraphs use only declared tokens (`<commit_call>`, `<scripts_dir>`, `<parity_review_path>`, `<arch_review_path>`) and no adopter literal.
   - No cited heading was renamed.
   - The inlined heartbeat literals are byte-identical to the strings the flow-host tests quote.

   If the author's own check does find a defect, add it as a new `finding_4.md` with its readiness entry and index pointer.

## Should Fix
1. **Finding 3 may be under-graded against the lessons ledger** — refers to review finding #3, `finding_3.md`. `harness-runs/lessons.md` → `## Unattended control loops` carries this lesson: "A park the run cannot honour on resume is not a park: an outcome the next drive would refuse again fails the run instead of offering a re-run." By the finding's own account, the `pass_flip` park is exactly that kind of park: its answer re-runs a flip that refuses again unless a person edits the run copy by hand. The finding grades it Should Fix because a person can delete the index first, but it never addresses the lesson. Either cite the lesson and argue why the grade stands, or regrade the finding as Must Fix, **Wrong behaviour**, with a failure sentence built on "the run driver resumes after the answered `pass_flip` park, and `pass_flip` refuses with the same text and parks again".
2. **Finding 2's fix leaves the same wrong owner in `docs/watcher.md`** — refers to review finding #2, `finding_2.md`. The fix rewords the watcher comment to name `records/ledger.py` → `PARITY_REVIEW_ENTRIES` / `ARCHITECTURE_REVIEW_ENTRIES`. But `docs/watcher.md` → **When a launch takes it.** still says `PLANNING_DRIVER_REVIEW_ENTRIES` mirrors "the review rows of `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`". Add a sub-step that repoints that clause to the same owner. It is the paragraph Finding 1 edits, so order the two consistently.

## Nice to Have
1. **Finding 3's site-anchor quote is hard to search for** — `finding_3.md`. The quoted substring embeds a literal `\n` and indentation ("…FAIL_OUTCOME:\n            return result"). Quote a single line, e.g. "result.outcome != FAIL_OUTCOME:", so an implementer can grep it as written.
