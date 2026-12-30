"""`run_single_row`: one drive of a row whose whole work is one walk of its graph, run with
GraphScene's `start_run` / `continue_run` to its `RunExit`, and acted on.

The rule:
- The caller gives what is the row's own: its `functions`; `latch`, the `HeldPushLatch` it built
  those functions with; `executor`, which builds its executor over the drive's `NodeSessions`;
  `pause_phase`; `already_parked`, a template over `{node}`;
  `reentry_command`, the command the STOP line names, `REENTRY_COMMANDS[TASK_ENGINE]` when not
  given; `worked_in_this_drive`, false when not given; `terminal_entry`, the ledger entry a
  failed completion check's park names as open, `RUN_COMPLETE_ENTRY` when not given; and
  `before_acting`, called after the held-push check and before the exit is acted on, so an exception
  it raises leaves the row with nothing written for the exit.
- The entry, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting
  as none, decided in this order:
  - any node of the graph in `host/row_walk.py` → `open_park_nodes` is `park`: `run_exits.
    STILL_PARKED_LINE` is narrated with those nodes, joined by `, `, and nothing runs or is
    written (`harness-runs/lessons.md` → "A park is left only by its answer");
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued with
    its `resume_outcome` when `host/call_failures.py` → `answered_function_interrupt` holds for
    this graph's own answered pairs; otherwise it is `park` as above;
  - a saved `Call` is continued with `outcome=None`, so no node before it runs again;
  - with a `terminal` that `resumes` the graph's flow, a saved `Dispatch` or `DispatchSet` is
    continued with `outcome=None`, so its agent's return is taken;
  - anything else is `start_run` from the graph's start.
- The run: `FileRunSignals` with `EverySet(MAX_CONCURRENT_DISPATCHES)` as its boundary, a
  `TimeBudget` over `read_deadline(environ)` and `first_exempt=not worked_in_this_drive`, wrapped
  in `KillSwitchSignals` over the main checkout, then in `HeldPushSignals` over `latch`, so a held
  push stops the walk at its next set, one the graph runs with its predecessor left out; a
  `FileDispatchCounter` never reset, created at
  `0` when its file is absent; `planning_limits()`; `call_failures.FAILURE_OUTCOME`; one
  `NodeSessions` as launch, call, usage and stream sink, closed in a `finally`; and `executor`
  called at the first dispatch, so a drive that dispatches nothing never builds one.
- With a `terminal`, `TerminalSessions` takes the place of `NodeSessions`, and the executor, limits,
  signals and counter pass through the `TerminalDrive`'s wrappers. `AgentsNeeded` leaves this
  function unchanged: the caller, which owns the row's state, calls `hold`. An exception that ends
  the call carries no `consumed`, so a caller whose walk used answers gives them to
  `TerminalDrive.note_consumed` itself. A docs row counts an answer about the switched-off phase
  only once `settle_docs_phase_off` acted on it; it is then archived, so an agent that reports the
  phase off later asks again.
- Acting on the exit:
  - `Halt("pause")` with `latch` held is `HeldPushError`, raised before any pause file is written;
  - `End` is `handed_off`;
  - an `Interrupt` bound `ASK_BINDING` at function node `N` is `park`, its title and body
    `call_failures.function_failure_park`'s over the node's `launch_result` and
    `terminal_entry`, written through `park_once`, raised by `<flow> <N>`;
  - `Halt("stop")`, `Halt("pause")` and `Halt("undelivered")` are `host/row_walk.py` →
    `act_on_halt`'s, with phase `pause_phase` and `reentry_command`;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`.
- A graph's own answered pairs, `own_answered_pairs`, are those raised by exactly `<flow> <node>` +
  `run_records.RAISED_BY_SUFFIX`: graphs share node ids, so a bare or foreign origin is never this
  row's. `consumed` is their indices, ascending, whenever a walk ran.
- `RefusingExecutor(row)` is the executor of a row whose graph dispatches no agent: a dispatch is a
  `ValueError` worded `NO_AGENT`, naming the row and the node.
- `uncommitted_call(request, node, entry)` is the one home of a row's re-entry test: true when the
  row's saved walk is a `Call` at `node` and `entry` is not resolved in the ledger `HEAD` holds
  (`read_committed_ledger_entries`), no line counting as open; a walk the store cannot read is
  `False`. A `RecordError` reading `HEAD`'s ledger propagates.
- `answered_before_commit(request, node, entry)` is that test for a question at `node`: true when
  the saved walk is an `Interrupt` there that one of this graph's own answered pairs answers, no
  question of the graph stands open, and `entry` is not resolved in the ledger `HEAD` holds. An
  unreadable walk and a `RecordError` go as for `uncommitted_call`.

Deliberately not covered:
- Whether the row runs, and how the drive ends: the engine's, `host/engine_run.py`.
- The Run gates and setup rows, whose entry rules differ: `host/run_gates_run.py` and
  `host/setup_run.py`.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    DispatchCounter,
    DispatchSet,
    End,
    Executor,
    FlowGraph,
    FunctionHost,
    FunctionNode,
    Halt,
    Interrupt,
    NodeResult,
    RunExit,
    RunSignals,
    Stop,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    answered_function_interrupt,
    function_failure_park,
)
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.re_entry import current_step
from devscene_flow_host.host.row_walk import (
    ASK_BINDING,
    NO_NODE,
    UNBOUND_EXIT,
    FirstDispatchExecutor,
    HeldPushSignals,
    act_on_halt,
    open_park_nodes,
    park_once,
    raise_after_held_push,
)
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    KillSwitchSignals,
    planning_limits,
)
from devscene_flow_host.host.run_exits import REENTRY_COMMANDS, STILL_PARKED_LINE, StopKind
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX
from devscene_flow_host.host.terminal_drive import TerminalDrive, TerminalSessions
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import AnsweredPair, read_answered_pairs
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    RUN_COMPLETE_ENTRY,
    TASK_ENGINE,
    read_committed_ledger_entries,
)

NO_AGENT: Final = "the {row} row dispatches no agent, and node '{node}' asked for one"


@dataclass(frozen=True)
class RowRequest:
    """`RunGatesRequest`'s fields but its process-table reader, meaning what they mean there.

    `terminal` is set only in a run typed in a terminal, whose session starts the agents.
    `screened_checklist` is the SHA-256 of the checklist such a run may commit."""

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
    plugin_dir: Path
    plugin_dir_added: bool
    command: tuple[str, ...]
    shared_args: tuple[str, ...]
    venv: Path | None
    scratch: Path
    run_reports: RunReportsTarget | None = None
    terminal: TerminalDrive | None = None
    screened_checklist: str | None = None


@dataclass(frozen=True)
class RowOutcome:
    kind: StopKind
    consumed: tuple[int, ...] = ()


class RefusingExecutor:
    def __init__(self, row: str) -> None:
        self._row = row

    async def run(self, dispatch: Dispatch) -> NodeResult:
        raise ValueError(NO_AGENT.format(row=self._row, node=dispatch.node))


def uncommitted_call(request: RowRequest, node: str, entry: str) -> bool:
    walker = open_walker(request.worktree, request.branch, request.graph)
    try:
        saved = current_step(walker, request.worktree, request.branch).action
    except ValueError:
        return False
    if not (isinstance(saved, Call) and saved.node == node):
        return False
    return not _resolved_in_head(request, entry)


def answered_before_commit(request: RowRequest, node: str, entry: str) -> bool:
    worktree, state_dir, branch, graph = (
        request.worktree,
        request.state_dir,
        request.branch,
        request.graph,
    )
    try:
        saved = open_walker(worktree, branch, graph).current()
    except ValueError:
        return False
    if not (isinstance(saved, Interrupt) and saved.node == node):
        return False
    if open_park_nodes(graph, worktree, state_dir, branch):
        return False
    pairs = own_answered_pairs(graph, worktree, state_dir, branch)
    if not answered_function_interrupt(graph, saved, pairs):
        return False
    return not _resolved_in_head(request, entry)


def _resolved_in_head(request: RowRequest, entry: str) -> bool:
    entries = read_committed_ledger_entries(request.worktree, request.state_dir, request.branch)
    return any(e.id == entry and e.mark in RESOLVED_VALUES for e in entries)


def own_answered_pairs(
    graph: FlowGraph, repo_root: Path, state_dir: str, branch: str
) -> list[AnsweredPair]:
    raisers = {f"{graph.flow} {node}{RAISED_BY_SUFFIX}" for node in graph.nodes}
    return [
        pair
        for pair in read_answered_pairs(repo_root, state_dir, branch)
        if pair.raised_by in raisers
    ]


async def run_single_row(
    request: RowRequest,
    *,
    functions: FunctionHost,
    latch: HeldPushLatch,
    executor: Callable[[NodeSessions], Executor],
    pause_phase: str,
    already_parked: str,
    reentry_command: str = REENTRY_COMMANDS[TASK_ENGINE],
    worked_in_this_drive: bool = False,
    terminal_entry: str = RUN_COMPLETE_ENTRY,
    before_acting: Callable[[], None] | None = None,
) -> RowOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    terminal = request.terminal
    walker = open_walker(worktree, branch, graph)
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None

    standing = await asyncio.to_thread(open_park_nodes, graph, worktree, state_dir, branch)
    if standing:
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(standing)))
        return RowOutcome("park")
    pairs = own_answered_pairs(graph, worktree, state_dir, branch)
    outcome: str | None = None
    continuing = isinstance(saved, Call)
    if (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        if not answered_function_interrupt(graph, saved, pairs):
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=saved.node))
            return RowOutcome("park")
        outcome, continuing = saved.resume_outcome, True
    if (
        terminal is not None
        and terminal.resumes(graph.flow)
        and isinstance(saved, (Dispatch, DispatchSet))
    ):
        continuing = True

    limits = planning_limits()
    sessions: NodeSessions
    if terminal is not None:
        limits = terminal.limits(limits)
        sessions = TerminalSessions(
            drive=terminal,
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrate,
            backoff_seconds=limits.backoff_seconds,
            undelivered_limit=UNDELIVERED_LIMIT,
        )
    else:
        sessions = NodeSessions(
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrate,
            backoff_seconds=limits.backoff_seconds,
            undelivered_limit=UNDELIVERED_LIMIT,
            run_reports=request.run_reports,
        )
    signals = KillSwitchSignals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=EverySet(MAX_CONCURRENT_DISPATCHES),
            first_exempt=not worked_in_this_drive,
        ),
        request.main_repo,
    )
    run_signals: RunSignals = HeldPushSignals(signals, latch)
    exit_: RunExit
    try:
        file_counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            file_counter.reset()
        counter: DispatchCounter = file_counter
        first_dispatch: Executor = FirstDispatchExecutor(lambda: executor(sessions))
        if terminal is not None:
            run_signals = terminal.signals(run_signals)
            counter = terminal.counter(counter)
            first_dispatch = terminal.wrap(first_dispatch)
        if continuing:
            exit_ = await continue_run(
                walker,
                first_dispatch,
                signals=run_signals,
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
                first_dispatch,
                signals=run_signals,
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

    raise_after_held_push(exit_, latch)
    if before_acting is not None:
        before_acting()
    kind = await _act(
        request,
        walker,
        sessions,
        signals,
        exit_,
        pause_phase=pause_phase,
        already_parked=already_parked,
        reentry_command=reentry_command,
        terminal_entry=terminal_entry,
    )
    return RowOutcome(kind, tuple(pair.index for pair in pairs))


async def _act(
    request: RowRequest,
    walker: Walker,
    sessions: NodeSessions,
    signals: KillSwitchSignals,
    exit_: RunExit,
    *,
    pause_phase: str,
    already_parked: str,
    reentry_command: str,
    terminal_entry: str,
) -> StopKind:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        return "handed_off"
    if isinstance(exit_, Interrupt) and exit_.binding == ASK_BINDING:
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            park = function_failure_park(
                node, sessions.launch_result(node.id), entry=terminal_entry
            )
            await park_once(
                graph=graph,
                node=node.id,
                title=park.title,
                body=park.body,
                repo_root=request.worktree,
                state_dir=state_dir,
                branch=branch,
                narrate=request.narrate,
                already_parked=already_parked.format(node=node.id),
            )
            return "park"
    if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
        return await act_on_halt(
            exit_,
            graph=graph,
            walker=walker,
            signals=signals,
            phase=pause_phase,
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            observations=request.observations,
            narrate=request.narrate,
            reentry_command=reentry_command,
        )
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )
