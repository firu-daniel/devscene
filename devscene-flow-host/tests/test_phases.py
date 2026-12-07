"""The rule this file exists to enforce: a phase row's graph file is `<flows>/<flow>.graph.json`,
`table_graph_files` gives every row's `(flow, path)` in table order, `owning_phase` finds the row
owning a ledger id or `None`, and `first_open_entry` gives the first entry whose mark is `" "`,
skipping `x` and `-`, or `None` when every entry is resolved. The task engine's table is the
planning row then the implementation row, which owns `A` alone. `SETUP_TABLES` keys the same
engines as `PHASE_TABLES`, the task engine's one setup row being `task_setup`, and a setup row's
graph file is listed ahead of the table's when the two are joined.

Every path and entry is planted literally; every expected value is written from the rules in the
task plan, never taken from the output of the code under test.

Deliberately not covered:
- The table's agreement with the ledger template and the graphs: `tests/test_core_agreement.py`
  → check 15 `phase-table`.
"""

from pathlib import Path

from devscene_flow_host.host.phases import (
    IMPLEMENTATION_PHASE,
    PHASE_TABLES,
    PLANNING_PHASE,
    SETUP_FLOWS,
    SETUP_TABLES,
    Phase,
    first_open_entry,
    graph_file,
    owning_phase,
    table_graph_files,
)
from devscene_flow_host.records.ledger import LedgerEntry

_FLOWS = Path("/repo/scripts/flows")


def test_a_rows_graph_file_is_its_flow_with_the_graph_suffix() -> None:
    assert graph_file(_FLOWS, PLANNING_PHASE) == Path(
        "/repo/scripts/flows/task_plan_writing.graph.json"
    )


def test_the_task_tables_graph_files_are_every_row_in_order() -> None:
    assert table_graph_files(_FLOWS, PHASE_TABLES["task"]) == (
        ("task_plan_writing", Path("/repo/scripts/flows/task_plan_writing.graph.json")),
        ("task_implementation", Path("/repo/scripts/flows/task_implementation.graph.json")),
    )


def test_the_task_engines_setup_row_is_task_setup() -> None:
    assert SETUP_TABLES["task"] == (Phase("task_setup", (), "[setup-drive] "),)


def test_the_setup_tables_hold_the_phase_tables_engines() -> None:
    assert set(SETUP_TABLES) == set(PHASE_TABLES)


def test_the_setup_flows_are_every_setup_rows_flow() -> None:
    assert SETUP_FLOWS == frozenset({"task_setup"})


def test_setup_then_table_lists_the_setup_graph_first() -> None:
    assert table_graph_files(_FLOWS, SETUP_TABLES["task"] + PHASE_TABLES["task"]) == (
        ("task_setup", Path("/repo/scripts/flows/task_setup.graph.json")),
        ("task_plan_writing", Path("/repo/scripts/flows/task_plan_writing.graph.json")),
        ("task_implementation", Path("/repo/scripts/flows/task_implementation.graph.json")),
    )


def test_the_planning_row_owns_p2() -> None:
    assert owning_phase(PHASE_TABLES["task"], "P2") == PLANNING_PHASE


def test_the_implementation_row_owns_a() -> None:
    assert owning_phase(PHASE_TABLES["task"], "A") == IMPLEMENTATION_PHASE


def test_the_implementation_row_owns_a_and_nothing_else() -> None:
    assert IMPLEMENTATION_PHASE == Phase("task_implementation", ("A",), "[impl-drive] ")


def test_an_id_no_row_owns_has_no_phase() -> None:
    assert owning_phase(PHASE_TABLES["task"], "P0") is None


def test_every_entry_resolved_has_no_open_entry() -> None:
    entries = (LedgerEntry("P0", "x"), LedgerEntry("P1", "-"), LedgerEntry("P2", "x"))

    assert first_open_entry(entries) is None


def test_the_first_open_entry_follows_the_resolved_ones() -> None:
    entries = (
        LedgerEntry("P0", "x"),
        LedgerEntry("P1", "x"),
        LedgerEntry("P2", " "),
        LedgerEntry("P3", " "),
    )

    assert first_open_entry(entries) == "P2"


def test_a_skipped_entry_is_not_open() -> None:
    entries = (LedgerEntry("P0", "x"), LedgerEntry("P1", "-"), LedgerEntry("P2", " "))

    assert first_open_entry(entries) == "P2"
