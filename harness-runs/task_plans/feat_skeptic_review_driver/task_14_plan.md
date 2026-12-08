### Task 14 — Add the skeptic review row to the task engine's `PHASE_TABLES`

**Goal:** `host/phases.py` → `PHASE_TABLES["task"]` gains `SKEPTIC_REVIEW_PHASE` as its sixth row, so a drive walks Phase C2 after Phase C and hands the engine session off at the ledger's next open entry, `E` or `G`.

**Depends on:**
- Task 4: `records/ledger.py` → `SKEPTIC_REVIEW_ENTRIES = ("C2g", "C2m", "C2f")`.
- Task 8: `host/loop_rows.py` → `SKEPTIC_REVIEW_FLOW = "task_skeptic_review"` in `LOOP_ROWS`, so `host/engine_run.py` → `_ROW_RUNNERS` and its resolved check already cover the flow.
- Task 1: the graph file `cli/templates/scripts/flows/task_skeptic_review.graph.json`, which `graph_file` resolves and every graph-hash digest over the table now includes.
- Tasks 9 and 13: the row's agreement checks and its end-to-end drive exist before it joins the table. Task 9 has added `"task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH)` to `tests/test_core_agreement.py` → `_real_graphs()`, the mapping that suite's real-phase-table cases pass to check 15 `phase-table` (`tests/core_agreement.py` → `phase_table_violations`). Because of that, the new row finds its graph, and check 15 holds it to the ledger template and that graph with no further change to `test_core_agreement.py`. Do not edit that file here. If a real-phase-table case reports `phase-table: flow 'task_skeptic_review' has no graph to check`, Task 9's edit is missing: stop and report it.

**The row.** `SKEPTIC_REVIEW_PHASE: Final = Phase(SKEPTIC_REVIEW_FLOW, SKEPTIC_REVIEW_ENTRIES, "[skeptic-drive] ")`, after `BRANCH_REVIEW_PHASE`.

**What it moves.** Every suite that drives the real `PHASE_TABLES["task"]` over a ledger whose last resolved entry is `C` and whose next is `C2g` now reaches the skeptic row, which would dispatch `skeptic-reviewer`. Those ledgers plant `C2g`, `C2m` and `C2f` `[x]` and an open `E` line after them, so the drive still hands off with no dispatch, now `next: E`. A new engine row changes the graph hash, so after the merge every paused or in-flight run parks once on the graph-change question; that is expected and needs no code.

**Where this task stops.** These belong to other tasks; do not edit their files:
- `tests/test_skeptic_review_drive.py` and `tests/test_branch_review_drive.py`, which pass their own tables;
- `tests/test_engine_run.py`, whose cases pass their own tables (Task 11 edits it);
- the README: Task 15.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_control.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`

**Work:**

- [ ] `phases.py`: add **The row**, importing `SKEPTIC_REVIEW_FLOW` and `SKEPTIC_REVIEW_ENTRIES`, and append it to `PHASE_TABLES["task"]`. The docstring's *"the task engine's from `C2g` on"* becomes *"from `E` on"*.
- [ ] `test_phases.py`: the table equals the six rows in order; `table_graph_files` lists `task_skeptic_review` last; `owning_phase` maps `C2g`, `C2m` and `C2f` to `SKEPTIC_REVIEW_PHASE`, and `E` to `None` (in place of the `C2g` → `None` case). Update its header sentence naming the first entry no row owns.
- [ ] `test_run_driver_command.py`: its ledger plants `C2g`, `C2m`, `C2f` `[x]` and `- [ ] E. …`; every expected `next: C2g` and `hand-off: next C2g` becomes `E`; its header sentence says the skeptic row is resolved too. Append `"task_skeptic_review"` to its `_RUN_FLOWS` tuple after `"task_branch_review"`, so `run_digest(_FLOWS, _RUN_FLOWS)` covers the same seven graphs, in the same order, as the driver's `table_graph_files` over the new table. After each expected `"[run-drive] phase task_branch_review: resolved"` line, add `"[run-drive] phase task_skeptic_review: resolved"`.
- [ ] `test_run_driver_control.py` and `test_run_driver_walk.py`: the same change to each ledger, expected hand-off and header sentence. Make the same two edits in each: append `"task_skeptic_review"` to its `_RUN_FLOWS` tuple after `"task_branch_review"`, and add `"[run-drive] phase task_skeptic_review: resolved"` after every expected `"[run-drive] phase task_branch_review: resolved"` line it has.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` passes, and the same for `tests/test_run_driver_command.py`, `tests/test_run_driver_control.py` and `tests/test_run_driver_walk.py`.
- `grep -n "C2g" devscene-flow-host/tests/test_run_driver_command.py devscene-flow-host/tests/test_run_driver_control.py devscene-flow-host/tests/test_run_driver_walk.py` finds only `[x]` ledger lines.
