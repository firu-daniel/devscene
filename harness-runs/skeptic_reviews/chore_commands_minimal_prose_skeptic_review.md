# Skeptic Review: chore_commands_minimal_prose

## Context

**Branch:** `chore_commands_minimal_prose`. **Date:** 2026-12-16. **Reviewed:** the whole-branch diff against `origin/dev`, 16 files under `plugin/commands/` (88 insertions, 177 deletions), all in the `plugin` layer, read hunk by hunk in the plan's four segments: `analyze.md`; the run-control commands; prompt, qa-test, the semi-autonomous plan start, the fix-plan start and `README.txt`; and the semi-autonomous implement and autonomous engine commands. 16 run-artifact files excluded from the reviewed diff. **De-duplicated against:** `harness-runs/code_reviews/chore_commands_minimal_prose_code_review.md` and its two findings, both applied on the branch (the restored untouched-skeleton sentence in (4a), the deleted Context sentence in `branch-implement-plan-semi-autonomous.md`), and `harness-runs/architecture_branch_reviews/chore_commands_minimal_prose_arch_review.md` (no findings). No parity review exists because `phases.parity` is `false`. The planning rounds recorded no incidental findings, and no task plan carries an `**Assumption:**` line.

**What was checked adversarially.** For every cut, the instruction, fact or edge case it removed was traced to where it still binds the reader:

- `branch-resume.md`: the parked and failed/completed redirects survive in step 3.
- `branch-answer.md`: the GitHub route's "every open question file in one invocation" survives in step 8.2.
- `branch-implement-plan-semi-autonomous.md`: the reviewer-question hand-back survives as `<ask>` in `plan_orchestration_instructions_semi_autonomous.md`.
- `branch-start-plan-autonomous.md`: the prompt-injection screen survives at step 4, and the walker-owned caps at step 5.
- `analyze.md`: the corpus axis's no-verdict and two-iteration terminator survive in (4d) iteration 2. The corpus-axis cap is now cited from `conventions-writer.md` → `## Invocation contract`.

The repository was searched for every distinctive cut phrase. No test, script or other file quotes any of them; the one hit, "less the time it was parked or paused" in `cli/test/run-analytics-report-work-time.test.mjs`, pins the jq report's Markdown, not `branch-status.md`. The removed `## Note` sections, the `-watch` wrapper guidance and the "Round-aware by inheritance" note are cited nowhere. The shared orchestrator paragraph was edited identically in both of its copies.

**Conclusion:** no net-new findings. Every cut is rationale, narrative or a restatement of a rule its owning file still states.

## Phase 2 Readiness — Ordered Fix List

No findings.
