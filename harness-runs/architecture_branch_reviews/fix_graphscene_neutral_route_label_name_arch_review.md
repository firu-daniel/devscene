# Architecture review — fix_graphscene_neutral_route_label_name

## Context

Branch `fix_graphscene_neutral_route_label_name`, reviewed 2026-12-31 against `origin/dev`: the rename of GraphScene's route label to `milestone` across `graphscene/`, the shipped graphs and `flow-walker.sh` under `cli/templates/scripts/`, `devscene-flow-host/`, the self-adopted copies under `scripts/` and the root documentation. 16 run-artifact files excluded from the reviewed diff. The layering holds: `MilestonePassage` is defined in `model`, encoded in `adapters`, produced in `engine` and exported through both `__all__` lists; the flow host reaches it only through `graphscene`'s public surface; the translation to DevScene's `ledger: <id>` line and `["ledger", …]` record stays in the host; both version raises landed with their tests; no alias remains; and the copies under `scripts/` match their templates. One Should Fix: six shipped graphs still describe themselves by the old format and, in four, by the old key. `.claude/context/graphscene.md` still states format 6 and walk-state version 3; the story plan's scope register already records that, so it is not raised here.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Six graph descriptions still name format 6 and the ledger edge _(layer: cli, general)_

## Should Fix

### 1. Six graph descriptions still name format 6 and the ledger edge

→ [finding_1.md](fix_graphscene_neutral_route_label_name_arch_review/finding_1.md)
