# Skeptic Review: chore_review_agents_minimal_prose

## Context

**Branch:** `chore_review_agents_minimal_prose`. **Date:** 2026-12-17. **Reviewed:** the whole branch diff against `origin/dev`, adversarially. It touches 11 files under `plugin/agents/`, with 89 insertions and 134 deletions. 21 run-artifact files excluded from the reviewed diff. **De-duplicated against:** `harness-runs/code_reviews/chore_review_agents_minimal_prose_code_review.md` and its three findings, and `harness-runs/architecture_branch_reviews/chore_review_agents_minimal_prose_arch_review.md`, which has no findings. No parity review exists, because `phases.parity` is `false`. The planning rounds record no incidental findings, and the task plans record no `**Assumption:** ` line.

**What was checked first-hand:**
- **Cited sources and removed paths.** Nothing in `plugin/`, `cli/` or `.claude/` cites the removed `## Findings-folder / index-path convention` sections. The only mention is a research note under `docs/work-report-research/`, and it records the cut. `<test_fix_review_folder>` is still passed in the architecture reviewer's sub-case (c) dispatch block, so dropping its expansion (`<gate_key>` / `<gate_round>`) leaves no placeholder the body still uses without a definition. The removed sentence "the key names are identical in all three sub-cases" was false for sub-case (c), which carries no `review_mode` or `revision_note` key, so cutting it removed an error rather than a rule.
- **Rules kept after their rationale was cut.** The `-U15` hunk rule is still in both modal reviewers' `## Process` step. The whole-method read of `<reference_impl>` is still in `branch-reviewer` step 5. Every reviewer still names **which file** each Must Fix targets, and the surface-owning layer's `path` scope for the call-site grep is still in `ui-tests-plan-reviewer` → `### Asserted attribute values agree with the source`. No cut sentence settled a clash between two rules.
- **Shared guidance block.** Both trimmed bullets are byte-identical in all ten roster files named by `dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop`. All ten end with a fenced `json` return, so dropping the prose-summary alternative leaves no carrier without a place for the section.
- **Pinned literals.** The `**Prose volume — the receiving side.**` paragraph and the no-`origin` fallback sentence are present. No cut phrase is quoted elsewhere as a literal. The only matches are independent sentences in `plugin/samples/` and `plugin/instructions/plan_orchestration_instructions_core.md` that happen to share wording.

**Headline:** no net-new findings. The code review's three findings are out of scope here.

## Phase 2 Readiness — Ordered Fix List

No findings.
