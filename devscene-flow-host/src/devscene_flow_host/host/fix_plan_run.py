"""`run_fix_planning_row`: one drive of a user-review round's fix planning, from its opening checks
to its stop, and `FixPlanBoundary`, the row's stopping points.

The rule: in this order —
1. the kill switch in the main checkout, then the worktree's STOP, each acted on before anything
   else is read or written, with `consumed` `()`;
2. the active user-review round (`records/review_rounds.py` → `active_review_round`), none being a
   `RecordError`, and the graph bound to it;
3. the dispatch counter's reset, then `host/drive_start.py` → `publish_landed`. No restore runs: it
   would remove a person's untracked files. `Observations.note_restore(None)` records that;
4. `decide_fix_plan_entry`. `PlanningDone` is `done` and `StillParked` is `parked`; a `StartWalk`
   runs `start_run`, first narrating `LOST_WALK_NARRATION` when its `lost_walk` is set, and a
   `ContinueWalk` runs `continue_run`. A start at the round first runs `restore_writer_files`: the
   round's commit stages the plan, so what a killed writer left half-revised would land in it;
5. `act_on_fix_plan_exit` on the outcome, its `pending` read from the walker after a `Halt`.
- The executor is `ClaudeExecutor` inside `PlanningExecutor` inside `FixPlanExecutor`, built at the
  first dispatch, so a drive of calls alone reads no agent contract and cuts no prompt.
- `FixPlanBoundary` answers `None` for a set with no dispatch, so a pause or a time stop always
  falls before an agent is sent and after the last commit. Any other set needs `set_seconds` plus
  `FOLLOWING_CALLS` times `CALL_SECONDS`, for the commits and the push after it.
- `consumed` is, ascending, the pairs of this fix plan answered when the drive began that a function
  node raised, and those whose number the answers record in `HEAD` lists. It is `()` when no walk
  ran and the record lists none of them. The record is read after the exit is acted on, since a halt
  may commit the draft that carries it. A pair whose writer asked again, failed, or was killed
  before its draft was committed is left for the next launch.
With a `terminal`, in a round typed in a terminal whose session starts the agents, these differ:
- `require_screened_round` comes before every step above, unless a return is owed and the ledger
  still holds the active round: that return is taken first.
- `read_fix_plan_start` is asked once, before the walk moves, and every judgement of the user's
  files goes by that one answer, over a `RunFiles` built anew each time.
- A call that `resumes` the graph's flow skips the kill switch, STOP, the counter's reset, the
  publish and the restore, and takes `resumed_fix_plan_entry`.
- From the outside in the executor is `terminal.wrap`, `FixPlanExecutor`, `PlanningExecutor`,
  `TerminalExecutor`; limits, signals and counter pass through the drive. No prompt is built before
  `require_screened_round` has passed again. `GuardedFixPlanFunctions` stands before
  `FixPlanFunctions`, for the calls a halt makes too.
- `UsersFilesInTheWay`, from a writer about to go out or from the restore before a start at the
  round, becomes one park raised by `LESSONS_NODE`. That is a function node, so the answer never
  reaches the writer. Answered, the walk goes on where it stood and looks at the files again.
- `vouch` is called once before the walk moves, with the record's `out`, so a call killed later
  leaves a record that names the user's files. When `AgentsNeeded` passes it is called with the
  nodes going out, then `hold`. At every other end, an exception included, it is called with none:
  otherwise an edit made after this call would count as its agent's.
- The row's state is `{"returns": …, "appended": […]}`: every agent's last return document, and the
  numbers of the answered pairs the writer's last prompt carried. One that does not decode is a
  `ValueError` worded `BAD_ROW_STATE`.
- Where an exception ends the call, the pairs `consumed` would hold go to
  `TerminalDrive.note_consumed`.

Deliberately not covered:
- Registering the row, and everything before it in a launch: the engine's, `host/engine_run.py`.
- Changes an interrupted drive left uncommitted: `host/fix_plan_entry.py` → `interrupted_paths`
  names them for the caller.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
- Screening a changed file again: the caller `PromptEdited` reaches.
"""

import asyncio
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    DispatchCounter,
    Executor,
    FlowGraph,
    FunctionHost,
    Halt,
    RunExit,
    RunSignals,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_origin
from devscene_flow_host.host.claude_executor import (
    NODE_INACTIVITY_LIMIT_SECONDS,
    AgentPromptBuilder,
    ClaudeExecutor,
)
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.drive_start import publish_landed
from devscene_flow_host.host.entry_loop import RETURNED_OUTCOME
from devscene_flow_host.host.fix_plan_dispatch import (
    FixPlanExecutor,
    FixPlanPromptBuilder,
    UsersFilesInTheWay,
    WriterHandOut,
    fix_plan_template,
    restore_writer_files,
)
from devscene_flow_host.host.fix_plan_entry import (
    applied_answers,
    decide_fix_plan_entry,
    resumed_fix_plan_entry,
)
from devscene_flow_host.host.fix_plan_exits import FixPlanOutcome, act_on_fix_plan_exit
from devscene_flow_host.host.fix_plan_files import (
    GuardedFixPlanFunctions,
    fix_plan_run_files,
    read_fix_plan_start,
)
from devscene_flow_host.host.fix_plan_functions import FixPlanFunctions
from devscene_flow_host.host.fix_plan_graph import (
    INDEX_PATH,
    LESSONS_NODE,
    ROUND_NODE,
    WRITER_NODE,
    bind_review_round,
)
from devscene_flow_host.host.ledger_creation import holds_active_round
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_entry import (
    ContinueWalk,
    PlanningDone,
    PlanningEntry,
    StartWalk,
    StillParked,
)
from devscene_flow_host.host.planning_executor import PlanningExecutor
from devscene_flow_host.host.planning_run import LOST_WALK_NARRATION, TakenNodes, graph_contracts
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.row_walk import FirstDispatchExecutor, park_once
from devscene_flow_host.host.run_control import (
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    KillSwitchSignals,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.run_exits import STILL_PARKED_LINE, StopKind
from devscene_flow_host.host.run_files import (
    RunFiles,
    RunStart,
    users_files,
    users_files_under,
    vouch,
)
from devscene_flow_host.host.screened_prompt import require_screened_round
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
)
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.host.time_budget import (
    CALL_SECONDS,
    TimeBudget,
    read_deadline,
    set_seconds,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.fix_plan_parks import FIX_PLAN_PARK_PREFIX, read_fix_plan_pairs
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.run_reports import OUTCOME_KEY
from devscene_flow_host.records.text import encodable_line

NO_REVIEW: Final = "no user-review file exists for branch '{branch}'"
# The longest run of calls after a set: the lessons commit, the draft commit and the push.
FOLLOWING_CALLS: Final = 3
USERS_FILES_TEMPLATE: Final = "users_files.md"
USERS_FILES_TITLE: Final = "The fix plan's writer would discard your uncommitted changes"


class FixPlanBoundary:
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if not any(isinstance(member, Dispatch) for member in pending):
            return None
        return set_seconds(pending, MAX_CONCURRENT_DISPATCHES) + FOLLOWING_CALLS * CALL_SECONDS


@dataclass
class _TerminalCall:
    """One call of a round typed in a terminal, over the graph bound to round `number`. `taken` is
    the nodes whose agents' returns it took; `answered` and `walked` are what `_consumed` takes."""

    drive: TerminalDrive
    request: RowRequest
    graph: FlowGraph
    number: int
    start: RunStart
    resumes: bool
    returns: Mapping[str, Mapping[str, object]] = field(default_factory=dict)
    appended: tuple[int, ...] = ()
    taken: set[str] = field(default_factory=set)
    answered: tuple[AnsweredPair, ...] = ()
    walked: bool = False

    @property
    def _place(self) -> tuple[Path, str, str]:
        return self.request.worktree, self.request.state_dir, self.request.branch

    def row_state(self) -> dict[str, object]:
        return {
            "returns": {node: dict(document) for node, document in self.returns.items()},
            "appended": list(self.appended),
        }

    def resumed_entry(self, walker: Walker) -> ContinueWalk:
        try:
            self.returns, self.appended = _decoded(self.drive.row_state())
        except ValueError as error:
            raise ValueError(BAD_ROW_STATE.format(flow=self.graph.flow, cause=error)) from None
        return resumed_fix_plan_entry(walker, *self._place, appended=self.appended)

    def _files(self) -> RunFiles:
        return fix_plan_run_files(self.graph, *self._place, self.number)

    def vouch(self, out: Collection[str]) -> None:
        vouch(self._files(), *self._place, self.start, out=out, taken=self.taken)

    def users_files(self, kind: str) -> tuple[str, ...]:
        return users_files(self._files(), *self._place, self.start, kind=kind, taken=self.taken)

    def users_writer_files(self) -> tuple[str, ...]:
        files = self._files()
        paths = files.node_paths[WRITER_NODE]
        return users_files_under(files, *self._place, self.start, paths=paths, taken=self.taken)

    def require_screened(self) -> None:
        require_screened_round(*self._place)

    def screened(self, builder: FixPlanPromptBuilder) -> AgentPromptBuilder:
        """`builder`, which builds no prompt over a file that was not screened."""

        def build(dispatch: Dispatch) -> str:
            self.require_screened()
            prompt = builder(dispatch)
            if dispatch.node == WRITER_NODE:
                self.appended = tuple(pair.index for pair in builder.pairs_for(dispatch))
            return prompt

        return build

    def writer_hand_out(self) -> WriterHandOut:
        return WriterHandOut(
            owed=lambda: self.drive.owed_return(WRITER_NODE) is not None,
            users_files=self.users_writer_files,
        )

    def consumed(self) -> tuple[int, ...]:
        return _consumed(self.request, self.graph, self.answered, walked=self.walked)


def _decoded(
    stored: Mapping[str, object],
) -> tuple[Mapping[str, Mapping[str, object]], tuple[int, ...]]:
    if set(stored) != {"returns", "appended"}:
        raise ValueError("its keys are not the row's")
    returns, appended = stored["returns"], stored["appended"]
    if not isinstance(returns, dict) or not all(
        isinstance(each, dict) for each in returns.values()
    ):
        raise ValueError("returns is not an object of objects")
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if not isinstance(appended, list) or not all(type(index) is int for index in appended):
        raise ValueError("appended is not a list of numbers")
    return returns, tuple(appended)


async def run_fix_planning_row(request: RowRequest) -> RowOutcome:
    terminal = request.terminal
    if terminal is None:
        return await _run_row(request, None)
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    number = active_review_round(worktree, state_dir, branch)
    if number is None:
        # `PromptEdited`, naming the file that is gone.
        require_screened_round(worktree, state_dir, branch)
        raise RecordError(NO_REVIEW.format(branch=branch))
    graph = bind_review_round(request.graph, number)
    walker = open_walker(worktree, branch, graph)
    start = await asyncio.to_thread(
        read_fix_plan_start, walker, worktree, state_dir, branch, number
    )
    call = _TerminalCall(
        terminal, request, graph, number, start, resumes=terminal.resumes(graph.flow)
    )
    try:
        if not (call.resumes and holds_active_round(worktree, state_dir, branch)):
            await asyncio.to_thread(call.require_screened)
        await asyncio.to_thread(call.vouch, () if start.record is None else start.record.out)
        outcome = await _run_row(request, call)
    except AgentsNeeded:
        terminal.note_consumed(call.consumed())
        await asyncio.to_thread(call.vouch, [agent.node for agent in terminal.pending()])
        await asyncio.to_thread(terminal.hold, graph.flow, call.row_state(), checklist=None)
        raise
    except Exception:
        await asyncio.to_thread(call.vouch, ())
        terminal.note_consumed(call.consumed())
        raise
    await asyncio.to_thread(call.vouch, ())
    return outcome


async def _run_row(request: RowRequest, call: _TerminalCall | None) -> RowOutcome:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    resumes = call is not None and call.resumes
    signals = KillSwitchSignals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=FixPlanBoundary(),
        ),
        request.main_repo,
    )
    if not resumes and signals.stop_requested():
        killed = kill_switch_present(request.main_repo)
        stopped = FixPlanOutcome("kill_switch" if killed else "stop_file")
        # A stop names no path of the round, so which round is bound does not matter.
        graph = bind_review_round(request.graph, 1)
        functions = _functions(request, graph, 1, call)
        return RowOutcome(await _act(request, stopped, graph, 1, functions, call))

    number = active_review_round(worktree, state_dir, branch) if call is None else call.number
    if number is None:
        raise RecordError(NO_REVIEW.format(branch=branch))
    graph = bind_review_round(request.graph, number)
    functions = _functions(request, graph, number, call)
    walker = open_walker(worktree, branch, graph)
    counter = FileDispatchCounter(worktree, state_dir)
    if not resumes:
        counter.reset()
        await publish_landed(
            push_script_path(request.main_repo), worktree, request.narrate, request.observations
        )
        request.observations.note_restore(None)

    index = render_path(graph.paths[INDEX_PATH], state_dir, branch)
    answered = read_fix_plan_pairs(worktree, state_dir, branch, index)
    entry: PlanningEntry
    if call is not None:
        call.answered = answered
    if call is not None and call.resumes:
        entry = call.resumed_entry(walker)
    else:
        entry = decide_fix_plan_entry(walker, worktree, state_dir, branch)
    if isinstance(entry, (PlanningDone, StillParked)):
        idle = FixPlanOutcome("done" if isinstance(entry, PlanningDone) else "parked")
        kind = await _act(request, idle, graph, number, functions, call)
        return RowOutcome(kind, _consumed(request, graph, answered, walked=False))
    if isinstance(entry, StartWalk) and entry.lost_walk is not None:
        request.narrate(LOST_WALK_NARRATION.format(reason=entry.lost_walk))

    if call is not None:
        call.walked = True
    try:
        if isinstance(entry, StartWalk) and entry.entry == ROUND_NODE:
            await asyncio.to_thread(_restore, request, graph, number, call)
        outcome = await _walk(request, call, walker, number, entry, signals, counter, functions)
    except UsersFilesInTheWay as blocked:
        await _ask_about(request, graph, blocked.paths)
        kind = "park"
    else:
        kind = await _act(request, outcome, graph, number, functions, call)
    return RowOutcome(kind, _consumed(request, graph, answered, walked=True))


def _restore(
    request: RowRequest, graph: FlowGraph, number: int, call: _TerminalCall | None
) -> None:
    users = () if call is None else call.users_writer_files()
    if users:
        raise UsersFilesInTheWay(users)
    restore_writer_files(graph, request.worktree, request.state_dir, request.branch, number)


async def _walk(
    request: RowRequest,
    call: _TerminalCall | None,
    walker: Walker,
    number: int,
    entry: StartWalk | ContinueWalk,
    file_signals: KillSwitchSignals,
    file_counter: FileDispatchCounter,
    functions: FunctionHost,
) -> FixPlanOutcome:
    limits = planning_limits()
    signals: RunSignals = file_signals
    counter: DispatchCounter = file_counter
    if call is not None:
        limits = call.drive.limits(limits)
        signals = call.drive.signals(signals)
        counter = call.drive.counter(counter)
    sessions = _sessions(request, call, limits.backoff_seconds)
    executor: Executor = FirstDispatchExecutor(
        lambda: _executor(request, walker.graph, number, entry.pairs, sessions, call)
    )
    if call is not None:
        executor = call.drive.wrap(executor)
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
                resume=entry.resume,
                functions=functions,
                call_sink=sessions,
            )
    finally:
        sessions.close()
        if call is not None and isinstance(sessions, TerminalSessions):
            call.returns = sessions.return_documents()

    budget_stop = (
        isinstance(exit_, Halt) and exit_.reason == "pause" and file_signals.halted_by == "budget"
    )
    return FixPlanOutcome(
        "run",
        exit=exit_,
        sessions=sessions,
        pending=await asyncio.to_thread(walker.current) if isinstance(exit_, Halt) else None,
        time_stop=file_signals.time_stop if budget_stop else None,
        writer_counts=_writer_counts(sessions),
    )


def _sessions(
    request: RowRequest, call: _TerminalCall | None, backoff_seconds: float
) -> NodeSessions:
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
            returns=call.returns,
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


def _functions(
    request: RowRequest, graph: FlowGraph, number: int, call: _TerminalCall | None
) -> FunctionHost:
    functions = FixPlanFunctions(
        graph,
        repo_root=request.worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        review_round=number,
        commit_wrapper=commit_wrapper_path(request.main_repo),
        push_script=push_script_path(request.main_repo),
        observations=request.observations,
    )
    if call is None:
        return functions
    return GuardedFixPlanFunctions(
        functions,
        call.start,
        graph=graph,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        review_round=number,
        home=request.environ.get("HOME"),
        taken=call.taken,
        before_final_commit=call.require_screened,
    )


def _executor(
    request: RowRequest,
    graph: FlowGraph,
    number: int,
    pairs: Sequence[AnsweredPair],
    sessions: NodeSessions,
    call: _TerminalCall | None,
) -> Executor:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    plugin_dir = request.plugin_dir
    builder = FixPlanPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        pairs=pairs,
    )
    contracts = graph_contracts(graph, plugin_dir)
    agents: Executor
    if call is not None:
        agents = TerminalExecutor(
            contracts=contracts,
            prompt_builder=call.screened(builder),
            usage_sink=TakenNodes(sessions, call.taken),
            cwd=worktree,
            drive=call.drive,
        )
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
    return FixPlanExecutor(
        PlanningExecutor(
            agents, graph=graph, repo_root=worktree, state_dir=state_dir, branch=branch
        ),
        builder=builder,
        graph=graph,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        hand_out=None if call is None else call.writer_hand_out(),
    )


async def _ask_about(request: RowRequest, graph: FlowGraph, paths: Sequence[str]) -> None:
    index = render_path(graph.paths[INDEX_PATH], request.state_dir, request.branch)
    listed = "\n".join(f"- `{encodable_line(rel)}`" for rel in paths)
    body = render_loop_template(fix_plan_template(USERS_FILES_TEMPLATE), {"files": listed})
    await park_once(
        graph=graph,
        node=LESSONS_NODE,
        title=USERS_FILES_TITLE,
        body=f"{FIX_PLAN_PARK_PREFIX}{index}\n\n{body}\n",
        repo_root=request.worktree,
        state_dir=request.state_dir,
        branch=request.branch,
        narrate=request.narrate,
        already_parked=STILL_PARKED_LINE.format(branch=request.branch, nodes=LESSONS_NODE),
    )


async def _act(
    request: RowRequest,
    outcome: FixPlanOutcome,
    graph: FlowGraph,
    number: int,
    functions: FunctionHost,
    call: _TerminalCall | None,
) -> StopKind:
    return await act_on_fix_plan_exit(
        outcome,
        graph=graph,
        functions=functions,
        repo_root=request.worktree,
        main_repo=request.main_repo,
        state_dir=request.state_dir,
        branch=request.branch,
        review_round=number,
        wrapper=commit_wrapper_path(request.main_repo),
        observations=request.observations,
        narrate=request.narrate,
        now=datetime.now(UTC),
        users_files=None if call is None else call.users_files,
    )


def _writer_counts(sessions: NodeSessions) -> Mapping[str, object] | None:
    document = sessions.return_document(WRITER_NODE)
    if document is None or document.get(OUTCOME_KEY) != RETURNED_OUTCOME:
        return None
    return document


def _consumed(
    request: RowRequest, graph: FlowGraph, answered: Sequence[AnsweredPair], *, walked: bool
) -> tuple[int, ...]:
    applied = applied_answers(graph, request.worktree, request.state_dir, request.branch).indices
    if not walked and not any(pair.index in applied for pair in answered):
        return ()
    return tuple(
        pair.index
        for pair in answered
        if pair.index in applied or function_origin(graph, pair) is not None
    )
