# Skeptic Review: chore_writer_agents_minimal_prose

## Context

**Branch:** `chore_writer_agents_minimal_prose`. **Date:** 2026-12-17. **Reviewed:** the whole-branch diff against `origin/dev`, 20 files under `plugin/agents/`, 110 insertions and 144 deletions, read as a word-level diff hunk by hunk. 22 run-artifact files excluded from the reviewed diff. **De-duplicated against:** `harness-runs/code_reviews/chore_writer_agents_minimal_prose_code_review.md` with its one finding, the run-on sentence in `conventions-writer.md`, which the branch has since fixed (`.claude/CLAUDE.md`.**`), and `harness-runs/architecture_branch_reviews/chore_writer_agents_minimal_prose_arch_review.md`, which has no findings. No parity review ran because `phases.parity` is `false`, so check 2's parity leg was skipped. The branch adds no host or address, so the runtime-address leg had nothing to check.

**What was verified.**
- **Shared blocks (check 3 / single-owner).** A repo-wide `git grep` for the old wording of all five rewritten shared blocks found no stale copy in `plugin`, `cli`, `docs`, `scripts`, `.claude`, `README.md` or `ARCHITECTURE.md`. The only hits are design prose that is not a copy (`docs/analyze.md`, `docs/development.md`, `cli/src/doctor/checks.ts`) and the dated record `docs/work-report-research/qa-tester-mobile-mcp.md`.
- **Agreement across copies.** The `Skip this phase unless` phase-off sentence now reads the same in all seven agents that carry it, and matches the precedent `business-parity-reviewer.md` already set. The `## Read first` conventions bullet also reads the same in all eight files that carry it.
- **Cut sentences.** About fifty cut sentences were searched for across the repository, including `cli/test`. None is quoted as a literal or pinned by a test.
- **Cited facts still hold.**
  - The read-only guarantee `.claude/context/plugin.md` cites still stands in `conventions-reviewer.md`: **You edit nothing and you write nothing, on either axis.** and the `that omission is deliberate` sentence.
  - Check (7)'s exemption still matches the shortened `<scripts_dir>` row.
  - `ui-tests-plan-writer.md` still holds the capability tagging that `.claude/context/plugin.md` credits to it (`### Capability guidance`, `request mocking`), even with the `browser_route` rationale cut.
- **No dropped tie-breaker.** No cut sentence was the only thing deciding between two rules, the defect class from `chore_commands_minimal_prose`. In particular, the cut reason in `ui-tests-plan-writer.md` → **Do not author tests that need a real backend call to fail.** leaves the unconditional *"is **not testable** here"* rule in place, so a stubbed-failure test is still ruled out.
- **No added prose.** Every added span shortens a sentence the branch already carried or rewrites it as a direct instruction, for example `**Never decorate, translate or reorder the … names below.**` and `Never invoke \`remote-run.sh\``. No added span is prose that changes nothing for its reader.

**Inputs with nothing to act on.** The planning rounds have no `## Incidental findings (not gating)` entries, and the per-task files record no `**Assumption:** ` line. **Not executed:** no test or probe was run; every confirmation above comes from reading and `git grep`. The test suite is the Run gates phase's job.

**Headline:** nothing net-new. Checks 1 and 5 have little to grip on, because the diff contains no executable code. The prose-specific risks were checked first-hand and came back clean: a dropped behaviour, a stale shared-block copy, a broken quoted literal, and a cut tie-breaker.

## Phase 2 Readiness — Ordered Fix List

No findings.
