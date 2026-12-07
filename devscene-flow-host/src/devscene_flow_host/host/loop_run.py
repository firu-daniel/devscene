"""`run_entry_loop`: one drive of a unit-loop row's walk, composed from the host's pieces and run
with GraphScene's `start_run` / `continue_run` to its `RunExit`, as `host/planning_run.py` →
`run_planning` composes the planning row's.

The rule: in `run_planning`'s order —
1. the kill switch present in the main checkout is `kind="kill_switch"`, and the worktree's
   `<stateDir>/STOP` present is `kind="stop_file"`, each before anything is written;
2. then the dispatch counter is reset and the walker opened (`host/walking.py` → `open_walker`);
3. then the drive start, `host/drive_start.py` → `prepare_drive`, over the main checkout's
   `push_script_path` and `restore_script_path`, `keep_walk` being `answered_function_park`;
4. then `decide_loop_entry` is asked: `LoopDone` is `kind="done"`; `LoopStillParked` is
   `kind="parked"` with the node as `pending_nodes`; `StartLoop` runs `start_run` from its
   `entry` node and `ContinueLoop` runs `continue_run` with its outcome, each with
   `FAILURE_OUTCOME` and `UNDELIVERED_LIMIT`, under `planning_limits()`.
The executor is `ClaudeExecutor`, its prompts from a `LoopPromptBuilder` given the graph and the
plugin directory, its environment
`session_env(request.environ, venv=request.venv)`, wrapped in an `EntryLoopExecutor` sharing the
builder's `FindingsMemory`, one `UnitNotes` and `NodeSessions.return_document`. `NodeSessions` is
the stream, usage, launch and call sink, closed once the run returns or raises. The function host
is `EntryLoopFunctions` over the main checkout's commit wrapper and push script, sharing that
`UnitNotes`. The signals carry a `TimeBudget` over `read_deadline(request.environ)` and a
`UnitBoundary`, so the first unit of a drive always runs. A `Halt` exit carries the pending nodes
of `walker.current()`; a `Halt("pause")` the budget raised carries `signals.time_stop` as
`time_stop`, any other exit `None`.
The builder's `notes` is `UnitAnswers.notes_for` (`host/loop_answers.py`), over
`read_answered_pairs`, built once after `decide_loop_entry` answers `StartLoop` or `ContinueLoop`.
`EntryLoopFunctions`' `on_committed` is `UnitAnswers.unit_committed`, so the `run` outcome's
`consumed` is the pairs of every unit that committed in this drive, whatever the exit; every other
kind's is `()`.

Deliberately not covered:
- Acting on the exit: `act_on_loop_exit`.
- Running the row inside a drive: `host/engine_run.py`'s row adapter.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TypeAlias

from graphscene import (
    Call,
    Dispatch,
    DispatchSet,
    FlowGraph,
    Halt,
    RunExit,
    Wait,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.drive_start import prepare_drive, restore_script_path
from devscene_flow_host.host.entry_loop import (
    EntryLoopFunctions,
    LoopRow,
    UnitBoundary,
    UnitNotes,
)
from devscene_flow_host.host.loop_answers import UnitAnswers
from devscene_flow_host.host.loop_entry import (
    ContinueLoop,
    LoopDone,
    LoopStillParked,
    decide_loop_entry,
)
from devscene_flow_host.host.loop_prompts import (
    EntryLoopExecutor,
    FindingsMemory,
    LoopPromptBuilder,
)
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_entry import answered_function_park
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.run_control import (
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.time_budget import TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name

LoopKind: TypeAlias = Literal["done", "kill_switch", "stop_file", "parked", "run"]


@dataclass(frozen=True)
class LoopRequest:
    """`PlanningRequest`'s fields plus the row: `command` is the agent CLI's argv prefix; `venv`
    is the flow host's environment directory, or `None`."""

    branch: str
    worktree: Path
    main_repo: Path
    plugin_dir: Path
    graph: FlowGraph
    log_path: Path
    formatter: str
    plugin_dir_added: bool
    command: tuple[str, ...]
    shared_args: tuple[str, ...]
    environ: Mapping[str, str]
    venv: Path | None
    scratch: Path
    observations: Observations
    narrate: Callable[[str], None]
    row: LoopRow


@dataclass(frozen=True)
class LoopOutcome:
    kind: LoopKind
    exit: RunExit | None = None
    sessions: NodeSessions | None = None
    pending_nodes: tuple[str, ...] = ()
    time_stop: str | None = None
    consumed: tuple[int, ...] = ()


async def run_entry_loop(request: LoopRequest) -> LoopOutcome:
    if kill_switch_present(request.main_repo):
        return LoopOutcome("kill_switch")
    worktree = request.worktree
    branch = request.branch
    row = request.row
    state_dir = read_config(worktree).state_dir
    signals = FileRunSignals(
        worktree,
        state_dir,
        budget=TimeBudget(read_deadline(request.environ)),
        boundary=UnitBoundary(row, repo_root=worktree, state_dir=state_dir, branch=branch),
    )
    if signals.stop_requested():
        return LoopOutcome("stop_file")

    counter = FileDispatchCounter(worktree, state_dir)
    counter.reset()
    graph = request.graph
    walker = open_walker(worktree, branch, graph)
    push_script = push_script_path(request.main_repo)
    await prepare_drive(
        push_script=push_script,
        restore_script=restore_script_path(request.main_repo),
        worktree=worktree,
        keep_walk=answered_function_park(walker, worktree, state_dir, branch),
        narrate=request.narrate,
        observations=request.observations,
    )
    entry = decide_loop_entry(walker, worktree, state_dir, branch, row)
    if isinstance(entry, LoopDone):
        return LoopOutcome("done")
    if isinstance(entry, LoopStillParked):
        return LoopOutcome("parked", pending_nodes=(entry.node,))

    plugin_dir = request.plugin_dir
    findings = FindingsMemory()
    notes = UnitNotes()
    answers = UnitAnswers(
        read_answered_pairs(worktree, state_dir, branch), graph, row.row, repo_root=worktree
    )
    builder = LoopPromptBuilder(
        row,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        findings=findings,
        notes=answers.notes_for,
        graph=graph,
        plugin_dir=plugin_dir,
    )
    contracts = graph_contracts(graph, plugin_dir)
    limits = planning_limits()
    sessions = NodeSessions(
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrate,
        backoff_seconds=limits.backoff_seconds,
        undelivered_limit=UNDELIVERED_LIMIT,
    )
    claude = ClaudeExecutor(
        command=request.command,
        plugin_dir=plugin_dir,
        plugin_name=read_plugin_name(plugin_dir),
        cwd=worktree,
        contracts=contracts,
        inactivity_limit_seconds=NODE_INACTIVITY_LIMIT_SECONDS,
        usage_sink=sessions,
        stream_sink=sessions,
        agent_prompt_builder=builder,
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )
    executor = EntryLoopExecutor(
        claude,
        row=row,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        notes=notes,
        findings=findings,
        documents=sessions.return_document,
        narrate=request.narrate,
    )
    functions = EntryLoopFunctions(
        row,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        commit_wrapper=commit_wrapper_path(request.main_repo),
        push_script=push_script,
        observations=request.observations,
        narrate=request.narrate,
        notes=notes,
        on_committed=answers.unit_committed,
    )

    exit_: RunExit
    try:
        if isinstance(entry, ContinueLoop):
            exit_ = await continue_run(
                walker,
                executor,
                signals=signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                outcome=entry.outcome,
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
                entry=entry.entry,
                functions=functions,
                call_sink=sessions,
            )
    finally:
        sessions.close()

    pending_nodes: tuple[str, ...] = ()
    time_stop: str | None = None
    if isinstance(exit_, Halt):
        pending_nodes = await _pending_nodes(walker)
        if exit_.reason == "pause" and signals.halted_by == "budget":
            time_stop = signals.time_stop
    return LoopOutcome(
        "run",
        exit=exit_,
        sessions=sessions,
        pending_nodes=pending_nodes,
        time_stop=time_stop,
        consumed=answers.consumed(),
    )


async def _pending_nodes(walker: Walker) -> tuple[str, ...]:
    step = await asyncio.to_thread(walker.current)
    if isinstance(step, Dispatch | Call):
        return (step.node,)
    if isinstance(step, DispatchSet):
        return tuple(dispatch.node for dispatch in step.dispatches)
    if isinstance(step, Wait):
        return step.pending
    return ()
