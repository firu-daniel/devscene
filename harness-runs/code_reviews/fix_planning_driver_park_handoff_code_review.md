# Code Review: fix_planning_driver_park_handoff

## Context

**Branch:** `fix_planning_driver_park_handoff`
**Date:** 2026-11-30
**Reviewed:** the whole branch diff against `origin/dev`: 18 files. They cover the watcher's stop-arm archive in `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run` and its suite (Task 1); the writers' `questions` first-line convention in both agent definitions and both return schemas (Task 2); delivery-gated `consumed` through `CorePromptBuilder.consumed_dispatch` and `_RoundRecorder.delivered` (Task 3); the second `consumed:` stop line in `commands/planning_driver.py` → `answer` (Task 4); the heading-then-detail ask park in `host/run_exits.py` → `_ask` and the end-to-end control cases (Task 5); and the stop-line documentation in `devscene-flow-host/README.md`, `docs/watcher.md` and `docs/flow-graph-walker.md` (Task 6). 15 run-artifact files excluded from the reviewed diff.

**Sweep (Pass 0).** `review-sweep.sh` exited `0` with no hits, so no finding came from it. The new-exported-symbol caller check found every new symbol wired: `CorePromptBuilder.consumed_dispatch` is read by `planning_run.py` → `_RoundRecorder.run`; `QUESTION_HEADING` and `QUESTION_BODY` are used by `run_exits.py` → `_ask`; and the removed `QUESTION_SECTION` has no remaining reader. `Completed`, newly imported in `planning_run.py`, is in `graphscene.__all__`.

**`plugin` layer (clean pass, `.claude/context/plugin.md`).** Task 2 changes the documented contract of the `questions` return field in `plugin/agents/task-plan-writer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/schemas/task-plan-writer.return.json` and `plugin/schemas/ui-tests-plan-writer.return.json`: an item's first line is now the decision needed, which becomes its heading. Under `## Wires: dispatch in, return out`, no field name, outcome value or field order changed; only the `questions` prose and the schema `description` moved, and the two agree (each schema reads "its first line the decision needed", and each agent's `### Return fields` bullet says the same, then adds the detail lines). Under `## Verifying a change in this layer`, the readers were re-derived with `grep -rn "questions"` over `devscene-flow-host/src/` and `cli/templates/scripts/`, plus a grep for `` `task-plan-writer.questions` `` / `` `ui-tests-plan-writer.questions` `` and `questions` items across `plugin/`. Every reader is consistent with the first line as heading. `devscene-flow-host/src/devscene_flow_host/host/run_exits.py` → `_ask` is the one code reader: it partitions each item at its first newline and renders `QUESTION_HEADING` = `"## Q{k} — {first}"`. The headless reroutes, `plugin/instructions/task_plan_writing_instructions_autonomous.md` → ``### `<escalate>` / `<ask>` — the headless clarification reroute`` and `plugin/instructions/user_review_fixes_instructions_autonomous.md` (its `<ask>` binding row), write one `## Q<k>` section per item in the canonical `## Q<k> — <decision needed>` form of `task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format (canonical, single source of truth)`, which the new first line now supplies. The supervised and semi-autonomous sites (`task_plan_writing_instructions_core.md`, `task_plan_writing_instructions_semi_autonomous.md`, `qa_test_instructions.md`, `user_review_fixes_instructions_core.md`, `user_review_fixes_instructions_semi_autonomous.md`) relay each item verbatim, which a heading-first item does not change. The `cli/templates/scripts/` hits (`remote-run.sh`'s `open_questions`, the `questions` outcome keys in `flows/task_plan_writing.graph.json`) read question files or route on the outcome, not the items' text. So no reader needed a finding.

**Tests.** Every changed module ships with an accompanying test. This review ran no suite; whether they pass is for the Run gates phase to establish. The watcher suite covers a delivered pause (local, plus a two-pass resume confirming the hand-off's engine session sees no top-level copy of the pair), a delivered park, an unreadable `consumed:` line, and a job-mode delivered pause, so every execution mode the failure reaches is covered. The Python suites cover `answer`'s two-line stop, `consumed_dispatch`, an undelivered writer reporting nothing (both `run_planning` and the end-to-end drive), and the heading-then-detail park.

**Probe.** `bash scripts/scratch-run.sh harness-runs/scratch/stop_line_split.py` ran the stop arm's `"${pd_out%%$'\n'*}"` / `"${pd_out#*$'\n'}"` split under `/bin/bash` 3.2.57. It gave `stop=[stopped: pause] consumed=[consumed: 2 3]` for a two-line stop and `consumed=[]` for a one-line stop, which shows the split holds on the plugin's bash floor.

**Parity.** `phases.parity` is `false`; no parity review applies.

**Pass 2.** The per-unit findings root `harness-runs/task_plan_point_reviews/fix_planning_driver_park_handoff_task_plan/` does not exist, because per-unit review was off, so there is nothing to carry over. No planning round recorded an `## Incidental findings (not gating)` lead.

Two findings remain, neither of them Must Fix.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Define the exit-`0` row's `consumed:` indices as the pairs delivered to a writer, in the README and in `docs/watcher.md` _(layer: devscene-flow-host, general)_
2. [ ] **Finding 1** — Share one archive-and-drop helper between `planning_driver_run`'s stop and hand-off arms _(layer: cli)_

---

## Must Fix

None.

---

## Should Fix

### 1. `planning_driver_run`'s new stop arm copies the hand-off arm's archive-and-drop sequence instead of sharing it
→ [finding_1.md](fix_planning_driver_park_handoff_code_review/finding_1.md)

---

## Nice to Have

### 2. The exit-`0` row of the driver's exit table, in both `devscene-flow-host/README.md` and `docs/watcher.md`, still defines a hand-off's `consumed:` indices as the pairs appended to a writer, not the pairs delivered to one
→ [finding_2.md](fix_planning_driver_park_handoff_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
