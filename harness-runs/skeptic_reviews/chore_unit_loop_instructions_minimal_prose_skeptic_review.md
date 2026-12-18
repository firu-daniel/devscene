# Skeptic Review: chore_unit_loop_instructions_minimal_prose

## Context

**Branch:** `chore_unit_loop_instructions_minimal_prose`
**Date:** 2026-12-18
**Reviewed:** the whole branch diff against `origin/dev`: the nine unit-loop and run-state instruction files, the copies of their shared blocks, `docs/instruction-files.md`, the re-pointed tests and tree guards, and the developer documents that cite the moved notes. 42 run-artifact files excluded from the reviewed diff.

No Must Fix. Two Should Fix findings, both in `plugin/instructions/mode_contract.md`: a shortened row points one flow family at a core that does not hold the answer, and a sentence another core quotes word for word was reworded. De-duplicated against the code review (five findings) and the architecture review (two findings), all already fixed; neither finding here was raised there.

The old and new text of the nine files was compared rule by rule. Beyond the two findings, no lost route, exit code, command or wire string was found. The `## The test-run rule` citer list moved to `docs/instruction-files.md` drops `plan_orchestration_instructions_autonomous.md`, which is correct: that file does not name the rule. Run during this review: `cli/test/agent-return-schemas.test.mjs`, 59 of 59 passing, and a read-only probe comparing quoted phrases with the old and new plugin text (`bash scripts/scratch-run.sh harness-runs/scratch/skeptic_quote_probe.py`). The probe's hits held no further broken quotation that needs a fix; Finding 2 was found by reading, not by the probe. The other suites, the type check and the full suite were not run here. The planning rounds' one incidental lead, rules in `.claude/context/plugin.md` this branch makes stale, is confirmed and returned as corpus staleness.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Name the fork as the place a dispatch-cap halt is stated when the core states none _(layer: plugin)_
2. [x] **Finding 2** — Restore the rule (5) sentence another core quotes _(layer: plugin)_

## Should Fix

### 1. The `<escalate>` row sends a dispatch-cap halt to a core that states none
→ [finding_1.md](chore_unit_loop_instructions_minimal_prose_skeptic_review/finding_1.md)

### 2. A core quotes a rule (5) sentence that `mode_contract.md` no longer carries
→ [finding_2.md](chore_unit_loop_instructions_minimal_prose_skeptic_review/finding_2.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
