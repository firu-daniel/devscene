"""`round_under_way` and `round_is_finishing`: whether the user-review round the ledger names is
still at work, so that a newer review file waits for it. `ledgers_round` and `waiting_round`: that
round's number, and the number of the later round whose review file waits.

The rule:
- `ledgers_round` is the round the first line of the ledger on disk names, `None` with no ledger
  on disk and for a ledger whose first line names no round.
- `waiting_round` is the newest review file's round when it is later than `ledgers_round`, else
  `None`, also when either is `None`. It does not ask whether the ledger's round has ended: the
  caller asks it only then.
- `round_under_way` and `round_is_finishing` are `False` where `ledgers_round` is `None`. Every mark
  is read from `HEAD`'s ledger, so one on disk alone decides nothing.
- `round_under_way` holds with `R3` resolved in two cases:
  - `RU` is open and that round's UI-test plan update is under way, which would else never be made:
    there is an open question or an answered pair of the update, an archived one included, or its
    started-update record or one that cannot be decoded, or a saved walk of its graph, the only sign
    that a call killed at the lone tick leaves;
  - `RU` is resolved and `RG` is open, or both are resolved and `R5d` is open, or all three are and
    any of `R5s`, `R5o`, `R5c` and `R5` is open, with no other sign.
- `round_is_finishing` holds with `R5` resolved while something of the last step is outstanding:
  `push_answered`, whether the caller used the answer to a held push, or the walk of `graph`, the
  completion row's, saved as a `Call`, or as an `Interrupt` at a function node resuming at itself.
  After the commit that ticks `R5` a held push asks its question with that walk at its end, so
  neither the ledger nor the walk tells of it. A saved walk that cannot be read counts as none.
- A `RecordError` reading the ledger or a question propagates.

Deliberately not covered:
- When a start asks, and what it does with the answer: `host/engine_run.py`.
- A held-push question that is still open: the start's held-push check parks before it asks.
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Final

from graphscene import Call, FlowGraph, FunctionNode, Interrupt

from devscene_flow_host.host.open_ui_test_update import unfinished_update_paths
from devscene_flow_host.host.phases import UI_TEST_PLAN_PHASE
from devscene_flow_host.host.store import saved_walk_stamp
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.ledger import (
    FIX_IMPLEMENTATION_ENTRY,
    OPEN_VALUE,
    RESOLVED_VALUES,
    REVIEW_DIGEST_ENTRY,
    REVIEW_DOCS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_STATISTICS_ENTRY,
    ROUND_COMPLETE_ENTRY,
    UI_TEST_PLAN_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    ledger_path,
    read_committed_ledger_entries,
    read_ledger_header,
)
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.ui_test_plan_parks import (
    read_open_update_parks,
    read_update_pairs,
)

_CLOSING_ENTRIES: Final = (
    REVIEW_STATISTICS_ENTRY,
    REVIEW_OBSERVATIONS_ENTRY,
    REVIEW_DIGEST_ENTRY,
    ROUND_COMPLETE_ENTRY,
)


def round_under_way(repo_root: Path, state_dir: str, branch: str) -> bool:
    number = ledgers_round(repo_root, state_dir, branch)
    if number is None:
        return False
    marks = _committed_marks(repo_root, state_dir, branch)
    if marks.get(FIX_IMPLEMENTATION_ENTRY) not in RESOLVED_VALUES:
        return False
    if marks.get(UI_TEST_PLAN_ENTRY) in RESOLVED_VALUES:
        for entry in (USER_REVIEW_RUN_GATES_ENTRY, REVIEW_DOCS_ENTRY):
            if marks.get(entry) not in RESOLVED_VALUES:
                return marks.get(entry) == OPEN_VALUE
        return any(marks.get(entry) == OPEN_VALUE for entry in _CLOSING_ENTRIES)
    if marks.get(UI_TEST_PLAN_ENTRY) != OPEN_VALUE:
        return False
    flow = UI_TEST_PLAN_PHASE.flow
    return (
        saved_walk_stamp(repo_root, state_dir, branch, flow) is not None
        or bool(unfinished_update_paths(repo_root, state_dir, branch, number))
        or bool(read_open_update_parks(repo_root, state_dir, branch, flow, number))
        or bool(read_update_pairs(repo_root, state_dir, branch, flow, number))
    )


def round_is_finishing(
    repo_root: Path, state_dir: str, branch: str, graph: FlowGraph, *, push_answered: bool
) -> bool:
    if ledgers_round(repo_root, state_dir, branch) is None:
        return False
    marks = _committed_marks(repo_root, state_dir, branch)
    if marks.get(ROUND_COMPLETE_ENTRY) not in RESOLVED_VALUES:
        return False
    return push_answered or _saved_at_a_function_node(repo_root, branch, graph)


def ledgers_round(repo_root: Path, state_dir: str, branch: str) -> int | None:
    if not ledger_path(repo_root, state_dir, branch).is_file():
        return None
    header = read_ledger_header(repo_root, state_dir, branch)
    return None if header is None else header.round_number


def waiting_round(repo_root: Path, state_dir: str, branch: str) -> int | None:
    ended = ledgers_round(repo_root, state_dir, branch)
    newest = active_review_round(repo_root, state_dir, branch)
    if ended is None or newest is None or newest <= ended:
        return None
    return newest


def _committed_marks(repo_root: Path, state_dir: str, branch: str) -> Mapping[str, str]:
    committed = read_committed_ledger_entries(repo_root, state_dir, branch)
    return {entry.id: entry.mark for entry in committed}


def _saved_at_a_function_node(repo_root: Path, branch: str, graph: FlowGraph) -> bool:
    try:
        saved = open_walker(repo_root, branch, graph).current()
    except ValueError:
        return False
    return isinstance(saved, Call) or (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    )
