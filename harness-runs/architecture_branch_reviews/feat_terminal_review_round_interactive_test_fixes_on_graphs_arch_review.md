# Architecture review — feat_terminal_review_round_interactive_test_fixes_on_graphs

## Context

Branch `feat_terminal_review_round_interactive_test_fixes_on_graphs`, reviewed 2026-12-30 against `origin/dev` (`origin/dev...HEAD`, 102 files). 37 run-artifact files excluded from the reviewed diff. Reviewed by segment: the flow host's `records`, `host` and `commands` layers with its suites; the new graph with its shipped-table row, schema listing and self-adopted copy; the plugin's commands, instructions and flow documents, with the two deleted instruction files; the templates; and the root documents. The architecture holds. The review-folder path is in `records/ui_test_rounds.py`, the row, the started-fix sign and the turn-taking are in `host`, and `commands/terminal_run.py` only loses the hand-over, so imports still point down. The new graph `user_review_interactive_test_fixes` lands with its `OUTER_LOOP_SCRIPTS` row, its `PHASE_TABLES` row and `_ROW_RUNNERS` runner, its resolved check, its `CORE_FOR_FLOW` and `_FUNCTION_TABLES` entries and its agreement cases. The new module `host/open_test_round_fix.py` has its own suite. The conventions documents that still describe the old hand-over (`.claude/context/plugin.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/conventions.md`) are not a finding: `plugin/agents/task-plan-writer.md` bars a task from editing them, and the branch's committed run reports record each as a `stale-rule` entry for a supervised follow-up.

## Phase 2 Readiness — Ordered Fix List

No findings.
