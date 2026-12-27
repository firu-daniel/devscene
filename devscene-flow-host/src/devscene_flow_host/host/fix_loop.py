"""Row `G.4`, the Run gates fix loop, per gate round: `gate_fix_row` and `review_gate_fix_row`, the
round's `LoopRow` in a task run and in a user-review round; `fix_answers` and `open_fix_units`, the
answered parks of its findings; `GateFixLoop`, the per-entry loop's function host, prompt builder
and executor for whichever round the tree is on; and `GateFixBoundary`, the Run gates drive's
`BoundaryRule` with the loop's stopping points.

The rule:
- `gate_fix_row(j)` is row `G.4` of `plugin/instructions/unit_loop_core.md` → `## Substitution
  table` over round `j`'s test fix plan index under `TASK_GATE_KEY`. Its `unit_label`, `Item {n}`,
  repeats in every round, so its `park_label` carries the round: `Finding {k} of gate round <j>`.
  It has no findings folder, so a task run's fixes are unreviewed.
- `review_gate_fix_row(number, j)` is the same row under `review_gate_key(number)`, with the
  findings folder `test_fix_findings_root(…) + "item_{n}/"`, keyed by the walk position as the row
  keys its units, and the `park_label` `Finding {k} of gate round <j> of user-review round
  <number>`. `names_review_gate_fix(number)` fullmatches that label for round `number`, any gate
  round and any `{k}` of `[A-Za-z0-9.]+`, and nothing else; `names_gate_fix` does the same for a
  task run's label.
- `fix_answers` keeps the parks of the loop's function nodes too, under row `G`. `open_fix_units`
  is the `park_unit` of every open entry of `row(j)`'s index on the `fix` arm, and empty on any
  other; a kept pair naming no such unit is read by no agent. It is `None` when the index's
  readiness list cannot be read, so `UnitAnswers.kept` holds every kept pair and `pick_entry`
  raises the park.
- `GateFixLoop` is one drive long, and so are its `UnitNotes` and `FindingsMemory`. A round's pieces
  are built over `row(j)` on first use and cached by `j`, because `EntryLoopFunctions` keeps its
  "never ticked" guard in the instance. `functions(j)` takes the round from its caller; `prompt`
  and the executor resolve it from the tree under `gate_key` on every dispatch. Every keyword
  parameter defaults to a task run's: `TASK_GATE_KEY`, `gate_fix_row`, and no `reviews`,
  `on_picked`, `on_committed` or `leave_out`. `leave_out` is each round's
  `EntryLoopFunctions`'s, and `executor`'s `heartbeat` each round's `EntryLoopExecutor`'s.
- `GateFixLoop.state` is, as JSON values, the round `functions`, `prompt` or the executor last
  resolved, the entry picked last in it, `UnitNotes.state`, and the `EntryLoopExecutor.state` of
  that round, `None` when it has no executor. `restored` is a copy of the loop, in a new process,
  that goes on from such a state when its round is the tree's; with any other it starts afresh, and
  the notes are checked for their shape alone. A value `state` does not write is a `ValueError`
  naming the wrong part, raised by `restored`, or by `executor` for the clauses. A `RecordError`
  from resolving the round propagates from `restored`.
- With `reviews` given, round `j`'s `LayerReviews` is `reviews(row(j))`, built once and cached by
  `j`: the functions' `review_limit` is its `spent`, and it is the prompt builder's and the
  executor's `reviews`. `last_failed` is the `last_failed` of the round `functions`, `prompt` or
  the executor last resolved; `None` without `reviews` or before any round. `on_committed` runs
  after `answers.unit_committed`.
- On an arm other than `fix` nothing is open: `prompt` is a `ValueError` and the executor
  `Failed("agent", …)` with nothing dispatched, each `implement: round <j> has no open finding`.
  A `RecordError` from resolving the round propagates from `prompt` and is the executor's
  `Failed("agent", <its message>)`.
- `FIX_LOOP_NODES` is the task graph's loop; `REVIEWED_FIX_LOOP_NODES` adds a reviewed loop's
  `limit` call and `review` dispatch.
- `GateFixBoundary` is `inner`'s answer for a pending set with no member in
  `REVIEWED_FIX_LOOP_NODES`. The lone `pick` call is `UnitBoundary`'s answer over `row(j)` of the
  round under `gate_key` on the `fix` arm, and `CALL_SECONDS` on any other arm or when the round
  cannot be read. Every other loop set is `None`, so PAUSE and the time check wait for the
  finding's commit.

Deliberately not covered:
- Deciding the round's arm: `host/gate_rounds.py`.
- Writing a park, and naming the pairs a drive still holds: the Run gates row runner.
- Building a round's answers, its `LayerReviews` factory and its open-fix record: the caller's.
- Running the walk, and routing its dispatches and calls here: the Run gates row's executor,
  prompt builder and function host, which import this module, never the reverse.
- Carrying `FindingsMemory` or a round's `LayerReviews` between two calls. `state` serves a
  user-review round without them: `restored` keeps the `reviews` factory, each call reads the
  reviews from their files, and a fix prompt whose findings file the call does not remember takes
  `LayerReviews.latest`'s.
"""

import asyncio
import copy
import re
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final, Protocol

from graphscene import Call, Dispatch, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.entry_loop import (
    LIMIT_NODE,
    PICK_NODE,
    REVIEW_NODE,
    EntryLoopFunctions,
    LoopRow,
    UnitBoundary,
    UnitNotes,
    loop_path,
    park_unit,
)
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, GateRound, resolve_gate_round
from devscene_flow_host.host.layer_reviews import FailedReview, LayerReviews
from devscene_flow_host.host.loop_answers import UnitAnswers
from devscene_flow_host.host.loop_prompts import (
    EntryLoopExecutor,
    FindingsMemory,
    LoopPromptBuilder,
    state_unit,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.time_budget import CALL_SECONDS, BoundaryRule
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.test_fix_plans import (
    review_gate_key,
    test_fix_findings_dir,
    test_fix_findings_root,
    test_fix_plan_path,
)

GATE_FIX_ROW: Final = "G"
FIX_ARM: Final = "fix"
IMPLEMENT_NODE: Final = "implement"
ADVANCE_NODE: Final = "advance"
COMMIT_NODE: Final = "commit"
FIX_PUSH_NODE: Final = "fix_push"
FIX_LOOP_NODES: Final = frozenset(
    {PICK_NODE, IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE, FIX_PUSH_NODE}
)
REVIEWED_FIX_LOOP_NODES: Final = FIX_LOOP_NODES | {LIMIT_NODE, REVIEW_NODE}
NO_OPEN_FINDING: Final = IMPLEMENT_NODE + ": round {gate_round} has no open finding"

_ROUND_KEY: Final = "round"
_PICKED_KEY: Final = "picked"
_NOTES_KEY: Final = "notes"
_CLAUSES_KEY: Final = "clauses"
_STATE_DIR: Final = "{state_dir}"
_BRANCH: Final = "{branch}"
_PARK_LABEL: Final = "Finding {k} of gate round {j}"
_REVIEW_PARK_LABEL: Final = _PARK_LABEL + " of user-review round {number}"
_FINDING_ID: Final = "[A-Za-z0-9.]+"
_GATE_ROUND: Final = "[0-9]+"


def gate_fix_row(j: int) -> LoopRow:
    return _gate_row(
        TASK_GATE_KEY, j, findings_folder=None, park_label=_PARK_LABEL.format(k="{k}", j=j)
    )


def review_gate_fix_row(number: int, j: int) -> LoopRow:
    gate_key = review_gate_key(number)
    return _gate_row(
        gate_key,
        j,
        findings_folder=test_fix_findings_root(_STATE_DIR, _BRANCH, gate_key, j) + "item_{n}/",
        park_label=_REVIEW_PARK_LABEL.format(k="{k}", j=j, number=number),
    )


def names_gate_fix(unit: str) -> bool:
    return re.fullmatch(_PARK_LABEL.format(k=_FINDING_ID, j=_GATE_ROUND), unit) is not None


def names_review_gate_fix(number: int) -> Callable[[str], bool]:
    name = re.compile(
        _REVIEW_PARK_LABEL.format(k=_FINDING_ID, j=_GATE_ROUND, number=re.escape(str(number)))
    )
    return lambda unit: name.fullmatch(unit) is not None


def _gate_row(gate_key: str, j: int, *, findings_folder: str | None, park_label: str) -> LoopRow:
    return LoopRow(
        row=GATE_FIX_ROW,
        index=test_fix_plan_path(_STATE_DIR, _BRANCH, gate_key, j),
        detail_file=test_fix_findings_dir(_STATE_DIR, _BRANCH, gate_key, j) + "finding_{k}.md",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=findings_folder,
        review_first_line="Review the in-progress review item.",
        unit_label="Item {n}",
        park_label=park_label,
    )


def fix_answers(pairs: Sequence[AnsweredPair], graph: FlowGraph, *, repo_root: Path) -> UnitAnswers:
    return UnitAnswers(pairs, graph, GATE_FIX_ROW, repo_root=repo_root, function_parks=True)


def open_fix_units(
    repo_root: Path,
    state_dir: str,
    branch: str,
    gate_round: GateRound,
    *,
    row: Callable[[int], LoopRow] = gate_fix_row,
) -> frozenset[str] | None:
    if gate_round.arm != FIX_ARM:
        return frozenset()
    loop_row = row(gate_round.number)
    index = repo_root / loop_path(loop_row.index, state_dir=state_dir, branch=branch)
    try:
        entries = read_readiness(index)
    except RecordError:
        return None
    return frozenset(park_unit(loop_row, entry) for entry in entries if entry.open)


class FixLoopAnswers(Protocol):
    def notes_for(self, label: str) -> str: ...

    def unit_committed(self, label: str) -> None: ...


class GateFixLoop:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        observations: Observations,
        narrate: Callable[[str], None],
        answers: FixLoopAnswers,
        gate_key: str = TASK_GATE_KEY,
        row: Callable[[int], LoopRow] = gate_fix_row,
        reviews: Callable[[LoopRow], LayerReviews] | None = None,
        on_picked: Callable[[str], None] | None = None,
        on_committed: Callable[[str], None] | None = None,
        leave_out: Callable[[], str | None] = lambda: None,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._observations = observations
        self._narrate = narrate
        self._answers = answers
        self._gate_key = gate_key
        self._row = row
        self._reviews_factory = reviews
        self._on_picked = on_picked
        self._on_committed = on_committed
        self._leave_out = leave_out
        self._start_afresh()

    def _start_afresh(self) -> None:
        self._notes = UnitNotes()
        self._findings = FindingsMemory()
        self._functions: dict[int, EntryLoopFunctions] = {}
        self._builders: dict[int, LoopPromptBuilder] = {}
        self._reviews: dict[int, LayerReviews] = {}
        self._executors: dict[int, EntryLoopExecutor] = {}
        self._last_round: int | None = None
        self._restored_round: int | None = None
        self._restored_pick: tuple[str, str] | None = None
        self._restored_clauses: object = None

    def state(self) -> dict[str, object]:
        j = self._last_round
        picked: tuple[str, str] | None = None
        clauses: object = None
        if j is not None:
            functions, executor = self._functions.get(j), self._executors.get(j)
            picked = self._pick_before(j) if functions is None else functions.picked
            if executor is not None:
                clauses = executor.state()
            elif j == self._restored_round:
                clauses = self._restored_clauses
        return {
            _ROUND_KEY: j,
            _PICKED_KEY: None if picked is None else list(picked),
            _NOTES_KEY: self._notes.state(),
            _CLAUSES_KEY: clauses,
        }

    def restored(self, state: object) -> "GateFixLoop":
        keys = {_ROUND_KEY, _PICKED_KEY, _NOTES_KEY, _CLAUSES_KEY}
        if not isinstance(state, dict) or set(state) != keys:
            raise ValueError("the fix loop's keys are not round, picked, notes and clauses")
        j, picked = state[_ROUND_KEY], state[_PICKED_KEY]
        if j is not None and (not isinstance(j, int) or isinstance(j, bool) or j < 1):
            raise ValueError("the fix loop's round is neither a round number nor null")
        notes = UnitNotes.restored(state[_NOTES_KEY])
        loop = copy.copy(self)
        loop._start_afresh()
        if j is None or j != self._tree_round().number:
            return loop
        if picked is not None:
            loop._restored_pick = state_unit(picked, "the fix loop's picked entry")
        loop._notes = notes
        loop._last_round = loop._restored_round = j
        loop._restored_clauses = state[_CLAUSES_KEY]
        return loop

    def _pick_before(self, j: int) -> tuple[str, str] | None:
        return self._restored_pick if j == self._restored_round else None

    @property
    def notes(self) -> UnitNotes:
        """The notes every round's fixes are committed with."""
        return self._notes

    @property
    def last_failed(self) -> FailedReview | None:
        if self._last_round is None:
            return None
        reviews = self._reviews.get(self._last_round)
        return None if reviews is None else reviews.last_failed

    def functions(self, j: int) -> EntryLoopFunctions:
        self._last_round = j
        functions = self._functions.get(j)
        if functions is None:
            reviews = self._round_reviews(j)
            functions = EntryLoopFunctions(
                self._row(j),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                commit_wrapper=commit_wrapper_path(self._main_repo),
                push_script=push_script_path(self._main_repo),
                observations=self._observations,
                narrate=self._narrate,
                notes=self._notes,
                on_committed=self._committed,
                on_picked=self._on_picked or (lambda _label: None),
                review_limit=None if reviews is None else reviews.spent,
                leave_out=self._leave_out,
                picked=self._pick_before(j),
            )
            self._functions[j] = functions
        return functions

    def prompt(self, dispatch: Dispatch) -> str:
        j = self._open_round()
        builder = self._builders.get(j)
        if builder is None:
            builder = LoopPromptBuilder(
                self._row(j),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                findings=self._findings,
                notes=self._answers.notes_for,
                reviews=self._round_reviews(j),
            )
            self._builders[j] = builder
        return builder(dispatch)

    def executor(
        self,
        inner: Executor,
        documents: Callable[[str], Mapping[str, object] | None],
        *,
        heartbeat: Callable[[str], None] | None = None,
    ) -> Executor:
        def build(j: int) -> EntryLoopExecutor:
            return EntryLoopExecutor(
                inner,
                row=self._row(j),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                notes=self._notes,
                findings=self._findings,
                documents=documents,
                narrate=self._narrate,
                reviews=self._round_reviews(j),
                heartbeat=heartbeat,
            )

        self._executors = {}
        restored = self._restored_round
        if restored is not None and self._restored_clauses is not None:
            self._executors[restored] = build(restored).restored(self._restored_clauses)
        return _RoundExecutor(self._open_round, build, self._executors)

    def _tree_round(self) -> GateRound:
        return resolve_gate_round(self._repo_root, self._state_dir, self._branch, self._gate_key)

    def _open_round(self) -> int:
        gate_round = self._tree_round()
        if gate_round.arm != FIX_ARM:
            raise ValueError(NO_OPEN_FINDING.format(gate_round=gate_round.number))
        self._last_round = gate_round.number
        return gate_round.number

    def _round_reviews(self, j: int) -> LayerReviews | None:
        if self._reviews_factory is None:
            return None
        reviews = self._reviews.get(j)
        if reviews is None:
            reviews = self._reviews[j] = self._reviews_factory(self._row(j))
        return reviews

    def _committed(self, label: str) -> None:
        self._answers.unit_committed(label)
        if self._on_committed is not None:
            self._on_committed(label)


class _RoundExecutor:
    def __init__(
        self,
        open_round: Callable[[], int],
        build: Callable[[int], EntryLoopExecutor],
        executors: dict[int, EntryLoopExecutor],
    ) -> None:
        self._open_round = open_round
        self._build = build
        self._executors = executors

    async def run(self, dispatch: Dispatch) -> NodeResult:
        try:
            j = await asyncio.to_thread(self._open_round)
        except (RecordError, ValueError) as error:
            return Failed("agent", str(error))
        executor = self._executors.get(j)
        if executor is None:
            executor = self._executors[j] = self._build(j)
        return await executor.run(dispatch)


class GateFixBoundary:
    def __init__(
        self,
        inner: BoundaryRule,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        gate_key: str = TASK_GATE_KEY,
        row: Callable[[int], LoopRow] = gate_fix_row,
    ) -> None:
        self._inner = inner
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._gate_key = gate_key
        self._row = row

    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if not any(member.node in REVIEWED_FIX_LOOP_NODES for member in pending):
            return self._inner.seconds(pending)
        if len(pending) != 1 or not isinstance(pending[0], Call) or pending[0].node != PICK_NODE:
            return None
        try:
            gate_round = resolve_gate_round(
                self._repo_root, self._state_dir, self._branch, self._gate_key
            )
        except RecordError:
            return CALL_SECONDS
        if gate_round.arm != FIX_ARM:
            return CALL_SECONDS
        return UnitBoundary(
            self._row(gate_round.number),
            repo_root=self._repo_root,
            state_dir=self._state_dir,
            branch=self._branch,
        ).seconds(pending)
