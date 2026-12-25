# Architecture review — refactor_remove_engine_session

## Context

Branch `refactor_remove_engine_session`, reviewed 2026-12-25 against `origin/dev`: the watcher and the other shipped scripts, the `cli` suites and source comments, the plugin's commands, instructions and flow documents, the flow host, the run report, and the root documents. 27 run-artifact files excluded from the reviewed diff. The layering holds. No file moves across a layer boundary, no import changes, no new module is added, and the launch vector keeps one producer (`spawn_engine`'s `session_flags`). The ledger templates in the plugin and the flow host stay equal, the removed binding is gone from both cores, the mode contract and all four forks, and the fork-to-fork citations stay inside the sanctioned classes. One Should Fix: the shipped-script table still says that a session runs the gate launcher.

`.claude/context/conventions.md` → `## Shell assets` still cites the removed `<gate_launcher>` row. It is not a finding here: `docs/development.md` → `## 5. Verifying a change` says a run cannot edit this checkout's `.claude/`, and the story plan's scope register row 1 records it for a hand edit.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The gate launcher's row in the shipped-script table still names a session as its caller _(layer: cli)_

## Should Fix

### 1. The gate launcher's row in the shipped-script table still names a session as its caller

→ [finding_1.md](refactor_remove_engine_session_arch_review/finding_1.md)
