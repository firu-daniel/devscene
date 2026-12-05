# Code Review: feat_entry_loops_budget_stop

## Context

**Branch:** `feat_entry_loops_budget_stop`
**Date:** 2026-12-05
**Reviewed:** the whole branch diff against `origin/dev`: 63 files, 5337 insertions and 189 deletions. I reviewed it in five segments, each against the conventions document of the layer it sits in, plus `harness-runs/lessons.md`:

- **cli:** the watcher's `stopped: budget` → `deadline` classification, `remote-run.sh`'s `deadline` chain and `harness-run-lib.sh`'s `status.json` vocabulary, with their `cli/test` cases. The self-adopted `scripts/` copies are byte-identical to the templates.
- **graphscene:** `RunSignals.pause_requested(pending)`.
- **devscene-flow-host records:** `records/readiness.py`, `records/unit_heading.py` and `records/config.py` → `layers`.
- **devscene-flow-host host:** `host/time_budget.py`, `run_control.py`, `planning_run.py` / `run_exits.py`'s budget stop, `commit_points.py` → `commit_unit`, `entry_loop.py`, `loop_prompts.py` with its `loop_templates/`, `loop_entry.py`, `loop_run.py` and `loop_exits.py`, plus the canonical graph generator `tests/entry_loop_graph.py` and the suites.
- **general:** the `docs/` records of the decisions.

32 run-artifact files excluded from the reviewed diff.

**Headline.**

- **Tests.** Every new module has its own suite, and every new test file opens with its rule. The budget stop is asserted end to end: the planning row in `test_planning_run.py` / `test_run_exits.py`, the loop row in `test_entry_loop_graph.py` / `test_loop_run.py`, the watcher in `cli/test/watcher-planning-driver.test.mjs`, and the chain in `cli/test/remote-run.test.mjs` and `cli/test/watcher-remote-job.test.mjs`. Whether they pass is the Run gates phase's to establish; this review ran no suite.
- **Pass 0 sweep.** `review-sweep.sh` exited 0 with no hits, so no hit became a finding.
- **Caller check.** Every new public name has a call site outside its defining file within the layer paths. `run_entry_loop`, `act_on_loop_exit` and `loop_resolved` are called only from their suites. The story index's `## Context` → **Not this branch's work** assigns their `_ROW_RUNNERS` wiring to each phase's own item.
- **Parity.** Not reviewed: `phases.parity` is `false`.

**Configuration note.** This checkout has no local `dev` branch, so the sweep document was read from `origin/dev:.claude/review-sweep.md`.

**Per-unit reconciliation.** Two-pass mode was requested, but the per-unit findings root `harness-runs/task_plan_point_reviews/feat_entry_loops_budget_stop_task_plan/` does not exist. Pass 2 found nothing to reconcile.

**What is left.** The three findings below, all Should Fix. One open decision is returned as a question, not filed as a finding: an answered `commit` park on a loop row re-runs only the commit node. In a GitHub job, the next job's checkout does not carry the unit's uncommitted implementer work, because the remote state bundle carries only `planning/` (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_planning_paths`). So the resumed `commit_entry` can land an index-only commit that ticks the entry `[x]`. `unit_landed_wrong_reason` accepts that commit, and the canonical unit loop treats `staged: index-only` as a notice rather than a halt. This was confirmed by reading those sources; no probe was run.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Name `read_unit_heading` in the flow host's README `records` row and **Records.** paragraph _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Correct `loop_exits.py`'s rule: a STOP or an undelivered halt can fall inside a unit _(layer: devscene-flow-host)_
3. [x] **Finding 1** — Move the loop's escalation and refused park bodies into `loop_templates/` package data _(layer: devscene-flow-host)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The loop's park bodies are Markdown documents assembled from string literals in `host/loop_exits.py`, not package-data templates
→ [finding_1.md](feat_entry_loops_budget_stop_code_review/finding_1.md)

### 2. `host/loop_exits.py`'s rule says every loop stop falls at `pick` after a commit, but a STOP or an undelivered halt can fall inside a unit
→ [finding_2.md](feat_entry_loops_budget_stop_code_review/finding_2.md)

### 3. The flow host's README never names `read_unit_heading`, the `records` reader this branch added for a loop unit's heading
→ [finding_3.md](feat_entry_loops_budget_stop_code_review/finding_3.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section is empty.
