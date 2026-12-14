# Code Review: feat_direct_instruction_files

## Context

**Branch:** `feat_direct_instruction_files`. **Date:** 2026-12-14. **Reviewed:** the whole branch diff against `origin/dev`: six agent definitions and `plugin/instructions/finding_grades.md` (`plugin`), the new suite `cli/test/direct-instruction-corpus.test.mjs` (`cli`), and two `treeGuards` entries in `devscene.config.json` (`general`). 11 run-artifact files excluded from the reviewed diff. The four definitions name the same covered files, both reviewers grade a breach Must Fix, and no severity rule found in the plugin grades it lower. Two Should Fix findings remain: one sentence in the task-plan writer's new bullet bars script facts its own first sentence allows, and the new suite does not notice a lowered grade in `finding_grades.md`. **Tests:** `test/direct-instruction-corpus.test.mjs` and `test/must-fix-triggers-corpus.test.mjs` were run and pass; the full suite was not run. **Sweep:** exit 0, no hits. **Per-unit reviews:** `per_task_findings_root` does not exist, so nothing was carried over. Parity is off.

Layer with no finding — `general` (`.claude/context/conventions.md`): the two `treeGuards` entries keep the existing entry shape, name an existing suite, and their `covers` globs match every plugin file that suite reads; no configuration key is added, so the schema, model and check need no change.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Let the task-plan writer plan the script facts a file's reader needs _(layer: plugin)_
2. [x] **Finding 2** — Make the new suite check the grades in `finding_grades.md` _(layer: cli)_

## Should Fix

### 1. The task-plan writer's new bullet bars script facts that its own first sentence allows
→ [finding_1.md](feat_direct_instruction_files_code_review/finding_1.md)

### 2. The new suite still passes when `finding_grades.md` lowers the grade
→ [finding_2.md](feat_direct_instruction_files_code_review/finding_2.md)

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
