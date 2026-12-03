### Task 6 — Add the task engine's phase table, held to the ledger template by check 15

**Goal:** Declare, in one place in the flow host, which ledger entries each phase graph owns, so the run driver can sequence phases from the ledger. Add a dev-time check that holds the table to the ledger template and to the graphs. Only the task engine's planning row exists on this branch; later phase items add their rows here.

**Depends on:** Task 5, which produces `records/ledger.py` → `PLANNING_ENTRIES` (already there: `("P1", "P2", "P3")`), `LedgerEntry(id: str, mark: Literal["x", "-", " "])` and `read_ledger_entries(...)`. This task's helpers take `LedgerEntry` values and never read the ledger themselves.

**The contract this task produces.** Task 9 (`run_engine`), Task 10 (the command) and Task 7 (which files are hashed) consume it.

- **`host/phases.py` (new) → `Phase`:** a frozen dataclass, `Phase(flow: str, entries: tuple[str, ...], narration: str)`.
  - `flow` is the graph's declared flow and the stem of its file.
  - `entries` are the ledger ids the row owns, in template order.
  - `narration` is the row's log prefix, including its trailing space.
- **`PLANNING_PHASE: Final = Phase("task_plan_writing", PLANNING_ENTRIES, "[plan-drive] ")`.** The prefix is today's, so planning's log lines stay byte-identical.
- **`PHASE_TABLES: Final[Mapping[str, tuple[Phase, ...]]] = MappingProxyType({"task": (PLANNING_PHASE,)})`**, keyed by engine. `ENGINES: Final = tuple(PHASE_TABLES)`.
- **`GRAPH_SUFFIX: Final = ".graph.json"`** and **`graph_file(flows: Path, phase: Phase) -> Path`**, which returns `flows / (phase.flow + GRAPH_SUFFIX)`.
- **`table_graph_files(flows: Path, table: Sequence[Phase]) -> tuple[tuple[str, Path], ...]`**: the `(flow, path)` pairs in table order. This is exactly the argument Task 5's `read_graph_hash` takes, so the hash covers every graph of the table, whichever the run mode skips.
- **`owning_phase(table, entry_id) -> Phase | None`.**
- **`first_open_entry(entries: Sequence[LedgerEntry]) -> str | None`**: the first entry whose mark is `" "`, else `None`.

**What this task does not do.** It runs no phase and decides no entry; that is Task 9's `host/engine_run.py`. It reads no file. The check lives in the suite's `core_agreement.py`, a dev-time check that is never shipped, as that module's header says.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py` (new).
- `devscene-flow-host/tests/test_phases.py` (new).
- `devscene-flow-host/tests/core_agreement.py` — check 15 `phase-table`.
- `devscene-flow-host/tests/test_core_agreement.py` — its cases.

**Work:**

- [ ] `phases.py`: write the module above in the `host` layer, importing `records.ledger` and the standard library only. Its docstring's *"The rule:"* states:
  - every ledger id sits in at most one row of an engine's table;
  - a row's graph file is `<flows>/<flow>.graph.json`;
  - the table is the only list of phase graphs, and `CORE_FOR_FLOW` keeps its own flow-to-core rows.

  *"Deliberately not covered"*: the engines and ledger ids with no row yet, which hand off to the engine session.
- [ ] `core_agreement.py`: add check 15 `phase-table` as a new public function, `phase_table_violations(repo_root: Path, graphs: Mapping[str, FlowGraph]) -> list[Violation]`. For each engine of `PHASE_TABLES`, in key order:
  - the engine's template block exists in `LEDGER_DOC` → `### 1.3 Templates`. `task` reads the `**Task engine**` block through the existing `_TASK_ENGINE` reader; any other engine with no block is a finding;
  - each row's `flow` is a key of `CORE_FOR_FLOW`;
  - each row entry is an id of that block;
  - no id is in two rows;
  - the row's graph is in `graphs`;
  - every `RouteEdge.ledger` of the row's graph is one of the row's entries.

  Report each finding at `tables.<engine>[<i>]` or `tables.<engine>[<i>].entries[<j>]`, its reason opening `phase-table: `. Extend the module docstring's check list with 15, and keep *"An owner document, section or phrase that yields nothing is a finding, never an empty pass"* true for the new check.
- [ ] `test_core_agreement.py`:
  - **The real case:** the shipped table against `cli/templates/scripts/flows/task_plan_writing.graph.json`, loaded with `load_graph_file`, and the real `plugin/` returns no finding. That is reading tracked files as test input, which the testing bar permits.
  - **Planted cases, each asserting its exact violation:** a row whose flow has no `CORE_FOR_FLOW` entry; an entry not in the template; an id in two rows; a graph routing `ledger: "P1"` from a row that does not own it; a missing template block; a table whose row's `flow` has no key in the `graphs` mapping passed in, asserting the exact `phase-table: ` violation at `tables.<engine>[<i>]`. That is one planted case per clause of check 15. Plant them by passing a substitute table, so make the table a keyword parameter defaulting to `PHASE_TABLES`.
- [ ] `test_phases.py`: open with the rule. Cover:
  - `graph_file` and `table_graph_files` paths for the task table;
  - `owning_phase` for `P2` (the planning row) and for `A` (`None`);
  - `first_open_entry` over planted `LedgerEntry` tuples: all resolved gives `None`; `P0` and `P1` resolved with `P2` open gives `P2`; a `-` entry is skipped.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_phases.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` pass.
- `phases.py` is the only place `"task_plan_writing"` appears as a table row, and `commands/planning_driver.py`'s own `FLOW` constant is left for Task 10 to remove.

**Deviations from plan:**

- A missing template block belongs to the engine, not to a row, so check 15 reports it at `tables.<engine>`, a third path form beside the plan's two. Its reason is `phase-table: <LEDGER_DOC> yields no '<engine>' engine template block; refusing to pass without it`. While the block is missing, the entry-in-template comparison is skipped for that engine. Every other clause still runs.
- The `RouteEdge.ledger` clause also reads `FunctionNode` outcomes, besides `DispatchNode` and `RoundNode`, because a function node's route can carry a ledger too. Each such finding is reported at `tables.<engine>[<i>]`, and its reason names `nodes.<id>.outcomes.<outcome>`.
- Two cases were added beyond the plan's list: an engine with no `_ENGINE_BLOCKS` row (`other`) refuses to pass, and the real table is checked against unchanged planted documents. The id-in-two-rows case passes a copy of the graph with its `ledger` keys removed, so the route clause adds no finding of its own.
