"""Where a loop row's drive enters, decided after the drive start from the open questions, the
saved walk and the rendered readiness index.

The rule: a live walk is never continued across drives (`docs/run-phases-graph-research/README.md`
→ **Resume, one rule.**), so a unit a crash or kill interrupted is re-run whole. The two parks
are checked before the index is read as finished. `decide_loop_entry` decides, in this order:
- an open question (`read_open_questions`) whose origin, read as `function_origin` reads one
  (`call_failures.raised_by_node`), is a node id of `walker.graph` is `LoopStillParked` naming
  that node: a park is left only by its answer, and nothing is run;
- `planning_entry.answered_park` holding — a saved `Interrupt` at a function node resuming at
  itself, answered — is `ContinueLoop` with its `resume_outcome`, re-running that node alone;
- no `[ ]` entry in the index `row.index` renders to is `LoopDone` when `row.ledger_entry` is
  `None` or its `read_ledger_entries` mark is one of `RESOLVED_VALUES`; a ledger with no line for
  the entry counts as open;
- otherwise `StartLoop(PICK_NODE)`, whatever the saved walk holds — with no `[ ]` entry, `pick`
  answers `done` and the graph routes to `flip_row_entry`; a saved walk the store cannot read
  counts as none.
`loop_resolved` holds exactly when `decide_loop_entry` would return `LoopDone`, and writes
nothing. A `RecordError` propagates.

Deliberately not covered:
- Delivering an answered escalation's text to the unit's implementer: `host/loop_answers.py`.
- Pins: no loop row continues from one.
- The restore that removes what an interrupted unit left: `host/drive_start.py`.
- Acting on the decision — `start_run` / `continue_run`, `keep_walk`: the row runner.
- Ticking the row's ledger entry: `host/entry_loop.py` → `flip_row_entry`.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

from graphscene import Walker

from devscene_flow_host.host.call_failures import raised_by_node
from devscene_flow_host.host.entry_loop import PICK_NODE, LoopRow, first_open_unit, loop_path
from devscene_flow_host.host.planning_entry import answered_park
from devscene_flow_host.records.clarifications import read_open_questions
from devscene_flow_host.records.ledger import RESOLVED_VALUES, read_ledger_entries
from devscene_flow_host.records.readiness import read_readiness


@dataclass(frozen=True)
class LoopDone:
    pass


@dataclass(frozen=True)
class LoopStillParked:
    node: str


@dataclass(frozen=True)
class ContinueLoop:
    outcome: str


@dataclass(frozen=True)
class StartLoop:
    entry: str


LoopEntry: TypeAlias = LoopDone | LoopStillParked | ContinueLoop | StartLoop


def decide_loop_entry(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, row: LoopRow
) -> LoopEntry:
    for question in read_open_questions(repo_root, state_dir, branch):
        node = raised_by_node(question.raised_by)
        if node in walker.graph.nodes:
            return LoopStillParked(node)
    parked = answered_park(walker, repo_root, state_dir, branch)
    if parked is not None:
        return ContinueLoop(parked.resume_outcome)
    index = loop_path(row.index, state_dir=state_dir, branch=branch)
    if first_open_unit(read_readiness(repo_root / index)) is None and _ledger_entry_resolved(
        repo_root, state_dir, branch, row
    ):
        return LoopDone()
    return StartLoop(PICK_NODE)


def _ledger_entry_resolved(repo_root: Path, state_dir: str, branch: str, row: LoopRow) -> bool:
    if row.ledger_entry is None:
        return True
    for entry in read_ledger_entries(repo_root, state_dir, branch):
        if entry.id == row.ledger_entry:
            return entry.mark in RESOLVED_VALUES
    return False


def loop_resolved(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, row: LoopRow
) -> bool:
    return isinstance(decide_loop_entry(walker, repo_root, state_dir, branch, row), LoopDone)
