# Skeptic Review: feat_user_review_statistics_driver

## Context

**Branch:** `feat_user_review_statistics_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, adversarially, in four segments:
- the `devscene-flow-host` row: `host/review_statistics_run.py`, `host/review_statistics_flow.py`, `StatisticsFunctions`' `entry` / `artifact` / `require_change`, `run_single_row`'s `reentry_command` and `worked_in_this_drive`, and `engine_run.py` steps 3, 6, 7 and 9;
- the `cli` graph `user_review_branch_statistics.graph.json`, its `OUTER_LOOP_SCRIPTS` row and `hr_ledger_phases`;
- the `plugin` prose: the canonical ledger document, the user-review core and autonomous fork, the observations and digest modules, and the start command;
- the `general` docs.

39 run-artifact files excluded from the reviewed diff.

**De-duplicated against:** the code review (`harness-runs/code_reviews/feat_user_review_statistics_driver_code_review.md`, Findings 1–4, all applied) and the architecture review (`harness-runs/architecture_branch_reviews/feat_user_review_statistics_driver_arch_review.md`, Finding 1, applied). `phases.parity` is `false`, so no parity review exists and check 2's parity leg did not run. No planning round recorded an incidental finding. No per-task file records an `**Assumption:** ` line.

**Verified, not findings:**
- **Wiring.** Every new runtime name has a caller outside its own module:
  - `run_review_statistics_row` → `engine_run._ROW_RUNNERS`;
  - `unfinished_statistics_paths` → `engine_run._left_by_an_earlier_drive`;
  - `REVIEW_STATISTICS_ENTRY` is in `commit_points._FLIPPABLE_ENTRIES` and `entry_ticks.PUSH_PROBLEMS`;
  - `STATISTICS_UPDATE_ARTIFACT` is a kind in `unit-commit-lib.sh` → `ucl_artifact`, subject `chore: Update branch statistics for <branch>`;
  - `--flip R5s` is accepted by `commit-on-branch.sh` for every artifact kind but `ledger`, `ledger-flip` and `graph-hash`.
- **Hand-offs.** `_unowned_open_entry` hands off at `R5d` while it is open. After the row, step 9 hands off at `R5o`, which no row owns.
- **Re-entry and time budget.** The re-entry rule (`_uncommitted_write`), the tree-check exemption, `require_change` and `first_exempt=not worked_in_this_drive` together cover every interruption case the task prompt lists.
- **Done summary.** Override D's git-log rule reads the right subjects: the round's ledger is committed through `--artifact ledger` (`host/setup_functions.py` → `_LEDGER_ARTIFACT`).
- **No deferral citations.** No deferred-work marker or "prompt point" is cited.

**Headline:** the runtime path is sound. Three net-new prose defects remain in the `plugin` layer. Two are Must Fix **Prose volume** additions that restate rules other sections already apply: the same class as code-review Finding 2, at sites that review did not raise. The third is a Should Fix: the `R5d` flip rule drifts from its `Dd` precedent's wording in a way that contradicts §1.5.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Drop the two "the driver does not run this step for a round" sentences from the observations and digest modules _(layer: plugin)_
2. [ ] **Finding 2** — Drop the Phase D case walk from the start command's driver-started-round paragraph _(layer: plugin)_
3. [ ] **Finding 3** — Word the `R5d` flip's skip arm as its `Dd` precedent words it _(layer: plugin)_

---

## Must Fix

### 1. The observations and digest modules each gained a sentence that the session's ledger-entry rule already makes redundant
→ [finding_1.md](feat_user_review_statistics_driver_skeptic_review/finding_1.md)

### 2. The start command re-walks Phase D's resume cases, which Override G and §1.7 already route
→ [finding_2.md](feat_user_review_statistics_driver_skeptic_review/finding_2.md)

---

## Should Fix

### 3. The `R5d` flip's "its skip included" reads as the `phases.docs` gate, where §1.5 forbids an `[x]`
→ [finding_3.md](feat_user_review_statistics_driver_skeptic_review/finding_3.md)
