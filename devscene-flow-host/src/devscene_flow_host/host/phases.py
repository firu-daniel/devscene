"""Each engine's phase table: which ledger entries each phase graph owns, in template order.

The rule: every ledger id sits in at most one row of an engine's table; a row's graph file is
`<flows>/<flow>.graph.json`; the table is the only list of phase graphs, and
`tests/core_agreement.py` → `CORE_FOR_FLOW` keeps its own flow-to-core rows. That module's check
15 `phase-table` holds each table to `autonomous_pause_and_ledger.md` → `### 1.3 Templates` and to
its graphs. Nothing here reads a file, runs a phase or decides an entry.
- `SETUP_TABLES` holds each engine's setup rows, keyed as `PHASE_TABLES` is. A setup row owns no
  ledger entry, runs on every launch — after the graph-change gate when the ledger is the run's or
  the active round's own, before it otherwise, the setup row then writing the ledger — and its graph
  file follows the same `<flows>/<flow>.graph.json` rule.
- The `docs` engine has no ledger: its setup row writes none, and its one phase row, which writes
  the documents, then the `INDEX`, and ends with the run's section of the run summary, owns no
  entry and is walked on every launch.
- Neither engine's interactive-test fixes row owns an entry either: the interactive-tests row before
  it owns `E` or `R4`, and the two take turns while a failed round's findings are fixed.

Deliberately not covered:
- The ledger ids with no row: the screen's `P0` and `R0`, which the setup row writes.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.fix_item_row import FIX_ITEMS_FLOW
from devscene_flow_host.host.fix_plan_graph import FIX_PLANNING_FLOW
from devscene_flow_host.host.interactive_tests_flow import (
    INTERACTIVE_TESTS_FLOW,
    REVIEW_INTERACTIVE_TESTS_FLOW,
)
from devscene_flow_host.host.loop_rows import (
    ARCHITECTURE_REVIEW_FLOW,
    BRANCH_REVIEW_FLOW,
    IMPLEMENTATION_FLOW,
    PARITY_REVIEW_FLOW,
    SKEPTIC_REVIEW_FLOW,
)
from devscene_flow_host.host.review_complete_flow import REVIEW_COMPLETE_FLOW
from devscene_flow_host.host.review_digest_flow import REVIEW_DIGEST_FLOW
from devscene_flow_host.host.review_docs_flow import REVIEW_DOCS_FLOW
from devscene_flow_host.host.review_observations_flow import REVIEW_OBSERVATIONS_FLOW
from devscene_flow_host.host.review_statistics_flow import REVIEW_STATISTICS_FLOW
from devscene_flow_host.host.test_round_fixes import (
    REVIEW_TEST_ROUND_FIXES_FLOW,
    TEST_ROUND_FIXES_FLOW,
)
from devscene_flow_host.host.ui_test_plan_dispatch import UI_TEST_PLAN_FLOW
from devscene_flow_host.records.ledger import (
    ARCHITECTURE_REVIEW_ENTRIES,
    BRANCH_REVIEW_ENTRIES,
    CLARIFICATION_DIGEST_ENTRY,
    CODE_REVIEW_ENTRY,
    DOCS_ENGINE,
    DOCS_ENTRY,
    FIX_IMPLEMENTATION_ENTRY,
    FIX_PLANNING_ENTRIES,
    IMPLEMENTATION_ENTRY,
    OBSERVATIONS_ENTRY,
    OPEN_VALUE,
    PARITY_REVIEW_ENTRIES,
    PLANNING_ENTRIES,
    QA_ENTRY,
    REVIEW_DIGEST_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_QA_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    RUN_COMPLETE_ENTRY,
    RUN_GATES_ENTRY,
    SKEPTIC_REVIEW_ENTRIES,
    STATISTICS_ENTRY,
    TASK_ENGINE,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_ENGINE,
    USER_REVIEW_RUN_GATES_ENTRY,
    LedgerEntry,
)


@dataclass(frozen=True)
class Phase:
    """`flow` is the graph's declared flow and its file's stem; `narration` keeps its trailing
    space."""

    flow: str
    entries: tuple[str, ...]
    narration: str


# The prefix the planning driver already narrates with, so its log lines stay byte-identical.
PLANNING_PHASE: Final = Phase("task_plan_writing", PLANNING_ENTRIES, "[plan-drive] ")

IMPLEMENTATION_PHASE: Final = Phase(IMPLEMENTATION_FLOW, (IMPLEMENTATION_ENTRY,), "[impl-drive] ")

PARITY_REVIEW_PHASE: Final = Phase(PARITY_REVIEW_FLOW, PARITY_REVIEW_ENTRIES, "[parity-drive] ")

ARCHITECTURE_REVIEW_PHASE: Final = Phase(
    ARCHITECTURE_REVIEW_FLOW, ARCHITECTURE_REVIEW_ENTRIES, "[arch-drive] "
)

BRANCH_REVIEW_PHASE: Final = Phase(
    BRANCH_REVIEW_FLOW, (*BRANCH_REVIEW_ENTRIES, CODE_REVIEW_ENTRY), "[review-drive] "
)

SKEPTIC_REVIEW_PHASE: Final = Phase(SKEPTIC_REVIEW_FLOW, SKEPTIC_REVIEW_ENTRIES, "[skeptic-drive] ")

INTERACTIVE_TESTS_PHASE: Final = Phase(INTERACTIVE_TESTS_FLOW, (QA_ENTRY,), "[tests-drive] ")

TEST_ROUND_FIXES_PHASE: Final = Phase(TEST_ROUND_FIXES_FLOW, (), "[testfixes-drive] ")

RUN_GATES_PHASE: Final = Phase("task_run_gates", (RUN_GATES_ENTRY,), "[gates-drive] ")

DOCS_SURVEY_PHASE: Final = Phase("task_docs_survey", (DOCS_ENTRY,), "[docs-drive] ")

STATISTICS_PHASE: Final = Phase("task_branch_statistics", (STATISTICS_ENTRY,), "[stats-drive] ")

OBSERVATIONS_PHASE: Final = Phase(
    "task_improvement_observations", (OBSERVATIONS_ENTRY,), "[obs-drive] "
)

CLARIFICATION_DIGEST_PHASE: Final = Phase(
    "task_clarification_digest", (CLARIFICATION_DIGEST_ENTRY,), "[digest-drive] "
)

RUN_COMPLETE_PHASE: Final = Phase("task_run_complete", (RUN_COMPLETE_ENTRY,), "[complete-drive] ")

# No hyphen before `-drive`: the watcher's log window colours only `[<letters>-drive]`.
FIX_PLANNING_PHASE: Final = Phase(FIX_PLANNING_FLOW, FIX_PLANNING_ENTRIES, "[fixplan-drive] ")

FIX_ITEMS_PHASE: Final = Phase(FIX_ITEMS_FLOW, (FIX_IMPLEMENTATION_ENTRY,), "[fixes-drive] ")

UI_TEST_PLAN_PHASE: Final = Phase(UI_TEST_PLAN_FLOW, (UI_TEST_PLAN_ENTRY,), "[uitests-drive] ")

REVIEW_INTERACTIVE_TESTS_PHASE: Final = Phase(
    REVIEW_INTERACTIVE_TESTS_FLOW, (REVIEW_QA_ENTRY,), "[roundtests-drive] "
)

REVIEW_TEST_ROUND_FIXES_PHASE: Final = Phase(
    REVIEW_TEST_ROUND_FIXES_FLOW, (), "[roundtestfixes-drive] "
)

REVIEW_RUN_GATES_PHASE: Final = Phase(
    "user_review_run_gates", (USER_REVIEW_RUN_GATES_ENTRY,), "[roundgates-drive] "
)

REVIEW_DOCS_PHASE: Final = Phase(REVIEW_DOCS_FLOW, (REVIEW_DOCS_ENTRY,), "[rounddocs-drive] ")

REVIEW_STATISTICS_PHASE: Final = Phase(
    REVIEW_STATISTICS_FLOW, (REVIEW_STATISTICS_ENTRY,), "[roundstats-drive] "
)

REVIEW_OBSERVATIONS_PHASE: Final = Phase(
    REVIEW_OBSERVATIONS_FLOW, (REVIEW_OBSERVATIONS_ENTRY,), "[roundobs-drive] "
)

REVIEW_DIGEST_PHASE: Final = Phase(
    REVIEW_DIGEST_FLOW, (REVIEW_DIGEST_ENTRY,), "[rounddigest-drive] "
)

REVIEW_COMPLETE_PHASE: Final = Phase(
    REVIEW_COMPLETE_FLOW, (ROUND_COMPLETE_ENTRY,), "[roundcomplete-drive] "
)

DOCS_CATALOG_PHASE: Final = Phase("docs_catalog_documents", (), "[catalog-drive] ")

PHASE_TABLES: Final[Mapping[str, tuple[Phase, ...]]] = MappingProxyType(
    {
        TASK_ENGINE: (
            PLANNING_PHASE,
            IMPLEMENTATION_PHASE,
            PARITY_REVIEW_PHASE,
            ARCHITECTURE_REVIEW_PHASE,
            BRANCH_REVIEW_PHASE,
            SKEPTIC_REVIEW_PHASE,
            INTERACTIVE_TESTS_PHASE,
            TEST_ROUND_FIXES_PHASE,
            RUN_GATES_PHASE,
            DOCS_SURVEY_PHASE,
            STATISTICS_PHASE,
            OBSERVATIONS_PHASE,
            CLARIFICATION_DIGEST_PHASE,
            RUN_COMPLETE_PHASE,
        ),
        USER_REVIEW_ENGINE: (
            FIX_PLANNING_PHASE,
            FIX_ITEMS_PHASE,
            UI_TEST_PLAN_PHASE,
            REVIEW_INTERACTIVE_TESTS_PHASE,
            REVIEW_TEST_ROUND_FIXES_PHASE,
            REVIEW_RUN_GATES_PHASE,
            REVIEW_DOCS_PHASE,
            REVIEW_STATISTICS_PHASE,
            REVIEW_OBSERVATIONS_PHASE,
            REVIEW_DIGEST_PHASE,
            REVIEW_COMPLETE_PHASE,
        ),
        DOCS_ENGINE: (DOCS_CATALOG_PHASE,),
    }
)
ENGINES: Final = tuple(PHASE_TABLES)

TASK_SETUP_PHASE: Final = Phase("task_setup", (), "[setup-drive] ")
USER_REVIEW_SETUP_PHASE: Final = Phase("user_review_setup", (), "[setup-drive] ")
DOCS_CATALOG_SETUP_PHASE: Final = Phase("docs_catalog_setup", (), "[setup-drive] ")

SETUP_TABLES: Final[Mapping[str, tuple[Phase, ...]]] = MappingProxyType(
    {
        TASK_ENGINE: (TASK_SETUP_PHASE,),
        USER_REVIEW_ENGINE: (USER_REVIEW_SETUP_PHASE,),
        DOCS_ENGINE: (DOCS_CATALOG_SETUP_PHASE,),
    }
)
SETUP_FLOWS: Final = frozenset(phase.flow for rows in SETUP_TABLES.values() for phase in rows)

GRAPH_SUFFIX: Final = ".graph.json"


def graph_file(flows: Path, phase: Phase) -> Path:
    return flows / (phase.flow + GRAPH_SUFFIX)


def table_graph_files(flows: Path, table: Sequence[Phase]) -> tuple[tuple[str, Path], ...]:
    """Every row's graph, whichever phase `phases.*` skips, so a hash over them covers the table."""
    return tuple((phase.flow, graph_file(flows, phase)) for phase in table)


def owning_phase(table: Sequence[Phase], entry_id: str) -> Phase | None:
    return next((phase for phase in table if entry_id in phase.entries), None)


def first_open_entry(entries: Sequence[LedgerEntry]) -> str | None:
    return next((entry.id for entry in entries if entry.mark == OPEN_VALUE), None)
