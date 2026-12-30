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
    (`harness-runs/lessons.md` → "A park is left only by its answer"). Another round's park
    and the task run's never hold this round;
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, is continued with
    its `resume_outcome` when `call_failures.answered_function_interrupt` holds over this round's
    pairs (`read_round_pairs`, archived ones included), but at a node of
    `loop_run.RERUN_WHOLE_NODES` the walk starts from `resolve`, so the fix is made again whole;
    unanswered, it is `park` as above, over its node;
  - a saved `Call` is continued with `outcome=None`, unless its node is in
    `fix_loop.REVIEWED_FIX_LOOP_NODES`: a live fix is never continued across drives;
  - anything else is `start_run` from `resolve`, which derives the round again from the tree.
- `parked_node` is the node of the answered function interrupt, or of a saved
  `Stop` at a node of `REVIEWED_FIX_LOOP_NODES`, which the open-park check has shown answered;
  otherwise `None`.
- The drive start: when the drive-start round's arm is `fix`, the saved step's node is in
  `REVIEWED_FIX_LOOP_NODES`, or `fix_unfinished` holds, `host/review_gate_fixes.py` →
  `start_round_fixes` runs over `parked_node` before the walk, and `True` makes the walk start from
  `resolve`. After `True`, before the walk moves, `host/open_test_round_fix.py` →
  `clear_restored_test_round_fix` clears the record of a started fix of the round's interactive
  tests, which `fix_unfinished` can stand for too; after `False`, or at an earlier return, that
  record stays. Any other drive neither publishes nor restores.
- The run is `host/run_gates_run.py` → `run_gates_walk`'s, as `run_gates_row`'s is, over
  `gate_units.round_gates` of the round and entry `USER_REVIEW_RUN_GATES_ENTRY`: `FileRunSignals`
  with `TimeBudget(read_deadline(environ))`, boundary `EverySet(MAX_CONCURRENT_DISPATCHES,
  exempt=RUN_GATES_EXEMPT)` wrapped in `GateFixBoundary` over the round's gate key and row, and
  `first_exempt=not worked_in_this_drive`, wrapped in `KillSwitchSignals` over the main checkout.
- The fix loop: one `FixItemAnswers` over `review_gate_fix_row(number, k)`, `names_review_gate_fix`
  of the round, the round line and `REVIEWED_FIX_LOOP_NODES`, `k` the highest-numbered test fix
  plan index of the gate key or, with none, the drive-start gate round; one `GateFixLoop` over it
  with that gate key, `row` `review_gate_fix_row(number, j)`, and per round a `LayerReviews` capped
  at the graph's `iteration` cap whose `answered_after` is the answers'. Its `on_picked` and
  `on_committed` are `host/open_fix.py` → `open_fix_callbacks`'.
- One `ReviewAnswers` over the drive-start `resolve_gate_round(…).pairs`, labelled
  `GATES_ANSWER_LABEL`, is the writer's `Park answer:` clause and is consumed by
  `on_plan_committed`.
- The exit is `host/review_gates_exits.py` → `act_on_review_gates_exit`'s, given the loop's
  `last_failed`; its stop kind is the outcome's.
- `consumed`, whenever a walk ran and whatever its exit, is ascending and without duplicates: the
  pairs of this round at the top level when the drive began whose `origin_node` is a node of the
  graph outside `REVIEWED_FIX_LOOP_NODES` and which are not among the drive-start
  `GateRound.pairs`, since no agent reads their answer; then `ReviewAnswers.consumed()`, the
  delivered pairs whose plan commit landed in this drive; then `FixItemAnswers.consumed` of the
  node the saved walk waits at, of none once it parked or ended, so an answered fix park is kept
  until that fix's commit lands (`harness-runs/lessons.md` → "An answered park is archived only
  once the unit it rules on has landed"). Another round's pairs and the task run's are
  never consumed. It is `()` when no walk ran.

With `RowRequest.terminal` set, in a round typed in a terminal whose session starts the agents,
these differ:
- The round is `round_number`, `None` being a `ValueError`, also beside a newer review file. Without
  a `terminal` neither `round_number` nor `call_ends` is read.
- One `TerminalGates` (`host/terminal_gates.py`) is built first, before anything moves the walk. It
  and every guard take the round's `GateScope`.
- A drive that `resumes` the flow continues the saved `Dispatch` or `Call` with `outcome=None`. It
  asks no question, publishes nothing and prepares nothing. Any other saved step is a `ValueError`.
- A fresh drive enters as above, except:
  - `publish_landed` alone runs where `start_round_fixes` stands, whose restore would remove the
    user's files;
  - a saved `Call` at `resolve` is a start there: a call killed right after it started the walk
    again leaves its unit open;
  - before a walk that starts at `resolve` it runs `prepare_gates`, then resolves the gate round
    again. A refusal is `park` through `park_users_files`: no walk moved, and no answer is used.
- `TerminalSessions` and `TerminalExecutor` take the places of `NodeSessions` and `ClaudeExecutor`,
  the prompts are screened, and `terminal.wrap` goes outside `GatesExecutor`. Limits, signals and
  counter pass through the drive. The stack is built before the walk moves, so a row state that does
  not decode is found first.
- `GatesMemory`, `ReviewAnswers`, the `GatesPromptBuilder` and the `GateFixLoop` are restored in a
  call that resumes the row. The heartbeats go to the drive, not to `narrate`.
- `GuardedGatesFunctions` stands before `RunGatesFunctions`, and every commit of the plan or a fix
  leaves the user's files out.
- A gate round is given `TerminalGates.terminal_round`'s answer over `call_ends`, so no launcher is
  asked. A round that outlasts the call is `WaitNeeded`, raised after `hold_wait`.
- `AgentsNeeded` passes after `TerminalGates.hold`; every other end, an exception included, is
  `TerminalGates.end`. Each gives `consumed` to `TerminalDrive.note_consumed`.
- `act_on_review_gates_exit` is given `typed`.

Deliberately not covered:
- Whether the row runs, whether a row ran before it in the drive, whether an earlier drive left a
  fix unfinished, and the number of a typed round: the engine's.
- What each exit writes: `host/review_gates_exits.py`'s.
- The task run's Run gates: `host/run_gates_run.py`.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Callable
from typing import Final

from graphscene import Call, Dispatch, FunctionNode, Interrupt, Step, Stop, Walker

from devscene_flow_host.host.call_failures import answered_function_interrupt, origin_node
from devscene_flow_host.host.drive_start import publish_landed
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER, LoopRow
from devscene_flow_host.host.fix_item_answers import FixItemAnswers
from devscene_flow_host.host.fix_loop import (
    FIX_ARM,
    REVIEWED_FIX_LOOP_NODES,
    GateFixBoundary,
    GateFixLoop,
    names_review_gate_fix,
)
from devscene_flow_host.host.fix_plan_run import NO_REVIEW
from devscene_flow_host.host.gate_round import ProcessTableReader, read_process_table
from devscene_flow_host.host.gate_rounds import resolve_gate_round
from devscene_flow_host.host.gate_units import round_gates
from devscene_flow_host.host.gates_dispatch import GatesMemory
from devscene_flow_host.host.layer_reviews import LayerReviews
from devscene_flow_host.host.loop_answers import ReviewAnswers
from devscene_flow_host.host.loop_run import RERUN_WHOLE_NODES
from devscene_flow_host.host.open_fix import open_fix_callbacks
from devscene_flow_host.host.open_test_round_fix import clear_restored_test_round_fix
from devscene_flow_host.host.planning_entry import NOTHING_TO_RESUME
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.review_gate_fixes import start_round_fixes
from devscene_flow_host.host.review_gates_exits import act_on_review_gates_exit, park_users_files
from devscene_flow_host.host.run_control import (
    MAX_CONCURRENT_DISPATCHES,
    FileRunSignals,
    KillSwitchSignals,
)
from devscene_flow_host.host.run_exits import STILL_PARKED_LINE
from devscene_flow_host.host.run_gates import RUN_GATES_EXEMPT
from devscene_flow_host.host.run_gates_run import (
    GATES_ANSWER_LABEL,
    end_typed_call,
    gates_leave_out,
    gates_sessions,
    never_ends,
    path_cleaner,
    run_gates_walk,
)
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_gates import TerminalGates, prepare_gates
from devscene_flow_host.host.time_budget import EverySet, TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import USER_REVIEW_RUN_GATES_ENTRY
from devscene_flow_host.records.review_rounds import active_review_round
from devscene_flow_host.records.round_parks import (
    RUN_GATES_PARK_LINE,
    read_open_round_parks,
    read_round_pairs,
)
from devscene_flow_host.records.test_fix_plans import list_fix_plan_indices

NO_ROUND_NUMBER: Final = "the Run gates row of a round in a terminal needs the round's number"


async def run_review_gates_row(
    request: RowRequest,
    *,
    worked_in_this_drive: bool,
    fix_unfinished: bool = False,
    round_number: int | None = None,
    call_ends: Callable[[], bool] = never_ends,
    read_process_table: ProcessTableReader = read_process_table,
) -> RowOutcome:
    """`call_ends` turns true once a running gate round must be left to a later call."""
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    number: int | None
    if request.terminal is None:
        number = active_review_round(worktree, state_dir, branch)
        if number is None:
            raise RecordError(NO_REVIEW.format(branch=branch))
    elif round_number is None:
        raise ValueError(NO_ROUND_NUMBER)
    else:
        number = round_number
    walker = open_walker(worktree, branch, request.graph)
    call: TerminalGates | None = None
    if request.terminal is not None:
        call = await asyncio.to_thread(
            TerminalGates,
            request.terminal,
            walker,
            call_ends,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            scope=round_gates(number),
        )
    walk = _run_walk(
        request,
        walker,
        call,
        number,
        worked_in_this_drive=worked_in_this_drive,
        fix_unfinished=fix_unfinished,
        read_process_table=read_process_table,
    )
    return await walk if call is None else await end_typed_call(call, walk)


async def _run_walk(
    request: RowRequest,
    walker: Walker,
    call: TerminalGates | None,
    number: int,
    *,
    worked_in_this_drive: bool,
    fix_unfinished: bool,
    read_process_table: ProcessTableReader,
) -> RowOutcome:
    worktree, state_dir, branch = request.worktree, request.state_dir, request.branch
    graph = request.graph
    scope = round_gates(number)
    gate_key = scope.gate_key
    line = RUN_GATES_PARK_LINE.format(number=number)
    resuming = call is not None and call.resumes

    if not resuming:
        parks = await asyncio.to_thread(
            read_open_round_parks, worktree, state_dir, branch, graph.flow, line
        )
        if parks:
            nodes = dict.fromkeys(origin_node(graph, park.raised_by) for park in parks)
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=", ".join(nodes)))
            return RowOutcome("park")

    saved: Step | None
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None
    if resuming and not isinstance(saved, (Call, Dispatch)):
        raise ValueError(NOTHING_TO_RESUME.format(flow=graph.flow))
    pairs = await asyncio.to_thread(read_round_pairs, worktree, state_dir, branch, graph.flow, line)
    outcome: str | None = None
    continuing = resuming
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
        parked_node = saved.node
        if saved.node not in RERUN_WHOLE_NODES:
            outcome, continuing = saved.resume_outcome, True
    elif isinstance(saved, Call) and not resuming:
        starts_there = call is not None and saved.node == graph.start
        continuing = saved.node not in REVIEWED_FIX_LOOP_NODES and not starts_there
    elif isinstance(saved, Stop) and saved.node in REVIEWED_FIX_LOOP_NODES:
        parked_node = saved.node

    gate_round = await asyncio.to_thread(resolve_gate_round, worktree, state_dir, branch, gate_key)
    if not resuming and (
        gate_round.arm == FIX_ARM or saved_node in REVIEWED_FIX_LOOP_NODES or fix_unfinished
    ):
        if call is not None:
            push_script = push_script_path(request.main_repo)
            await publish_landed(push_script, worktree, request.narrate, request.observations)
        elif await start_round_fixes(
            parked_node=parked_node,
            fix_unfinished=fix_unfinished,
            worktree=worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            environ=request.environ,
            narrate=request.narrate,
            observations=request.observations,
        ):
            await asyncio.to_thread(clear_restored_test_round_fix, worktree, state_dir, branch)
            outcome, continuing = None, False
    if call is not None and not continuing:
        refusal = await asyncio.to_thread(
            prepare_gates,
            call.files,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            clean=path_cleaner(request),
            narrate=request.narrate,
            scope=scope,
        )
        if refusal is not None:
            await park_users_files(
                refusal,
                graph=graph,
                repo_root=worktree,
                main_repo=request.main_repo,
                home=request.environ.get("HOME"),
                state_dir=state_dir,
                branch=branch,
                review_round=number,
                narrate=request.narrate,
            )
            return RowOutcome("park")
        gate_round = await asyncio.to_thread(
            resolve_gate_round, worktree, state_dir, branch, gate_key
        )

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
    memory = GatesMemory() if call is None else call.memory
    answers = (
        ReviewAnswers(gate_round.pairs, GATES_ANSWER_LABEL)
        if call is None
        else call.answers(gate_round.pairs, GATES_ANSWER_LABEL)
    )
    indices = list_fix_plan_indices(worktree, state_dir, branch, gate_key)
    item_answers = FixItemAnswers(
        graph,
        scope.row(indices[-1].number if indices else gate_round.number),
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        names=names_review_gate_fix(number),
        round_line=line,
        nodes=REVIEWED_FIX_LOOP_NODES,
    )
    on_picked, on_committed = open_fix_callbacks(worktree, state_dir, branch)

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
        row=scope.row,
        reviews=reviews,
        on_picked=on_picked,
        on_committed=on_committed,
        leave_out=gates_leave_out(call),
    )
    if call is not None:
        fix_loop = call.fix_loop(fix_loop)

    def consumed() -> tuple[int, ...]:
        step = walker.current()
        waits_at = (step.node,) if isinstance(step, (Dispatch, Call)) else ()
        return tuple(sorted({*unread, *answers.consumed(), *item_answers.consumed(waits_at)}))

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
                gate_key=gate_key,
                row=scope.row,
            ),
            first_exempt=not worked_in_this_drive,
        ),
        request.main_repo,
    )
    exit_ = await run_gates_walk(
        request,
        walker,
        call,
        scope=scope,
        entry=USER_REVIEW_RUN_GATES_ENTRY,
        read_process_table=read_process_table,
        sessions=sessions,
        signals=signals,
        memory=memory,
        answers=answers,
        fix_loop=fix_loop,
        consumed=consumed,
        continuing=continuing,
        outcome=outcome,
    )
    used = consumed()
    kind = await act_on_review_gates_exit(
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
        typed=call is not None,
    )
    return RowOutcome(kind, used)
