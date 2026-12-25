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
With a `terminal`, in a run typed in a terminal whose session starts the agents, these differ:
- `read_planning_start` is asked once, before anything that can end the call or move the walk. The
  guard, `users_files` and every `vouch` judge by that one answer.
- A drive that `resumes` the graph's flow takes `resumed_entry`, with no kill switch, STOP, counter
  reset or publish before it. Any other runs `publish_landed` alone, never `prepare_drive`, whose
  restore would put back the user's files, and decides the entry with the saved walk kept.
- `TerminalSessions` and `TerminalExecutor` take the places of `NodeSessions` and `ClaudeExecutor`.
  From the outside in the executor is `_RoundRecorder`, `terminal.wrap`, `PlanningExecutor`,
  `TerminalExecutor`: a replayed result still counts as dispatched, and a refused round file is
  stored as the failure it became. Limits, signals and counter pass through the drive.
- `KillSwitchSignals` wraps the file signals, and a stop with the kill switch present is
  `kind="kill_switch"`.
- `GuardedPlanningFunctions` stands before `PlanningFunctions`.
- No prompt is built while the task prompt on disk is not one the ledger's `screened:` lines hold:
  `PromptEdited` passes instead of `AgentsNeeded`. A return that is owed is taken first.
- `vouch` is called once before the walk moves, with the record's `out`, so a call killed later
  leaves a record that names the user's files. When `AgentsNeeded` passes, `vouch` is called with
  the nodes going out, then `hold`. At every other end, an exception included, `vouch` is called
  with none: a walk that moved past its record would read as a headless run's, and every file the
  record does not name as the user's would count as the run's.
- The row's state is `{"returns": …, "appended": …}`: every agent's last return document, and the
  node and indices of the answered pairs its prompt carried. A state that does not decode is a
  `ValueError` worded `BAD_ROW_STATE`.
- `consumed` is the pairs a now `Completed` agent was handed, in whichever call, and every answered
  pair of the function park this walk continued from, so an old answer never opens a later park at
  the same node. Where an exception ends the call, they go to `TerminalDrive.note_consumed`.
Every value read from `devscene.config.json` and `.mcp.json` comes through `records`.

Deliberately not covered:
- Acting on the exit — the hand-off narration, the pause files, the partial commit, the parks:
  `host/run_exits.py`.
- Exit statuses and the observation flush: the command over this module,
  `commands/run_driver.py`.
- Screening an edited task prompt again: the caller `PromptEdited` reaches.
- Printing `consumed` and archiving the pairs: `commands/run_driver.py` and the watcher.
"""

import asyncio
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final, Literal, TypeAlias

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchCounter,
    DispatchNode,
    DispatchSet,
    Executor,
    FlowGraph,
    FunctionHost,
    Halt,
    NodeResult,
    Passage,
    RunExit,
    RunSignals,
    Wait,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.agent_prompts import CorePromptBuilder
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_origin
from devscene_flow_host.host.claude_executor import (
    NODE_INACTIVITY_LIMIT_SECONDS,
    ClaudeExecutor,
    SessionUsage,
    UsageSink,
)
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.drive_start import (
    prepare_drive,
    publish_landed,
    restore_script_path,
)
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_entry import (
    ContinueWalk,
    PlanningDone,
    PlanningEntry,
    StartWalk,
    StillParked,
    answered_function_park,
    answered_park,
    decide_planning_entry,
    resumed_entry,
)
from devscene_flow_host.host.planning_executor import PlanningExecutor
from devscene_flow_host.host.planning_files import (
    GuardedPlanningFunctions,
    PlanningStart,
    read_planning_start,
    users_planning_files,
    vouch,
)
from devscene_flow_host.host.planning_functions import PlanningFunctions
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.run_control import (
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    KillSwitchSignals,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
)
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.host.time_budget import TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.branch_artifacts import TASK_PROMPT
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import SCREENED_LINE, read_screened_lines, require_ledger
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
PROMPT_EDITED_CAUSE: Final = "the task prompt has changed since it was screened"

PlanningKind: TypeAlias = Literal["done", "kill_switch", "stop_file", "parked", "run"]


@dataclass(frozen=True)
class PlanningRequest:
    """`command` is the agent CLI's argv prefix; `venv` is the flow host's environment directory,
    or `None`. `terminal` is set only in a run typed in a terminal, whose session starts the
    agents."""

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
    terminal: TerminalDrive | None = None


@dataclass(frozen=True)
class PlanningOutcome:
    """`users_files` is `run_exits.act_on_exit`'s argument of that name, set only with a
    `terminal`."""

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
    users_files: Callable[[str], tuple[str, ...]] | None = None


class PromptEdited(Exception):
    """The task prompt on disk is not one that was screened; it must be screened again."""


@dataclass(frozen=True)
class _Appended:
    """The answered pairs the prompt of `node`'s agent carried."""

    node: str
    indices: tuple[int, ...]


@dataclass
class _TerminalCall:
    """One call of a run typed in a terminal. `taken` is the nodes whose agents' returns it took."""

    drive: TerminalDrive
    start: PlanningStart
    resumes: bool
    returns: Mapping[str, Mapping[str, object]] = field(default_factory=dict)
    appended: _Appended | None = None
    taken: set[str] = field(default_factory=set)
    consumed: set[int] = field(default_factory=set)

    def row_state(self) -> dict[str, object]:
        appended = self.appended
        return {
            "returns": {node: dict(document) for node, document in self.returns.items()},
            "appended": None
            if appended is None
            else {"node": appended.node, "indices": list(appended.indices)},
        }

    def restore(self, flow: str) -> None:
        try:
            self.returns, self.appended = _decoded(self.drive.row_state())
        except ValueError as error:
            raise ValueError(BAD_ROW_STATE.format(flow=flow, cause=error)) from None

    def completed(self, node: str) -> None:
        if self.appended is not None and self.appended.node == node:
            self.consumed.update(self.appended.indices)
            self.appended = None


def _decoded(
    stored: Mapping[str, object],
) -> tuple[Mapping[str, Mapping[str, object]], _Appended | None]:
    if set(stored) != {"returns", "appended"}:
        raise ValueError("its keys are not the row's")
    returns, appended = stored["returns"], stored["appended"]
    if not isinstance(returns, dict) or not all(
        isinstance(each, dict) for each in returns.values()
    ):
        raise ValueError("returns is not an object of objects")
    if appended is None:
        return returns, None
    if not isinstance(appended, dict) or set(appended) != {"node", "indices"}:
        raise ValueError("appended is not a node and its indices")
    node, indices = appended["node"], appended["indices"]
    if not isinstance(node, str):
        raise ValueError("the appended node is not a string")
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if not isinstance(indices, list) or not all(type(index) is int for index in indices):
        raise ValueError("the appended indices are not numbers")
    return returns, _Appended(node, tuple(indices))


class _ScreenedPromptBuilder:
    """Builds no prompt over a task prompt that was not screened, and keeps which pairs went out."""

    def __init__(
        self,
        inner: CorePromptBuilder,
        call: _TerminalCall,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
    ) -> None:
        self._inner = inner
        self._call = call
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch

    def __call__(self, dispatch: Dispatch) -> str:
        rel = TASK_PROMPT.format(state_dir=self._state_dir, branch=self._branch)
        line = SCREENED_LINE.format(path=rel, sha=document_digest(self._repo_root / rel))
        if line not in read_screened_lines(self._repo_root, self._state_dir, self._branch):
            raise PromptEdited(PROMPT_EDITED_CAUSE)
        prompt = self._inner(dispatch)
        if dispatch == self._inner.consumed_dispatch:
            self._call.appended = _Appended(dispatch.node, self._inner.consumed)
        return prompt


class _TakenReturns:
    def __init__(self, inner: UsageSink, taken: set[str]) -> None:
        self._inner = inner
        self._taken = taken

    def record(self, usage: SessionUsage) -> None:
        self._taken.add(usage.node)
        self._inner.record(usage)


class _CallPassages:
    """A `FunctionHost` over the planning functions keeping the passages each call carried since the
    last dispatch, once per call node."""

    def __init__(self, inner: FunctionHost) -> None:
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
    def __init__(
        self,
        inner: Executor,
        builder: CorePromptBuilder,
        calls: _CallPassages,
        call: _TerminalCall | None,
    ) -> None:
        self._inner = inner
        self._builder = builder
        self._calls = calls
        self._call = call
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
        if isinstance(result, Completed) and self._call is not None:
            self._call.completed(dispatch.node)
        return result


async def run_planning(request: PlanningRequest) -> PlanningOutcome:
    terminal = request.terminal
    if terminal is None:
        return await _run_walk(request, None)
    worktree = request.worktree
    branch = request.branch
    flow = request.graph.flow
    state_dir = read_config(worktree).state_dir
    start = await asyncio.to_thread(read_planning_start, worktree, state_dir, branch)
    call = _TerminalCall(terminal, start, resumes=terminal.resumes(flow))

    async def vouch_for(out: Collection[str]) -> None:
        await asyncio.to_thread(
            vouch, worktree, state_dir, branch, start, out=out, taken=call.taken
        )

    def users_files(kind: str) -> tuple[str, ...]:
        return users_planning_files(worktree, state_dir, branch, start, kind=kind, taken=call.taken)

    # A call killed after the walk moved leaves this record, which still names the user's files.
    await vouch_for(() if start.record is None else start.record.out)
    try:
        outcome = await _run_walk(request, call)
    except AgentsNeeded:
        terminal.note_consumed(sorted(call.consumed))
        await vouch_for([agent.node for agent in terminal.pending()])
        await asyncio.to_thread(terminal.hold, flow, call.row_state(), checklist=None)
        raise
    except Exception:
        terminal.note_consumed(sorted(call.consumed))
        await vouch_for(())
        raise
    await vouch_for(())
    return replace(outcome, users_files=users_files)


async def _run_walk(request: PlanningRequest, call: _TerminalCall | None) -> PlanningOutcome:
    resuming = call is not None and call.resumes
    if not resuming and kill_switch_present(request.main_repo):
        return PlanningOutcome("kill_switch")
    worktree = request.worktree
    branch = request.branch
    state_dir = read_config(worktree).state_dir
    file_signals = FileRunSignals(
        worktree, state_dir, budget=TimeBudget(read_deadline(request.environ))
    )
    if not resuming and file_signals.stop_requested():
        return PlanningOutcome("stop_file")
    try:
        require_ledger(worktree, state_dir, branch)
    except RecordError as error:
        raise RecordError(f"{error}; {SETUP_CREATES_LEDGER}") from None

    file_counter = FileDispatchCounter(worktree, state_dir)
    if not resuming:
        file_counter.reset()
    graph = request.graph
    walker = open_walker(worktree, branch, graph)
    push_script = push_script_path(request.main_repo)
    entry = await _entry(request, call, walker, state_dir, push_script)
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
    signals: RunSignals = file_signals
    counter: DispatchCounter = file_counter
    sessions: NodeSessions
    agents: Executor
    if call is not None:
        limits = call.drive.limits(limits)
        signals = call.drive.signals(KillSwitchSignals(file_signals, request.main_repo))
        counter = call.drive.counter(counter)
        sessions = TerminalSessions(
            drive=call.drive,
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrate,
            backoff_seconds=limits.backoff_seconds,
            undelivered_limit=UNDELIVERED_LIMIT,
            run_reports=request.run_reports,
            returns=call.returns,
        )
        agents = TerminalExecutor(
            contracts=contracts,
            prompt_builder=_ScreenedPromptBuilder(
                builder, call, repo_root=worktree, state_dir=state_dir, branch=branch
            ),
            usage_sink=_TakenReturns(sessions, call.taken),
            cwd=worktree,
            drive=call.drive,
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
        agents = ClaudeExecutor(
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
    checked: Executor = PlanningExecutor(
        agents, graph=graph, repo_root=worktree, state_dir=state_dir, branch=branch
    )
    if call is None:
        calls = _CallPassages(functions)
    else:
        checked = call.drive.wrap(checked)
        calls = _CallPassages(
            GuardedPlanningFunctions(
                functions,
                call.start,
                repo_root=worktree,
                main_repo=request.main_repo,
                state_dir=state_dir,
                branch=branch,
                home=request.environ.get("HOME"),
                taken=call.taken,
            )
        )
    executor = _RoundRecorder(checked, builder, calls, call)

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
        if call is not None and isinstance(sessions, TerminalSessions):
            call.returns = sessions.return_documents()

    kind: PlanningKind = "run"
    consumed = builder.consumed if executor.delivered else ()
    if call is not None:
        consumed = tuple(sorted(call.consumed))
        stopped = isinstance(exit_, Halt) and exit_.reason == "stop"
        if stopped and kill_switch_present(request.main_repo):
            kind = "kill_switch"
    pending_round: int | None = None
    pending_nodes: tuple[str, ...] = ()
    time_stop: str | None = None
    if isinstance(exit_, Halt):
        pending_round, pending_nodes = await _pending(walker)
        if exit_.reason == "pause" and file_signals.halted_by == "budget":
            time_stop = file_signals.time_stop
    return PlanningOutcome(
        kind,
        exit=exit_,
        consumed=consumed,
        last_round=functions.last_round,
        pending_round=pending_round,
        sessions=sessions,
        pending_nodes=pending_nodes,
        dispatched_round=executor.last_round,
        dispatch_cap=limits.dispatch_cap,
        call_passages=tuple(calls.passed),
        time_stop=time_stop,
    )


async def _entry(
    request: PlanningRequest,
    call: _TerminalCall | None,
    walker: Walker,
    state_dir: str,
    push_script: Path,
) -> PlanningEntry:
    worktree = request.worktree
    branch = request.branch
    if call is None:
        keep_walk = answered_function_park(walker, worktree, state_dir, branch)
        start = await prepare_drive(
            push_script=push_script,
            restore_script=restore_script_path(request.main_repo),
            worktree=worktree,
            keep_walk=keep_walk,
            narrate=request.narrate,
            observations=request.observations,
        )
        return decide_planning_entry(
            walker, worktree, state_dir, branch, discard_walk=start.discard_walk
        )
    if call.resumes:
        call.restore(request.graph.flow)
        return resumed_entry(walker, worktree, state_dir, branch)
    await publish_landed(push_script, worktree, request.narrate, request.observations)
    parked = answered_park(walker, worktree, state_dir, branch)
    entry = decide_planning_entry(walker, worktree, state_dir, branch, discard_walk=False)
    if parked is not None:
        call.consumed.update(
            pair.index
            for pair in read_answered_pairs(worktree, state_dir, branch)
            if function_origin(request.graph, pair) == parked.node
        )
    return entry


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
