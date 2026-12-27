"""`run_gates_row`: one drive of the `task_run_gates` row's walk, run with GraphScene's
`start_run` / `continue_run` to its `RunExit`, and acted on. The graph has function nodes and the
dispatch nodes `write`, `revise`, `arch` and the fix loop's `implement`.

The rule:
- The entry, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting
  as none:
  - first, any node of the graph in `host/row_walk.py` → `open_park_nodes` is `park`: `run_exits.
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
  wrapped in `host/run_control.py` → `KillSwitchSignals` over the main checkout; a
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
    dispatch (`host/row_walk.py` → `FirstDispatchExecutor`), so a walk that dispatches nothing
    never reads the plugin directory.
  - `RunGatesFunctions`, given the request's `read_process_table` (by default the real `ps`
    read), `on_plan_committed` calling `ReviewAnswers.review_committed(GATES_ANSWER_LABEL)`, and
    `session_env(environ, venv=…)` as its environment: the gates must import the branch's own
    packages, never the main checkout's that the flow host's `PYTHONPATH` names.
- Acting on the exit:
  - `End` is `handed_off`, with no ledger read;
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
  - `round_cap_exit_park` and `gates_exit_park` are the one place a Run gates park's round, logs,
    index and failure text are assembled, for any gate key and ledger entry; they write nothing.
    This row passes `TASK_GATE_KEY` and `RUN_GATES_ENTRY`. Their `rerun_file` is the repo-relative
    file to delete for a fresh gate run, by default the round's `gate_commit_path`;
  - each park above but the fix loop's, which `act_on_loop_exit` writes, is written through
    `host/row_walk.py` → `park_once`, raised by `task_run_gates <N>`, with
    `ALREADY_PARKED_NARRATION` as its already-parked text;
  - any other `Stop` bound `ESCALATE_BINDING`, `branch_gone`, is `run_exits.act_on_exit` over a
    `run` `PlanningOutcome` carrying the exit and the sessions;
  - `Halt("stop")`, `Halt("pause")` and `Halt("undelivered")` are `host/row_walk.py` →
    `act_on_halt`'s, with phase `RUN_GATES_PAUSE_PHASE`;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`.
- `consumed`, whenever a walk ran and whatever its exit, is ascending and without duplicates:
  every answered pair whose `call_failures.origin_node` is any node of the graph and which is not
  among the drive-start `GateRound.pairs`, nor an answered escalation naming a finding open at the
  drive's start (`UnitAnswers.kept` over `open_fix_units`), since no agent reads its answer
  (`plan_orchestration_instructions_core.md` → **Which Phase G answers G.0 consumes.**); then
  `ReviewAnswers.consumed()`, the delivered pairs whose G.3 commit landed in this drive, and
  `UnitAnswers.consumed()`, the pairs whose finding's commit did (`harness-runs/lessons.md` → "An
  answered park is archived only once the unit it rules on has landed").

With `RunGatesRequest.terminal` set, in a run typed in a terminal whose session starts the agents,
these differ:
- One `TerminalGates` (`host/terminal_gates.py`) is built first, before anything moves the walk.
- A fresh drive enters as above, but runs `publish_landed` alone where `prepare_drive` stands, whose
  restore would remove the user's files. Before a walk that starts at `resolve` it runs
  `prepare_gates`, then resolves the round again. A refusal is `park`, its title and body
  `gates_parks.users_files_park`'s, raised by `task_run_gates resolve`: no walk moved, and no answer
  is used.
- A drive that `resumes` the flow continues the saved `Dispatch` or `Call` with `outcome=None`. It
  asks no question, publishes nothing and prepares nothing. Any other saved step is a `ValueError`.
- `TerminalSessions` and `TerminalExecutor` take the places of `NodeSessions` and `ClaudeExecutor`,
  and `terminal.wrap` goes outside `GatesExecutor`. Limits, signals and counter pass through the
  drive. The stack is built before the walk moves, not at the first dispatch, so a row state that
  does not decode is found first.
- `GatesMemory`, `ReviewAnswers`, the `GatesPromptBuilder` and the `GateFixLoop` are restored in a
  call that resumes the row. The heartbeats go to the drive, not to `narrate`.
- `GuardedGatesFunctions` stands before `RunGatesFunctions`, and every commit of the plan or a fix
  leaves the user's files out.
- A gate round is given `TerminalGates.terminal_round`'s answer over the request's `call_ends`, so
  no launcher is asked. A round that outlasts the call is `WaitNeeded`, raised after `hold_wait`.
- `AgentsNeeded` passes after `TerminalGates.hold`; every other end, an exception included, is
  `TerminalGates.end`. Each gives `consumed` to `TerminalDrive.note_consumed`.
- The questions that say how to have the round run again name its `.verdict` file, not `.commit`: a
  verdict over uncommitted files is kept without reading `.commit`.

`run_gates_walk`, `gates_sessions`, `gates_leave_out`, `path_cleaner` and `end_typed_call` are the
one place a Run gates walk is composed, run and ended, for this row and for a user-review round's
(`host/review_gates_run.py`), whose `GateScope` and ledger entry `run_gates_walk` takes. Their
`call` is `None` in a drive without a terminal.

Deliberately not covered:
- The engine's row loop, its resolved check, which faults an `End` with `G` still open, the hand-off
  line and reporting the held pairs on a park: `host/engine_run.py`.
- The gate round's launch, wait and round-ending step, the ledger flip's and the plan's commits:
  `host/run_gates.py` and `host/gate_round.py`.
- The prompts, the return mapping and the park texts: `host/gates_dispatch.py` and
  `host/gates_parks.py`.
- Picking, implementing and committing a finding: `host/fix_loop.py`.
"""

import asyncio
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, TypeAlias, TypeVar

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchCounter,
    End,
    ExecutionLimits,
    Executor,
    Failed,
    FlowGraph,
    FunctionHost,
    FunctionNode,
    Halt,
    Interrupt,
    RunExit,
    RunSignals,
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
from devscene_flow_host.host.drive_start import (
    prepare_drive,
    publish_landed,
    restore_script_path,
)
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
from devscene_flow_host.host.gate_round import (
    GateRoundRunning,
    ProcessTableReader,
    read_process_table,
)
from devscene_flow_host.host.gate_rounds import (
    MAX_GATE_ROUNDS,
    TASK_GATE_KEY,
    resolve_gate_round,
)
from devscene_flow_host.host.gate_units import TASK_GATES, GateScope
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
    GatesPark,
    gates_park,
    round_cap_park,
    users_files_park,
)
from devscene_flow_host.host.loop_answers import ReviewAnswers
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_run import LoopOutcome
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_entry import NOTHING_TO_RESUME
from devscene_flow_host.host.planning_run import PlanningOutcome, graph_contracts
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.row_walk import (
    ASK_BINDING,
    NO_NODE,
    UNBOUND_EXIT,
    FirstDispatchExecutor,
    act_on_halt,
    open_park_nodes,
    park_once,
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
from devscene_flow_host.host.run_exits import STILL_PARKED_LINE, StopKind, act_on_exit
from devscene_flow_host.host.run_gates import (
    ROUND_CAP_OUTCOME,
    RUN_GATES_EXEMPT,
    RunGatesFunctions,
)
from devscene_flow_host.host.single_row import RowRequest
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
    WaitNeeded,
)
from devscene_flow_host.host.terminal_gates import (
    GuardedGatesFunctions,
    TerminalGates,
    prepare_gates,
)
from devscene_flow_host.host.terminal_loop import TakenReturns
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.gate_lane import (
    gate_commit_path,
    gate_log_path,
    gate_verdict_path,
)
from devscene_flow_host.records.ledger import RUN_GATES_ENTRY
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.test_fix_plans import list_fix_plan_indices, test_fix_plan_path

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
ALREADY_PARKED_NARRATION: Final = (
    "G: the park raised by {node} is still unanswered; not written again"
)


def never_ends() -> bool:
    return False


@dataclass(frozen=True)
class RunGatesRequest:
    """`SetupRequest`'s fields, the round's process-table reader, and `LoopRequest`'s agent CLI
    fields, meaning what they mean there. The agent CLI fields default until the engine passes
    them. `terminal` is set only in a run typed in a terminal, whose session starts the agents.
    `call_ends` is read with it alone, and turns true once a running gate round must be left to a
    later call."""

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
    run_reports: RunReportsTarget | None = None
    terminal: TerminalDrive | None = None
    call_ends: Callable[[], bool] = never_ends


@dataclass(frozen=True)
class RunGatesOutcome:
    kind: StopKind
    consumed: tuple[int, ...] = ()


GatesRequest: TypeAlias = RunGatesRequest | RowRequest
_Outcome = TypeVar("_Outcome")


def _executor(
    request: GatesRequest,
    gate_key: str,
    sessions: NodeSessions,
    memory: GatesMemory,
    answers: ReviewAnswers,
    fix_loop: GateFixLoop,
    call: TerminalGates | None,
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
        gate_key=gate_key,
    )
    contracts = graph_contracts(graph, plugin_dir)
    agents: Executor
    if call is not None:
        agents = TerminalExecutor(
            contracts=contracts,
            prompt_builder=call.screened(call.prompts(builder)),
            usage_sink=TakenReturns(sessions, call.files),
            cwd=worktree,
            drive=call.drive,
            heartbeat=call.heartbeat,
        )
        fix = call.fix_executor(fix_loop, agents, sessions.return_document)
    else:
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
        fix = fix_loop.executor(agents, sessions.return_document)
    return GatesExecutor(
        agents,
        graph=graph,
        repo_root=worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        memory=memory,
        documents=sessions.return_document,
        narrate=request.narrate,
        fix=fix,
        gate_key=gate_key,
        heartbeat=None if call is None else call.say_heartbeat,
    )


async def run_gates_row(request: RunGatesRequest) -> RunGatesOutcome:
    walker = open_walker(request.worktree, request.branch, request.graph)
    if request.terminal is None:
        return await _run_walk(request, walker, None)
    call = await asyncio.to_thread(
        TerminalGates,
        request.terminal,
        walker,
        request.call_ends,
        repo_root=request.worktree,
        state_dir=request.state_dir,
        branch=request.branch,
    )
    return await end_typed_call(call, _run_walk(request, walker, call))


async def end_typed_call(call: TerminalGates, walk: Awaitable[_Outcome]) -> _Outcome:
    """Awaits `walk`, then ends `call` by how it ended."""
    try:
        outcome = await walk
    except AgentsNeeded:
        await asyncio.to_thread(call.hold)
        raise
    except GateRoundRunning as running:
        await asyncio.to_thread(call.hold_wait, running)
        raise WaitNeeded(str(running)) from None
    except Exception:
        await asyncio.to_thread(call.end)
        raise
    await asyncio.to_thread(call.end)
    return outcome


async def _run_walk(
    request: RunGatesRequest, walker: Walker, call: TerminalGates | None
) -> RunGatesOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    resuming = call is not None and call.resumes
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None

    if resuming:
        if not isinstance(saved, (Call, Dispatch)):
            raise ValueError(NOTHING_TO_RESUME.format(flow=graph.flow))
    else:
        standing = await asyncio.to_thread(open_park_nodes, graph, worktree, state_dir, branch)
        if standing:
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(standing)))
            return RunGatesOutcome("park")
    pairs = read_answered_pairs(worktree, state_dir, branch)
    outcome: str | None = None
    continuing = resuming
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
    if not resuming:
        if gate_round.arm == FIX_ARM or saved_node in FIX_LOOP_NODES:
            push_script = push_script_path(request.main_repo)
            if call is not None:
                await publish_landed(push_script, worktree, request.narrate, request.observations)
            else:
                await prepare_drive(
                    push_script=push_script,
                    restore_script=restore_script_path(request.main_repo),
                    worktree=worktree,
                    keep_walk=continuing,
                    narrate=request.narrate,
                    observations=request.observations,
                )
        elif isinstance(saved, Call):
            continuing = True
    if call is not None and not continuing:
        refusal = await asyncio.to_thread(
            prepare_gates,
            call.files,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            clean=path_cleaner(request),
            narrate=request.narrate,
        )
        if refusal is not None:
            park = users_files_park(refusal)
            await _park(request, graph.start, park.title, park.body)
            return RunGatesOutcome("park")
        gate_round = await asyncio.to_thread(
            resolve_gate_round, worktree, state_dir, branch, TASK_GATE_KEY
        )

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
    memory = GatesMemory() if call is None else call.memory
    answers = (
        ReviewAnswers(gate_round.pairs, GATES_ANSWER_LABEL)
        if call is None
        else call.answers(gate_round.pairs, GATES_ANSWER_LABEL)
    )
    fix_loop = GateFixLoop(
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=branch,
        observations=request.observations,
        narrate=request.narrate,
        answers=finding_answers,
        leave_out=gates_leave_out(call),
    )
    if call is not None:
        fix_loop = call.fix_loop(fix_loop)

    sessions = gates_sessions(request, call)
    signals = KillSwitchSignals(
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

    def consumed() -> tuple[int, ...]:
        return tuple(sorted({*unread, *answers.consumed(), *finding_answers.consumed()}))

    exit_ = await run_gates_walk(
        request,
        walker,
        call,
        scope=TASK_GATES,
        entry=RUN_GATES_ENTRY,
        read_process_table=request.read_process_table,
        sessions=sessions,
        signals=signals,
        memory=memory,
        answers=answers,
        fix_loop=fix_loop,
        consumed=consumed,
        continuing=continuing,
        outcome=outcome,
    )
    return await _act(request, walker, sessions, signals, memory, exit_, consumed())


def gates_sessions(request: GatesRequest, call: TerminalGates | None) -> NodeSessions:
    backoff_seconds = _limits(call).backoff_seconds
    if call is not None:
        return TerminalSessions(
            drive=call.drive,
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrate,
            backoff_seconds=backoff_seconds,
            undelivered_limit=UNDELIVERED_LIMIT,
            run_reports=request.run_reports,
        )
    return NodeSessions(
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrate,
        backoff_seconds=backoff_seconds,
        undelivered_limit=UNDELIVERED_LIMIT,
        run_reports=request.run_reports,
    )


async def run_gates_walk(
    request: GatesRequest,
    walker: Walker,
    call: TerminalGates | None,
    *,
    scope: GateScope,
    entry: str,
    read_process_table: ProcessTableReader,
    sessions: NodeSessions,
    signals: RunSignals,
    memory: GatesMemory,
    answers: ReviewAnswers,
    fix_loop: GateFixLoop,
    consumed: Callable[[], tuple[int, ...]],
    continuing: bool,
    outcome: str | None,
) -> RunExit:
    """Runs the walk to its exit and closes `sessions`. With `continuing` the saved step goes on
    with `outcome`; otherwise the walk starts at the graph's start. `consumed` answers the pairs
    used so far."""
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    limits = _limits(call)
    try:
        file_counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            file_counter.reset()
        counter: DispatchCounter = file_counter
        functions: FunctionHost = RunGatesFunctions(
            repo_root=worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            narrate=request.narrate,
            environ=session_env(request.environ, venv=request.venv),
            observations=request.observations,
            read_process_table=read_process_table,
            on_plan_committed=lambda: answers.review_committed(GATES_ANSWER_LABEL),
            fix_loop=fix_loop,
            gate_key=scope.gate_key,
            entry=entry,
            leave_out=gates_leave_out(call),
            terminal=None if call is None else call.terminal_round,
        )
        executor: Executor
        if call is None:
            executor = FirstDispatchExecutor(
                lambda: _executor(
                    request, scope.gate_key, sessions, memory, answers, fix_loop, None
                )
            )
        else:
            executor = call.drive.wrap(
                _executor(request, scope.gate_key, sessions, memory, answers, fix_loop, call)
            )
            signals = call.drive.signals(signals)
            counter = call.drive.counter(counter)
            functions = GuardedGatesFunctions(
                functions,
                call.files,
                fix_loop.notes,
                repo_root=worktree,
                state_dir=state_dir,
                branch=branch,
                clean=path_cleaner(request),
                narrate=request.narrate,
                scope=scope,
            )
            call.walk_moves(consumed)
        if continuing:
            return await continue_run(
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
        return await start_run(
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


def _limits(call: TerminalGates | None) -> ExecutionLimits:
    limits = planning_limits()
    return limits if call is None else call.drive.limits(limits)


def path_cleaner(request: GatesRequest) -> Callable[[str], str]:
    return machine_path_cleaner(
        worktree=str(request.worktree),
        main_repo=str(request.main_repo),
        home=request.environ.get("HOME"),
    )


def gates_leave_out(call: TerminalGates | None) -> Callable[[], str | None]:
    return _nothing_left_out if call is None else call.files.leave_out_file


def _nothing_left_out() -> str | None:
    return None


async def _act(
    request: RunGatesRequest,
    walker: Walker,
    sessions: NodeSessions,
    signals: KillSwitchSignals,
    memory: GatesMemory,
    exit_: RunExit,
    consumed: tuple[int, ...],
) -> RunGatesOutcome:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        return RunGatesOutcome("handed_off", consumed)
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
    if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
        kind = await act_on_halt(
            exit_,
            graph=graph,
            walker=walker,
            signals=signals,
            phase=RUN_GATES_PAUSE_PHASE,
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            observations=request.observations,
            narrate=request.narrate,
        )
        return RunGatesOutcome(kind, consumed)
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


async def _rerun_file(request: RunGatesRequest) -> str | None:
    """`rerun_file` of the tree's round, `None` for the default."""
    if request.terminal is None:
        return None
    resolved = await asyncio.to_thread(
        resolve_gate_round, request.worktree, request.state_dir, request.branch, TASK_GATE_KEY
    )
    return gate_verdict_path(request.state_dir, request.branch, TASK_GATE_KEY, resolved.number)


async def _round_cap_park(request: RunGatesRequest, exit_: Stop) -> None:
    park = await round_cap_exit_park(
        request.worktree,
        request.state_dir,
        request.branch,
        TASK_GATE_KEY,
        rerun_file=await _rerun_file(request),
    )
    await _park(request, exit_.node, park.title, park.body)


async def round_cap_exit_park(
    worktree: Path, state_dir: str, branch: str, gate_key: str, *, rerun_file: str | None = None
) -> GatesPark:
    resolved = await asyncio.to_thread(resolve_gate_round, worktree, state_dir, branch, gate_key)
    j = resolved.number
    logs = [gate_log_path(state_dir, branch, gate_key, k) for k in range(1, j + 1)]
    return round_cap_park(
        gate_round=j,
        cap=MAX_GATE_ROUNDS,
        logs=[log for log in logs if (worktree / log).is_file()],
        index_path=list_fix_plan_indices(worktree, state_dir, branch, gate_key)[-1].rel,
        commit_path=str(
            worktree / (rerun_file or gate_commit_path(state_dir, branch, gate_key, j))
        ),
    )


def _launch_failure(sessions: NodeSessions, node: str) -> str | None:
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
    park = await gates_exit_park(
        exit_,
        request.worktree,
        request.state_dir,
        request.branch,
        TASK_GATE_KEY,
        RUN_GATES_ENTRY,
        memory,
        sessions,
        request.graph.counters[ITERATION_COUNTER].cap,
        rerun_file=await _rerun_file(request),
    )
    await _park(request, exit_.node, park.title, park.body)


async def gates_exit_park(
    exit_: Stop,
    worktree: Path,
    state_dir: str,
    branch: str,
    gate_key: str,
    entry: str,
    memory: GatesMemory,
    sessions: NodeSessions,
    cap: int,
    *,
    rerun_file: str | None = None,
) -> GatesPark:
    resolved = await asyncio.to_thread(resolve_gate_round, worktree, state_dir, branch, gate_key)
    if exit_.reason == NOT_FIXABLE_OUTCOME:
        still_pending = resolved.arm == ANSWER_ARM
        j, under_clause = resolved.number if still_pending else resolved.number - 1, False
    else:
        j, under_clause = resolved.number, resolved.arm == ANSWER_ARM
    return gates_park(
        exit_.reason,
        node=exit_.node,
        gate_round=j,
        index_path=test_fix_plan_path(state_dir, branch, gate_key, j),
        under_clause=under_clause,
        questions=memory.questions(),
        blocker=memory.blocker(),
        findings_file=memory.findings(),
        cap=cap,
        state_dir=state_dir,
        failure=_launch_failure(sessions, exit_.node) if exit_.reason == ERROR_REASON else None,
        commit_path=str(
            worktree / (rerun_file or gate_commit_path(state_dir, branch, gate_key, j))
        ),
        entry=entry,
    )


async def _park(request: RunGatesRequest, node: str, title: str, body: str) -> None:
    await park_once(
        graph=request.graph,
        node=node,
        title=title,
        body=body,
        repo_root=request.worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        narrate=request.narrate,
        already_parked=ALREADY_PARKED_NARRATION.format(node=node),
    )
