"""`run_ui_test_plan_row`: one drive of a user-review round's UI-test plan update, from wherever an
earlier drive left it to its end, a park or a pause, and `UiTestPlanBoundary`, the row's stopping
points.

The rule: the row is round `round_number`'s, in the graph's binding, the parks, the pairs and the
record of the started update. Without a number it is the active user-review round's
(`records/review_rounds.py` → `active_review_round`), none being a `RecordError`. The entry is the
first that holds:
1. An open park of this round is `park`: `STILL_PARKED_LINE` is narrated over the nodes that raised
   them, and nothing runs or is written.
2. A saved `Call` at one of `CONTINUED_NODES`, or a saved `Interrupt` at one of them resuming at
   itself, continues there, whether or not its answer is still on disk. `commit_ui_test_update`
   answers `redo` when the files are not what the writer left, so this is always safe. The walk
   keeps its `redo` count.
3. Anything else is `start_run` at the writer, the `redo` count at 0: no walk, one the store cannot
   read (its `ValueError`, narrated as `LOST_WALK_NARRATION`), a saved dispatch, a writer's park, a
   `Stop`, and `commit_questions`, whose questions lived only in the drive that asked them.
- The executor is `ClaudeExecutor` inside `UiTestPlanExecutor`, built at the first dispatch. The
  dispatch counter is created when absent and never reset.
- `UiTestPlanBoundary` answers `None` for a set of calls, so no pause or time stop falls between the
  writer and its commit. The writer needs `set_seconds` plus `FOLLOWING_CALLS` times `CALL_SECONDS`.
  The drive's first writer goes out whatever the time left, unless `worked_in_this_drive`.
- One `HeldPushLatch` is shared by the functions and `HeldPushSignals`, around the row's signals. A
  walk it paused is `HeldPushError`, raised before the exit is acted on. `commit_questions` ends in
  the writer's park, which is written first: its questions live only in this drive, and the next
  drive's start finds the held push.
- The writer gets every pair of this round its own node raised, archived ones included: a stopped
  run's watcher archives an answer the update has not used.
- `consumed` is, ascending, the pairs at the top level when the drive began that a function node
  raised, and once `RU` is resolved in `HEAD` those the writer raised. It is `()` when no walk ran.
With a `terminal`, in a round typed in a terminal whose session starts the agents, these differ:
- `round_number` is required, a `ValueError` without it: a newer review file must not take the
  update over.
- A saved `Dispatch` is continued when the drive `resumes` the graph's flow, so the writer's return
  is taken.
- `TerminalExecutor` stands where `ClaudeExecutor` does, `terminal.wrap` goes outside the row's
  whole executor, and `TerminalSessions` takes the place of `NodeSessions`. Limits, signals and
  counter pass through the drive.
- Before a writer goes out, `require_screened_fixes` raises `PromptEdited` over an input that was
  not screened, and then `users_plan_changes` names the user's plan files. A return that is owed is
  taken without either check.
- `UsersFilesInTheWay` ends the row as one `park` raised by `COMMIT_UPDATE_NODE`. That is a function
  node, so the answer never reaches the writer. Answered, the next call looks at the files again.
- `AgentsNeeded` gives `note_consumed` what `consumed` would hold, then calls `hold` with an empty
  state: the pairs are read from disk in each call, and a writer's questions are asked in the call
  that takes its return. Any other exception gives the same pairs. Each goes on.

Deliberately not covered:
- Whether the row runs, which drive has worked before it, and which round a typed one is in: the
  engine's, `host/engine_run.py`.
- Screening a changed input again: the caller `PromptEdited` reaches.
- What each exit writes: `host/ui_test_plan_exits.py`'s.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Sequence
from typing import Final

from graphscene import (
    Call,
    Dispatch,
    DispatchCounter,
    Executor,
    FlowGraph,
    Interrupt,
    RunExit,
    RunSignals,
    Step,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME, function_origin, origin_node
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.fix_plan_dispatch import UsersFilesInTheWay, WriterHandOut
from devscene_flow_host.host.fix_plan_graph import bind_review_round
from devscene_flow_host.host.fix_plan_run import NO_REVIEW
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.open_ui_test_update import users_plan_changes
from devscene_flow_host.host.planning_run import LOST_WALK_NARRATION, graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.row_walk import (
    FirstDispatchExecutor,
    HeldPushSignals,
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
from devscene_flow_host.host.run_exits import PARKED_LINE, STILL_PARKED_LINE, StopKind
from devscene_flow_host.host.run_records import write_park
from devscene_flow_host.host.screened_prompt import require_screened_fixes
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
)
from devscene_flow_host.host.time_budget import (
    CALL_SECONDS,
    TimeBudget,
    read_deadline,
    set_seconds,
)
from devscene_flow_host.host.ui_test_plan_dispatch import (
    UI_TESTS_WRITER_NODE,
    UiTestPlanExecutor,
    UiTestPlanPromptBuilder,
)
from devscene_flow_host.host.ui_test_plan_exits import (
    act_on_ui_test_plan_exit,
    ui_test_plan_text,
)
from devscene_flow_host.host.ui_test_plan_step import UiTestPlanFunctions
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    AnsweredPair,
    read_answered_pairs,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    UI_TEST_PLAN_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.text import encodable_line
from devscene_flow_host.records.ui_test_plan_parks import (
    UI_TEST_PLAN_PARK_LINE,
    read_open_update_parks,
    read_update_pairs,
)

COMMIT_UPDATE_NODE: Final = "commit_update"
TICK_NODE: Final = "tick"
CONTINUED_NODES: Final = (COMMIT_UPDATE_NODE, TICK_NODE)
# The longest run of calls after the writer: the update's commit, then the tick.
FOLLOWING_CALLS: Final = 2
NO_ROUND_NUMBER: Final = "a UI-test plan update typed in a terminal needs its round's number"
USERS_FILES_TEMPLATE: Final = "users_files.md"
USERS_FILES_TITLE: Final = "The UI-test plan's writer would discard your uncommitted changes"


class UiTestPlanBoundary:
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if not any(isinstance(member, Dispatch) for member in pending):
            return None
        return set_seconds(pending, MAX_CONCURRENT_DISPATCHES) + FOLLOWING_CALLS * CALL_SECONDS


async def run_ui_test_plan_row(
    request: RowRequest, *, worked_in_this_drive: bool, round_number: int | None = None
) -> RowOutcome:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    terminal = request.terminal
    number = round_number
    if number is None:
        if terminal is not None:
            raise ValueError(NO_ROUND_NUMBER)
        number = active_review_round(worktree, state_dir, branch)
    if number is None:
        raise RecordError(NO_REVIEW.format(branch=branch))
    graph = bind_review_round(request.graph, number)

    parks = read_open_update_parks(worktree, state_dir, branch, graph.flow, number)
    if parks:
        nodes = dict.fromkeys(origin_node(graph, park.raised_by) for park in parks)
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(nodes)))
        return RowOutcome("park")

    pairs = read_update_pairs(worktree, state_dir, branch, graph.flow, number)
    top_level = read_answered_pairs(worktree, state_dir, branch)
    writer_pairs = [pair for pair in pairs if _raised_by_writer(graph, pair)]
    used = [pair for pair in pairs if pair in top_level]

    walker = open_walker(worktree, branch, graph)
    saved: Step | None = None
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError as error:
        request.narrate(LOST_WALK_NARRATION.format(reason=error))

    try:
        kind = await _walk(
            request, walker, number, saved, writer_pairs, worked_in_this_drive=worked_in_this_drive
        )
    except Exception as raised:
        if terminal is not None:
            terminal.note_consumed(_consumed(request, graph, used))
            if isinstance(raised, AgentsNeeded):
                await asyncio.to_thread(terminal.hold, graph.flow, {}, checklist=None)
        raise
    return RowOutcome(kind, _consumed(request, graph, used))


async def _walk(
    request: RowRequest,
    walker: Walker,
    number: int,
    saved: Step | None,
    pairs: Sequence[AnsweredPair],
    *,
    worked_in_this_drive: bool,
) -> StopKind:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    graph = walker.graph
    terminal = request.terminal
    signals = KillSwitchSignals(
        FileRunSignals(
            worktree,
            state_dir,
            budget=TimeBudget(read_deadline(request.environ)),
            boundary=UiTestPlanBoundary(),
            first_exempt=not worked_in_this_drive,
        ),
        request.main_repo,
    )
    latch = HeldPushLatch()
    run_signals: RunSignals = HeldPushSignals(signals, latch)
    file_counter = FileDispatchCounter(worktree, state_dir)
    if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
        file_counter.reset()
    counter: DispatchCounter = file_counter
    functions = UiTestPlanFunctions(
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        narrate=request.narrate,
        observations=request.observations,
        latch=latch,
    )
    limits = planning_limits()
    if terminal is not None:
        limits = terminal.limits(limits)
        run_signals = terminal.signals(run_signals)
        counter = terminal.counter(counter)
    sessions = _sessions(request, limits.backoff_seconds)
    executor: Executor = FirstDispatchExecutor(
        lambda: _executor(request, graph, number, pairs, sessions)
    )
    continuing = _continues(saved)
    if terminal is not None:
        executor = terminal.wrap(executor)
        continuing = continuing or (isinstance(saved, Dispatch) and terminal.resumes(graph.flow))
    exit_: RunExit
    try:
        if continuing:
            exit_ = await continue_run(
                walker,
                executor,
                signals=run_signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                outcome=saved.resume_outcome if isinstance(saved, Interrupt) else None,
                functions=functions,
                call_sink=sessions,
            )
        else:
            exit_ = await start_run(
                walker,
                executor,
                signals=run_signals,
                counter=counter,
                sink=sessions,
                limits=limits,
                failure_outcome=FAILURE_OUTCOME,
                undelivered_limit=UNDELIVERED_LIMIT,
                functions=functions,
                call_sink=sessions,
            )
    except UsersFilesInTheWay as blocked:
        return await _ask_about(request, graph, number, blocked.paths)
    finally:
        sessions.close()

    raise_after_held_push(exit_, latch)
    return await act_on_ui_test_plan_exit(
        exit_,
        graph=graph,
        walker=walker,
        signals=signals,
        sessions=sessions,
        repo_root=worktree,
        main_repo=request.main_repo,
        home=request.environ.get("HOME"),
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        observations=request.observations,
        narrate=request.narrate,
    )


def _sessions(request: RowRequest, backoff_seconds: float) -> NodeSessions:
    if request.terminal is not None:
        return TerminalSessions(
            drive=request.terminal,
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


async def _ask_about(
    request: RowRequest, graph: FlowGraph, number: int, paths: Sequence[str]
) -> StopKind:
    listed = "\n".join(f"- `{encodable_line(rel)}`" for rel in paths)
    line = UI_TEST_PLAN_PARK_LINE.format(number=number)
    await asyncio.to_thread(
        write_park,
        request.worktree,
        request.state_dir,
        request.branch,
        raised_by=f"{graph.flow} {COMMIT_UPDATE_NODE}",
        title=USERS_FILES_TITLE,
        body=f"{line}\n\n{ui_test_plan_text(USERS_FILES_TEMPLATE, {'files': listed})}",
    )
    directory = f"{request.state_dir}/{CLARIFICATIONS_DIRECTORY}/{request.branch}"
    request.narrate(PARKED_LINE.format(branch=request.branch, directory=directory))
    return "park"


def _continues(saved: Step | None) -> bool:
    if isinstance(saved, Call):
        return saved.node in CONTINUED_NODES
    return (
        isinstance(saved, Interrupt)
        and saved.node in CONTINUED_NODES
        and saved.resume == saved.node
    )


def _raised_by_writer(graph: FlowGraph, pair: AnsweredPair) -> bool:
    return origin_node(graph, pair.raised_by) == UI_TESTS_WRITER_NODE


def _executor(
    request: RowRequest,
    graph: FlowGraph,
    number: int,
    pairs: Sequence[AnsweredPair],
    sessions: NodeSessions,
) -> Executor:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    plugin_dir = request.plugin_dir
    contracts = graph_contracts(graph, plugin_dir)
    prompt_builder = UiTestPlanPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        pairs=pairs,
    )
    writer: Executor
    if request.terminal is not None:
        writer = TerminalExecutor(
            contracts=contracts,
            prompt_builder=prompt_builder,
            usage_sink=sessions,
            cwd=worktree,
            drive=request.terminal,
        )
    else:
        writer = ClaudeExecutor(
            command=request.command,
            plugin_dir=plugin_dir,
            plugin_name=read_plugin_name(plugin_dir),
            cwd=worktree,
            contracts=contracts,
            inactivity_limit_seconds=NODE_INACTIVITY_LIMIT_SECONDS,
            usage_sink=sessions,
            stream_sink=sessions,
            agent_prompt_builder=prompt_builder,
            session_args=session_args(
                request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
            ),
            agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
            env=session_env(request.environ, venv=request.venv),
        )
    return UiTestPlanExecutor(
        writer,
        graph=graph,
        documents=sessions.return_document,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        narrate=request.narrate,
        hand_out=None if request.terminal is None else _hand_out(request, request.terminal, number),
    )


def _hand_out(request: RowRequest, terminal: TerminalDrive, number: int) -> WriterHandOut:
    place = request.worktree, request.state_dir, request.branch

    def users_files() -> tuple[str, ...]:
        require_screened_fixes(*place, number)
        return users_plan_changes(*place, number)

    return WriterHandOut(
        owed=lambda: terminal.owed_return(UI_TESTS_WRITER_NODE) is not None,
        users_files=users_files,
    )


def _consumed(
    request: RowRequest, graph: FlowGraph, pairs: Sequence[AnsweredPair]
) -> tuple[int, ...]:
    entries = read_committed_ledger_entries(request.worktree, request.state_dir, request.branch)
    landed = any(
        entry.id == UI_TEST_PLAN_ENTRY and entry.mark in RESOLVED_VALUES for entry in entries
    )
    return tuple(
        pair.index
        for pair in pairs
        if function_origin(graph, pair) is not None or (landed and _raised_by_writer(graph, pair))
    )
