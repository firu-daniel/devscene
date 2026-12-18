# Architecture review — chore_user_review_instructions_minimal_prose

## Context

Branch `chore_user_review_instructions_minimal_prose`, reviewed 2026-12-18 against `origin/dev`: 25 files, the seven user-review instruction files, the sibling instruction files and commands that carry copies of the same blocks, two developer documents and one shipped README. 28 run-artifact files excluded from the reviewed diff. The layering holds: every change sits in the layer its task names, maintainer notes moved out of `plugin/` into `docs/instruction-files.md`, the cores stay free of mode literals, every binding a core declares is still bound by its forks after `<app_root>` left the fix-plan family, and no new fork-to-fork citation appears. One Should Fix: the autonomous fix-plan fork's rewritten ledger-creation block still restates a rule the shared ledger module owns.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Point at the ledger creation rule instead of restating it _(layer: plugin)_

## Should Fix

### 1. Point at the ledger creation rule instead of restating it

→ [finding_1.md](chore_user_review_instructions_minimal_prose_arch_review/finding_1.md)
