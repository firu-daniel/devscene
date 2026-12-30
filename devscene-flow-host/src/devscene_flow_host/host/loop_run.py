"""`run_entry_loop`: one drive of a unit-loop row's walk, composed from the host's pieces and run
with GraphScene's `start_run` / `continue_run` to its `RunExit`, as `host/planning_run.py` →
`run_planning` composes the planning row's.

The rule: in `run_planning`'s order —
1. the kill switch present in the main checkout is `kind="kill_switch"`, and the worktree's
   `<stateDir>/STOP` present is `kind="stop_file"`, each before anything is written;
2. then the dispatch counter is reset and the walker opened (`host/walking.py` → `open_walker`);
   with `keeps_dispatch_count` the counter goes on from its file, created at 0 when absent;
3. then the drive start, `host/drive_start.py` → `prepare_drive`, over the main checkout's
   `push_script_path` and `restore_script_path`, `keep_walk` being `answered_function_park`; with
   `fix_items` set, one of the three starts below instead;
4. then `decide_loop_entry` is asked: `LoopDone` is `kind="done"`; `LoopStillParked` is
   `kind="parked"` with the node as `pending_nodes`; `StartLoop` runs `start_run` from its
   `entry` node and `ContinueLoop` runs `continue_run` with its outcome, each with
   `FAILURE_OUTCOME` and `UNDELIVERED_LIMIT`, under `planning_limits()`;
5. a `StartLoop(GENERATE_NODE)` or `StartLoop(ANSWER_NODE)` on a row with a `generator` first
   runs `host/stale_review.py` → `clear_stale_review` with the drive's narrator, before
   `start_run`, whatever the row: it returns the index and its findings folder to their committed
   state, so nothing a killed drive left is read as this drive's review. The pending answer an
   answer entry carries lives under `<stateDir>/clarifications/<branch>/`, which
   `clear_stale_review` never touches. A `ContinueLoop`, or a `StartLoop` at `pick` or
   `meta_flip`, changes nothing.
The executor is `ClaudeExecutor`, its prompts from a `LoopPromptBuilder` given the graph and the
plugin directory, its environment
`session_env(request.environ, venv=request.venv)`, wrapped in an `EntryLoopExecutor` sharing the
builder's `FindingsMemory`, one `UnitNotes` and `NodeSessions.return_document`. `NodeSessions` is
the stream, usage, launch and call sink, closed once the run returns or raises. The function host
is `EntryLoopFunctions` over the main checkout's commit wrapper and push script, sharing that
`UnitNotes`. The signals carry a `TimeBudget` over `read_deadline(request.environ)` and a
`UnitBoundary`, so the first unit of a drive always runs, unless `FixItems.planned_in_this_drive`:
then the first fix too runs only when it fits. A `Halt` exit carries the pending nodes of
`walker.current()`; a `Halt("pause")` the budget raised carries `signals.time_stop` as
`time_stop`, any other exit `None`.
The builder's `notes` is `UnitAnswers.notes_for` (`host/loop_answers.py`), over
`read_answered_pairs`, built once after `decide_loop_entry` answers `StartLoop` or `ContinueLoop`.
On a row with a `generator`, one `ReviewMemory` is both the builder's and the executor's
`review`, and the `run` outcome's `review_questions` is its `questions()`, whatever the exit.
On a generator with a `questions_origin`, a `ReviewAnswers` over `records/review_park.py` →
`pending_review_answers` for the rendered index, labelled `generator.label`, is built beside
`UnitAnswers`, and its `deliver` is the builder's `answer_pairs`.
`EntryLoopFunctions`' `on_committed` calls `UnitAnswers.unit_committed`, then
`ReviewAnswers.review_committed` when there is one, so the `run` outcome's `consumed` is the pairs
of every unit that committed in this drive, then the review pairs a landed review commit consumed,
without duplicates, whatever the exit. Every other kind's `consumed` and `review_questions` are
`()`.

With `LoopRequest.fix_items` set, the row is a user-review round's fixes, those of its fix plan or
those of one of its failed rounds of interactive tests, which only a run typed in a terminal makes:
- An untracked file may be a person's, so the run copy is restored only after an interrupted fix.
  The three starts are:
  - an `answered_park` at any node but `limit` and `advance`: `publish_landed` alone, every file
    left as it is, since the call runs again over them;
  - otherwise, with `unfinished` or an `answered_park` at `limit` or `advance`: `prepare_drive`
    with `keep_walk=False`, then `host/fix_item_entry.py` → `restore_fix_files`, narrated when it
    changed a file. In a GitHub job, where `HARNESS_JOB_MODE` is `1`, it passes
    `job_checkout=True`, since the checkout to restore there is the main one;
  - otherwise `publish_landed` alone.
  A start that only publishes calls `Observations.note_restore(None)`.
  These three starts are `start_fix_drive`'s, the one home of a fix drive's start for this row
  and for the user-review Run gates row (`host/review_gate_fixes.py`); it answers `True` when it
  restored and `False` when it only published.
- A `ContinueLoop` for a park at `limit` or `advance` runs `StartLoop(PICK_NODE)` instead, which
  discards the saved walk: an earlier layer's edits were only in the working tree, so resuming
  there could commit the fix without them. A park at `commit` is continued: over an emptied tree
  the commit answers `no_work`, which leads back to `pick`.
- One `FixItemAnswers` takes the place of `UnitAnswers`, its `names` being `FixItems.names`, and one
  `LayerReviews`, its `cap` the graph's `iteration` cap, goes to the builder, the executor and, as
  `review_limit`, the functions.
- `on_picked` and `on_committed` also run `host/open_fix.py` → `open_fix_callbacks`' pair.
- The `run` outcome's `consumed` is `FixItemAnswers.consumed` of its `pending_nodes`, and its
  `failed_review` is `LayerReviews.last_failed`, `None` for every other row and kind.

With `LoopRequest.terminal` set, in a run typed in a terminal whose session starts the agents, these
differ, for a row with a `generator`, for one without and for a round's fixes.
- One `TerminalLoop` (`host/terminal_loop.py`) is built first, before anything moves the walk. It
  takes `own_unit`, which no call without `terminal` reads.
- Where step 5 runs `clear_stale_review`, which would discard the user's edits,
  `TerminalLoop.prepare_review` runs instead. What it refuses is `kind="users_files"` with the text
  as `refusal`: no walk moved, no agent is out and no answer is used.
- `ReviewMemory` and `ReviewAnswers` are `TerminalLoop.review` and `.review_answers`, restored in a
  call that resumes the row.
- The executor's `heartbeat` is `TerminalLoop.say_heartbeat`; its other lines go to `narrate`.
- A drive that `resumes` the flow takes `resumed_loop_entry`, with no kill switch, STOP, counter
  reset or publish before it. Any other runs `publish_landed` alone, never `prepare_drive`, whose
  restore would remove the user's files, and then `decide_loop_entry`.
- On a row with no `generator` and no `ledger_entry`, `LoopDone` over an index that is not as `HEAD`
  holds it is `StartLoop(PICK_NODE)` instead, so that `pick` asks about the user's change.
- `TerminalSessions` and `TerminalExecutor` take the places of `NodeSessions` and `ClaudeExecutor`,
  and `terminal.wrap` goes outside `EntryLoopExecutor`. Limits, signals and counter pass through the
  drive. `KillSwitchSignals` wraps the file signals, and a stop with the kill switch present is
  `kind="kill_switch"`.
- `GuardedLoopFunctions` stands before `EntryLoopFunctions`.
- With `fix_items` too, its `names` is `TerminalLoop`'s, its `round_number` is `TerminalLoop`'s
  `fix_round`, and `None` there is a `ValueError`. `FixItems.unfinished` is not read:
  `publish_landed` alone is the start, since `start_fix_drive`'s restore would remove the user's
  files, and `GuardedLoopFunctions` puts an interrupted fix back at `pick`. The
  `StartLoop(PICK_NODE)` in place of a `ContinueLoop` at `limit` or `advance` holds here too.
  `TerminalLoop.fix_answers` gives the `FixItemAnswers`;
  `LayerReviews`, the open-fix callbacks and `failed_review` are as above.
- `AgentsNeeded` passes after `TerminalLoop.hold`; every other end, an exception included, is
  `TerminalLoop.end`. `consumed` is `TerminalLoop.consumed`, the review pairs a landed commit used
  among them, which goes to `TerminalDrive.note_consumed` where `AgentsNeeded` or another exception
  ends the call.

Deliberately not covered:
- Acting on the exit, the review-question park from `review_questions` and the question a
  `users_files` refusal becomes included: `act_on_loop_exit`.
- Running the row inside a drive: `host/engine_run.py`'s row adapter.
- Whether an earlier drive left a fix unfinished: the caller's, in `FixItems.unfinished`.
- Archiving the consumed pairs: the watcher's, from the command's `consumed:` line.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypeAlias

from graphscene import (
    Call,
    Dispatch,
    DispatchCounter,
    DispatchSet,
    Executor,
    FlowGraph,
    FunctionHost,
    Halt,
    RunExit,
    RunSignals,
    Wait,
    Walker,
    continue_run,
    start_run,
)

from devscene_flow_host.host.agent_flags import agent_args, session_args, session_env
from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.drive_start import (
    prepare_drive,
    publish_landed,
    restore_script_path,
)
from devscene_flow_host.host.entry_loop import (
    ANSWER_NODE,
    GENERATE_NODE,
    ITERATION_COUNTER,
    LIMIT_NODE,
    PICK_NODE,
    EntryLoopFunctions,
    LoopRow,
    UnitBoundary,
    UnitNotes,
    loop_path,
)
from devscene_flow_host.host.fix_item_answers import FixItemAnswers
from devscene_flow_host.host.fix_item_entry import restore_fix_files
from devscene_flow_host.host.fix_item_row import names_fix
from devscene_flow_host.host.fix_loop import ADVANCE_NODE
from devscene_flow_host.host.layer_reviews import FailedReview, LayerReviews
from devscene_flow_host.host.loop_answers import ReviewAnswers, UnitAnswers
from devscene_flow_host.host.loop_entry import (
    ContinueLoop,
    LoopDone,
    LoopEntry,
    LoopStillParked,
    StartLoop,
    decide_loop_entry,
    resumed_loop_entry,
)
from devscene_flow_host.host.loop_prompts import (
    EntryLoopExecutor,
    FindingsMemory,
    LoopPromptBuilder,
    ReviewMemory,
)
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_fix import open_fix_callbacks
from devscene_flow_host.host.planning_entry import answered_function_park, answered_park
from devscene_flow_host.host.planning_run import graph_contracts
from devscene_flow_host.host.push_points import push_script_path
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    KillSwitchSignals,
    in_job,
    kill_switch_present,
    planning_limits,
)
from devscene_flow_host.host.stale_review import clear_stale_review
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
)
from devscene_flow_host.host.terminal_loop import GuardedLoopFunctions, TerminalLoop
from devscene_flow_host.host.time_budget import TimeBudget, read_deadline
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.git_tracked import is_as_committed
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.review_park import ReviewParkPair, pending_review_answers

LoopKind: TypeAlias = Literal["done", "kill_switch", "stop_file", "parked", "users_files", "run"]

RESTORED_FIX_FILES: Final = "restored {count} file(s) an interrupted fix left under {state_dir}"
NO_ROUND_NUMBER: Final = "row {row}: fix items in a terminal need their round's number"
RERUN_WHOLE_NODES: Final = frozenset({LIMIT_NODE, ADVANCE_NODE})


@dataclass(frozen=True)
class FixItems:
    """`unfinished` is whether an earlier drive started a fix that has not landed;
    `planned_in_this_drive` is whether this drive ran the round's fix planning; `round_number` is
    the user-review round's, required in a run typed in a terminal; `names` is whether the unit an
    answered question names is a fix of the row's kind, of any round."""

    unfinished: bool
    planned_in_this_drive: bool = False
    round_number: int | None = None
    names: Callable[[str], bool] = names_fix


@dataclass(frozen=True)
class LoopRequest:
    """`PlanningRequest`'s fields plus the row: `command` is the agent CLI's argv prefix; `venv`
    is the flow host's environment directory, or `None`. `terminal` is set only in a run typed in a
    terminal, whose session starts the agents. `own_unit` answers whether a unit an earlier call
    recorded is one of this row's, `None` for `TerminalLoop`'s own test. `keeps_dispatch_count` is
    whether the count of started agents goes on from the rows before."""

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
    run_reports: RunReportsTarget | None = None
    fix_items: FixItems | None = None
    terminal: TerminalDrive | None = None
    own_unit: Callable[[str], bool] | None = None
    keeps_dispatch_count: bool = False

    def __post_init__(self) -> None:
        fix_items = self.fix_items
        if self.terminal is not None and fix_items is not None and fix_items.round_number is None:
            raise ValueError(NO_ROUND_NUMBER.format(row=self.row.row))


@dataclass(frozen=True)
class LoopOutcome:
    """`refusal` is the one-line text of a `users_files` outcome, `None` on any other."""

    kind: LoopKind
    exit: RunExit | None = None
    sessions: NodeSessions | None = None
    pending_nodes: tuple[str, ...] = ()
    time_stop: str | None = None
    consumed: tuple[int, ...] = ()
    review_questions: tuple[str, ...] = ()
    failed_review: FailedReview | None = None
    refusal: str | None = None


async def run_entry_loop(request: LoopRequest) -> LoopOutcome:
    terminal = request.terminal
    if terminal is None:
        return await _run_walk(request, None)
    worktree = request.worktree
    fix_items = request.fix_items
    call = await asyncio.to_thread(
        TerminalLoop,
        terminal,
        open_walker(worktree, request.branch, request.graph),
        request.row,
        repo_root=worktree,
        state_dir=read_config(worktree).state_dir,
        branch=request.branch,
        fix_round=None if fix_items is None else fix_items.round_number,
        names=names_fix if fix_items is None else fix_items.names,
        own_unit=request.own_unit,
    )
    try:
        outcome = await _run_walk(request, call)
    except AgentsNeeded:
        terminal.note_consumed(call.consumed())
        await asyncio.to_thread(call.hold)
        raise
    except Exception:
        terminal.note_consumed(call.consumed())
        await asyncio.to_thread(call.end)
        raise
    await asyncio.to_thread(call.end)
    return outcome


async def _run_walk(request: LoopRequest, call: TerminalLoop | None) -> LoopOutcome:
    resuming = call is not None and call.resumes
    if not resuming and kill_switch_present(request.main_repo):
        return LoopOutcome("kill_switch")
    worktree = request.worktree
    branch = request.branch
    row = request.row
    state_dir = read_config(worktree).state_dir
    file_signals = FileRunSignals(
        worktree,
        state_dir,
        budget=TimeBudget(read_deadline(request.environ)),
        boundary=UnitBoundary(row, repo_root=worktree, state_dir=state_dir, branch=branch),
        first_exempt=request.fix_items is None or not request.fix_items.planned_in_this_drive,
    )
    if not resuming and file_signals.stop_requested():
        return LoopOutcome("stop_file")

    file_counter = FileDispatchCounter(worktree, state_dir)
    if request.keeps_dispatch_count:
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            file_counter.reset()
    elif not resuming:
        file_counter.reset()
    graph = request.graph
    walker = open_walker(worktree, branch, graph) if call is None else call.walker
    push_script = push_script_path(request.main_repo)
    rerun_whole = False
    if call is not None:
        if not resuming:
            if request.fix_items is not None:
                rerun_whole = _answered_park_node(request, walker, state_dir) in RERUN_WHOLE_NODES
            await publish_landed(push_script, worktree, request.narrate, request.observations)
    elif request.fix_items is None:
        await prepare_drive(
            push_script=push_script,
            restore_script=restore_script_path(request.main_repo),
            worktree=worktree,
            keep_walk=answered_function_park(walker, worktree, state_dir, branch),
            narrate=request.narrate,
            observations=request.observations,
        )
    else:
        rerun_whole = await _start_fix_items(request, request.fix_items, walker, state_dir)
    entry: LoopEntry = (
        resumed_loop_entry(walker)
        if resuming
        else decide_loop_entry(walker, worktree, state_dir, branch, row)
    )
    if rerun_whole and isinstance(entry, ContinueLoop):
        entry = StartLoop(PICK_NODE)
    if (
        call is not None
        and isinstance(entry, LoopDone)
        and row.generator is None
        and row.ledger_entry is None
        and not await asyncio.to_thread(
            is_as_committed,
            worktree,
            loop_path(row.index, state_dir=state_dir, branch=branch),
        )
    ):
        # `pick` asks about the user's change in the index.
        entry = StartLoop(PICK_NODE)
    if isinstance(entry, LoopDone):
        return LoopOutcome("done")
    if isinstance(entry, LoopStillParked):
        return LoopOutcome("parked", pending_nodes=(entry.node,))

    generator = row.generator
    if (
        generator is not None
        and isinstance(entry, StartLoop)
        and entry.entry in (GENERATE_NODE, ANSWER_NODE)
    ):
        if call is None:
            clear_stale_review(
                row, repo_root=worktree, state_dir=state_dir, branch=branch, narrate=request.narrate
            )
        else:
            refusal = await asyncio.to_thread(
                call.prepare_review, clean=_path_cleaner(request), narrate=request.narrate
            )
            if refusal is not None:
                return LoopOutcome("users_files", refusal=refusal)
    plugin_dir = request.plugin_dir
    findings = FindingsMemory()
    notes = UnitNotes() if call is None else call.notes
    answers: UnitAnswers | FixItemAnswers
    reviews: LayerReviews | None = None
    if request.fix_items is None:
        pairs = read_answered_pairs(worktree, state_dir, branch)
        answers = (
            UnitAnswers(pairs, graph, row.row, repo_root=worktree)
            if call is None
            else call.answers(pairs)
        )
    else:
        answers = (
            FixItemAnswers(
                graph,
                row,
                repo_root=worktree,
                state_dir=state_dir,
                branch=branch,
                names=request.fix_items.names,
            )
            if call is None
            else call.fix_answers()
        )
        reviews = LayerReviews(
            row,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            cap=graph.counters[ITERATION_COUNTER].cap,
            answered_after=answers.answered_after,
        )
    record_pick, record_commit = open_fix_callbacks(worktree, state_dir, branch)
    review = ReviewMemory() if generator is not None else None
    review_answers: ReviewAnswers | None = None
    if call is not None:
        review, review_answers = call.review, call.review_answers
    elif generator is not None and generator.questions_origin is not None:
        index = loop_path(row.index, state_dir=state_dir, branch=branch)
        review_answers = ReviewAnswers(
            pending_review_answers(worktree, state_dir, branch, index), generator.label
        )
    answer_pairs: Callable[[], Sequence[ReviewParkPair]] = (
        _no_pairs if review_answers is None else review_answers.deliver
    )

    def on_picked(label: str) -> None:
        if request.fix_items is not None:
            record_pick(label)

    def on_committed(label: str) -> None:
        answers.unit_committed(label)
        if review_answers is not None:
            review_answers.review_committed(label)
        if request.fix_items is not None:
            record_commit(label)

    builder = LoopPromptBuilder(
        row,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        findings=findings,
        notes=answers.notes_for,
        graph=graph,
        plugin_dir=plugin_dir,
        review=review,
        answer_pairs=answer_pairs,
        reviews=reviews,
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
        )
        agents = TerminalExecutor(
            contracts=contracts,
            prompt_builder=call.screened(builder),
            usage_sink=call.taking(sessions),
            cwd=worktree,
            drive=call.drive,
            heartbeat=call.heartbeat,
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
    entry_executor = EntryLoopExecutor(
        agents,
        row=row,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        notes=notes,
        findings=findings,
        documents=sessions.return_document,
        narrate=request.narrate,
        review=review,
        reviews=reviews,
        heartbeat=None if call is None else call.say_heartbeat,
    )
    entry_functions = EntryLoopFunctions(
        row,
        repo_root=worktree,
        state_dir=state_dir,
        branch=branch,
        commit_wrapper=commit_wrapper_path(request.main_repo),
        push_script=push_script,
        observations=request.observations,
        narrate=request.narrate,
        notes=notes,
        on_committed=on_committed,
        on_picked=on_picked,
        review_limit=None if reviews is None else reviews.spent,
        leave_out=_nothing_left_out if call is None else call.files.leave_out_file,
        picked=None if call is None else call.picked,
    )
    executor: Executor = entry_executor
    functions: FunctionHost = entry_functions
    if call is not None:
        entry_executor = call.restored(entry_executor)
        call.remember(entry_functions, entry_executor)
        executor = call.drive.wrap(entry_executor)
        functions = GuardedLoopFunctions(
            entry_functions,
            call.files,
            notes,
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            index=loop_path(row.index, state_dir=state_dir, branch=branch),
            clean=_path_cleaner(request),
            narrate=request.narrate,
            row=row,
        )
        call.walk_moves()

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

    pending: tuple[str, ...] = ()
    time_stop: str | None = None
    if isinstance(exit_, Halt):
        pending = await pending_nodes(walker)
        if exit_.reason == "pause" and file_signals.halted_by == "budget":
            time_stop = file_signals.time_stop
    kind: LoopKind = "run"
    if call is not None:
        consumed = call.consumed()
        stopped = isinstance(exit_, Halt) and exit_.reason == "stop"
        if stopped and kill_switch_present(request.main_repo):
            kind = "kill_switch"
    elif isinstance(answers, FixItemAnswers):
        consumed = answers.consumed(pending)
    else:
        review_consumed = review_answers.consumed() if review_answers is not None else ()
        consumed = tuple(dict.fromkeys((*answers.consumed(), *review_consumed)))
    return LoopOutcome(
        kind,
        exit=exit_,
        sessions=sessions,
        pending_nodes=pending,
        time_stop=time_stop,
        consumed=consumed,
        review_questions=review.questions() if review is not None else (),
        failed_review=None if reviews is None else reviews.last_failed,
    )


async def _start_fix_items(
    request: LoopRequest, fix_items: FixItems, walker: Walker, state_dir: str
) -> bool:
    """`True` when the saved walk is an answered park whose fix must run again whole."""
    parked_node = _answered_park_node(request, walker, state_dir)
    await start_fix_drive(
        parked_node=parked_node,
        unfinished=fix_items.unfinished,
        worktree=request.worktree,
        main_repo=request.main_repo,
        state_dir=state_dir,
        branch=request.branch,
        environ=request.environ,
        narrate=request.narrate,
        observations=request.observations,
    )
    return parked_node in RERUN_WHOLE_NODES


def _answered_park_node(request: LoopRequest, walker: Walker, state_dir: str) -> str | None:
    parked = answered_park(walker, request.worktree, state_dir, request.branch)
    return None if parked is None else parked.node


async def start_fix_drive(
    *,
    parked_node: str | None,
    unfinished: bool,
    worktree: Path,
    main_repo: Path,
    state_dir: str,
    branch: str,
    environ: Mapping[str, str],
    narrate: Callable[[str], None],
    observations: Observations,
) -> bool:
    """`parked_node` is the answered park's node, `None` when there is none."""
    push_script = push_script_path(main_repo)
    rerun_whole = parked_node in RERUN_WHOLE_NODES
    if rerun_whole or (parked_node is None and unfinished):
        await prepare_drive(
            push_script=push_script,
            restore_script=restore_script_path(main_repo),
            worktree=worktree,
            keep_walk=False,
            narrate=narrate,
            observations=observations,
            job_checkout=in_job(environ),
        )
        restored = await asyncio.to_thread(restore_fix_files, worktree, state_dir, branch)
        if restored:
            narrate(RESTORED_FIX_FILES.format(count=len(restored), state_dir=state_dir))
        return True
    await publish_landed(push_script, worktree, narrate, observations)
    observations.note_restore(None)
    return False


def _path_cleaner(request: LoopRequest) -> Callable[[str], str]:
    return machine_path_cleaner(
        worktree=str(request.worktree),
        main_repo=str(request.main_repo),
        home=request.environ.get("HOME"),
    )


def _nothing_left_out() -> str | None:
    return None


def _no_pairs() -> tuple[ReviewParkPair, ...]:
    return ()


async def pending_nodes(walker: Walker) -> tuple[str, ...]:
    step = await asyncio.to_thread(walker.current)
    if isinstance(step, Dispatch | Call):
        return (step.node,)
    if isinstance(step, DispatchSet):
        return tuple(dispatch.node for dispatch in step.dispatches)
    if isinstance(step, Wait):
        return step.pending
    return ()
