"""`run_review_gates_row`: one drive of the active user-review round's `user_review_run_gates`
walk, from wherever an earlier drive left it to its hand-off, a park or a pause.

The rule:
- The round is `records/review_rounds.py` → `active_review_round`, none being a `RecordError`
  worded `fix_plan_run.NO_REVIEW`; its gate key is `review_gate_key` of it, and its round line
  `round_parks.RUN_GATES_PARK_LINE` of it.
- The entry, decided in this order, a walk the store cannot read (its `ValueError`) counting as
  none:
  - an open park of this round (`records/round_parks.py` → `read_open_round_parks` with this flow
    and the round line) is `park`: `run_exits.STILL_PARKED_LINE` is narrated over the nodes that
    raised them, by `call_failures.origin_node`, joined by `, `, and nothing runs or is written
    (`harness-runs/lessons.md` → "A park is left only by its answer"). Another round's park, an
    engine session's and the task run's never hold this round;
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued with
    its `resume_outcome` when `call_failures.answered_function_interrupt` holds over this round's
    pairs (`read_round_pairs`, archived ones included); otherwise it is `park` as above, over its
    node;
  - a saved `Call` is continued with `outcome=None`, unless its node is in
    `fix_loop.REVIEWED_FIX_LOOP_NODES`: a live fix is never continued across drives;
  - anything else is `start_run` from `resolve`, which derives the round again from the tree.
- `parked_node` is the node of the answered function interrupt being continued, or of a saved
  `Stop` at a node of `REVIEWED_FIX_LOOP_NODES`, which the open-park check has shown answered;
  otherwise `None`.
- The drive start: when the drive-start round's arm is `fix`, the saved step's node is in
  `REVIEWED_FIX_LOOP_NODES`, or `fix_unfinished` holds, `host/review_gate_fixes.py` →
  `start_round_fixes` runs over `parked_node` before the walk, and `True` makes the walk start from
  `resolve`. Any other drive neither publishes nor restores.
- The run is `host/run_gates_run.py` → `run_gates_row`'s: `FileRunSignals` with
  `TimeBudget(read_deadline(environ))`, boundary `EverySet(MAX_CONCURRENT_DISPATCHES,
  exempt=RUN_GATES_EXEMPT)` wrapped in `GateFixBoundary` over the round's gate key and row, and
  `first_exempt=not worked_in_this_drive`, wrapped in `KillSwitchSignals` over the main checkout; a
  `FileDispatchCounter` never reset, created at `0` when its file is absent; `planning_limits()`;
  `call_failures.FAILURE_OUTCOME`; a `NodeSessions` as launch, call, usage and stream sink, closed
  in a `finally`; the `ClaudeExecutor` inside `GatesExecutor`, both keyed by the round's gate key,
  built at the first dispatch, the builder's `fix_prompt` the loop's `prompt` and the executor's
  `fix` the loop's `executor` over that `ClaudeExecutor` and `NodeSessions.return_document`;
  `RunGatesFunctions` with that gate key, entry `USER_REVIEW_RUN_GATES_ENTRY`, the `fix_loop`,
  `session_env(environ, venv=…)` as its environment and the runner's `read_process_table`.
- The fix loop: one `FixItemAnswers` over `review_gate_fix_row(number, k)`, `names_review_gate_fix`
  of the round, the round line and `REVIEWED_FIX_LOOP_NODES`, `k` the highest-numbered test fix
  plan index of the gate key or, with none, the drive-start gate round; one `GateFixLoop` over it
  with that gate key, `row` `review_gate_fix_row(number, j)`, and per round a `LayerReviews` capped
  at the graph's `iteration` cap whose `answered_after` is the answers'. Its `on_picked` writes the
  fix to `OpenFixStore` and its `on_committed` clears it, each under `RefusalStore`'s lock, as
  `host/loop_run.py` does.
- One `ReviewAnswers` over the drive-start `resolve_gate_round(…).pairs`, labelled
  `GATES_ANSWER_LABEL`, is the writer's `Park answer:` clause and is consumed by
  `on_plan_committed`.
- The exit is `host/review_gates_exits.py` → `act_on_review_gates_exit`'s, given the loop's
  `last_failed`; its entry is the outcome's `next_entry`.
- `consumed`, whenever a walk ran and whatever its exit, is ascending and without duplicates: the
  pairs of this round at the top level when the drive began whose `origin_node` is a node of the
  graph outside `REVIEWED_FIX_LOOP_NODES` and which are not among the drive-start
  `GateRound.pairs`, since no agent reads their answer; then `ReviewAnswers.consumed()`, the
  delivered pairs whose plan commit landed in this drive; then `FixItemAnswers.consumed` of
  `loop_run.pending_nodes` after a `Halt` and of `()` otherwise, so an answered fix park is kept
  until that fix's commit lands (`harness-runs/lessons.md` → "An answered park is archived only
  once the unit it rules on has landed"). A pair the engine session raised, another round's and the
  task run's are never consumed. It is `()` when no walk ran.

Deliberately not covered:
- Whether the row runs, whether a row ran before it in the drive, and whether an earlier drive
  left a fix unfinished: the engine's.
- What each exit writes: `host/review_gates_exits.py`'s.
- The task run's Run gates: `host/run_gates_run.py`.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio

from graphscene import (
    Call,
    Dispatch,
    Executor,
    FlowGraph,
    FunctionNode,
    Halt,
    Interrupt,
    RunExit,
    Step,
    Stop,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    answered_function_interrupt,
    origin_node,
)
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER, LoopRow
from devscene_flow_host.host.fix_item_answers import FixItemAnswers
from devscene_flow_host.host.fix_loop import (
    FIX_ARM,
    REVIEWED_FIX_LOOP_NODES,
    GateFixBoundary,
    GateFixLoop,
    names_review_gate_fix,
    review_gate_fix_row,
)
from devscene_flow_host.host.fix_plan_run import NO_REVIEW
from devscene_flow_host.host.gate_round import ProcessTableReader, read_process_table
from devscene_flow_host.host.gate_rounds import resolve_gate_round
from devscene_flow_host.host.gates_dispatch import GatesExecutor, GatesMemory, GatesPromptBuilder
from devscene_flow_host.host.layer_reviews import LayerReviews
from devscene_flow_host.host.loop_answers import ReviewAnswers
from devscene_flow_host.host.loop_run import pending_nodes
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.review_gate_fixes import start_round_fixes
from devscene_flow_host.host.review_gates_exits import act_on_review_gates_exit
from devscene_flow_host.host.row_walk import FirstDispatchExecutor, KillSwitchSignals
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    MAX_CONCURRENT_DISPATCHES,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    planning_limits,
)
from devscene_flow_host.host.run_exits import STILL_PARKED_LINE
from devscene_flow_host.host.run_gates import RUN_GATES_EXEMPT, RunGatesFunctions
from devscene_flow_host.host.run_gates_run import GATES_ANSWER_LABEL
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import USER_REVIEW_RUN_GATES_ENTRY
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.round_parks import (
    RUN_GATES_PARK_LINE,
    read_open_round_parks,
    read_round_pairs,
)
from devscene_flow_host.records.test_fix_plans import list_fix_plan_indices, review_gate_key


async def run_review_gates_row(
    request: RowRequest,
    *,
    worked_in_this_drive: bool,
    fix_unfinished: bool = False,
    read_process_table: ProcessTableReader = read_process_table,
) -> RowOutcome:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    graph = request.graph
    number = active_review_round(worktree, state_dir, branch)
    if number is None:
        raise RecordError(NO_REVIEW.format(branch=branch))
    gate_key = review_gate_key(number)
    line = RUN_GATES_PARK_LINE.format(number=number)

    parks = await asyncio.to_thread(
        read_open_round_parks, worktree, state_dir, branch, graph.flow, line
    )
    if parks:
        nodes = dict.fromkeys(origin_node(graph, park.raised_by) for park in parks)
        request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(nodes)))
        return RowOutcome("park")

    walker = open_walker(worktree, branch, graph)
    saved: Step | None
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None
    pairs = await asyncio.to_thread(read_round_pairs, worktree, state_dir, branch, graph.flow, line)
    outcome: str | None = None
    continuing = False
    parked_node: str | None = None
    saved_node = saved.node if isinstance(saved, (Call, Dispatch, Interrupt, Stop)) else None
    if (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        if not answered_function_interrupt(graph, saved, pairs):
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=saved.node))
            return RowOutcome("park")
        outcome, continuing, parked_node = saved.resume_outcome, True, saved.node
    elif isinstance(saved, Call):
        continuing = saved.node not in REVIEWED_FIX_LOOP_NODES
    elif isinstance(saved, Stop) and saved.node in REVIEWED_FIX_LOOP_NODES:
        parked_node = saved.node

    gate_round = await asyncio.to_thread(resolve_gate_round, worktree, state_dir, branch, gate_key)
    if gate_round.arm == FIX_ARM or saved_node in REVIEWED_FIX_LOOP_NODES or fix_unfinished:
        restarted = await start_round_fixes(
            parked_node=parked_node,
            fix_unfinished=fix_unfinished,
            worktree=worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            environ=request.environ,
            narrate=request.narrate,
            observations=request.observations,
        )
        if restarted:
            outcome, continuing = None, False

    top_level = {pair.index for pair in read_answered_pairs(worktree, state_dir, branch)}
    delivered = {pair.index for pair in gate_round.pairs}
    unread = [
        pair.index
        for pair in pairs
        if pair.index in top_level
        and origin_node(graph, pair.raised_by) in graph.nodes
        and origin_node(graph, pair.raised_by) not in REVIEWED_FIX_LOOP_NODES
        and pair.index not in delivered
    ]
    memory = GatesMemory()
    answers = ReviewAnswers(gate_round.pairs, GATES_ANSWER_LABEL)

    def row(j: int) -> LoopRow:
        return review_gate_fix_row(number, j)

    indices = list_fix_plan_indices(worktree, state_dir, branch, gate_key)
    item_answers = FixItemAnswers(
        graph,
        row(indices[-1].number if indices else gate_round.number),
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        names=names_review_gate_fix(number),
        round_line=line,
        nodes=REVIEWED_FIX_LOOP_NODES,
    )
    open_fix = OpenFixStore(worktree, state_dir, branch)
    refusals = RefusalStore(worktree, state_dir, branch)

    def on_picked(label: str) -> None:
        with refusals.lock():
            open_fix.write(label)

    def on_committed(label: str) -> None:
        with refusals.lock():
            open_fix.clear()

    def reviews(loop_row: LoopRow) -> LayerReviews:
        return LayerReviews(
            loop_row,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            cap=graph.counters[ITERATION_COUNTER].cap,
            answered_after=item_answers.answered_after,
        )

    fix_loop = GateFixLoop(
        repo_root=worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=branch,
        observations=request.observations,
        narrate=request.narrate,
        answers=item_answers,
        gate_key=gate_key,
        row=row,
        reviews=reviews,
        on_picked=on_picked,
        on_committed=on_committed,
    )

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
                gate_key=gate_key,
                row=row,
            ),
            first_exempt=not worked_in_this_drive,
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
            read_process_table=read_process_table,
            on_plan_committed=lambda: answers.review_committed(GATES_ANSWER_LABEL),
            gate_key=gate_key,
            entry=USER_REVIEW_RUN_GATES_ENTRY,
            fix_loop=fix_loop,
        )
        executor = FirstDispatchExecutor(
            lambda: _executor(request, graph, gate_key, sessions, memory, answers, fix_loop)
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

    pending = await pending_nodes(walker) if isinstance(exit_, Halt) else ()
    consumed = tuple(sorted({*unread, *answers.consumed(), *item_answers.consumed(pending)}))
    kind, next_entry = await act_on_review_gates_exit(
        exit_,
        graph=graph,
        walker=walker,
        signals=signals,
        sessions=sessions,
        memory=memory,
        repo_root=worktree,
        main_repo=request.main_repo,
        home=request.environ.get("HOME"),
        state_dir=state_dir,
        branch=branch,
        review_round=number,
        observations=request.observations,
        narrate=request.narrate,
        failed_review=fix_loop.last_failed,
    )
    return RowOutcome(kind, consumed, next_entry)


def _executor(
    request: RowRequest,
    graph: FlowGraph,
    gate_key: str,
    sessions: NodeSessions,
    memory: GatesMemory,
    answers: ReviewAnswers,
    fix_loop: GateFixLoop,
) -> Executor:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    plugin_dir = request.plugin_dir
    builder = GatesPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        memory=memory,
        answer_pairs=answers.deliver,
        fix_prompt=fix_loop.prompt,
        gate_key=gate_key,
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
        state_dir=state_dir,
        branch=branch,
        memory=memory,
        documents=sessions.return_document,
        narrate=request.narrate,
        fix=fix_loop.executor(claude, sessions.return_document),
        gate_key=gate_key,
    )
