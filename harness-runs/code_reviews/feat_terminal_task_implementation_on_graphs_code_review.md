# Code Review: feat_terminal_task_implementation_on_graphs

## Context

**Branch:** `feat_terminal_task_implementation_on_graphs`
**Date:** 2026-12-25
**Reviewed:** the branch diff against `origin/dev`: the commit wrapper's `--leave-out`, the flow host's typed implementation row (`task_files.py`, `set_aside.py`, `terminal_loop.py`, `loop_run.py`, `engine_run.py`), its suites, and the plugin and documentation changes. 32 run-artifact files excluded from the reviewed diff.

The typed run walks the headless run's graph with the same prompt builder, function nodes and commit calls. Two gaps against the task prompt remain, both reproduced by a probe: a redo after a commit with no work drops what the implementer recorded, and a hand edit of the ledger is committed without the documentation naming the case. The tests that accompany the change are present; this review ran no suite, only its own probes. The mechanical sweep (`review-sweep.sh`) exited 0 with no hits, so none became a finding. Every new exported symbol checked has a caller outside its defining file, or is reached through the class or record its module exports. No per-unit review files exist, because per-unit review was off, so nothing was carried over.

- **cli**, no finding: the self-adopted copies are byte-identical to the templates, the `--leave-out` refusals match those of `--plan`, and the header, the usage text, the `REPRO` entry and the tests accompany the flag.
- **plugin**, no finding: the fork's phase list, flip table and commit calls agree with the flow host's hand-over at `A`, and the text checked under the prose rule is instruction its reader acts on.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Name a hand edit of the run's own records as a case the run commits _(layer: devscene-flow-host, general)_
2. [x] **Finding 1** — Keep a task's files when its commit found no work and it is redone in the same call _(layer: devscene-flow-host)_

---

## Must Fix

### 1. A task redone after a commit with no work loses what its implementer recorded, only in a typed run
→ [finding_1.md](feat_terminal_task_implementation_on_graphs_code_review/finding_1.md)

### 2. A user's edit of the flow-progress ledger goes into a task's commit, and the documentation names no such case
→ [finding_2.md](feat_terminal_task_implementation_on_graphs_code_review/finding_2.md)
