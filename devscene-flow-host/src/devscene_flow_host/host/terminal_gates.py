"""What `run_gates_row` needs beside the headless drive's pieces in a run typed in a terminal:
`TerminalGates`, one call's own state; and what keeps the user's files out of the gate rounds,
`prepare_gates`, before a walk starts afresh, and `GuardedGatesFunctions`, before each function of
the row. The units are those of `host/gate_units.py`, and whose a file is `TaskFiles` decides.

The rule:
- All three take a `GateScope`, the task run's gates by default. Every round they resolve, plan
  path, unit name and row is the scope's, and a recorded unit of another scope is not open.
- `TerminalGates` is built before anything moves the walk, because `TaskFiles` judges by the saved
  one. The row's state between two calls is `{"memory": …, "prompt": …, "fix": …, "answers": …,
  "wait": …}`: `GatesMemory.state`, `GatesPromptBuilder.state`, `GateFixLoop.state`,
  `ReviewAnswers.state`, and the running round's `{"label": …, "relaunched": …}`, `null` where an
  agent is out. One that does not decode is a `ValueError` worded `BAD_ROW_STATE`.
- A call ends in one of three ways, each of which gives the used pairs to
  `TerminalDrive.note_consumed` and saves `TaskFiles`: `hold` records the unit whose agent goes out,
  then the drive's hand-out; `hold_wait` records the running round; `end` is every other end. No
  pair is used before `walk_moves`.
- `terminal_round` answers `run_gate_round`'s `TerminalRound`. It takes the owed wait first, so
  STOP, the kill switch and PAUSE are heard again, by the round's own poll. Only the first round of
  a call, and only the one the earlier call left running, is `resumed`.
- No prompt is built over a task prompt that was not screened or, in a user-review round, over
  inputs `require_screened_fixes` refuses for its number: `PromptEdited`. A return that is owed is
  taken before any prompt is built. The heartbeat is the agent's and is not narrated.
- The unit an agent goes out for is the first open fix at `implement` and `review`, and the plan at
  the plan's own nodes. Under the plan's name a layer reviewer would open a new unit, and the
  implementer's files would count as the user's.
- `prepare_gates` answers a one-line refusal, with which no walk may start, or `None`. With a unit
  open, what it left is put back and copied aside:
  - for a fix, by `host/terminal_loop.py` → `undo_unit`: every file it changed, except, in a
    user-review round, those in its own findings folder;
  - for a test fix plan, only what lies under its round's `plan_paths`, and its review folder stays
    on disk as the run's, so the next review takes the next free number.
  A file that holds changes of both, or that a git filter applies to, refuses once and is then the
  user's. `TaskFiles` is saved, after a refusal too. What the checks raise is a refusal worded
  `UNCHECKED_CAUSE`.
- `GuardedGatesFunctions` makes its checks, saves `TaskFiles`, then calls the function. Whatever its
  checks refuse or raise is `Failed("agent", …)`, which the graph asks about; what the function
  raises propagates.
  - `pick_entry` and `commit_entry` run through a `GuardedLoopFunctions` over the index of the round
    the tree is on, one per round, because it remembers that a fix found no work and keeps its
    files. It is given the scope's row where that row has a findings folder.
  - At `resolve_gate_round` on the `run` and `answer` arms, before the call, and after a
    `run_gate_round` that answers `failed`, a change of the user's under the round's `plan_paths`
    refuses every time, for as long as it stands, since the plan's agents write those files again.
  - At `commit_test_fix_plan` the user's files are left out, and a file under the round's
    `plan_paths` that holds changes of both refuses once and then goes into the commit as it is. A
    commit that landed, right or wrong, closes the unit; a `landed_wrong` that made no commit,
    `NOT_LANDED_REASON`, does not.

Deliberately not covered:
- A tick of a round's last fix that no commit holds: it moves the round on, so the caller takes it
  back before it builds `TaskFiles`.
- Giving `TaskFiles.leave_out_file` to the functions that commit, calling `prepare_gates` and asking
  what it refuses: the row's.
"""

import asyncio
import contextlib
from collections.abc import Callable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Completed,
    Dispatch,
    Executor,
    Failed,
    FunctionHost,
    NodeResult,
    Walker,
)

from devscene_flow_host.host.claude_executor import AgentPromptBuilder
from devscene_flow_host.host.entry_loop import (
    COMMIT_ENTRY,
    PICK_ENTRY,
    REVIEW_NODE,
    LoopRow,
    UnitNotes,
    open_unit,
    park_unit,
)
from devscene_flow_host.host.fix_loop import FIX_ARM, IMPLEMENT_NODE, GateFixLoop
from devscene_flow_host.host.gate_round import GateRoundRunning, TerminalRound
from devscene_flow_host.host.gate_rounds import GateRound, resolve_gate_round
from devscene_flow_host.host.gate_units import (
    TASK_GATES,
    GateScope,
    gate_units,
    plan_paths,
    plan_round,
    plan_unit,
)
from devscene_flow_host.host.gates_dispatch import (
    ARCH_NODE,
    REVISE_NODE,
    WRITE_NODE,
    GatesMemory,
    GatesPromptBuilder,
)
from devscene_flow_host.host.loop_answers import ReviewAnswers
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME
from devscene_flow_host.host.run_gates import (
    COMMIT_TEST_FIX_PLAN,
    FAILED_OUTCOME,
    NOT_LANDED_REASON,
    RESOLVE_GATE_ROUND,
    RUN_GATE_ROUND,
    UNFIXABLE_OUTCOME,
)
from devscene_flow_host.host.screened_prompt import (
    require_screened_fixes,
    require_screened_prompt,
)
from devscene_flow_host.host.task_files import TaskFiles
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.terminal_loop import (
    COMMIT_SHARED_CAUSE,
    NO_OPEN_TASK,
    GuardedLoopFunctions,
    listed,
    put_back,
    unchecked,
    undo_unit,
)
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.records.review_park import ReviewParkPair

PLAN_CHANGED_CAUSE: Final = (
    "the agents of {unit} write these files again, and they hold changes of yours that no commit "
    "holds: {paths}. Commit them, or move away a file that no commit holds, then answer."
)

_FIX_AGENT_NODES: Final = frozenset({IMPLEMENT_NODE, REVIEW_NODE})
_PLAN_AGENT_NODES: Final = frozenset({WRITE_NODE, REVISE_NODE, ARCH_NODE})
_MEMORY_KEY: Final = "memory"
_PROMPT_KEY: Final = "prompt"
_FIX_KEY: Final = "fix"
_ANSWERS_KEY: Final = "answers"
_WAIT_KEY: Final = "wait"
_LABEL_KEY: Final = "label"
_RELAUNCHED_KEY: Final = "relaunched"


class TerminalGates:
    """One call. `memory`, and what `answers`, `fix_loop`, `prompts` and `fix_executor` give back,
    hold what the call before remembered, or start afresh when this one does not resume the row."""

    def __init__(
        self,
        drive: TerminalDrive,
        walker: Walker,
        call_ends: Callable[[], bool],
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        scope: GateScope = TASK_GATES,
    ) -> None:
        self.drive = drive
        self._call_ends = call_ends
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._scope = scope
        self._flow = walker.graph.flow
        self.resumes = drive.resumes(self._flow)
        self.memory = GatesMemory()
        self._stored: Mapping[str, object] = {}
        self._wait: tuple[str, bool] | None = None
        if self.resumes:
            with self._decoding():
                self._stored = _row_state(drive.row_state())
                self.memory = GatesMemory.restored(self._stored[_MEMORY_KEY])
                self._wait = _wait(self._stored[_WAIT_KEY])
        self._states: dict[str, Callable[[], object]] = {_MEMORY_KEY: self.memory.state}
        self.files = TaskFiles(
            repo_root,
            state_dir,
            branch,
            walker,
            gate_units(repo_root, state_dir, branch, scope),
            resumes=self.resumes,
            fix_round=scope.review_round,
            own_unit=scope.names,
        )
        self._out: str | None = None
        self._heartbeat = ""
        self._consumed: Callable[[], tuple[int, ...]] = tuple

    @contextlib.contextmanager
    def _decoding(self) -> Iterator[None]:
        try:
            yield
        except ValueError as error:
            raise ValueError(BAD_ROW_STATE.format(flow=self._flow, cause=error)) from None

    # --- what a call before remembered ------------------------------------------------------------

    def answers(self, pairs: Sequence[ReviewParkPair], label: str) -> ReviewAnswers:
        answers = ReviewAnswers(pairs, label)
        if self.resumes:
            with self._decoding():
                answers = ReviewAnswers.restored(pairs, label, self._stored[_ANSWERS_KEY])
        self._states[_ANSWERS_KEY] = answers.state
        return answers

    def fix_loop(self, loop: GateFixLoop) -> GateFixLoop:
        if self.resumes:
            with self._decoding():
                loop = loop.restored(self._stored[_FIX_KEY])
        self._states[_FIX_KEY] = loop.state
        return loop

    def prompts(self, builder: GatesPromptBuilder) -> GatesPromptBuilder:
        if self.resumes:
            with self._decoding():
                builder = builder.restored(self._stored[_PROMPT_KEY])
        self._states[_PROMPT_KEY] = builder.state
        return builder

    def fix_executor(
        self,
        loop: GateFixLoop,
        inner: Executor,
        documents: Callable[[str], Mapping[str, object] | None],
    ) -> Executor:
        with self._decoding():
            return loop.executor(inner, documents, heartbeat=self.say_heartbeat)

    # --- the agent and the round ------------------------------------------------------------------

    def say_heartbeat(self, line: str) -> None:
        self._heartbeat = line

    def heartbeat(self, _dispatch: Dispatch) -> str:
        return self._heartbeat

    def screened(self, inner: AgentPromptBuilder) -> AgentPromptBuilder:
        def build(dispatch: Dispatch) -> str:
            self._require_screened()
            prompt = inner(dispatch)
            self._out = self._unit_at(dispatch.node)
            return prompt

        return build

    def _require_screened(self) -> None:
        root, state_dir, branch = self._repo_root, self._state_dir, self._branch
        number = self._scope.review_round
        if number is None:
            require_screened_prompt(root, state_dir, branch)
        else:
            require_screened_fixes(root, state_dir, branch, number)

    def _unit_at(self, node: str) -> str:
        root, state_dir, branch, scope = self._repo_root, self._state_dir, self._branch, self._scope
        j = resolve_gate_round(root, state_dir, branch, scope.gate_key).number
        if node in _PLAN_AGENT_NODES:
            return plan_unit(j, scope)
        if node not in _FIX_AGENT_NODES:
            raise ValueError(f"no unit of the gates has an agent at '{node}'")
        row = scope.row(j)
        entry = open_unit(row, repo_root=root, state_dir=state_dir, branch=branch)
        if entry is None:
            index = plan_paths(state_dir, branch, j, scope)[0]
            raise ValueError(NO_OPEN_TASK.format(index=index))
        return park_unit(row, entry)

    def terminal_round(self, label: str) -> TerminalRound:
        self.drive.wait_taken()
        wait, self._wait = self._wait, None
        if wait is None or wait[0] != label:
            return TerminalRound(self._call_ends)
        return TerminalRound(self._call_ends, resumed=True, relaunched=wait[1])

    # --- the end of the call ----------------------------------------------------------------------

    def walk_moves(self, consumed: Callable[[], tuple[int, ...]]) -> None:
        """`consumed` is asked at the call's end for the pairs it used."""
        self._consumed = consumed

    def hold(self) -> None:
        if self._out is None:
            raise ValueError(f"the walk of '{self._flow}' handed no agent out")
        self.files.hand_out(self._out)
        self.end()
        self.drive.hold(self._flow, self._state(None), checklist=None)

    def hold_wait(self, running: GateRoundRunning) -> None:
        self.end()
        wait = {_LABEL_KEY: running.label, _RELAUNCHED_KEY: running.relaunched}
        self.drive.hold_wait(self._flow, self._state(wait))

    def end(self) -> None:
        self.drive.note_consumed(self._consumed())
        self.files.save()

    def _state(self, wait: Mapping[str, object] | None) -> dict[str, object]:
        return {**{key: state() for key, state in self._states.items()}, _WAIT_KEY: wait}


def _row_state(stored: Mapping[str, object]) -> Mapping[str, object]:
    if set(stored) != {_MEMORY_KEY, _PROMPT_KEY, _FIX_KEY, _ANSWERS_KEY, _WAIT_KEY}:
        raise ValueError("its keys are not the row's")
    return stored


def _wait(value: object) -> tuple[str, bool] | None:
    if value is None:
        return None
    if isinstance(value, dict) and set(value) == {_LABEL_KEY, _RELAUNCHED_KEY}:
        label, relaunched = value[_LABEL_KEY], value[_RELAUNCHED_KEY]
        if isinstance(label, str) and isinstance(relaunched, bool):
            return label, relaunched
    raise ValueError("the wait is not a label and whether its round was relaunched")


def prepare_gates(
    files: TaskFiles,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    clean: Callable[[str], str],
    narrate: Callable[[str], None],
    scope: GateScope = TASK_GATES,
) -> str | None:
    """`clean` takes this machine's paths out of a text."""
    try:
        refusal = _undo_refusal(
            files,
            scope,
            repo_root=repo_root,
            state_dir=state_dir,
            branch=branch,
            narrate=narrate,
        )
        files.save()
    except Exception as error:
        return unchecked(error, clean)
    return None if refusal is None else clean(refusal)


def _undo_refusal(
    files: TaskFiles,
    scope: GateScope,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
) -> str | None:
    unit = files.unit
    if unit is None:
        return None
    j = plan_round(unit, scope)
    if j is None:
        gate_round = resolve_gate_round(repo_root, state_dir, branch, scope.gate_key)
        # A call killed after the round's last fix landed leaves that fix recorded, and the next
        # round has no plan yet.
        fixing = gate_round.arm == FIX_ARM
        return undo_unit(
            files,
            unit,
            _reviewed_row(scope, gate_round.number) if fixing else None,
            repo_root=repo_root,
            state_dir=state_dir,
            branch=branch,
            narrate=narrate,
        )
    within = plan_paths(state_dir, branch, j, scope)
    refusal, kept = put_back(
        files,
        unit,
        but=within[2],
        repo_root=repo_root,
        state_dir=state_dir,
        branch=branch,
        narrate=narrate,
        within=within,
    )
    if refusal is not None:
        return refusal
    if kept:
        files.restarted(kept)
    else:
        files.closed()
    return None


def _reviewed_row(scope: GateScope, j: int) -> LoopRow | None:
    """Round `j`'s row, `None` where its fixes are not reviewed."""
    row = scope.row(j)
    return None if row.findings_folder is None else row


class GuardedGatesFunctions:
    """`inner` is the row's `RunGatesFunctions` and `notes` the `UnitNotes` its fix loop commits
    with. `clean` takes this machine's paths out of a text."""

    def __init__(
        self,
        inner: FunctionHost,
        files: TaskFiles,
        notes: UnitNotes,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        clean: Callable[[str], str],
        narrate: Callable[[str], None],
        scope: GateScope = TASK_GATES,
    ) -> None:
        self._inner = inner
        self._files = files
        self._notes = notes
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._clean = clean
        self._narrate = narrate
        self._scope = scope
        self._loops: dict[int, GuardedLoopFunctions] = {}

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        if call.function in (PICK_ENTRY, COMMIT_ENTRY):
            try:
                gate_round = await asyncio.to_thread(self._round)
            except Exception as error:
                return Failed("agent", unchecked(error, self._clean))
            return await self._loop(gate_round.number).run(call)
        if call.function == COMMIT_TEST_FIX_PLAN:
            return await self._commit_plan(call)
        refusal = await self._checked(
            self._before_resolve if call.function == RESOLVE_GATE_ROUND else _nothing, save=True
        )
        if refusal is not None:
            return refusal
        result = await self._inner.run(call)
        if call.function == RUN_GATE_ROUND and result == Completed(FAILED_OUTCOME):
            return await self._checked(self._after_failure, save=False) or result
        return result

    async def _checked(self, check: Callable[[], str | None], *, save: bool) -> Failed | None:
        try:
            refusal = await asyncio.to_thread(check)
            if save:
                await asyncio.to_thread(self._files.save)
        except Exception as error:
            return Failed("agent", unchecked(error, self._clean))
        return None if refusal is None else Failed("agent", self._clean(refusal))

    def _round(self) -> GateRound:
        return resolve_gate_round(
            self._repo_root, self._state_dir, self._branch, self._scope.gate_key
        )

    def _plan_paths(self, j: int) -> tuple[str, str, str]:
        return plan_paths(self._state_dir, self._branch, j, self._scope)

    def _loop(self, j: int) -> GuardedLoopFunctions:
        loop = self._loops.get(j)
        if loop is None:
            loop = self._loops[j] = GuardedLoopFunctions(
                self._inner,
                self._files,
                self._notes,
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                index=self._plan_paths(j)[0],
                clean=self._clean,
                narrate=self._narrate,
                row=_reviewed_row(self._scope, j),
            )
        return loop

    def _before_resolve(self) -> str | None:
        gate_round = self._round()
        return None if gate_round.arm == FIX_ARM else self._users_in_plan(gate_round.number)

    def _after_failure(self) -> str | None:
        return self._users_in_plan(self._round().number)

    def _users_in_plan(self, j: int) -> str | None:
        users = self._files.users_under(self._plan_paths(j))
        if not users:
            return None
        return PLAN_CHANGED_CAUSE.format(unit=plan_unit(j, self._scope), paths=listed(users))

    async def _commit_plan(self, call: Call) -> NodeResult:
        index = ""

        def check() -> str | None:
            nonlocal index
            j = self._round().number
            within = self._plan_paths(j)
            index = within[0]
            shared = self._files.for_commit(index, within).shared
            if not shared:
                return None
            self._files.ask(shared)
            return COMMIT_SHARED_CAUSE.format(unit=plan_unit(j, self._scope), paths=listed(shared))

        refusal = await self._checked(check, save=True)
        if refusal is not None:
            return refusal
        result = await self._inner.run(call)
        not_landed = Completed(LANDED_WRONG_OUTCOME, NOT_LANDED_REASON.format(path=index))
        if (
            isinstance(result, Completed)
            and result.outcome in (COMMITTED_OUTCOME, UNFIXABLE_OUTCOME, LANDED_WRONG_OUTCOME)
            and result != not_landed
        ):
            self._files.closed()
        return result


def _nothing() -> str | None:
    return None
