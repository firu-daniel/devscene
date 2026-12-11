"""`run_gates_row`: one drive of the `task_run_gates` row's walk, run with GraphScene's
`start_run` / `continue_run` to its `RunExit`, and acted on.

The rule:
- The entry:
  - first, an open question whose `raised_by`, less `run_records.RAISED_BY_SUFFIX`, satisfies
    `host/gate_parks.py` → `is_gate_park_raiser` is `park`: it narrates
    `run_exits.STILL_PARKED_LINE` with `nodes` `G_TWO_NODES`, since that raiser names a phase
    rather than a node, runs nothing and writes nothing (`harness-runs/lessons.md` → "A park is
    left only by its answer");
  - then, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting as
    none: a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued
    with its `resume_outcome` when `host/call_failures.py` → `answered_function_interrupt` holds for
    the answered pairs; unanswered, it is `park`, narrating `STILL_PARKED_LINE`, running nothing and
    writing nothing. `call_failures.setup_origin` is never the test: it answers only for
    `host/phases.py` → `SETUP_FLOWS`;
  - a saved `Call` is continued with `outcome=None`;
  - anything else — a saved `Stop`, `Dispatch` or `End` among them — is `start_run` from the
    graph's start, `resolve`: G.0 re-derives the round on every drive.
- The run: `FileRunSignals` with `EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT)` as
  its boundary, so each dispatch is budgeted and the gate round stays exempt, and a `TimeBudget`
  over `read_deadline(environ)`, wrapped so `stop_requested` is also true while
  `kill_switch_present(main_repo)`; a `FileDispatchCounter` never reset, created at `0` when its
  file is absent; `planning_limits()`; `call_failures.FAILURE_OUTCOME`; `RunGatesFunctions`, given
  the request's `read_process_table` (by default the real `ps` read); a `NodeSessions` as launch,
  call, usage and stream sink, closed in a `finally`.
- The executor is `FixPlanExecutor` over a `ClaudeExecutor` composed as `host/loop_run.py` →
  `run_entry_loop` composes it — contracts from `plugin_dir`, `session_args`, `agent_args` over
  `read_mcp_servers` and `scratch`, `session_env(environ, venv=venv)` — at the drive's first
  dispatch, so a drive that dispatches nothing needs none of those fields. Its prompt builder is a
  `FixPlanPromptBuilder` sharing one `FixPlanMemory` with the `FixPlanExecutor`, whose `documents`
  is `NodeSessions.return_document`. Composing it with `plugin_dir` or `scratch` `None` is a
  `ValueError` worded `UNSET_FIELD`.
- Acting on the exit:
  - `End` reads `G`'s ledger mark: resolved is `handed_off` with `next_entry` `None`; otherwise
    `HAND_OFF_LINE` is narrated and it is `handed_off` with `next_entry` `RUN_GATES_ENTRY`;
  - an `Interrupt` bound `ASK_BINDING` at function node `N` is `park`. With an open question raised
    by `task_run_gates <N>` + `RAISED_BY_SUFFIX`, `ALREADY_PARKED_NARRATION` is narrated and
    nothing written; otherwise one park is written through `run_records.write_park`, raised by
    `task_run_gates <N>`, with `call_failures.function_failure_park`'s title and body over the
    node's `launch_result`, its quoted reason with every listed test fix plan index replaced by
    `gate_parks.INDEX_STAND_IN`; then `run_exits.PARKED_LINE`;
  - a `Stop` bound `ESCALATE_BINDING` with reason `questions`, `blocker`, `error` or `cap` at a
    dispatch node, or `unfixable` at `ROUTE_NODE`, writes `gate_park`'s park through `write_park`,
    narrates `PARKED_LINE`, adds `run_exits`' escalation observation and is `park`. At a dispatch
    node the round is `resolve_gate_round(…, TASK_GATE_KEY)` and the index its
    `test_fix_plan_path`; at `ROUTE_NODE` both come from the highest-numbered
    `list_fix_plan_indices` entry, its round `GateRound(<number>, "run")`, never from
    `resolve_gate_round`, which counts the index G.3 just committed complete and names round
    `<j> + 1` (`harness-runs/lessons.md` → "A park the run cannot honour on resume is not a park").
    With no index listed there, the stop goes to `act_on_exit` with reason `error`. The park's
    document is the node's return; its `reason_text` the memory's findings file for `cap`, else
    `run_exits.launch_reason` for the node;
  - every other `Stop` bound `ESCALATE_BINDING`, `branch_gone` among them, is
    `run_exits.act_on_exit` over a `run` `PlanningOutcome` carrying the exit and the sessions;
  - `Halt("stop")` is `act_on_exit` over `PlanningOutcome("kill_switch")` while the kill switch is
    present, else `PlanningOutcome("stop_file")`;
  - `Halt("pause")` and `Halt("undelivered")` write `run_records.write_pause` with phase
    `RUN_GATES_PAUSE_PHASE`, narrate `run_exits.PAUSED_LINE`, and are `undelivered` for the latter.
    The next step is `DISPATCH_NEXT_STEP` over a pending `Dispatch`'s node, else `PAUSE_NEXT_STEP`
    over the pending call's; a pause the signals' budget raised writes `DISPATCH_BUDGET_NEXT_STEP`
    or `BUDGET_NEXT_STEP`, carrying their `time_stop`, and is `budget`, else `pause`;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`.
- Whenever a walk ran, `consumed` is the indices, ascending and without duplicates, of every
  answered pair whose `call_failures.function_origin` is a function node of the graph, plus
  `RunGatesFunctions.consumed_answers`: a G.2 park's raiser is no function origin, so its pair is
  consumed only by the answer-mode commit landing. `session_rows` is the drive's
  `NodeSessions.rows`. With no walk run, both are `()`.

Deliberately not covered:
- The engine's row loop, its resolved check and the hand-off line: `host/engine_run.py`.
- The gate round's launch, wait and round-ending step, and the ledger flip's commit:
  `host/run_gates.py` and `host/gate_round.py`.
- Routing, the prompts, reading the returns and the park text: the graph,
  `host/fix_plan_prompts.py`, `host/fix_plan_executor.py` and `host/gate_parks.py`.
- Archiving a consumed pair: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Completed,
    Dispatch,
    End,
    Failed,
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

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    answered_function_interrupt,
    function_failure_park,
    function_origin,
)
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.fix_plan_executor import FixPlanExecutor
from devscene_flow_host.host.fix_plan_prompts import (
    GATE_NODE,
    FixPlanMemory,
    FixPlanPromptBuilder,
)
from devscene_flow_host.host.gate_parks import (
    BLOCKER_REASON,
    CAP_REASON,
    ERROR_REASON,
    INDEX_STAND_IN,
    QUESTIONS_REASON,
    ROUTE_NODE,
    UNFIXABLE_REASON,
    WRITER_NODES,
    GatePark,
    gate_park,
    is_gate_park_raiser,
)
from devscene_flow_host.host.gate_round import ProcessTableReader, read_process_table
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, GateRound, resolve_gate_round
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome, graph_contracts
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
from devscene_flow_host.host.run_exits import BUDGET_NEXT_STEP as DISPATCH_BUDGET_NEXT_STEP
from devscene_flow_host.host.run_exits import (
    ESCALATE_EVIDENCE,
    ESCALATE_PROBLEM,
    FLOW_EFFICIENCY,
    PARKED_COST,
    PARKED_LINE,
    PAUSED_LINE,
    STILL_PARKED_LINE,
    StopKind,
    act_on_exit,
    launch_reason,
)
from devscene_flow_host.host.run_exits import PAUSE_NEXT_STEP as DISPATCH_NEXT_STEP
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
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.test_fix_plans import list_fix_plan_indices, test_fix_plan_path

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
UNSET_FIELD: Final = "RunGatesRequest.{field} is unset; the row cannot compose its executor"
G_TWO_NODES: Final = "G.2"
NO_NODE: Final = "none"
DISPATCH_NODES: Final = (*WRITER_NODES, GATE_NODE)
DISPATCH_REASONS: Final = (QUESTIONS_REASON, BLOCKER_REASON, ERROR_REASON, CAP_REASON)


@dataclass(frozen=True)
class RunGatesRequest:
    """`SetupRequest`'s fields a function-only row needs, the round's process-table reader, and
    `LoopRequest`'s executor fields, each defaulted for a drive that dispatches nothing."""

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
    plugin_dir: Path | None = None
    plugin_dir_added: bool = False
    command: tuple[str, ...] = ()
    shared_args: tuple[str, ...] = ()
    venv: Path | None = None
    scratch: Path | None = None


@dataclass(frozen=True)
class RunGatesOutcome:
    kind: StopKind
    consumed: tuple[int, ...] = ()
    next_entry: str | None = None
    session_rows: tuple[str, ...] = ()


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


class _FirstDispatchClaude:
    """`ClaudeExecutor`, composed at the first dispatch."""

    def __init__(
        self, request: RunGatesRequest, sessions: NodeSessions, builder: FixPlanPromptBuilder
    ) -> None:
        self._request = request
        self._sessions = sessions
        self._builder = builder
        self._claude: ClaudeExecutor | None = None

    async def run(self, dispatch: Dispatch) -> NodeResult:
        if self._claude is None:
            self._claude = self._compose()
        return await self._claude.run(dispatch)

    def _compose(self) -> ClaudeExecutor:
        request = self._request
        plugin_dir = request.plugin_dir
        if plugin_dir is None:
            raise ValueError(UNSET_FIELD.format(field="plugin_dir"))
        scratch = request.scratch
        if scratch is None:
            raise ValueError(UNSET_FIELD.format(field="scratch"))
        contracts = graph_contracts(request.graph, plugin_dir)
        return ClaudeExecutor(
            command=request.command,
            plugin_dir=plugin_dir,
            plugin_name=read_plugin_name(plugin_dir),
            cwd=request.worktree,
            contracts=contracts,
            inactivity_limit_seconds=NODE_INACTIVITY_LIMIT_SECONDS,
            usage_sink=self._sessions,
            stream_sink=self._sessions,
            agent_prompt_builder=self._builder,
            session_args=session_args(
                request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
            ),
            agent_args=agent_args(contracts, read_mcp_servers(request.worktree), scratch),
            env=session_env(request.environ, venv=request.venv),
        )


async def run_gates_row(request: RunGatesRequest) -> RunGatesOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    standing = await asyncio.to_thread(read_open_questions, worktree, state_dir, branch)
    if any(
        question.raised_by is not None
        and is_gate_park_raiser(question.raised_by.removesuffix(RAISED_BY_SUFFIX))
        for question in standing
    ):
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=G_TWO_NODES))
        return RunGatesOutcome("park")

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
    origin_pairs = [pair.index for pair in pairs if function_origin(graph, pair)]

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
    memory = FixPlanMemory()
    builder = FixPlanPromptBuilder(
        repo_root=worktree, state_dir=state_dir, branch=branch, memory=memory
    )
    executor = FixPlanExecutor(
        _FirstDispatchClaude(request, sessions, builder),
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        memory=memory,
        documents=sessions.return_document,
        narrate=request.narrate,
    )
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
    exit_: RunExit
    try:
        counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            counter.reset()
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

    consumed = tuple(sorted({*origin_pairs, *functions.consumed_answers}))
    kind, next_entry = await _act(request, walker, sessions, memory, signals, exit_)
    return RunGatesOutcome(kind, consumed, next_entry, sessions.rows)


async def _act(
    request: RunGatesRequest,
    walker: Walker,
    sessions: NodeSessions,
    memory: FixPlanMemory,
    signals: _Signals,
    exit_: RunExit,
) -> tuple[StopKind, str | None]:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        entries = read_ledger_entries(request.worktree, state_dir, branch)
        mark = next((entry.mark for entry in entries if entry.id == RUN_GATES_ENTRY), None)
        if mark in RESOLVED_VALUES:
            return "handed_off", None
        request.narrate(HAND_OFF_LINE)
        return "handed_off", RUN_GATES_ENTRY
    if isinstance(exit_, Interrupt) and exit_.binding == ASK_BINDING:
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            await _park(request, node, sessions.launch_result(node.id))
            return "park", None
    if isinstance(exit_, Stop) and exit_.binding == ESCALATE_BINDING:
        if (exit_.node in DISPATCH_NODES and exit_.reason in DISPATCH_REASONS) or (
            exit_.node == ROUTE_NODE and exit_.reason == UNFIXABLE_REASON
        ):
            park = await asyncio.to_thread(_gate_park, request, sessions, memory, exit_)
            if park is not None:
                await _write_gate_park(request, exit_, park)
                return "park", None
            exit_ = replace(exit_, reason=ERROR_REASON)
        kind = await _act_on_exit(request, PlanningOutcome("run", exit=exit_, sessions=sessions))
        return kind, None
    if isinstance(exit_, Halt) and exit_.reason == "stop":
        killed = kill_switch_present(request.main_repo)
        kind = await _act_on_exit(
            request, PlanningOutcome("kill_switch" if killed else "stop_file")
        )
        return kind, None
    if isinstance(exit_, Halt) and exit_.reason in ("pause", "undelivered"):
        pending = await _pending_step(walker)
        pending_node = NO_NODE if pending is None else pending.node
        budget = exit_.reason == "pause" and signals.halted_by == "budget"
        if isinstance(pending, Dispatch):
            next_step = (
                DISPATCH_BUDGET_NEXT_STEP.format(nodes=pending_node, detail=signals.time_stop)
                if budget
                else DISPATCH_NEXT_STEP.format(nodes=pending_node)
            )
        elif budget:
            next_step = BUDGET_NEXT_STEP.format(node=pending_node, detail=signals.time_stop)
        else:
            next_step = PAUSE_NEXT_STEP.format(node=pending_node)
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
            return "undelivered", None
        return ("budget" if budget else "pause"), None
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )


def _gate_park(
    request: RunGatesRequest, sessions: NodeSessions, memory: FixPlanMemory, stop: Stop
) -> GatePark | None:
    root, state_dir, branch = request.worktree, request.state_dir, request.branch
    if stop.node == ROUTE_NODE:
        indices = list_fix_plan_indices(root, state_dir, branch, TASK_GATE_KEY)
        if not indices:
            return None
        gate_round = GateRound(indices[-1].number, "run")
        index = indices[-1].rel
    else:
        gate_round = resolve_gate_round(root, state_dir, branch, TASK_GATE_KEY)
        index = test_fix_plan_path(state_dir, branch, TASK_GATE_KEY, gate_round.number)
    reason_text = (
        memory.findings() if stop.reason == CAP_REASON else launch_reason(sessions, stop.node)
    )
    return gate_park(
        stop,
        gate_round=gate_round,
        index=index,
        document=sessions.return_document(stop.node),
        reason_text=reason_text,
    )


async def _write_gate_park(request: RunGatesRequest, stop: Stop, park: GatePark) -> None:
    branch = request.branch
    state_dir = request.state_dir
    await asyncio.to_thread(
        write_park,
        request.worktree,
        state_dir,
        branch,
        raised_by=park.raised_by,
        title=park.title,
        body=park.body,
    )
    directory = f"{state_dir}/{CLARIFICATIONS_DIRECTORY}/{branch}"
    request.narrate(PARKED_LINE.format(branch=branch, directory=directory))
    request.observations.add(
        FLOW_EFFICIENCY,
        ESCALATE_PROBLEM,
        ESCALATE_EVIDENCE.format(node=stop.node, reason=stop.reason),
        PARKED_COST,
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
    indices = await asyncio.to_thread(
        list_fix_plan_indices, request.worktree, state_dir, branch, TASK_GATE_KEY
    )
    park = function_failure_park(node, _scrubbed(result, tuple(index.rel for index in indices)))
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


def _scrubbed(result: NodeResult | None, paths: tuple[str, ...]) -> NodeResult | None:
    def scrub(text: str) -> str:
        for path in paths:
            text = text.replace(path, INDEX_STAND_IN)
        return text

    if isinstance(result, Failed):
        return replace(result, reason=scrub(result.reason))
    if isinstance(result, Completed) and result.detail:
        return replace(result, detail=scrub(result.detail))
    return result


async def _pending_step(walker: Walker) -> Call | Dispatch | None:
    try:
        step = await asyncio.to_thread(walker.current)
    except ValueError:
        return None
    if isinstance(step, (Call, Dispatch)):
        return step
    return None
