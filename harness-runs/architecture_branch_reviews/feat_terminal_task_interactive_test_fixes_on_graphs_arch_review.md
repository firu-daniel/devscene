# Architecture review — feat_terminal_task_interactive_test_fixes_on_graphs

## Context

Branch `feat_terminal_task_interactive_test_fixes_on_graphs`, reviewed 2026-12-29 as the diff `origin/dev...HEAD` (81 files) across the `cli`, `plugin`, `devscene-flow-host` and `general` layers, against every conventions document `devscene.config.json` → `layers` names. 31 run-artifact files excluded from the reviewed diff. This was a review by reading: no test, lint or typecheck was run. The layering holds. The pointer reader `records/finding_files.py` imports only `records` and the standard library and names the bash reader it mirrors; the row, the turn-taking of the two rows and the derived observations sit in `host`; `commands` only parses and renders. The new graph has its `PHASE_TABLES` row, its runner, its resolved check, its agreement-check entries, its shipped-script row, its schema-validation entry and an identical self-adopted copy. The deleted orchestration fork is gone from the closed lists in `docs/instruction-files.md`, and no file under `plugin/` cites it. `.claude/context/plugin.md` and `.claude/context/devscene-flow-host.md` still describe the old hand-over, and the first still cites the deleted file; the story plan's scope register (row 27) leaves both to the supervised conventions follow-up, as `plugin/agents/task-plan-writer.md` requires, so this is not a finding.

## Phase 2 Readiness — Ordered Fix List

No findings.
