# Skeptic Review: chore_review_agents_minimal_prose

## Context

**Branch:** `chore_review_agents_minimal_prose`. **Date:** 2026-12-16. **Reviewed:** the whole diff against `origin/dev`. It changes 10 files, all under `plugin/agents/`, with 38 insertions and 40 deletions. The files are the ten reviewer agents the task prompt's `## Decided` list names. 14 run-artifact files excluded from the reviewed diff. **De-duplicated against** the committed `harness-runs/code_reviews/chore_review_agents_minimal_prose_code_review.md` (one Nice to Have, already fixed) and `harness-runs/architecture_branch_reviews/chore_review_agents_minimal_prose_arch_review.md` (no findings). No parity review exists, because `phases.parity` is `false`.

**Checks run.** I read every cut and every reworded sentence as a possibly lost rule:
- **Edge cases and rule clashes.** No cut drops an edge case or a sentence that settles which of two rules wins.
- **Phase gates.** The phase-gate sentences in `business-parity-reviewer.md`, `docs-reviewer.md` and `ui-tests-plan-reviewer.md` keep the same scope and the same outcome.
- **Pointers in cut sentences.** Where a cut sentence pointed at a rule, that rule still holds where it lives. The whole-method read is still in `business-parity-reviewer.md` → `## Process` step 3 ("read the *entire* corresponding reference method"). The no-plan guard is still in `ui-tests-plan-reviewer.md` → `## Process` step 0.
- **Rewordings.** The rewritten skeptic-reviewer opening ("as claims, never as standards") keeps the three claims the role distrusts. The rewritten branch-reviewer line still forbids deferring a check to `skeptic-reviewer`.
- **Quoted literals.** A `git grep` of every distinctive cut phrase over `cli devscene-flow-host devscene-run-report graphscene docs scripts plugin README.md ARCHITECTURE.md .claude` finds no test, instruction or command that quotes one. The only hits are research notes under `docs/work-report-research/` and an unrelated "clean no-op" in `docs/analyze.md`.
- **Prose volume.** No added sentence is new prose: every insertion is a shorter rewording of the line it replaces.

**Checks with nothing to check.** The diff is Markdown prose only. So check 1 (reachability), check 2 (the spec and the runtime address) and check 5 (runtime faults) have no code to check. No task file records an `**Assumption:** ` line. The planning rounds' `## Incidental findings (not gating)` sections give no leads.

**Conclusion:** no net-new findings.

## Phase 2 Readiness — Ordered Fix List

No findings.
