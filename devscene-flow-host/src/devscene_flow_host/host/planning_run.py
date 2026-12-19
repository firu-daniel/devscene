"""`run_planning`: one drive of a branch's planning walk, composed from the host's pieces and run
with GraphScene's `start_run` / `continue_run` to its `RunExit`.

The rule: it does what the retired bash driver's `pd_main`, `pd_entry` and `pd_run_set` did
(`cli/templates/scripts/lib/planning-driver-lib.sh`, read in that file's history), in
`pd_main`'s order:
- the kill switch present in the main checkout is `kind="kill_switch"`, and the worktree's
  `<stateDir>/STOP` present is `kind="stop_file"`, each before anything is dispatched or written;
- a missing flow-progress ledger is `records/ledger.py` → `require_ledger`'s `RecordError`, its
  message followed by `; ` and `SETUP_CREATES_LEDGER`;
- then the dispatch counter is reset and the walker opened;
- then the drive start, `host/drive_start.py` → `prepare_drive`, over the main checkout's
  `push_script_path` and `restore_script_path`, `keep_walk` being `answered_function_park`: it
  publishes, then restores unless the walk is kept;
- then `decide_planning_entry` is asked, with the drive start's `discard_walk`: `PlanningDone` is
  `kind="done"`; `StillParked` is `kind="parked"` with the node as `pending_nodes`; a
  `StartWalk` runs `start_run` from its entry and resume, first narrating `LOST_WALK_NARRATION`
  when its `lost_walk` is set, a `ContinueWalk` runs `continue_run` with its outcome;
- the executor is `ClaudeExecutor` wrapped in `PlanningExecutor`, with one agent contract per
  distinct agent of the graph's dispatch nodes, the entry's pairs given to `CorePromptBuilder`,
  and `NodeSessions` as the stream sink, the usage sink, the launch sink and the call sink, closed
  once the run returns or raises so its formatter has written every line to the log;
- the graph's function nodes run through `PlanningFunctions` over `commit_wrapper_path(main_repo)`,
  `push_script_path(main_repo)` and the request's observations, which replaces the retired
  hooks: no hook host is passed, and `last_round` is the round its last
  `commit_plan_round` committed;
- `call_passages` is, in order, the passages each call node's first call carried since the drive's
  last dispatch; followed by the exit's own `passed`, it is everything the walk passed since that
  dispatch;
- a `Halt` exit carries the round of the walk's pending dispatch, the first dispatch's for a set,
  and the pending nodes: a dispatch's node, a set's nodes, a wait's pending gates, a call's node;
- the limits are `planning_limits()`, which set no dispatch cap, so every `run` outcome's
  `dispatch_cap` is `None`; it carries the round number of the last dispatch that carried one, as
  `dispatched_round`;
- `consumed` is the entry's pairs only when the dispatch `CorePromptBuilder` appended them to
  returned a `Completed` result, else `()`;
- the signals carry a `TimeBudget` over `read_deadline(request.environ)` and the default
  `EverySet` boundary, so every set is a stopping point and the first always goes out; a
  `Halt("pause")` the budget raised carries `signals.time_stop` as `time_stop`, any other exit
  `None`. The setup row (`host/setup_run.py`) passes no budget.
Every value read from `devscene.config.json` and `.mcp.json` comes through `records`.

Deliberately not covered:
- Acting on the exit — the hand-off narration, the pause files, the partial commit, the parks:
  `host/run_exits.py`.
- Exit statuses and the observation flush: the command over this module,
  `commands/run_driver.py`.
- Printing `consumed` and archiving the pairs: `commands/run_driver.py` and the watcher.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypeAlias

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchNode,
    DispatchSet,
    Executor,
    FlowGraph,
    Halt,
    NodeResult,
    Passage,
    RunExit,
    Wait,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.agent_prompts import CorePromptBuilder
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.drive_start import prepare_drive, restore_script_path
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_entry import (
    ContinueWalk,
    PlanningDone,
    StartWalk,
    StillParked,
    answered_function_park,
    decide_planning_entry,
)
from devscene_flow_host.host.planning_executor import PlanningExecutor
from devscene_flow_host.host.planning_functions import PlanningFunctions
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
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import require_ledger
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import (
    AgentContract,
    read_agent_contract,
    read_plugin_name,
)

SETUP_CREATES_LEDGER: Final = "the setup graph's write_ledger node creates it"
LOST_WALK_NARRATION: Final = (
    "walk: the saved walk could not be read ({reason}); rebuilt from the ledger"
)

PlanningKind: TypeAlias = Literal["done", "kill_switch", "stop_file", "parked", "run"]


@dataclass(frozen=True)
class PlanningRequest:
    """`command` is the agent CLI's argv prefix; `venv` is the flow host's environment directory,
    or `None`."""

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
    run_reports: RunReportsTarget | None = None


@dataclass(frozen=True)
class PlanningOutcome:
    kind: PlanningKind
    exit: RunExit | None = None
    consumed: tuple[int, ...] = ()
    last_round: int | None = None
    pending_round: int | None = None
    sessions: NodeSessions | None = None
    pending_nodes: tuple[str, ...] = ()
    dispatched_round: int | None = None
    dispatch_cap: int | None = None
    call_passages: tuple[Passage, ...] = ()
    time_stop: str | None = None


class _CallPassages:
    """A `FunctionHost` over `PlanningFunctions` keeping the passages each call carried since the
    last dispatch, once per call node."""

    def __init__(self, inner: PlanningFunctions) -> None:
        self._inner = inner
        self._nodes: set[str] = set()
        self.passed: list[Passage] = []

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        if call.node not in self._nodes:
            self._nodes.add(call.node)
            self.passed.extend(call.passed)
        return await self._inner.run(call)

    def dispatched(self) -> None:
        self._nodes.clear()
        self.passed.clear()


class _RoundRecorder:
    def __init__(self, inner: Executor, builder: CorePromptBuilder, calls: _CallPassages) -> None:
        self._inner = inner
        self._builder = builder
        self._calls = calls
        self.last_round: int | None = None
        self.delivered = False

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self._calls.dispatched()
        if dispatch.round_number is not None:
            self.last_round = dispatch.round_number
        result = await self._inner.run(dispatch)
        # After `run`: `ClaudeExecutor` calls the builder inside it.
        if isinstance(result, Completed) and dispatch == self._builder.consumed_dispatch:
            self.delivered = True
        return result


async def run_planning(request: PlanningRequest) -> PlanningOutcome:
    if kill_switch_present(request.main_repo):
        return PlanningOutcome("kill_switch")
    worktree = request.worktree
    branch = request.branch
    state_dir = read_config(worktree).state_dir
    signals = FileRunSignals(worktree, state_dir, budget=TimeBudget(read_deadline(request.environ)))
    if signals.stop_requested():
        return PlanningOutcome("stop_file")
    try:
        require_ledger(worktree, state_dir, branch)
    except RecordError as error:
        raise RecordError(f"{error}; {SETUP_CREATES_LEDGER}") from None

    counter = FileDispatchCounter(worktree, state_dir)
    counter.reset()
    graph = request.graph
    walker = open_walker(worktree, branch, graph)
    keep_walk = answered_function_park(walker, worktree, state_dir, branch)
    push_script = push_script_path(request.main_repo)
    start = await prepare_drive(
        push_script=push_script,
        restore_script=restore_script_path(request.main_repo),
        worktree=worktree,
        keep_walk=keep_walk,
        narrate=request.narrate,
        observations=request.observations,
    )
    entry = decide_planning_entry(
        walker, worktree, state_dir, branch, discard_walk=start.discard_walk
    )
    if isinstance(entry, PlanningDone):
        return PlanningOutcome("done")
    if isinstance(entry, StillParked):
        return PlanningOutcome("parked", pending_nodes=(entry.node,))
    if isinstance(entry, StartWalk) and entry.lost_walk is not None:
        request.narrate(LOST_WALK_NARRATION.format(reason=entry.lost_walk))

    plugin_dir = request.plugin_dir
    builder = CorePromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        pairs=entry.pairs,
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
        run_reports=request.run_reports,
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
    functions = PlanningFunctions(
        graph,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        commit_wrapper=commit_wrapper_path(request.main_repo),
        push_script=push_script,
        observations=request.observations,
    )
    calls = _CallPassages(functions)
    executor = _RoundRecorder(
        PlanningExecutor(
            claude, graph=graph, repo_root=worktree, state_dir=state_dir, branch=branch
        ),
        builder,
        calls,
    )

    exit_: RunExit
    try:
        if isinstance(entry, ContinueWalk):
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
                functions=calls,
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
                resume=entry.resume,
                functions=calls,
                call_sink=sessions,
            )
    finally:
        sessions.close()

    pending_round: int | None = None
    pending_nodes: tuple[str, ...] = ()
    time_stop: str | None = None
    if isinstance(exit_, Halt):
        pending_round, pending_nodes = await _pending(walker)
        if exit_.reason == "pause" and signals.halted_by == "budget":
            time_stop = signals.time_stop
    return PlanningOutcome(
        "run",
        exit=exit_,
        consumed=builder.consumed if executor.delivered else (),
        last_round=functions.last_round,
        pending_round=pending_round,
        sessions=sessions,
        pending_nodes=pending_nodes,
        dispatched_round=executor.last_round,
        dispatch_cap=limits.dispatch_cap,
        call_passages=tuple(calls.passed),
        time_stop=time_stop,
    )


def graph_contracts(graph: FlowGraph, plugin_dir: Path) -> dict[str, AgentContract]:
    contracts: dict[str, AgentContract] = {}
    for node in graph.nodes.values():
        if isinstance(node, DispatchNode) and node.agent not in contracts:
            contracts[node.agent] = read_agent_contract(plugin_dir, node.agent)
    return contracts


async def _pending(walker: Walker) -> tuple[int | None, tuple[str, ...]]:
    step = await asyncio.to_thread(walker.current)
    if isinstance(step, Dispatch):
        return step.round_number, (step.node,)
    if isinstance(step, DispatchSet):
        nodes = tuple(dispatch.node for dispatch in step.dispatches)
        return (step.dispatches[0].round_number if step.dispatches else None), nodes
    if isinstance(step, Wait):
        return None, step.pending
    if isinstance(step, Call):
        return None, (step.node,)
    return None, ()
