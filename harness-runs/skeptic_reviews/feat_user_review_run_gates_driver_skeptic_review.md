# Skeptic Review: feat_user_review_run_gates_driver

## Context

**Branch:** `feat_user_review_run_gates_driver`
**Date:** 2026-12-21
**Reviewed:** the whole branch diff against `origin/dev`, 70 files across the `devscene-flow-host`, `cli`, `plugin` and `general` layers, reviewed adversarially from the diff hunks, with targeted reads of `host/gate_rounds.py`, `records/review_park.py` → `pairs_naming_index`, `host/run_records.py` → `write_park`, `host/setup_functions.py`, the user-review ledger template, `host/ledger_creation.py`, the watcher's headless-QA clause and `--remote-skipped` passing, and `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0`–`### G.5`. 38 run-artifact files excluded from the reviewed diff.

**De-duplicated against:** the committed code review `harness-runs/code_reviews/feat_user_review_run_gates_driver_code_review.md` (findings 1–3, all applied: the hand-off prompt's Run gates claim, the graph description's `flip ticks G`, and `launch_failure` made private again) and the architecture review `harness-runs/architecture_branch_reviews/feat_user_review_run_gates_driver_arch_review.md` (finding 1, applied: `round_cap_exit_park` and `gates_exit_park` in `host/run_gates_run.py` now assemble the park for both engines). `phases.parity` is `false`, so no parity review exists and check 2's parity leg does not apply. The one planning lead (`architecture_reviews/feat_user_review_run_gates_driver/review_0.md`, the `RG` ledgers in `test_user_review_setup_drive.py` and `test_run_driver_command.py`) was already settled by the code review. No task plan records an `**Assumption:** ` line.

**What was checked, and held:**
- **Wiring (check 1).** `run_review_gates_row` is in `host/engine_run.py` → `_ROW_RUNNERS`, and `REVIEW_RUN_GATES_PHASE` is in `host/phases.py` → `PHASE_TABLES` and in `_resolved`. `unfinished_gate_paths` is reached from `_left_by_an_earlier_drive`, `RG` is in `reopen_uncommitted_tick`'s `_RESOLVED_MARKS` and in `flip_ledger_entry`'s `_FLIPPABLE_ENTRIES`, and `read_round_pairs`, `read_open_round_parks` and `RUN_GATES_PARK_LINE` all have callers. The graph is in `OUTER_LOOP_SCRIPTS`, in `validate:graphscene-schema` and in the watcher's plugin-file check (`plan_orchestration_instructions_core.md`). The template and self-adopted copies of the graph and of the watcher are byte-identical (`cmp`).
- **Runtime addresses (check 2).** The paths compose correctly. `review_gate_key(n)` gives `review_<n>`, so the round's plan is `<state_dir>/test_fix_plans/<branch>_review_<n>_round_<j>.md` and its gate label is `review_<n>_round_<j>`. These match the fixes core's `<gate_key>` row. Because the label carries `review_<n>`, `pairs_naming_index` only returns pairs for this round's index.
- **Citations (check 3).** Both `harness-runs/lessons.md` entries that `host/review_gates_run.py` cites exist and say what the docstring claims: "A park is left only by its answer" and "An answered park is archived only once the unit it rules on has landed". The diff carries no deferred-work marker and no prompt-point citation.
- **Divergences (check 4).** The row writes parks with `write_park` instead of `park_once` and reads them back by round line. That passes both legs: `host/ui_test_plan_exits.py` already does the same, for the same stated reason. The other differences from the task run's row — no fix loop and no drive-start publish or restore — both have a reason: the task prompt sends the fixes to the engine session, and a resolved `RG` row runs nothing, exactly as a resolved `G` row does.
- **Runtime behaviour (check 5).**
  - The `fix` arm and the `in-session` answer both end at `gates_end` with `RG` open, and `act_on_review_gates_exit` hands off at `RG`.
  - A pass reaches `flip` only through the lane's `pass` check.
  - A killed answer-mode writer leaves `HEAD`'s text with no entries, so `resolve_gate_round` takes the `answer` arm again. Its plan paths are left out of the tree check only while `RG` is open in `HEAD`.
  - A headless round's `R4` is `[-]` through `--remote-skipped qa`, so engine step 7 does not hand off ahead of `RG`.
  - The not-fixable park's two routes can both be carried out on the round: the writer's revision either becomes the `fix` arm, handed to the engine session, or is committed with its `Park answer consumed:` line and starts the next gate round.

**Headline.** No net-new finding. Every defect class this review owns was checked against the code itself, and nothing the committed reviews left open turned out to be wrong. No probe was run: each conclusion above comes from reading the code and its callers.

## Phase 2 Readiness — Ordered Fix List

No findings.
