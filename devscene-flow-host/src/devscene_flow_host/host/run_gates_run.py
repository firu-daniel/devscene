"""`run_gates_row`: one drive of the `task_run_gates` row's walk, run with GraphScene's
`start_run` / `continue_run` to its `RunExit`, and acted on. The graph has function nodes and the
dispatch nodes `write`, `revise`, `arch` and the fix loop's `implement`.

The rule:
- The entry, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting
  as none:
  - first, any open question (`read_open_questions`) raised by `task_run_gates <node>` +
    `run_records.RAISED_BY_SUFFIX`, for any node of the graph, is `park`: `run_exits.
    STILL_PARKED_LINE` is narrated with those nodes, joined by `, `, and nothing runs or is
    written (`harness-runs/lessons.md` → "A park is left only by its answer"). This holds the
    `<escalate>` parks, whose saved walk is a `Stop`, as well as the function interrupts;
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued with
    its `resume_outcome` when `host/call_failures.py` → `answered_function_interrupt` holds for
    the answered pairs; unanswered, it is `park` as above. `call_failures.setup_origin` is never
    the test: it answers only for `host/phases.py` → `SETUP_FLOWS`;
  - a saved `Call` is continued with `outcome=None`, unless the round's arm is `fix` or its node is
    in `fix_loop.FIX_LOOP_NODES`: a live fix is never continued across drives;
  - anything else is `start_run` from the graph's start, `resolve`: G.0 re-derives the round on
    every drive, so a drive stopped between two findings resumes at the first open one without
    running the gates again.
- Once the round is resolved, a drive whose arm is `fix`, or whose saved step's node is in
  `FIX_LOOP_NODES`, opens with `host/drive_start.py` → `prepare_drive` over the main checkout's
  push and restore scripts, as every other loop row does: it publishes a landed commit and removes
  what an interrupted fix left. `keep_walk` is true exactly when an answered function interrupt is
  being continued. The restore never touches `<stateDir>/`, so the round does not change. Any other
  drive neither publishes nor restores here.
- The run: `FileRunSignals` with `EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT)`,
  wrapped in `GateFixBoundary`, as its boundary and a `TimeBudget` over `read_deadline(environ)`,
  wrapped so `stop_requested` is also true while `kill_switch_present(main_repo)`; a
  `FileDispatchCounter` never reset, created at `0` when its file is absent; `planning_limits()`;
  `call_failures.FAILURE_OUTCOME`; a `NodeSessions` as launch, call, usage and stream sink, closed
  in a `finally`.
  - One `fix_answers` over every answered pair, and one `GateFixLoop` over it: its `prompt` is the
    builder's `fix_prompt`, its `executor` over the same `ClaudeExecutor` and
    `NodeSessions.return_document` the `GatesExecutor`'s `fix`, and itself `RunGatesFunctions`'
    `fix_loop`.
  - One `GatesMemory`, and one `ReviewAnswers` over the drive-start `resolve_gate_round(…).pairs`,
    labelled `GATES_ANSWER_LABEL`, so it is empty off the `answer` arm; its `deliver` is the
    `GatesPromptBuilder`'s `answer_pairs`.
  - The executor is `ClaudeExecutor` composed as `host/loop_run.py` → `run_entry_loop` composes
    it — `graph_contracts`, `read_plugin_name`, `session_args`, `agent_args` over
    `read_mcp_servers` and the request's `scratch`, `session_env(environ, venv=…)`,
    `NODE_INACTIVITY_LIMIT_SECONDS` — wrapped in `GatesExecutor` over the same loaded graph, the
    builder's memory and `NodeSessions.return_document`. The stack is built at the first
    dispatch, so a walk that dispatches nothing never reads the plugin directory.
  - `RunGatesFunctions`, given the request's `read_process_table` (by default the real `ps`
    read), `on_plan_committed` calling `ReviewAnswers.review_committed(GATES_ANSWER_LABEL)`, and
    `session_env(environ, venv=…)` as its environment: the gates must import the branch's own
    packages, as they do when an engine session launches the round, never the main checkout's
    that the flow host's `PYTHONPATH` names.
- Acting on the exit:
  - `End` reads `G`'s ledger mark: resolved is `handed_off` with `next_entry` `None`; otherwise,
    which only the launcher's `in-session` answer reaches, `HAND_OFF_LINE` is narrated and it is
    `handed_off` with `next_entry` `RUN_GATES_ENTRY`;
  - an `Interrupt` bound `ASK_BINDING` at function node `N` is `park`, its title and body
    `call_failures.function_failure_park`'s over the node's `launch_result`;
  - a `Stop` bound `ESCALATE_BINDING` at a node of `LOOP_STOP_NODES`, tested before the reasons
    below because it shares `blocker`, `error` and `cap` with them, is `host/loop_exits.py` →
    `act_on_loop_exit` over `gate_fix_row` of the re-resolved round, and is `park`: its text names
    `Finding <K> of gate round <j>` and quotes the blocker or the failure;
  - a `Stop` bound `ESCALATE_BINDING` with reason `ROUND_CAP_OUTCOME` is `park`, its title and body
    `host/gates_parks.py` → `round_cap_park`'s over the re-resolved round `j`: the log of each
    round up to `j` that is a file, the highest-numbered test fix plan index, and the resolved
    `gate_commit_path` of round `j`;
  - a `Stop` bound `ESCALATE_BINDING` whose reason is in `GATES_PARK_REASONS` is `park`, its title
    and body `host/gates_parks.py` → `gates_park`'s over `GatesMemory` and the iteration cap, and,
    for `error` only, the node's failure as `run_exits.py` → `_session_detail` reads it: the
    `Failed.reason` or `Completed.detail` of its `launch_result`, then each `exhausted_attempts`
    line, one per line; every other reason passes no failure. The round is re-resolved from the
    tree, never carried in memory: `not_fixable`, never under the clause, names the round whose
    index `commit_test_fix_plan` just committed with no entry and no `Park answer consumed:`
    line. The tree reads that index either complete, so the round is `resolved.number − 1`, or
    still pending an answer because an answered question names it, so the arm is `answer` and the
    round is `resolved.number`. Every other reason names `resolved.number`, under the clause when
    the arm is `answer`, since its index is absent, untracked or still pending;
  - each park above but the fix loop's, which `act_on_loop_exit` writes, is written through
    `run_records.write_park`, raised by `task_run_gates <N>`, unless an open question already
    carries that raiser, when `ALREADY_PARKED_NARRATION` is narrated and nothing written; then
    `run_exits.PARKED_LINE`;
  - any other `Stop` bound `ESCALATE_BINDING`, `branch_gone`, is `run_exits.act_on_exit` over a
    `run` `PlanningOutcome` carrying the exit and the sessions;
  - `Halt("stop")` is `act_on_exit` over `PlanningOutcome("kill_switch")` while the kill switch is
    present, else `PlanningOutcome("stop_file")`;
  - `Halt("pause")` and `Halt("undelivered")` write `run_records.write_pause` with phase
    `RUN_GATES_PAUSE_PHASE` and next step `PAUSE_NEXT_STEP` over the pending call's node, narrate
    `run_exits.PAUSED_LINE`, and are `undelivered` for the latter; a pause the signals' budget
    raised writes `BUDGET_NEXT_STEP`, carrying their `time_stop`, and is `budget`, else `pause`;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`.
- `consumed`, whenever a walk ran and whatever its exit, is ascending and without duplicates:
  every answered pair whose `call_failures.origin_node` is any node of the graph and which is not
  among the drive-start `GateRound.pairs`, nor an answered escalation naming a finding open at the
  drive's start (`UnitAnswers.kept` over `open_fix_units`), since no agent reads its answer
  (`plan_orchestration_instructions_core.md` → **Which Phase G answers G.0 consumes.**); then
  `ReviewAnswers.consumed()`, the delivered pairs whose G.3 commit landed in this drive, and
  `UnitAnswers.consumed()`, the pairs whose finding's commit did (`harness-runs/lessons.md` → "An
  answered park is archived only once the unit it rules on has landed"). A pair the engine session
  raised for Phase G has no such origin and is left for G.0.

Deliberately not covered:
- The engine's row loop, its resolved check, the hand-off line and reporting the held pairs on a
  park: `host/engine_run.py`.
- The gate round's launch, wait and round-ending step, the ledger flip's and the plan's commits:
  `host/run_gates.py` and `host/gate_round.py`.
- The prompts, the return mapping and the park texts: `host/gates_dispatch.py` and
  `host/gates_parks.py`.
- Picking, implementing and committing a finding: `host/fix_loop.py`.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Completed,
    Dispatch,
    End,
    Executor,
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
    origin_node,
)
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.drive_start import prepare_drive, restore_script_path
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER, QUESTIONS_OUTCOME
from devscene_flow_host.host.fix_loop import (
    ADVANCE_NODE,
    COMMIT_NODE,
    FIX_ARM,
    FIX_LOOP_NODES,
    IMPLEMENT_NODE,
    GateFixBoundary,
    GateFixLoop,
    fix_answers,
    gate_fix_row,
    open_fix_units,
)
from devscene_flow_host.host.gate_round import ProcessTableReader, read_process_table
from devscene_flow_host.host.gate_rounds import (
    MAX_GATE_ROUNDS,
    TASK_GATE_KEY,
    resolve_gate_round,
)
from devscene_flow_host.host.gates_dispatch import (
    ANSWER_ARM,
    BLOCKER_OUTCOME,
    NOT_FIXABLE_OUTCOME,
    GatesExecutor,
    GatesMemory,
    GatesPromptBuilder,
)
from devscene_flow_host.host.gates_parks import (
    CAP_REASON,
    ERROR_REASON,
    gates_park,
    round_cap_park,
)
from devscene_flow_host.host.loop_answers import ReviewAnswers
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_run import LoopOutcome
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome, graph_contracts
from devscene_flow_host.host.push_points import push_script_path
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
from devscene_flow_host.host.run_gates import (
    ROUND_CAP_OUTCOME,
    RUN_GATES_EXEMPT,
    RunGatesFunctions,
)
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park, write_pause
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    read_answered_pairs,
    read_open_questions,
)
from devscene_flow_host.records.gate_lane import gate_commit_path, gate_log_path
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
GATES_PARK_REASONS: Final = (
    NOT_FIXABLE_OUTCOME,
    QUESTIONS_OUTCOME,
    BLOCKER_OUTCOME,
    ERROR_REASON,
    CAP_REASON,
)
LOOP_STOP_NODES: Final = (IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE)
GATES_ANSWER_LABEL: Final = "the test fix plan"
RUN_GATES_PAUSE_PHASE: Final = "G"
PAUSE_NEXT_STEP: Final = "call {node}"
BUDGET_NEXT_STEP: Final = "call {node}; {detail}"
HAND_OFF_LINE: Final = "G: the engine session runs Phase G from here"
ALREADY_PARKED_NARRATION: Final = (
    "G: the park raised by {node} is still unanswered; not written again"
)
UNBOUND_EXIT: Final = "the walk of '{flow}' ended in {exit}, which this row does not act on"
NO_NODE: Final = "none"


@dataclass(frozen=True)
class RunGatesRequest:
    """`SetupRequest`'s fields, the round's process-table reader, and `LoopRequest`'s agent CLI
    fields, meaning what they mean there. The agent CLI fields default until the engine passes
    them."""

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
    plugin_dir: Path = field(default_factory=Path)
    plugin_dir_added: bool = False
    command: tuple[str, ...] = ()
    shared_args: tuple[str, ...] = ()
    venv: Path | None = None
    scratch: Path = field(default_factory=Path)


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


class _FirstDispatchExecutor:
    def __init__(self, build: Callable[[], Executor]) -> None:
        self._build = build
        self._inner: Executor | None = None

    async def run(self, dispatch: Dispatch) -> NodeResult:
        if self._inner is None:
            self._inner = self._build()
        return await self._inner.run(dispatch)


def _open_park_nodes(request: RunGatesRequest) -> tuple[str, ...]:
    graph = request.graph
    raisers = {f"{graph.flow} {node}{RAISED_BY_SUFFIX}": node for node in graph.nodes}
    standing = read_open_questions(request.worktree, request.state_dir, request.branch)
    nodes = (raisers.get(question.raised_by or "") for question in standing)
    return tuple(dict.fromkeys(node for node in nodes if node is not None))


def _executor(
    request: RunGatesRequest,
    sessions: NodeSessions,
    memory: GatesMemory,
    answers: ReviewAnswers,
    fix_loop: GateFixLoop,
) -> Executor:
    graph = request.graph
    worktree = request.worktree
    plugin_dir = request.plugin_dir
    builder = GatesPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        memory=memory,
        answer_pairs=answers.deliver,
        fix_prompt=fix_loop.prompt,
    )
    contracts = graph_contracts(graph, plugin_dir)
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
    return GatesExecutor(
        claude,
        graph=graph,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        memory=memory,
        documents=sessions.return_document,
        narrate=request.narrate,
        fix=fix_loop.executor(claude, sessions.return_document),
    )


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

    standing = await asyncio.to_thread(_open_park_nodes, request)
    if standing:
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(standing)))
        return RunGatesOutcome("park")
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

    gate_round = await asyncio.to_thread(
        resolve_gate_round, worktree, state_dir, branch, TASK_GATE_KEY
    )
    saved_node = saved.node if isinstance(saved, (Call, Dispatch, Interrupt, Stop)) else None
    if gate_round.arm == FIX_ARM or saved_node in FIX_LOOP_NODES:
        await prepare_drive(
            push_script=push_script_path(request.main_repo),
            restore_script=restore_script_path(request.main_repo),
            worktree=worktree,
            keep_walk=continuing,
            narrate=request.narrate,
            observations=request.observations,
        )
    elif isinstance(saved, Call):
        continuing = True

    finding_answers = fix_answers(pairs, graph, repo_root=worktree)
    open_units = await asyncio.to_thread(open_fix_units, worktree, state_dir, branch, gate_round)
    pending = {
        *(pair.index for pair in gate_round.pairs),
        *finding_answers.kept(units=open_units),
    }
    unread = [
        pair.index
        for pair in pairs
        if origin_node(graph, pair.raised_by) in graph.nodes and pair.index not in pending
    ]
    memory = GatesMemory()
    answers = ReviewAnswers(gate_round.pairs, GATES_ANSWER_LABEL)
    fix_loop = GateFixLoop(
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=branch,
        observations=request.observations,
        narrate=request.narrate,
        answers=finding_answers,
    )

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
            boundary=GateFixBoundary(
                EverySet(MAX_CONCURRENT_DISPATCHES, exempt=RUN_GATES_EXEMPT),
                repo_root=worktree,
                state_dir=state_dir,
                branch=branch,
            ),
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
            environ=session_env(request.environ, venv=request.venv),
            observations=request.observations,
            read_process_table=request.read_process_table,
            on_plan_committed=lambda: answers.review_committed(GATES_ANSWER_LABEL),
            fix_loop=fix_loop,
        )
        executor = _FirstDispatchExecutor(
            lambda: _executor(request, sessions, memory, answers, fix_loop)
        )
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

    consumed = tuple(sorted({*unread, *answers.consumed(), *finding_answers.consumed()}))
    return await _act(request, walker, sessions, signals, memory, exit_, consumed)


async def _act(
    request: RunGatesRequest,
    walker: Walker,
    sessions: NodeSessions,
    signals: _Signals,
    memory: GatesMemory,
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
            park = function_failure_park(node, sessions.launch_result(node.id))
            await _park(request, node.id, park.title, park.body)
            return RunGatesOutcome("park", consumed)
    if isinstance(exit_, Stop) and exit_.binding == ESCALATE_BINDING:
        if exit_.node in LOOP_STOP_NODES:
            return RunGatesOutcome(await _fix_loop_park(request, exit_, sessions), consumed)
        if exit_.reason == ROUND_CAP_OUTCOME:
            await _round_cap_park(request, exit_)
            return RunGatesOutcome("park", consumed)
        if exit_.reason in GATES_PARK_REASONS:
            await _gates_park(request, exit_, memory, sessions)
            return RunGatesOutcome("park", consumed)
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


async def _fix_loop_park(request: RunGatesRequest, exit_: Stop, sessions: NodeSessions) -> StopKind:
    resolved = await asyncio.to_thread(
        resolve_gate_round, request.worktree, request.state_dir, request.branch, TASK_GATE_KEY
    )
    return await act_on_loop_exit(
        LoopOutcome("run", exit=exit_, sessions=sessions),
        row=gate_fix_row(resolved.number),
        graph=request.graph,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        observations=request.observations,
        narrate=request.narrate,
        now=datetime.now(UTC),
    )


async def _round_cap_park(request: RunGatesRequest, exit_: Stop) -> None:
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    resolved = await asyncio.to_thread(
        resolve_gate_round, worktree, state_dir, branch, TASK_GATE_KEY
    )
    j = resolved.number
    logs = [gate_log_path(state_dir, branch, TASK_GATE_KEY, k) for k in range(1, j + 1)]
    park = round_cap_park(
        gate_round=j,
        cap=MAX_GATE_ROUNDS,
        logs=[log for log in logs if (worktree / log).is_file()],
        index_path=list_fix_plan_indices(worktree, state_dir, branch, TASK_GATE_KEY)[-1].rel,
        commit_path=str(worktree / gate_commit_path(state_dir, branch, TASK_GATE_KEY, j)),
    )
    await _park(request, exit_.node, park.title, park.body)


def _failure(sessions: NodeSessions, node: str) -> str | None:
    result = sessions.launch_result(node)
    lines: list[str] = []
    if isinstance(result, Failed) and result.reason:
        lines.append(result.reason)
    elif isinstance(result, Completed) and result.detail:
        lines.append(result.detail)
    exhausted = sessions.exhausted_attempts(node)
    if exhausted is not None:
        lines.extend(exhausted[1])
    return "\n".join(lines) or None


async def _gates_park(
    request: RunGatesRequest, exit_: Stop, memory: GatesMemory, sessions: NodeSessions
) -> None:
    state_dir = request.state_dir
    branch = request.branch
    resolved = await asyncio.to_thread(
        resolve_gate_round, request.worktree, state_dir, branch, TASK_GATE_KEY
    )
    if exit_.reason == NOT_FIXABLE_OUTCOME:
        still_pending = resolved.arm == ANSWER_ARM
        j, under_clause = resolved.number if still_pending else resolved.number - 1, False
    else:
        j, under_clause = resolved.number, resolved.arm == ANSWER_ARM
    park = gates_park(
        exit_.reason,
        node=exit_.node,
        gate_round=j,
        index_path=test_fix_plan_path(state_dir, branch, TASK_GATE_KEY, j),
        under_clause=under_clause,
        questions=memory.questions(),
        blocker=memory.blocker(),
        findings_file=memory.findings(),
        cap=request.graph.counters[ITERATION_COUNTER].cap,
        state_dir=state_dir,
        failure=_failure(sessions, exit_.node) if exit_.reason == ERROR_REASON else None,
        commit_path=str(request.worktree / gate_commit_path(state_dir, branch, TASK_GATE_KEY, j)),
    )
    await _park(request, exit_.node, park.title, park.body)


async def _park(request: RunGatesRequest, node: str, title: str, body: str) -> None:
    branch = request.branch
    state_dir = request.state_dir
    raised_by = f"{request.graph.flow} {node}"
    standing = read_open_questions(request.worktree, state_dir, branch)
    if any(question.raised_by == raised_by + RAISED_BY_SUFFIX for question in standing):
        request.narrate(ALREADY_PARKED_NARRATION.format(node=node))
        return
    await asyncio.to_thread(
        write_park,
        request.worktree,
        state_dir,
        branch,
        raised_by=raised_by,
        title=title,
        body=body,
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
