"""What the runners of single-walk engine rows share: the kill switch read as STOP, the row's open
parks, a park written once, the node a halted walk waits at, what a halt records, and an executor
built only when a walk dispatches.

The rule:
- `KillSwitchSignals` is `FileRunSignals` whose `stop_requested` is also true while
  `kill_switch_present(main_repo)`; `halted_by`, `time_stop` and `pause_requested` pass through.
- `HeldPushSignals` is any signals whose `pause_requested` is also true once the row's
  `HeldPushLatch` is held, the inner one then not asked; `stop_requested` passes through.
- `raise_after_held_push` raises `HeldPushError` for a `pause` `Halt` while the latch is held, and
  returns for every other exit. A runner calls it before it acts on the exit, so no pause file is
  written for a held push.
- `open_park_nodes` is the graph's nodes with an open question (`read_open_questions`) raised by
  exactly `<flow> <node>` + `run_records.RAISED_BY_SUFFIX`, in question order, without duplicates.
- `park_once` writes one park through `run_records.write_park`, raised by `<flow> <node>`, then
  narrates `run_exits.PARKED_LINE`. While an open question already carries that raiser it narrates
  `already_parked`, as given, and writes nothing.
- `pending_node` is the node of the saved `Call` or `Dispatch`; any other step, and a walk the
  store cannot read (its `ValueError`), is `NO_NODE`.
- `act_on_halt` acts on a `stop`, `pause` or `undelivered` `Halt`; its caller never passes it a
  `cap` one:
  - `stop` is `run_exits.act_on_exit` over `PlanningOutcome("kill_switch")` while the kill switch is
    present, else `PlanningOutcome("stop_file")`, its STOP line naming `reentry_command`, the task
    engine's when none is given;
  - `pause` and `undelivered` write `run_records.write_pause` with the given phase and next step
    `PAUSE_NEXT_STEP` over `pending_node`, narrate `run_exits.PAUSED_LINE`, and are the halt's own
    reason; a pause the signals' budget raised writes `BUDGET_NEXT_STEP`, carrying their
    `time_stop`, and is `budget`.
- `FirstDispatchExecutor` calls `build` at its first `run` and keeps that executor for every later
  one, so a walk that dispatches nothing never builds it.

Deliberately not covered:
- A park's title and body, the already-parked text, and when to park: the caller's.
- The setup row's parks, whose title and body depend on the node's result: `host/setup_run.py`.
- A loop row's parks and its several pending nodes: `host/loop_exits.py` and `host/loop_run.py`.
"""

import asyncio
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    Executor,
    FlowGraph,
    Halt,
    NodeResult,
    RunExit,
    RunSignals,
    Walker,
)

from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome
from devscene_flow_host.host.push_points import HeldPushError, HeldPushLatch
from devscene_flow_host.host.run_control import FileRunSignals, HaltedBy, kill_switch_present
from devscene_flow_host.host.run_exits import (
    PARKED_LINE,
    PAUSED_LINE,
    REENTRY_COMMANDS,
    StopKind,
    act_on_exit,
)
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park, write_pause
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    read_open_questions,
)
from devscene_flow_host.records.ledger import TASK_ENGINE

NO_NODE: Final = "none"
ASK_BINDING: Final = "<ask>"
PAUSE_NEXT_STEP: Final = "call {node}"
BUDGET_NEXT_STEP: Final = "call {node}; {detail}"
UNBOUND_EXIT: Final = "the walk of '{flow}' ended in {exit}, which this row does not act on"


class KillSwitchSignals:
    def __init__(self, inner: FileRunSignals, main_repo: Path) -> None:
        self._inner = inner
        self._main_repo = main_repo

    @property
    def halted_by(self) -> HaltedBy | None:
        return self._inner.halted_by

    @property
    def time_stop(self) -> str | None:
        return self._inner.time_stop

    def stop_requested(self) -> bool:
        return self._inner.stop_requested() or kill_switch_present(self._main_repo)

    def pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool:
        return self._inner.pause_requested(pending)


class HeldPushSignals:
    def __init__(self, inner: RunSignals, latch: HeldPushLatch) -> None:
        self._inner = inner
        self._latch = latch

    def stop_requested(self) -> bool:
        return self._inner.stop_requested()

    def pause_requested(self, pending: Sequence[Dispatch | Call]) -> bool:
        return self._latch.held or self._inner.pause_requested(pending)


def raise_after_held_push(exit_: RunExit, latch: HeldPushLatch) -> None:
    if latch.held and isinstance(exit_, Halt) and exit_.reason == "pause":
        raise HeldPushError()


class FirstDispatchExecutor:
    def __init__(self, build: Callable[[], Executor]) -> None:
        self._build = build
        self._inner: Executor | None = None

    async def run(self, dispatch: Dispatch) -> NodeResult:
        if self._inner is None:
            self._inner = self._build()
        return await self._inner.run(dispatch)


def open_park_nodes(
    graph: FlowGraph, repo_root: Path, state_dir: str, branch: str
) -> tuple[str, ...]:
    raisers = {f"{graph.flow} {node}{RAISED_BY_SUFFIX}": node for node in graph.nodes}
    standing = read_open_questions(repo_root, state_dir, branch)
    nodes = (raisers.get(question.raised_by or "") for question in standing)
    return tuple(dict.fromkeys(node for node in nodes if node is not None))


async def park_once(
    *,
    graph: FlowGraph,
    node: str,
    title: str,
    body: str,
    repo_root: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
    already_parked: str,
) -> None:
    raised_by = f"{graph.flow} {node}"
    standing = read_open_questions(repo_root, state_dir, branch)
    if any(question.raised_by == raised_by + RAISED_BY_SUFFIX for question in standing):
        narrate(already_parked)
        return
    await asyncio.to_thread(
        write_park,
        repo_root,
        state_dir,
        branch,
        raised_by=raised_by,
        title=title,
        body=body,
    )
    directory = f"{state_dir}/{CLARIFICATIONS_DIRECTORY}/{branch}"
    narrate(PARKED_LINE.format(branch=branch, directory=directory))


async def pending_node(walker: Walker) -> str:
    try:
        step = await asyncio.to_thread(walker.current)
    except ValueError:
        return NO_NODE
    if isinstance(step, (Call, Dispatch)):
        return step.node
    return NO_NODE


async def act_on_halt(
    halt: Halt,
    *,
    graph: FlowGraph,
    walker: Walker,
    signals: KillSwitchSignals,
    phase: str,
    repo_root: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    observations: Observations,
    narrate: Callable[[str], None],
    reentry_command: str = REENTRY_COMMANDS[TASK_ENGINE],
) -> StopKind:
    if halt.reason == "stop":
        killed = kill_switch_present(main_repo)
        return await act_on_exit(
            PlanningOutcome("kill_switch" if killed else "stop_file"),
            graph=graph,
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            wrapper=commit_wrapper_path(main_repo),
            observations=observations,
            narrate=narrate,
            now=datetime.now(UTC),
            reentry_command=reentry_command,
        )
    pending = await pending_node(walker)
    budget = halt.reason == "pause" and signals.halted_by == "budget"
    if budget:
        next_step = BUDGET_NEXT_STEP.format(node=pending, detail=signals.time_stop)
    else:
        next_step = PAUSE_NEXT_STEP.format(node=pending)
    await asyncio.to_thread(
        write_pause,
        repo_root,
        state_dir,
        branch,
        phase=phase,
        next_step=next_step,
        now=datetime.now(UTC),
    )
    narrate(PAUSED_LINE.format(branch=branch, phase=phase))
    if halt.reason == "undelivered":
        return "undelivered"
    return "budget" if budget else "pause"
