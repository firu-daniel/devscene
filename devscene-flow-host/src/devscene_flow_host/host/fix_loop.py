"""Row `G.4`, the Run gates fix loop, per gate round: `gate_fix_row`, the round's `LoopRow`;
`fix_answers` and `open_fix_units`, the answered parks of its findings; `GateFixLoop`, the per-entry
loop's function host, prompt builder and executor for whichever round the tree is on; and
`GateFixBoundary`, the Run gates drive's `BoundaryRule` with the loop's stopping points.

The rule:
- `gate_fix_row(j)` is row `G.4` of `plugin/instructions/unit_loop_core.md` → `## Substitution
  table` over round `j`'s test fix plan index. Its `unit_label`, `Item {n}`, repeats in every
  round, so its `park_label` carries the round: `Finding {k} of gate round <j>`.
- `fix_answers` keeps the parks of the loop's function nodes too, under row `G`. `open_fix_units`
  is the `park_unit` of every open entry of the round's index on the `fix` arm, and empty on any
  other; a kept pair naming no such unit is read by no agent. It is `None` when the index's
  readiness list cannot be read, so `UnitAnswers.kept` holds every kept pair and `pick_entry`
  raises the park.
- `GateFixLoop` is one drive long, and so are its `UnitNotes` and `FindingsMemory`. A round's pieces
  are built on first use and cached by `j`, because `EntryLoopFunctions` keeps its "never ticked"
  guard in the instance. `functions(j)` takes the round from its caller; `prompt` and the executor
  resolve it from the tree on every dispatch.
- On an arm other than `fix` nothing is open: `prompt` is a `ValueError` and the executor
  `Failed("agent", …)` with nothing dispatched, each `implement: round <j> has no open finding`.
  A `RecordError` from resolving the round propagates from `prompt` and is the executor's
  `Failed("agent", <its message>)`.
- `GateFixBoundary` is `inner`'s answer for a pending set with no member in `FIX_LOOP_NODES`. The
  lone `pick` call is `UnitBoundary`'s answer over the round's row on the `fix` arm, and
  `CALL_SECONDS` on any other arm or when the round cannot be read. Every other loop set is `None`,
  so PAUSE and the time check wait for the finding's commit.

Deliberately not covered:
- Deciding the round's arm: `host/gate_rounds.py`.
- Writing a park, and naming the pairs a drive still holds: the Run gates row runner.
- Running the walk, and routing its dispatches and calls here: the Run gates row's executor,
  prompt builder and function host, which import this module, never the reverse.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final

from graphscene import Call, Dispatch, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.entry_loop import (
    PICK_NODE,
    EntryLoopFunctions,
    LoopRow,
    UnitBoundary,
    UnitNotes,
    loop_path,
    park_unit,
)
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, GateRound, resolve_gate_round
from devscene_flow_host.host.loop_answers import UnitAnswers
from devscene_flow_host.host.loop_prompts import (
    EntryLoopExecutor,
    FindingsMemory,
    LoopPromptBuilder,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.time_budget import CALL_SECONDS, BoundaryRule
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.readiness import read_readiness
from devscene_flow_host.records.test_fix_plans import test_fix_findings_dir, test_fix_plan_path

GATE_FIX_ROW: Final = "G"
FIX_ARM: Final = "fix"
IMPLEMENT_NODE: Final = "implement"
ADVANCE_NODE: Final = "advance"
COMMIT_NODE: Final = "commit"
FIX_PUSH_NODE: Final = "fix_push"
FIX_LOOP_NODES: Final = frozenset(
    {PICK_NODE, IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE, FIX_PUSH_NODE}
)
NO_OPEN_FINDING: Final = IMPLEMENT_NODE + ": round {gate_round} has no open finding"

_STATE_DIR: Final = "{state_dir}"
_BRANCH: Final = "{branch}"


def gate_fix_row(j: int) -> LoopRow:
    return LoopRow(
        row=GATE_FIX_ROW,
        index=test_fix_plan_path(_STATE_DIR, _BRANCH, TASK_GATE_KEY, j),
        detail_file=test_fix_findings_dir(_STATE_DIR, _BRANCH, TASK_GATE_KEY, j) + "finding_{k}.md",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=None,
        review_first_line="Review the in-progress review item.",
        unit_label="Item {n}",
        park_label=f"Finding {{k}} of gate round {j}",
    )


def fix_answers(pairs: Sequence[AnsweredPair], graph: FlowGraph, *, repo_root: Path) -> UnitAnswers:
    return UnitAnswers(pairs, graph, GATE_FIX_ROW, repo_root=repo_root, function_parks=True)


def open_fix_units(
    repo_root: Path, state_dir: str, branch: str, gate_round: GateRound
) -> frozenset[str] | None:
    if gate_round.arm != FIX_ARM:
        return frozenset()
    row = gate_fix_row(gate_round.number)
    index = repo_root / loop_path(row.index, state_dir=state_dir, branch=branch)
    try:
        entries = read_readiness(index)
    except RecordError:
        return None
    return frozenset(park_unit(row, entry) for entry in entries if entry.open)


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
        answers: UnitAnswers,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._observations = observations
        self._narrate = narrate
        self._answers = answers
        self._notes = UnitNotes()
        self._findings = FindingsMemory()
        self._functions: dict[int, EntryLoopFunctions] = {}
        self._builders: dict[int, LoopPromptBuilder] = {}

    def functions(self, j: int) -> EntryLoopFunctions:
        functions = self._functions.get(j)
        if functions is None:
            functions = EntryLoopFunctions(
                gate_fix_row(j),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                commit_wrapper=commit_wrapper_path(self._main_repo),
                push_script=push_script_path(self._main_repo),
                observations=self._observations,
                narrate=self._narrate,
                notes=self._notes,
                on_committed=self._answers.unit_committed,
            )
            self._functions[j] = functions
        return functions

    def prompt(self, dispatch: Dispatch) -> str:
        j = self._open_round()
        builder = self._builders.get(j)
        if builder is None:
            builder = LoopPromptBuilder(
                gate_fix_row(j),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                findings=self._findings,
                notes=self._answers.notes_for,
            )
            self._builders[j] = builder
        return builder(dispatch)

    def executor(
        self, inner: Executor, documents: Callable[[str], Mapping[str, object] | None]
    ) -> Executor:
        def build(j: int) -> EntryLoopExecutor:
            return EntryLoopExecutor(
                inner,
                row=gate_fix_row(j),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                notes=self._notes,
                findings=self._findings,
                documents=documents,
                narrate=self._narrate,
            )

        return _RoundExecutor(self._open_round, build)

    def _open_round(self) -> int:
        gate_round = resolve_gate_round(
            self._repo_root, self._state_dir, self._branch, TASK_GATE_KEY
        )
        if gate_round.arm != FIX_ARM:
            raise ValueError(NO_OPEN_FINDING.format(gate_round=gate_round.number))
        return gate_round.number


class _RoundExecutor:
    def __init__(
        self, open_round: Callable[[], int], build: Callable[[int], EntryLoopExecutor]
    ) -> None:
        self._open_round = open_round
        self._build = build
        self._executors: dict[int, EntryLoopExecutor] = {}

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
        self, inner: BoundaryRule, *, repo_root: Path, state_dir: str, branch: str
    ) -> None:
        self._inner = inner
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch

    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if not any(member.node in FIX_LOOP_NODES for member in pending):
            return self._inner.seconds(pending)
        if len(pending) != 1 or not isinstance(pending[0], Call) or pending[0].node != PICK_NODE:
            return None
        try:
            gate_round = resolve_gate_round(
                self._repo_root, self._state_dir, self._branch, TASK_GATE_KEY
            )
        except RecordError:
            return CALL_SECONDS
        if gate_round.arm != FIX_ARM:
            return CALL_SECONDS
        return UnitBoundary(
            gate_fix_row(gate_round.number),
            repo_root=self._repo_root,
            state_dir=self._state_dir,
            branch=self._branch,
        ).seconds(pending)
