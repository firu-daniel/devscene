# Skeptic Review: feat_direct_instruction_files

## Context

**Branch:** `feat_direct_instruction_files`. **Date:** 2026-12-14. **Reviewed:** the whole-branch diff against `origin/dev`: six agent definitions and `plugin/instructions/finding_grades.md`, `cli/test/direct-instruction-corpus.test.mjs`, and two `treeGuards` entries in `devscene.config.json`. 15 run-artifact files excluded from the reviewed diff. **De-duplicated against:** the code review (two Should Fix findings, both fixes present in the tree) and the architecture review (no finding). **Checked:** each new graded rule has its `### Must Fix triggers` row and a failure sentence in `finding_grades.md` → `## Calibration`, so the grade is not lowered by the failure-sentence condition; the writer, plan reviewer, implementer and diff reviewers name the same covered files and the same text that may stay; a search of `plugin/` for the prose bars and grades found no rule that grades the finding lower or gives an instruction or command file a looser bar. No per-task file records an `**Assumption:**` line, and the planning rounds searched carry no incidental finding. **Tests:** `test/direct-instruction-corpus.test.mjs` (26 pass) and `test/must-fix-triggers-corpus.test.mjs` (13 pass) were run; the full suite was not. How agents apply the new wording was judged by reading, not by running them. Parity is off. **Conclusion:** no net-new finding.

## Phase 2 Readiness — Ordered Fix List

No findings.
