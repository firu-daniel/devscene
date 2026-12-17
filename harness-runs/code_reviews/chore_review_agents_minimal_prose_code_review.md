# Code Review: chore_review_agents_minimal_prose

## Context

**Branch:** `chore_review_agents_minimal_prose`
**Date:** 2026-12-17
**Reviewed:** the whole branch diff against `origin/dev`: 11 files under `plugin/agents/`, 87 lines added and 132 removed. It covers Task 1 (the shared `## Unsolicited dispatch guidance` block, trimmed in all ten copies, `qa-tester.md` included) and Tasks 2–6 (minimal-prose cuts to `architecture-reviewer.md`, `business-parity-reviewer.md`, `branch-reviewer.md`, `skeptic-reviewer.md`, `task-plan-reviewer.md`, `ui-tests-plan-reviewer.md`, `review-plan-reviewer.md`, `layer-reviewer.md`, `docs-reviewer.md` and `prompt-injection-reviewer.md`). 16 run-artifact files excluded from the reviewed diff.

**What was checked.**
- **Removed sections, placeholders and phrases.** The removed `## Findings-folder / index-path convention` heading has no citer anywhere in `plugin/`, `cli/` or `docs/`. Every placeholder dropped from a `## Resolved values` lead-in (`<gate_key>`, `<gate_round>`, `<full_path>`) is no longer used in that file's body, and every placeholder the lead-ins still name is still used. No removed phrase is pinned by `cli/test` or the Python suites.
- **Shared guidance block.** The trimmed block is byte-identical across all ten roster agents that `dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop` names. Every one of them ends its reply with a fenced `json` block, so dropping the prose-summary clause leaves no carrier without a form.
- **Behaviour.** Every rewording keeps the behaviour it replaced: phase gates, outcome exactness, the which-file rule for Must Fix, and catch-all reading.
- **Literals.** The pinned literals named in the story index are untouched: the `### Must Fix triggers` labels, the `**Prose volume — the receiving side.**` paragraph and the diff-base fallback sentence.
- **Tests.** This review ran no test suite. The tree guards that cover `plugin/agents/*.md` are the Run gates phase's to establish.
- **Pass 0 sweep.** `bash /Users/daniel/Work/devscene/scripts/review-sweep.sh --repo /Users/daniel/Work/devscene-chore_review_agents_minimal_prose` exited 0 with 0 hits, so 0 findings came from it. The new-exported-symbol caller check had nothing to check: the diff changes Markdown only and adds no exported symbol.
- **Parity and other inputs.** Parity is not reviewed, because `phases.parity` is `false`. The planning rounds have no incidental findings, and the per-unit findings root holds no review files. The task plans record no `**Assumption:** ` line.

**Findings.** Three are left. The branch's behaviour is intact. What remains is cuts the plan assigned but did not make, plus one punctuation nit.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Cut the "key off it" clause Task 5 kept in `review-plan-reviewer.md` _(layer: plugin)_
2. [ ] **Finding 3** — Split the back-to-back parentheticals in the skeptic's Parity leg _(layer: plugin)_
3. [ ] **Finding 1** — Cut the allowlist sentence still in `review-plan-reviewer.md` and `docs-reviewer.md` _(layer: plugin)_

---

## Should Fix

### 1. The allowlist sentence that Tasks 5 and 6 planned to cut is still in `review-plan-reviewer.md` and `docs-reviewer.md`
→ [finding_1.md](chore_review_agents_minimal_prose_code_review/finding_1.md)

### 2. Task 5 kept the "key off it" clause in `review-plan-reviewer.md` because of a sentence that only shares its words
→ [finding_2.md](chore_review_agents_minimal_prose_code_review/finding_2.md)

---

## Nice to Have

### 3. Two parentheticals now sit back to back in the skeptic's **Parity leg.**
→ [finding_3.md](chore_review_agents_minimal_prose_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
