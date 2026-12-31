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
  - the walk of `graph`, the completion row's, is saved as a `Call`, or as an `Interrupt` at a
    function node resuming at itself. A saved walk that cannot be read counts as none;
  - or the checks record says `owed` for this round;
  - or `push_answered`, whether the caller used the answer to a held push, while that record does
    not say `passed` for this round. After the commit that ticks `R5` a held push asks its question
    with that walk at its end, so neither the ledger nor the walk tells of it. Once the checks have
    passed, the push was of a later commit, and the answer says nothing of the round.
- `note_checks_owed` and `note_checks_passed` write the checks record, whether the round's
  end-of-run checks are owed or have passed, in the branch's own file,
  `<repo_root>/<stateDir>/.flow_walker_state/round_checks/<quote(branch, safe="")>.json`, under
  `RefusalStore`'s lock. Both write nothing when `HEAD` holds no ledger or that ledger is no
  round's.
- The record's key is the first line of `HEAD`'s ledger, which names the branch and the round, and
  not the ledger's digest: a `- screened:` line or a fix committed while the checks are owed changes
  the digest, and the record must hold across it. A record that is missing, cannot be decoded, holds
  another state or names another round counts as none. It has no bash reader.
- A `RecordError` reading the ledger or a question propagates.

Deliberately not covered:
- When a start asks, what it does with the answer, and when a state is recorded:
  `host/engine_run.py`.
- A held-push question that is still open: the start's held-push check parks before it asks.
- A branch created again under the same name in the same checkout: it can find the old branch's
  record, which costs one call at most.
"""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Final
from urllib.parse import quote

from graphscene import Call, FlowGraph, FunctionNode, Interrupt

from devscene_flow_host.host.open_ui_test_update import unfinished_update_paths
from devscene_flow_host.host.phases import UI_TEST_PLAN_PHASE
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY, saved_walk_stamp
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.git_tracked import committed_text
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
    parse_ledger_header,
    read_committed_ledger_entries,
    read_ledger_header,
)
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.ui_test_plan_parks import (
    read_open_update_parks,
    read_update_pairs,
)

ROUND_CHECKS_DIRECTORY: Final = "round_checks"
_ROUND_KEY: Final = "round"
_CHECKS_KEY: Final = "checks"
_OWED: Final = "owed"
_PASSED: Final = "passed"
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
    if _saved_at_a_function_node(repo_root, branch, graph):
        return True
    checks = _recorded_checks(repo_root, state_dir, branch)
    return checks == _OWED or (push_answered and checks != _PASSED)


def round_checks_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    name = quote(branch, safe="") + ".json"
    return repo_root / state_dir / STATE_DIRECTORY / ROUND_CHECKS_DIRECTORY / name


def note_checks_owed(repo_root: Path, state_dir: str, branch: str) -> None:
    _note_checks(repo_root, state_dir, branch, _OWED)


def note_checks_passed(repo_root: Path, state_dir: str, branch: str) -> None:
    _note_checks(repo_root, state_dir, branch, _PASSED)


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


def _note_checks(repo_root: Path, state_dir: str, branch: str, checks: str) -> None:
    named = _committed_round_line(repo_root, state_dir, branch)
    if named is None:
        return
    document = json.dumps({_ROUND_KEY: named, _CHECKS_KEY: checks})
    with RefusalStore(repo_root, state_dir, branch).lock():
        replace_file(round_checks_path(repo_root, state_dir, branch), document.encode("utf-8"))


def _committed_round_line(repo_root: Path, state_dir: str, branch: str) -> str | None:
    """`None` when `HEAD` holds no ledger, or one that is no round's."""
    rel = ledger_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()
    ledger = committed_text(repo_root, rel)
    if ledger is None:
        return None
    header = parse_ledger_header(ledger)
    if header is None or header.round_number is None:
        return None
    return ledger.partition("\n")[0]


def _recorded_checks(repo_root: Path, state_dir: str, branch: str) -> str | None:
    """`_OWED` or `_PASSED`, or `None` when no record counts for the round `HEAD`'s ledger names."""
    try:
        document = json.loads(round_checks_path(repo_root, state_dir, branch).read_bytes())
    except (FileNotFoundError, ValueError):
        return None
    if not isinstance(document, dict):
        return None
    named = _committed_round_line(repo_root, state_dir, branch)
    if named is None or document.get(_ROUND_KEY) != named:
        return None
    checks = document.get(_CHECKS_KEY)
    return checks if checks in (_OWED, _PASSED) else None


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
