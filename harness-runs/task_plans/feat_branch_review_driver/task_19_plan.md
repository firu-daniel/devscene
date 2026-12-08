### Task 19 — Add the branch review row to the task engine's `PHASE_TABLES`

**Goal:** The task engine's phase table gains its fifth row, `BRANCH_REVIEW_PHASE`. It is the flow `task_branch_review`, owning `Bg`, `Bm` and `C`, narrating `[review-drive] `. With it the run driver walks Phases B and C after Phase A2, and hands the engine session off at `C2g`. This is the change that makes the driver load the graph, so it ships after the graph, the functions, the entry, the exits, core agreement and the end-to-end drive exist.

**Depends on:**
- Task 15: `host/loop_rows.py` → `BRANCH_REVIEW_FLOW`. `_ROW_RUNNERS` and the resolved check already cover every flow in `LOOP_ROWS`.
- Task 4: `records/ledger.py` → `BRANCH_REVIEW_ENTRIES` and `CODE_REVIEW_ENTRY`.
- Task 16: check 15 holds the new row to the ledger template's ids. Task 16 owns `devscene-flow-host/tests/test_core_agreement.py` and has it load the shipped `cli/templates/scripts/flows/task_branch_review.graph.json` (Task 1's file) beside the other graphs. This task edits only the phase-table cases below, which change because the row lands here.

**The table rule, restated** (`host/phases.py`'s docstring): every ledger id sits in at most one row; a row's graph file is `<flows>/<flow>.graph.json`; the table is the only list of phase graphs. The template's order is `… A2g, A2f, Bg, Bm, C, C2g …` (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`). A new engine row changes the graph hash: a ledger's recorded digest covers every table graph, so after this branch's merge and re-render every paused or in-flight run parks once on the graph-change question. Nothing here works around that.

**Where this task stops.** It adds the row and brings the tests that pin the table's shape or its hand-off up to it. A planted ledger that leaves `Bg` `[ ]` to exercise some other route now plants `Bg`, `Bm` and `C` `[x]`, and expects `next: C2g` — never a weaker assertion. The README is Task 20's and the docs Task 22's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_core_agreement.py` — the phase-table cases that read the default `PHASE_TABLES`
- `devscene-flow-host/tests/test_engine_run.py`, `devscene-flow-host/tests/test_run_driver_command.py`, `devscene-flow-host/tests/test_run_driver_walk.py`, `devscene-flow-host/tests/test_run_driver_control.py`, and `devscene-flow-host/tests/drive_scripts.py` where it plants the same ledger — the cases expecting a hand-off at `Bg`

**Work:**

- [ ] `phases.py`: import `BRANCH_REVIEW_FLOW` and the two ledger names. Add `BRANCH_REVIEW_PHASE: Final = Phase(BRANCH_REVIEW_FLOW, (*BRANCH_REVIEW_ENTRIES, CODE_REVIEW_ENTRY), "[review-drive] ")` and append it to `PHASE_TABLES["task"]` after `ARCHITECTURE_REVIEW_PHASE`. The docstring's *"Deliberately not covered"* line becomes *"the task engine's from `C2g` on"*.
- [ ] `tests/test_phases.py`:
  - the task-table case expects the five rows in order, its name naming the branch review;
  - the graph-files case lists five files;
  - add a case that the branch review row owns `Bg`, `Bm` and `C` and nothing else.
- [ ] The listed suites: every case asserting `next: Bg`, `next_entry == "Bg"` or `hand-off: next Bg` over a ledger whose `Bg` is `[ ]` now plants `Bg`, `Bm` and `C` `[x]`, and asserts `C2g` in the same place. Update each module docstring's sentence naming the `Bg` hand-off. Find them with `grep -rn "Bg" devscene-flow-host/tests/`. A case whose subject is the old hand-off itself keeps its intent, asserting the new one.
- [ ] Every other test whose expected result changes because `PHASE_TABLES["task"]` gains a fifth row. `tests/core_agreement.py` → `phase_table_violations(repo_root, graphs, *, tables=PHASE_TABLES, …)` reports `tables.task[<i>]` … `has no graph to check` for every row whose flow is missing from `graphs`, and the run driver hashes and loads every table graph:
  - `tests/test_core_agreement.py` → `test_a_row_with_no_graph_is_found`: add the fifth expected violation, `Violation("tables.task[4]", "phase-table: flow 'task_branch_review' has no graph to check")`, after `tables.task[3]` and before `setup.task[0]`.
  - `tests/test_core_agreement.py` → `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found`: add `"task_branch_review": load_graph_file(<shipped graph>)` to each explicit graph mapping, after `"task_architecture_review"`, so each still expects its single violation. `<shipped graph>` is the module constant Task 16 added for `_FLOWS / "task_branch_review.graph.json"`; if it added none, add `_BRANCH_REVIEW_GRAPH = _FLOWS / "task_branch_review.graph.json"` beside `_ARCH_GRAPH`. Add the same entry to `_real_graphs()` if Task 16 has not already added it there.
  - The `_RUN_FLOWS` tuple of `tests/test_run_driver_command.py`, `tests/test_run_driver_walk.py` and `tests/test_run_driver_control.py`: append `"task_branch_review"` after `"task_architecture_review"`, so `run_digest(_FLOWS, _RUN_FLOWS)` and each suite's planted flows directory match the graphs the driver now hashes and loads.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` passes.
- `grep -rn "next: Bg\|next Bg\|\"Bg\")" devscene-flow-host/tests/` finds no case still expecting the old hand-off.
- Each edited suite passes when run alone with the same command form: `tests/test_core_agreement.py`, `tests/test_engine_run.py`, `tests/test_run_driver_command.py`, `tests/test_run_driver_walk.py` and `tests/test_run_driver_control.py`, each one this task edits.

**Deviations from plan:**
- `tests/drive_scripts.py` plants no ledger, so it has no `Bg` case to change. Its `run_digest` docstring example now names `task_branch_review` as a sixth flow, because the five-flow digest it gave no longer meets an `unchanged` gate against the default table.
- `tests/test_engine_run.py` passes an explicit four-row `_REVIEW_TABLE` and never reads `PHASE_TABLES`. Its `_REVIEW_LEDGER` still plants `Bg`, `Bm` and `C` `[x]` plus a `C2g` `[ ]` line and asserts `C2g`, as the plan asks.
- In the three run-driver suites, the default-table drives now resolve the fifth row, so each expected `[run-drive]` log gains a `[run-drive] phase task_branch_review: resolved` line before the hand-off.
- The grep in `**Verification:**` still matches `tests/test_phases.py` → `test_the_branch_review_row_owns_bg_bm_and_c_and_nothing_else` (`owning_phase(…, "Bg") == BRANCH_REVIEW_PHASE`). That is the new ownership case, not an old hand-off.
