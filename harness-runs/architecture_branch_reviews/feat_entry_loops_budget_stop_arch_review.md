# Architecture review — feat_entry_loops_budget_stop

## Context

Branch `feat_entry_loops_budget_stop`, reviewed 2026-12-05 against `origin/dev...HEAD` (iteration 0). Reviewed: the 61 changed files of the branch diff, grouped into five segments: `cli/templates/scripts` with its `cli/test` suites and the self-adopted `scripts/` copies (byte-identical to the templates), `graphscene` (`RunSignals.pause_requested(pending)`), `devscene-flow-host` records (`records/readiness.py`, `records/config.py` → `layers`), `devscene-flow-host` host (`host/time_budget.py`, `run_control.py`, `entry_loop.py`, `loop_prompts.py`, `loop_entry.py`, `loop_run.py`, `loop_exits.py`, `commit_points.py` → `commit_unit`, the `loop_templates/` package data) with their tests and test-support modules, and `docs/`. They were checked against every conventions document `devscene.config.json` → `layers[]` names, plus the lessons ledger. 29 run-artifact files excluded from the reviewed diff.

Headline: the layering holds. GraphScene learns only the pending set: the change is in `model` and `engine`, with no harness name. Every flow-host import of GraphScene goes through `graphscene.__all__`. Imports point `commands` → `host` → `records`, and `records` imports no GraphScene. The new record reader `records/readiness.py` follows the reader shape: `Final` constants, the bash reader it reads as, and `RecordError` cases. Every new host module has its rule docstring and its own suite. Prompt templates ship as package data, as `ledger_templates/` already does. One boundary is crossed: `host/loop_prompts.py` reads the unit's `### ` heading from the plan files itself, outside `records`, and raises `ValueError` rather than `RecordError`. So a missing detail file ends the drive as a fault instead of a park.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Move the loop's plan-heading read into `records` with a `RecordError` contract _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Correct `records/config.py`'s rule to count the four keys it reads _(layer: devscene-flow-host)_

## Must Fix

### 1. The loop prompt builder reads the unit's plan heading in `host`, outside `records` and its `RecordError` contract
→ [finding_1.md](feat_entry_loops_budget_stop_arch_review/finding_1.md)

## Should Fix

_None._

## Nice to Have

### 2. `records/config.py`'s rule still says it reads three keys
→ [finding_2.md](feat_entry_loops_budget_stop_arch_review/finding_2.md)
