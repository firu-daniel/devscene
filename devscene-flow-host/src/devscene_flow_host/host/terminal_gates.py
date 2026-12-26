"""What keeps the user's files out of a task run's gate rounds in a run typed in a terminal:
`prepare_gates`, before a walk starts afresh, and `GuardedGatesFunctions`, before each function of
the row. The units are those of `host/gate_units.py`, and whose a file is `TaskFiles` decides.

The rule:
- `prepare_gates` answers a one-line refusal, with which no walk may start, or `None`. With a unit
  open, what it left is put back and copied aside by `host/terminal_loop.py` → `put_back`:
  - for a fix, every file it changed;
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
    files.
  - At `resolve_gate_round` on the `run` and `answer` arms, before the call, and after a
    `run_gate_round` that answers `failed`, a change of the user's under the round's `plan_paths`
    refuses every time, for as long as it stands, since the plan's agents write those files again.
  - At `commit_test_fix_plan` the user's files are left out, and a file under the round's
    `plan_paths` that holds changes of both refuses once and then goes into the commit as it is. A
    commit that landed, right or wrong, closes the unit; a `landed_wrong` that made no commit,
    `NOT_LANDED_REASON`, does not.

Deliberately not covered:
- A user-review round's gates.
- A tick of a round's last fix that no commit holds: it moves the round on, so the caller takes it
  back before it builds `TaskFiles`.
- Giving `TaskFiles.leave_out_file` to the functions that commit, calling `prepare_gates` and asking
  what it refuses: the row's.
"""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Final

from graphscene import Call, Completed, Failed, FunctionHost, NodeResult

from devscene_flow_host.host.entry_loop import COMMIT_ENTRY, PICK_ENTRY, UnitNotes
from devscene_flow_host.host.fix_loop import FIX_ARM
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, GateRound, resolve_gate_round
from devscene_flow_host.host.gate_units import plan_paths, plan_round, plan_unit
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME
from devscene_flow_host.host.run_gates import (
    COMMIT_TEST_FIX_PLAN,
    FAILED_OUTCOME,
    NOT_LANDED_REASON,
    RESOLVE_GATE_ROUND,
    RUN_GATE_ROUND,
    UNFIXABLE_OUTCOME,
)
from devscene_flow_host.host.task_files import TaskFiles
from devscene_flow_host.host.terminal_loop import (
    COMMIT_SHARED_CAUSE,
    GuardedLoopFunctions,
    listed,
    put_back,
    unchecked,
)

PLAN_CHANGED_CAUSE: Final = (
    "the agents of {unit} write these files again, and they hold changes of yours that no commit "
    "holds: {paths}. Commit them, or move away a file that no commit holds, then answer."
)


def prepare_gates(
    files: TaskFiles,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    clean: Callable[[str], str],
    narrate: Callable[[str], None],
) -> str | None:
    """`clean` takes this machine's paths out of a text."""
    try:
        refusal = _undo_refusal(
            files, repo_root=repo_root, state_dir=state_dir, branch=branch, narrate=narrate
        )
        files.save()
    except Exception as error:
        return unchecked(error, clean)
    return None if refusal is None else clean(refusal)


def _undo_refusal(
    files: TaskFiles,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
) -> str | None:
    unit = files.unit
    if unit is None:
        return None
    j = plan_round(unit)
    within = None if j is None else plan_paths(state_dir, branch, j)
    refusal, kept = put_back(
        files,
        unit,
        but=None if within is None else within[2],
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
    ) -> None:
        self._inner = inner
        self._files = files
        self._notes = notes
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._clean = clean
        self._narrate = narrate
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
        return resolve_gate_round(self._repo_root, self._state_dir, self._branch, TASK_GATE_KEY)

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
                index=plan_paths(self._state_dir, self._branch, j)[0],
                clean=self._clean,
                narrate=self._narrate,
            )
        return loop

    def _before_resolve(self) -> str | None:
        gate_round = self._round()
        return None if gate_round.arm == FIX_ARM else self._users_in_plan(gate_round.number)

    def _after_failure(self) -> str | None:
        return self._users_in_plan(self._round().number)

    def _users_in_plan(self, j: int) -> str | None:
        users = self._files.users_under(plan_paths(self._state_dir, self._branch, j))
        if not users:
            return None
        return PLAN_CHANGED_CAUSE.format(unit=plan_unit(j), paths=listed(users))

    async def _commit_plan(self, call: Call) -> NodeResult:
        index = ""

        def check() -> str | None:
            nonlocal index
            j = self._round().number
            within = plan_paths(self._state_dir, self._branch, j)
            index = within[0]
            shared = self._files.for_commit(index, within).shared
            if not shared:
                return None
            self._files.ask(shared)
            return COMMIT_SHARED_CAUSE.format(unit=plan_unit(j), paths=listed(shared))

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
