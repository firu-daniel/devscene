"""Each engine's phase table: which ledger entries each phase graph owns, in template order.

The rule: every ledger id sits in at most one row of an engine's table; a row's graph file is
`<flows>/<flow>.graph.json`; the table is the only list of phase graphs, and
`tests/core_agreement.py` → `CORE_FOR_FLOW` keeps its own flow-to-core rows. That module's check
15 `phase-table` holds each table to `autonomous_pause_and_ledger.md` → `### 1.3 Templates` and to
its graphs. Nothing here reads a file, runs a phase or decides an entry.

Deliberately not covered:
- The engines and ledger ids with no row yet, which hand off to the engine session.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.records.ledger import PLANNING_ENTRIES, LedgerEntry


@dataclass(frozen=True)
class Phase:
    """`flow` is the graph's declared flow and its file's stem; `narration` keeps its trailing
    space."""

    flow: str
    entries: tuple[str, ...]
    narration: str


# The prefix the planning driver already narrates with, so its log lines stay byte-identical.
PLANNING_PHASE: Final = Phase("task_plan_writing", PLANNING_ENTRIES, "[plan-drive] ")

PHASE_TABLES: Final[Mapping[str, tuple[Phase, ...]]] = MappingProxyType({"task": (PLANNING_PHASE,)})
ENGINES: Final = tuple(PHASE_TABLES)

GRAPH_SUFFIX: Final = ".graph.json"

_OPEN: Final = " "


def graph_file(flows: Path, phase: Phase) -> Path:
    return flows / (phase.flow + GRAPH_SUFFIX)


def table_graph_files(flows: Path, table: Sequence[Phase]) -> tuple[tuple[str, Path], ...]:
    """Every row's graph, whichever the run mode skips, so a hash over them covers the table."""
    return tuple((phase.flow, graph_file(flows, phase)) for phase in table)


def owning_phase(table: Sequence[Phase], entry_id: str) -> Phase | None:
    return next((phase for phase in table if entry_id in phase.entries), None)


def first_open_entry(entries: Sequence[LedgerEntry]) -> str | None:
    return next((entry.id for entry in entries if entry.mark == _OPEN), None)
