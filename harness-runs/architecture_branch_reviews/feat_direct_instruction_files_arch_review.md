# Architecture review — feat_direct_instruction_files

## Context

Branch `feat_direct_instruction_files`, reviewed 2026-12-14 against `origin/dev` (`git diff origin/dev...HEAD`): nine files — six agent definitions and `plugin/instructions/finding_grades.md` (`plugin`), `cli/test/direct-instruction-corpus.test.mjs` (`cli`), and `devscene.config.json` (`general`). 10 run-artifact files excluded from the reviewed diff. Every file sits in the layer that owns it and follows that layer's naming pattern. The paragraph the three diff reviewers share is one wording in all three copies, as `.claude/context/plugin.md` → `## Writing agent prose` requires. The new suite only reads tracked files, opens with the rule it enforces, and imports `WORKSPACE_ROOT` from its owner. Its two `treeGuards` entries cover every plugin file it reads. No import crosses the `cli` / `plugin` boundary. The suite was not run for this review. Headline conclusion: no layer-placement, ownership or dependency-direction violation.

## Phase 2 Readiness — Ordered Fix List

No findings.
