"""`run_gates_row`: one drive of the `task_run_gates` row's walk, run with GraphScene's
`start_run` / `continue_run` to its `RunExit`, and acted on.

The rule:
- The entry, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting
  as none:
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued with
    its `resume_outcome` when `host/call_failures.py` → `answered_function_interrupt` holds for
    the answered pairs; unanswered, it is `park`, narrating `run_exits.STILL_PARKED_LINE`, running
    nothing and writing nothing (`harness-runs/lessons.md` → "A park is left only by its answer").
    `call_failures.setup_origin` is never the test: it answers only for `host/phases.py` →
    `SETUP_FLOWS`;
  - a saved `Call` is continued with `outcome=None`;
  - anything else is `start_run` from the graph's start, `resolve`: G.0 re-derives the round on
    every drive.
- The run: `FileRunSignals` with `EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT)` as
  its boundary and a `TimeBudget` over `read_deadline(environ)`, wrapped so `stop_requested` is
  also true while `kill_switch_present(main_repo)`; a `FileDispatchCounter` never reset, created
  at `0` when its file is absent; `planning_limits()`; `call_failures.FAILURE_OUTCOME`;
  `RunGatesFunctions`, given the request's `read_process_table` (by default the real `ps` read);
  a `NodeSessions` as launch and call sink, closed in a `finally`. The graph
  has no dispatch node, so the executor is `_NoDispatch`, which refuses any dispatch.
- Acting on the exit:
  - `End` reads `G`'s ledger mark: resolved is `handed_off` with `next_entry` `None`; otherwise
    `HAND_OFF_LINE` is narrated and it is `handed_off` with `next_entry` `RUN_GATES_ENTRY`;
  - an `Interrupt` bound `ASK_BINDING` at function node `N` is `park`. With an open question raised
    by `task_run_gates <N>` + `run_records.RAISED_BY_SUFFIX`, `ALREADY_PARKED_NARRATION` is
    narrated and nothing written; otherwise one park is written through `run_records.write_park`,
    raised by `task_run_gates <N>`, with `call_failures.function_failure_park`'s title and body
    over the node's `launch_result`; then `run_exits.PARKED_LINE`;
  - a `Stop` bound `ESCALATE_BINDING` is `run_exits.act_on_exit` over a `run` `PlanningOutcome`
    carrying the exit and the sessions;
  - `Halt("stop")` is `act_on_exit` over `PlanningOutcome("kill_switch")` while the kill switch is
    present, else `PlanningOutcome("stop_file")`;
  - `Halt("pause")` and `Halt("undelivered")` write `run_records.write_pause` with phase
    `RUN_GATES_PAUSE_PHASE` and next step `PAUSE_NEXT_STEP` over the pending call's node, narrate
    `run_exits.PAUSED_LINE`, and are `undelivered` for the latter; a pause the signals' budget
    raised writes `BUDGET_NEXT_STEP`, carrying their `time_stop`, and is `budget`, else `pause`;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`.
- `consumed` is the indices, ascending, of every answered pair whose `call_failures.function_origin`
  is a function node of the graph, whenever a walk ran. A pair the engine session raised for Phase
  G has no such origin and is left for G.0.

Deliberately not covered:
- The engine's row loop, its resolved check and the hand-off line: `host/engine_run.py`.
- The gate round's launch, wait and round-ending step, and the ledger flip's commit:
  `host/run_gates.py` and `host/gate_round.py`.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    End,
    FlowGraph,
    FunctionNode,
    Halt,
    Interrupt,
    NodeResult,
    RunExit,
    Stop,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    answered_function_interrupt,
    function_failure_park,
    function_origin,
)
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.gate_round import ProcessTableReader, read_process_table
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    HaltedBy,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.run_exits import (
    PARKED_LINE,
    PAUSED_LINE,
    STILL_PARKED_LINE,
    StopKind,
    act_on_exit,
)
from devscene_flow_host.host.run_gates import RUN_GATES_EXEMPT, RunGatesFunctions
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park, write_pause
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    read_answered_pairs,
    read_open_questions,
)
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    RUN_GATES_ENTRY,
    read_ledger_entries,
)

ASK_BINDING: Final = "<ask>"
ESCALATE_BINDING: Final = "<escalate>"
RUN_GATES_PAUSE_PHASE: Final = "G"
PAUSE_NEXT_STEP: Final = "call {node}"
BUDGET_NEXT_STEP: Final = "call {node}; {detail}"
HAND_OFF_LINE: Final = "G: the engine session runs Phase G from here"
ALREADY_PARKED_NARRATION: Final = (
    "G: the park raised by {node} is still unanswered; not written again"
)
UNBOUND_EXIT: Final = "the walk of '{flow}' ended in {exit}, which this row does not act on"
NO_DISPATCH: Final = "the '{flow}' graph has no dispatch node, so '{node}' cannot be dispatched"
NO_NODE: Final = "none"


@dataclass(frozen=True)
class RunGatesRequest:
    """`SetupRequest`'s fields a function-only row needs, and the round's process-table reader."""

    branch: str
    worktree: Path
    main_repo: Path
    state_dir: str
    graph: FlowGraph
    log_path: Path
    formatter: str
    observations: Observations
    narrate: Callable[[str], None]
    environ: Mapping[str, str]
    read_process_table: ProcessTableReader = read_process_table


@dataclass(frozen=True)
class RunGatesOutcome:
    kind: StopKind
    consumed: tuple[int, ...] = ()
    next_entry: str | None = None


class _Signals:
    """`FileRunSignals`, with the main checkout's kill switch also read as STOP."""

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


class _NoDispatch:
    def __init__(self, flow: str) -> None:
        self._flow = flow

    async def run(self, dispatch: Dispatch) -> NodeResult:
        raise ValueError(NO_DISPATCH.format(flow=self._flow, node=dispatch.node))


async def run_gates_row(request: RunGatesRequest) -> RunGatesOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    walker = open_walker(worktree, branch, graph)
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None

    pairs = read_answered_pairs(worktree, state_dir, branch)
    outcome: str | None = None
    continuing = False
    if (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        if not answered_function_interrupt(graph, saved, pairs):
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=saved.node))
            return RunGatesOutcome("park")
        outcome, continuing = saved.resume_outcome, True
    elif isinstance(saved, Call):
        continuing = True
    consumed = tuple(sorted(pair.index for pair in pairs if function_origin(graph, pair)))

    limits = planning_limits()
    sessions = NodeSessions(
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrate,
        backoff_seconds=limits.backoff_seconds,
        undelivered_limit=UNDELIVERED_LIMIT,
    )
    signals = _Signals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT),
        ),
        request.main_repo,
    )
    exit_: RunExit
    try:
        counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            counter.reset()
        functions = RunGatesFunctions(
            repo_root=worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            narrate=request.narrate,
            environ=request.environ,
            observations=request.observations,
            read_process_table=request.read_process_table,
        )
        executor = _NoDispatch(graph.flow)
        if continuing:
            exit_ = await continue_run(
                walker,
                executor,
                signals=signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                outcome=outcome,
                functions=functions,
                call_sink=sessions,
            )
        else:
            exit_ = await start_run(
                walker,
                executor,
                signals=signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                functions=functions,
                call_sink=sessions,
            )
    finally:
        sessions.close()

    return await _act(request, walker, sessions, signals, exit_, consumed)


async def _act(
    request: RunGatesRequest,
    walker: Walker,
    sessions: NodeSessions,
    signals: _Signals,
    exit_: RunExit,
    consumed: tuple[int, ...],
) -> RunGatesOutcome:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        entries = read_ledger_entries(request.worktree, state_dir, branch)
        mark = next((entry.mark for entry in entries if entry.id == RUN_GATES_ENTRY), None)
        if mark in RESOLVED_VALUES:
            return RunGatesOutcome("handed_off", consumed)
        request.narrate(HAND_OFF_LINE)
        return RunGatesOutcome("handed_off", consumed, RUN_GATES_ENTRY)
    if isinstance(exit_, Interrupt) and exit_.binding == ASK_BINDING:
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            await _park(request, node, sessions.launch_result(node.id))
            return RunGatesOutcome("park", consumed)
    if isinstance(exit_, Stop) and exit_.binding == ESCALATE_BINDING:
        kind = await _act_on_exit(request, PlanningOutcome("run", exit=exit_, sessions=sessions))
        return RunGatesOutcome(kind, consumed)
    if isinstance(exit_, Halt) and exit_.reason == "stop":
        killed = kill_switch_present(request.main_repo)
        kind = await _act_on_exit(
            request, PlanningOutcome("kill_switch" if killed else "stop_file")
        )
        return RunGatesOutcome(kind, consumed)
    if isinstance(exit_, Halt) and exit_.reason in ("pause", "undelivered"):
        pending = await _pending_node(walker)
        budget = exit_.reason == "pause" and signals.halted_by == "budget"
        if budget:
            next_step = BUDGET_NEXT_STEP.format(node=pending, detail=signals.time_stop)
        else:
            next_step = PAUSE_NEXT_STEP.format(node=pending)
        await asyncio.to_thread(
            write_pause,
            request.worktree,
            state_dir,
            branch,
            phase=RUN_GATES_PAUSE_PHASE,
            next_step=next_step,
            now=datetime.now(UTC),
        )
        request.narrate(PAUSED_LINE.format(branch=branch, phase=RUN_GATES_PAUSE_PHASE))
        if exit_.reason == "undelivered":
            return RunGatesOutcome("undelivered", consumed)
        return RunGatesOutcome("budget" if budget else "pause", consumed)
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )


async def _act_on_exit(request: RunGatesRequest, outcome: PlanningOutcome) -> StopKind:
    return await act_on_exit(
        outcome,
        graph=request.graph,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        wrapper=commit_wrapper_path(request.main_repo),
        observations=request.observations,
        narrate=request.narrate,
        now=datetime.now(UTC),
    )


async def _park(request: RunGatesRequest, node: FunctionNode, result: NodeResult | None) -> None:
    branch = request.branch
    state_dir = request.state_dir
    raised_by = f"{request.graph.flow} {node.id}"
    standing = read_open_questions(request.worktree, state_dir, branch)
    if any(question.raised_by == raised_by + RAISED_BY_SUFFIX for question in standing):
        request.narrate(ALREADY_PARKED_NARRATION.format(node=node.id))
        return
    park = function_failure_park(node, result)
    await asyncio.to_thread(
        write_park,
        request.worktree,
        state_dir,
        branch,
        raised_by=raised_by,
        title=park.title,
        body=park.body,
    )
    directory = f"{state_dir}/{CLARIFICATIONS_DIRECTORY}/{branch}"
    request.narrate(PARKED_LINE.format(branch=branch, directory=directory))


async def _pending_node(walker: Walker) -> str:
    try:
        step = await asyncio.to_thread(walker.current)
    except ValueError:
        return NO_NODE
    if isinstance(step, (Call, Dispatch)):
        return step.node
    return NO_NODE
