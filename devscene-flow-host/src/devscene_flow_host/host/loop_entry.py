"""Where a loop row's drive enters, decided after the drive start from the open questions, the
saved walk and the rendered readiness index.

The rule: a live walk is never continued across drives (`docs/run-phases-graph-research/README.md`
→ **Resume, one rule.**), so a unit a crash or kill interrupted is re-run whole. The two parks
are checked before the index is read as finished. `decide_loop_entry` decides, in this order:
- an open question (`read_open_questions`) whose origin, read against `walker.graph` as
  `call_failures.origin_node` reads one, is a node id of `walker.graph` is `LoopStillParked`
  naming that node: a park is left only by its answer, and nothing is run. An unanswered review
  question, raised by `<flow> questions_push` once the index is committed, on a reviewer's `PASS`
  as on its `FAIL`, is caught here;
- `planning_entry.answered_park` holding — a saved `Interrupt` at a function node resuming at
  itself, answered — is `ContinueLoop` with its `resume_outcome`, re-running that node alone.
  On a row with a `generator`, a park at `commit_questions` or `questions_push` is not continued:
  the reviewer's questions were captured only in the drive that parked, so it reads on to the
  `generator` branch below, which starts the review again, and the reviewer re-derives and
  re-returns its questions. A review question resumes at `answer`, not at its own node, so this
  never holds for one;
- for a row with a `generator`, the ledger mark of `generator.review_entry`:
  - open, or no line, is `StartLoop(ANSWER_NODE)` when the generator has a `questions_origin`
    and `records/review_park.py` → `pending_review_answers` over the rendered index is non-empty,
    else `StartLoop(GENERATE_NODE)`; the pairs are read only here, so a committed review never
    re-runs its writer, and a resolved generating entry never reaches `ANSWER_NODE`;
  - `[-]` is `LoopDone` when every other entry the row owns — `meta.entry` when there is a
    `meta`, then `row.ledger_entry` — is `[-]` too, else
    `RecordError("the ledger '<path>' has <review_entry> [-] but <first such entry> not")`,
    `<path>` repo-relative;
  - `[x]` on a row with a `meta` whose `meta.entry` is open or has no line is
    `StartLoop(META_FLIP_NODE)`; anything else reads on, so a resolved review never dispatches
    its reviewer again;
- no open entry (`entry_loop.open_unit`) is `LoopDone` when `row.ledger_entry` is `None` or its
  `read_ledger_entries` mark is one of `RESOLVED_VALUES`; a ledger with no line for the entry
  counts as open. A clean review's index has no open entry; an absent index is the readiness
  `RecordError`, whatever the ledger marks;
- an index on disk that `read_readiness` cannot read, on a row with no `generator` and with
  `row.ledger_entry` `None`, is `StartLoop(PICK_NODE)`: `pick` fails on it and the graph asks. On
  any other row it is the readiness `RecordError`;
- otherwise `StartLoop(PICK_NODE)`, whatever the saved walk holds — with no open entry, `pick`
  answers `done` and the graph routes to `flip_row_entry`; a saved walk the store cannot read
  counts as none.
`loop_resolved` holds exactly when `decide_loop_entry` would return `LoopDone`, and writes
nothing. A `RecordError` propagates.
`resumed_loop_entry` is the entry of a call typed in a terminal that brings the return of the agent
an earlier call handed out, the one live walk that is continued: the saved `Dispatch`, with
`outcome=None`. It asks neither the questions nor the index. Any other saved step is a `ValueError`,
and so is a walk the store cannot read.

Deliberately not covered:
- Delivering an answered escalation's text to the unit's implementer: `host/loop_answers.py`.
- Pins: no loop row continues from one.
- The restore that removes what an interrupted unit left: `host/drive_start.py`.
- Acting on the decision — `start_run` / `continue_run`, `keep_walk`: the row runner.
- Ticking the row's ledger entry: `host/entry_loop.py` → `flip_row_entry`.
- Building the answer prompt and consuming the pairs: `host/loop_prompts.py`'s and
  `host/loop_answers.py`'s.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

from graphscene import Dispatch, Walker

from devscene_flow_host.host.call_failures import origin_node
from devscene_flow_host.host.entry_loop import (
    ANSWER_NODE,
    COMMIT_QUESTIONS,
    GENERATE_NODE,
    META_FLIP_NODE,
    PICK_NODE,
    QUESTIONS_PUSH_NODE,
    LoopRow,
    loop_path,
    open_unit,
)
from devscene_flow_host.host.planning_entry import NOTHING_TO_RESUME, answered_park
from devscene_flow_host.records.clarifications import read_open_questions
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    SKIPPED_VALUE,
    LedgerMark,
    ledger_path,
    read_ledger_entries,
)
from devscene_flow_host.records.review_park import pending_review_answers


@dataclass(frozen=True)
class LoopDone:
    pass


@dataclass(frozen=True)
class LoopStillParked:
    node: str


@dataclass(frozen=True)
class ContinueLoop:
    """`outcome` is `None` for `continue_run(outcome=None)`, else the interrupt's resume
    outcome."""

    outcome: str | None


@dataclass(frozen=True)
class StartLoop:
    entry: str


LoopEntry: TypeAlias = LoopDone | LoopStillParked | ContinueLoop | StartLoop


def decide_loop_entry(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, row: LoopRow
) -> LoopEntry:
    graph = walker.graph
    for question in read_open_questions(repo_root, state_dir, branch):
        node = origin_node(graph, question.raised_by)
        if node in graph.nodes:
            return LoopStillParked(node)
    parked = answered_park(walker, repo_root, state_dir, branch)
    if parked is not None and not (
        row.generator is not None and parked.node in (COMMIT_QUESTIONS, QUESTIONS_PUSH_NODE)
    ):
        return ContinueLoop(parked.resume_outcome)
    generator = row.generator
    if generator is not None:
        review_entry = generator.review_entry
        review_mark = _ledger_mark(repo_root, state_dir, branch, review_entry)
        if review_mark not in RESOLVED_VALUES:
            if generator.questions_origin is not None and pending_review_answers(
                repo_root,
                state_dir,
                branch,
                loop_path(row.index, state_dir=state_dir, branch=branch),
            ):
                return StartLoop(ANSWER_NODE)
            return StartLoop(GENERATE_NODE)
        meta_entry = generator.meta.entry if generator.meta is not None else None
        if review_mark == SKIPPED_VALUE:
            owned = [row.ledger_entry] if meta_entry is None else [meta_entry, row.ledger_entry]
            for entry_id in owned:
                if (
                    entry_id is None
                    or _ledger_mark(repo_root, state_dir, branch, entry_id) != SKIPPED_VALUE
                ):
                    path = ledger_path(repo_root, state_dir, branch)
                    rel = path.relative_to(repo_root).as_posix()
                    raise RecordError(
                        f"the ledger '{rel}' has {review_entry} [-] but {entry_id} not"
                    )
            return LoopDone()
        if (
            meta_entry is not None
            and _ledger_mark(repo_root, state_dir, branch, meta_entry) not in RESOLVED_VALUES
        ):
            return StartLoop(META_FLIP_NODE)
    try:
        entry = open_unit(row, repo_root=repo_root, state_dir=state_dir, branch=branch)
    except RecordError:
        index = repo_root / loop_path(row.index, state_dir=state_dir, branch=branch)
        if generator is None and row.ledger_entry is None and index.exists():
            return StartLoop(PICK_NODE)
        raise
    if entry is None and _ledger_entry_resolved(repo_root, state_dir, branch, row):
        return LoopDone()
    return StartLoop(PICK_NODE)


def resumed_loop_entry(walker: Walker) -> ContinueLoop:
    if not isinstance(walker.current(), Dispatch):
        raise ValueError(NOTHING_TO_RESUME.format(flow=walker.graph.flow))
    return ContinueLoop(None)


def _ledger_mark(repo_root: Path, state_dir: str, branch: str, entry_id: str) -> LedgerMark | None:
    for entry in read_ledger_entries(repo_root, state_dir, branch):
        if entry.id == entry_id:
            return entry.mark
    return None


def _ledger_entry_resolved(repo_root: Path, state_dir: str, branch: str, row: LoopRow) -> bool:
    if row.ledger_entry is None:
        return True
    return _ledger_mark(repo_root, state_dir, branch, row.ledger_entry) in RESOLVED_VALUES


def loop_resolved(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, row: LoopRow
) -> bool:
    return isinstance(decide_loop_entry(walker, repo_root, state_dir, branch, row), LoopDone)
