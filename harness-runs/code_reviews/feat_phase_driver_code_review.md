# Code Review: feat_phase_driver

## Context

**Branch:** `feat_phase_driver`
**Date:** 2026-12-03
**Reviewed:** the whole branch diff against `origin/dev`, 65 files (+3650 / −857). It covers:

- **Write protection and the commit wrapper:** `<scriptsDir>/flows` write protection and the job-surfaces refusal (Task 1); the `graph-hash` artifact kind in `commit-on-branch.sh` and `unit-commit-lib.sh` (Task 2).
- **Plugin prose:** the `- graph-hash:` ledger line and the run driver's name in the plugin prose (Task 3).
- **GraphScene:** a `RoundResume` that carries counters (Task 4).
- **Flow host:** the graph-hash and ledger-entry readers (Task 5); the phase table and check 15 (Task 6); the graph-change gate (Task 7); the planning entry's rebuild, writer-pair exclusion and resolved check (Task 8); `run_engine` (Task 9); `devscene-run-driver` and the dropped session cap (Task 10); the flow host README (Task 11).
- **Watcher:** it now launches `--engine task` and reads `next:` (Task 12).
- **Catch-all:** the re-rendered self-adopted scripts (Task 13) and the documents of record (Task 14).

26 run-artifact files excluded from the reviewed diff.

**Tests.** Every new module ships with its suite: `test_phases.py`, `test_graph_hash.py`, `test_graph_change.py`, `test_engine_run.py`, `test_run_driver_command.py` and the renamed `test_run_driver_control.py` / `test_run_driver_walk.py`. Existing suites were extended where they apply: `test_ledger.py`, `test_resume.py`, `test_planning_entry.py`, `test_core_agreement.py` for check 15, and `graphscene/tests/engine/test_walker.py` and `test_walk_state.py`. On the CLI side: `cli/test/flows-protection.test.mjs`, which reads fixed files and is not a tree-reading test, so it owes no `treeGuards` entry; the watcher suite's `next:` / `done` / answered-park cases; and `HR_FLOW_HOST_DRIVER` pinned against `[project.scripts]`. The retired `test_core_limits.py` and `test_planning_driver_command.py` went with their modules. This review ran no suite.

**Sweep and wiring.** The Pass 0 sweep (`review-sweep.sh`) exited `0`: 0 hits, 0 findings. Half (b) found every new public symbol in `host/` and `records/` called from outside its defining file, or reached through the wired `check_graphs` / `run_engine` entry points. `scripts/` matches `cli/templates/scripts/` byte for byte for the changed scripts.

**Pass 2.** The per-unit findings root, `harness-runs/task_plan_point_reviews/feat_phase_driver_task_plan/`, does not exist, so Pass 2 had nothing to reconcile.

**Leads checked.** The planning rounds' incidental leads were checked against the diff and none was filed. The one non-cosmetic lead was that a `stop` answer's consumed index is never reported on exit `2`. That matches the story's choice that `stop` fails the run, and a re-launch fails it again rather than re-parking, as the lessons ledger's *"A park the run cannot honour on resume is not a park"* asks.

**Parity.** `phases.parity` is `false`, so no parity check ran.

Two Should Fix findings remain, plus one decision owed to the maintainer, returned as a question.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Give the ledger's open mark and the graph-file suffix one owner each and import them _(layer: devscene-flow-host)_
2. [ ] **Finding 1** — Let the graph-change gate's answer word skip a `Q<k>` label and copied decoration _(layer: devscene-flow-host)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The graph-change gate reads a `Q1:`-labelled or decorated answer as neither `continue` nor `stop`, and re-parks
→ [finding_1.md](feat_phase_driver_code_review/finding_1.md)

### 2. The ledger's open mark and the graph-file suffix are retyped in second modules instead of imported from one owner
→ [finding_2.md](feat_phase_driver_code_review/finding_2.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from and this section is empty.
