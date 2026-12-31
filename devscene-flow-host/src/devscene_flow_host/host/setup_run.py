"""`run_setup`: one drive of a setup row's walk, run with GraphScene's `start_run` /
`continue_run` to its `RunExit`, and acted on.

The rule:
- With a `terminal` that `resumes` the graph's flow, a saved `Dispatch` or `DispatchSet` is
  continued with `outcome=None`, whatever `restart` is. `ScreenState` is rebuilt from the drive's
  `row_state()` first; a state that does not decode is a `ValueError` naming the flow.
- With `restart` set, the round's ledger is not written yet, so a saved walk belongs to an earlier
  start: a saved `Interrupt` is `park`, as a screen park below is, while any top-level question is
  open, and anything else is `start_run` from the graph's start. A docs catalog run sets it on
  every launch: it writes no ledger and keeps no walk between launches.
- With `restart` unset, the entry, from the row's saved walk, a walk the store cannot read (its
  `ValueError`) counting as none, decided in this order:
  - a saved `Interrupt` whose binding is `SCREEN_PARK_BINDING` is `park` while any top-level
    question is open (`read_open_questions`), narrating `run_exits.STILL_PARKED_LINE`, running
    nothing and writing nothing (`harness-runs/lessons.md` → "A park is left only by its
    answer"); with none open it is continued with its `resume_outcome`;
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, with an answered
    pair whose `host/call_failures.py` → `setup_origin` is `(graph.flow, node)`, is continued with
    its `resume_outcome`, which re-runs the check; on the `user_review` engine, at a node of
    `AFTER_SCREEN_NODES`, it is `start_run` from the graph's start instead, so that the answer and
    any edit made meanwhile are screened;
  - such an `Interrupt` with no answered pair naming it is `park`, narrated as above. On the
    `user_review` engine it is `park` only while any top-level question is open; with none open it
    is `start_run` from the graph's start: the question was answered, and a launch that could not
    use the driver archived the pair, so no later launch would see it. Starting again is safe
    because every node checks before it acts;
  - a saved `Call` is continued with `outcome=None`; at a node of `AFTER_SCREEN_NODES` it is
    `start_run` from the graph's start on every engine, for the same reason: a held push of
    `commit_rescreened` stops the walk there until its question is answered;
  - anything else, no walk, a saved `Dispatch` and a saved `End` included, is `start_run` from the
    graph's start: a setup row runs on every launch, and the screen's in-memory target is always
    set before a dispatch.
- `interrupted_paths` reaches `SetupFunctions` as given, for `check_tree` to leave out, and
  `fixing_round` as given, for `write_ledger` to keep that round's ledger.
- With a `terminal` on the `user_review` engine, `check_tree` asks `Observations.users_edit`, so
  the user's own edit of the improvement observations parks as one of any other tracked file does.
  Every other run leaves that file out.
- The run: `FileRunSignals` in `HeldPushSignals`, whose `HeldPushLatch` `SetupFunctions` shares, a
  `FileDispatchCounter` never reset, but created at `0` when its file is absent, since on a new run
  copy nothing creates it before `run_planning`'s reset (the screen's dispatches are bounded by the
  files to screen), `planning_limits()`,
  `call_failures.FAILURE_OUTCOME`, one `ScreenState` shared by `SetupFunctions` and
  `ScreenPromptBuilder`, and a `NodeSessions` as `sink`, `stream_sink` and `call_sink`, wrapped
  in `ScreenReplySink` as the usage sink, closed in a `finally`. The executor is
  `ClaudeExecutor` composed as `run_planning` composes its own: `planning_run.graph_contracts`,
  `host/agent_flags.py`'s session args, agent args and session environment, and
  `NODE_INACTIVITY_LIMIT_SECONDS`. It is built on every drive, so the reviewer's contract and
  prompt block are read even when nothing is screened.
- With a `terminal`, `TerminalSessions` takes the place of `NodeSessions` and `TerminalExecutor`
  that of `ClaudeExecutor`, with the same prompt builder and usage sink, and the executor, limits,
  signals and counter pass through the `TerminalDrive`'s wrappers. When `AgentsNeeded` passes, the
  row calls `hold` with its `ScreenState` and no checklist digest, and the exception goes on.
- With a `terminal`, a file that changed while its reviewer was out is screened again: the script
  hashes it at `verdict`, so the answer would otherwise pass text no reviewer read. The target is
  forgotten before `screen_verdict`, which then answers `absent`.
- `screened_checklist` is set only with a `terminal`, when the row passes: a SHA-256 the screen
  passed for the branch's docs checklist, and that of the file on disk when it is one of them. An
  edit the screen did not see therefore never matches it.
- Acting on the exit:
  - `Halt("pause")` with the latch held is `HeldPushError`, raised before any pause file is written;
  - `End` is `passed`, narrating `SETUP_PASSED_NARRATION`;
  - an `Interrupt` bound `SCREEN_PARK_BINDING` at a function node is `park`: the screen script
    wrote the park, so nothing is written and `run_exits.PARKED_LINE` is narrated;
  - an `Interrupt` bound `SCREEN_PARK_BINDING` at a dispatch node is `park`, the screen's
    fail-closed halt, since a file whose reviewer failed was not screened: with an open question
    whose `raised_by` starts with `screen_calls.SCREEN_ORIGIN`, `ALREADY_PARKED_NARRATION` is
    narrated and nothing written; otherwise one park is written through `run_records.write_park`,
    raised by `SCREEN_ORIGIN`, `SCREEN_HALT_TITLE` / `SCREEN_HALT_BODY` quoting the node's
    `launch_result` reason, else `call_failures.NOT_CAPTURED`; then `PARKED_LINE`;
  - an `Interrupt` bound `ASK_BINDING` at function node `N` is `park`. A park is checked before it
    is written: when an open question is raised by `<flow> <N>` followed by
    `run_records.RAISED_BY_SUFFIX`, `ALREADY_PARKED_NARRATION` is narrated and nothing written.
    Otherwise one park is written through `run_records.write_park`, raised by `<flow> <N>`, its
    text picked by the node's function and `launch_result`: `MISSING_PROMPT_TITLE` /
    `MISSING_PROMPT_BODY` for `check_task_prompt`'s `Completed(MISSING_OUTCOME, path)`,
    `MISSING_REVIEW_TITLE` / `MISSING_REVIEW_TEMPLATE` for `check_review_file`'s,
    `MODIFIED_TREE_TITLE` / `MODIFIED_TREE_TEMPLATE` for `check_tree`'s
    `Completed(MODIFIED_OUTCOME, paths)`, listing at most `MODIFIED_PATHS_SHOWN` paths and then how
    many more, else `call_failures.function_failure_park`'s title and body; then `PARKED_LINE`. A
    template is a `setup_templates/` file beside this module, read through `importlib.resources`
    less its one trailing newline, its `<…>` tokens replaced in one pass;
  - `Halt("stop")` is `run_exits.act_on_exit` over `PlanningOutcome("stop_file")`, with the
    engine's row of `REENTRY_COMMANDS`, and is `stop`;
  - `Halt("pause")` and `Halt("undelivered")` write `run_records.write_pause` with phase
    `SETUP_PAUSE_PHASE` and next step `call <N>`, `<N>` being `host/row_walk.py` → `pending_node`,
    narrate `run_exits.PAUSED_LINE`, and are `pause` and `undelivered`;
  - a `Stop` at the node running `check_docs_checklist` is a `RecordError` worded `NO_CHECKLIST`,
    its path the node's `launch_result` detail, with no question written;
  - every other exit is a `ValueError` worded `UNBOUND_EXIT`: no setup graph binds one.
- `consumed` is the indices, ascending, of every answered pair whose `setup_origin` names the
  graph's flow, whenever a walk ran. With a `terminal` it also holds every answered pair whose
  origin starts with `screen_calls.SCREEN_ORIGIN`: the screen has run again, so such an answer has
  nothing left to do. Without one it leaves them out, since the run driver prints `consumed`.
- `SetupFunctions` skips the interactive tests only without a `terminal`.

Deliberately not covered:
- Pins: the engine's, after setup. The ledger is the setup graph's own `write_ledger` node's.
- The screen functions' own outcomes: `host/setup_functions.py` and `host/screen_functions.py`.
- That the watcher launches no drive while a top-level question is unanswered: the watcher's.
"""

import asyncio
import functools
import re
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib.resources import files
from pathlib import Path
from typing import Final, Literal, TypeAlias

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchCounter,
    DispatchNode,
    DispatchSet,
    End,
    Executor,
    Failed,
    FlowGraph,
    FunctionHost,
    FunctionNode,
    Halt,
    Interrupt,
    NodeResult,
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
    NOT_CAPTURED,
    function_failure_park,
    setup_origin,
)
from devscene_flow_host.host.claude_executor import NODE_INACTIVITY_LIMIT_SECONDS, ClaudeExecutor
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.docs_progress import document_digest
from devscene_flow_host.host.node_sessions import NodeSessions, RunReportsTarget
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome, graph_contracts
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.row_walk import (
    HeldPushSignals,
    pending_node,
    raise_after_held_push,
)
from devscene_flow_host.host.run_control import (
    DISPATCH_COUNTER_FILE,
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    planning_limits,
)
from devscene_flow_host.host.run_exits import (
    PARKED_LINE,
    PAUSED_LINE,
    REENTRY_COMMANDS,
    STILL_PARKED_LINE,
    act_on_exit,
)
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park, write_pause
from devscene_flow_host.host.screen_calls import SCREEN_ORIGIN
from devscene_flow_host.host.screen_dispatch import ScreenPromptBuilder, ScreenReplySink
from devscene_flow_host.host.screen_functions import SCREEN_VERDICT, ScreenState, ScreenTarget
from devscene_flow_host.host.setup_functions import (
    CHECK_DOCS_CHECKLIST,
    CHECK_REVIEW_FILE,
    CHECK_TASK_PROMPT,
    CHECK_TREE,
    MISSING_OUTCOME,
    MODIFIED_OUTCOME,
    SetupFunctions,
)
from devscene_flow_host.host.terminal_drive import (
    AgentsNeeded,
    TerminalDrive,
    TerminalExecutor,
    TerminalSessions,
)
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    read_answered_pairs,
    read_open_questions,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import USER_REVIEW_ENGINE
from devscene_flow_host.records.mcp_servers import read_mcp_servers
from devscene_flow_host.records.plugin_contracts import read_plugin_name
from devscene_flow_host.records.text import encodable_line

ASK_BINDING: Final = "<ask>"
SCREEN_PARK_BINDING: Final = "<screen_park>"
# The setup graphs' nodes after the screen's last `plan` call.
AFTER_SCREEN_NODES: Final = frozenset({"mark_screened", "commit_marked", "check_tree"})
SETUP_PASSED_NARRATION: Final = "setup: passed"
ALREADY_PARKED_NARRATION: Final = (
    "setup: the park raised by {node} is still unanswered; not written again"
)
SETUP_PAUSE_PHASE: Final = "setup"
SETUP_PAUSE_NEXT_STEP: Final = "call {node}"
UNBOUND_EXIT: Final = "the setup walk of '{flow}' ended in {exit}, which its graph binds none of"
NO_CHECKLIST: Final = "no docs checklist at {path}"
MISSING_PROMPT_TITLE: Final = "The task prompt is missing"
MISSING_PROMPT_BODY: Final = (
    "This run has no task prompt at `{path}`, so nothing can be planned.\n"
    "\n"
    "Supply it by the route this run was launched by:\n"
    "\n"
    "- **A local run.** The run's working copy is the one holding this question. Write the "
    "prompt there at `{path}` and commit it to `{branch}`, then answer. Commit it yourself: "
    "nothing else commits a new prompt, and a commit in the run's working copy reaches `{branch}` "
    "in the main checkout at the run's next commit or push. Do not drop it into the watcher's "
    "inbox: the watcher refuses a drop for a branch whose run is parked.\n"
    "- **A GitHub job.** The job checks out the branch, so the prompt reaches it only as a "
    "commit: commit it to `{branch}` at `{path}` and push.\n"
    "\n"
    "## Q1 — Has the task prompt been supplied?\n"
    "\n"
    "Answering re-runs the check; a prompt still missing parks again.\n"
)
SETUP_TEMPLATE_DIRECTORY: Final = "setup_templates"
MISSING_REVIEW_TITLE: Final = "The user review is missing"
MISSING_REVIEW_TEMPLATE: Final = "missing_review.md"
MODIFIED_TREE_TITLE: Final = "The working copy has modified files"
MODIFIED_TREE_TEMPLATE: Final = "modified_tree.md"
MODIFIED_PATHS_SHOWN: Final = 20
MORE_PATHS: Final = "\nand {count} more.\n"
SCREEN_HALT_TITLE: Final = "The prompt-injection screen halted"
SCREEN_HALT_BODY: Final = (
    "## Q1 — The screen's reviewer dispatch failed at `{node}`\n"
    "\n"
    "The `{agent}` dispatch at `{node}` failed, so the file it was screening was not screened "
    "and the run halted fail-closed:\n"
    "\n"
    "```text\n{reason}\n```\n"
    "\n"
    "The likeliest fix: fix the cause above, then answer; the next launch re-runs the screen "
    "from its plan. Or run attended, through the supervised `/devscene:branch-*` commands.\n"
)

SetupKind: TypeAlias = Literal["passed", "park", "pause", "undelivered", "stop"]


@dataclass(frozen=True)
class SetupRequest:
    """`EngineRequest`'s fields a setup row needs, with its own `graph` and `narrate`; `restart`
    is set while the round's ledger is not written yet, and on every launch of a docs catalog run,
    which keeps no walk between launches; `interrupted_paths` is what an interrupted drive of the
    round may have left modified; `terminal` is set only in a run typed in a terminal, whose session
    starts the agents; `fixing_round` is the user-review round whose fixes have begun, set to keep
    its ledger while a newer review file is on disk."""

    branch: str
    worktree: Path
    main_repo: Path
    state_dir: str
    graph: FlowGraph
    log_path: Path
    formatter: str
    observations: Observations
    narrate: Callable[[str], None]
    plugin_dir: Path
    command: tuple[str, ...]
    shared_args: tuple[str, ...]
    environ: Mapping[str, str]
    venv: Path | None
    scratch: Path
    plugin_dir_added: bool
    engine: str
    graph_files: tuple[tuple[str, Path], ...]
    remote_skipped: tuple[str, ...] = ()
    run_reports: RunReportsTarget | None = None
    restart: bool = False
    interrupted_paths: tuple[str, ...] = ()
    terminal: TerminalDrive | None = None
    fixing_round: int | None = None


@dataclass(frozen=True)
class SetupOutcome:
    """`screened_checklist` is the SHA-256 of the checklist a terminal run may commit."""

    kind: SetupKind
    consumed: tuple[int, ...] = ()
    screened_checklist: str | None = None


async def run_setup(request: SetupRequest) -> SetupOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    terminal = request.terminal
    walker = open_walker(worktree, branch, graph)
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None

    pairs = read_answered_pairs(worktree, state_dir, branch)
    consumed = tuple(
        pair.index
        for pair in pairs
        if ((origin := setup_origin(pair)) is not None and origin[0] == graph.flow)
        or (terminal is not None and (pair.raised_by or "").startswith(SCREEN_ORIGIN))
    )

    outcome: str | None = None
    continuing = False
    screen_state = ScreenState()
    if (
        terminal is not None
        and terminal.resumes(graph.flow)
        and isinstance(saved, (Dispatch, DispatchSet))
    ):
        screen_state = _screen_state(graph.flow, terminal.row_state())
        continuing = True
    elif request.restart:
        if isinstance(saved, Interrupt) and read_open_questions(worktree, state_dir, branch):
            return _still_parked(request, saved)
    elif isinstance(saved, Interrupt) and saved.binding == SCREEN_PARK_BINDING:
        if read_open_questions(worktree, state_dir, branch):
            return _still_parked(request, saved)
        outcome, continuing = saved.resume_outcome, True
    elif (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        if any(setup_origin(pair) == (graph.flow, saved.node) for pair in pairs):
            if not _starts_over(request, saved.node):
                outcome, continuing = saved.resume_outcome, True
        elif request.engine != USER_REVIEW_ENGINE or read_open_questions(
            worktree, state_dir, branch
        ):
            return _still_parked(request, saved)
    elif isinstance(saved, Call):
        continuing = saved.node not in AFTER_SCREEN_NODES

    limits = planning_limits()
    sessions: NodeSessions
    if terminal is not None:
        limits = terminal.limits(limits)
        sessions = TerminalSessions(
            drive=terminal,
            log_path=request.log_path,
            formatter=request.formatter,
            observations=request.observations,
            narrate=request.narrate,
            backoff_seconds=limits.backoff_seconds,
            undelivered_limit=UNDELIVERED_LIMIT,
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
    latch = HeldPushLatch()
    exit_: RunExit
    try:
        signals: RunSignals = HeldPushSignals(FileRunSignals(worktree, state_dir), latch)
        file_counter = FileDispatchCounter(worktree, state_dir)
        if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file():
            file_counter.reset()
        counter: DispatchCounter = file_counter
        functions: FunctionHost = SetupFunctions(
            repo_root=worktree,
            state_dir=state_dir,
            branch=branch,
            main_repo=request.main_repo,
            latch=latch,
            engine=request.engine,
            screen_state=screen_state,
            graph_files=request.graph_files,
            remote_skipped=request.remote_skipped,
            interrupted_paths=request.interrupted_paths,
            skips_interactive_tests=terminal is None,
            observations_edited=(
                request.observations.users_edit
                if terminal is not None and request.engine == USER_REVIEW_ENGINE
                else None
            ),
            fixing_round=request.fixing_round,
        )
        executor = _executor(request, sessions, screen_state)
        if terminal is not None:
            functions = _EditAwareFunctions(functions, screen_state, worktree)
            signals = terminal.signals(signals)
            counter = terminal.counter(counter)
            executor = terminal.wrap(executor)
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
    except AgentsNeeded:
        if terminal is not None:
            await asyncio.to_thread(
                terminal.hold, graph.flow, _row_state(screen_state), checklist=None
            )
        raise
    finally:
        sessions.close()

    raise_after_held_push(exit_, latch)
    kind = await _act(request, walker, sessions, exit_)
    if terminal is not None and kind == "passed":
        return SetupOutcome(kind, consumed, _screened_checklist(request, screen_state))
    return SetupOutcome(kind, consumed)


def _row_state(state: ScreenState) -> dict[str, object]:
    passed = sorted(state.passed, key=lambda target: (target.path, target.sha))
    return {
        "target": None if state.target is None else asdict(state.target),
        "safe": None if state.safe is None else asdict(state.safe),
        "passed": [asdict(target) for target in passed],
    }


def _screen_state(flow: str, stored: Mapping[str, object]) -> ScreenState:
    state = ScreenState()
    try:
        if set(stored) != {"target", "safe", "passed"}:
            raise ValueError("its keys are not the screen's")
        passed = stored["passed"]
        if not isinstance(passed, list):
            raise ValueError("passed is not a list")
        target, safe = stored["target"], stored["safe"]
        state.target = None if target is None else _screen_target(target)
        state.safe = None if safe is None else _screen_target(safe)
        state.passed = {_screen_target(item) for item in passed}
    except ValueError as error:
        raise ValueError(BAD_ROW_STATE.format(flow=flow, cause=error)) from None
    return state


def _screen_target(value: object) -> ScreenTarget:
    if not isinstance(value, dict) or set(value) != {"path", "sha"}:
        raise ValueError("a screened file is not a path and a sha")
    path, sha = value["path"], value["sha"]
    if not isinstance(path, str) or not isinstance(sha, str):
        raise ValueError("a screened file's path or sha is not a string")
    return ScreenTarget(path, sha)


def _screened_checklist(request: SetupRequest, state: ScreenState) -> str | None:
    checklist = DOCS_CHECKLIST.format(state_dir=request.state_dir, branch=request.branch)
    passed = sorted(target.sha for target in state.passed if target.path == checklist)
    on_disk = document_digest(request.worktree / checklist)
    # An edit between two screens leaves more than one passed digest.
    return on_disk if on_disk in passed else next(iter(passed), None)


class _EditAwareFunctions:
    """Forgets the target before `screen_verdict` when its file changed since the hand-out."""

    def __init__(self, inner: FunctionHost, state: ScreenState, repo_root: Path) -> None:
        self._inner = inner
        self._state = state
        self._repo_root = repo_root

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        target = self._state.target
        if call.function == SCREEN_VERDICT and target is not None:
            on_disk = await asyncio.to_thread(document_digest, self._repo_root / target.path)
            if on_disk != target.sha:
                self._state.target = None
        return await self._inner.run(call)


def _starts_over(request: SetupRequest, node: str) -> bool:
    return request.engine == USER_REVIEW_ENGINE and node in AFTER_SCREEN_NODES


def _still_parked(request: SetupRequest, saved: Interrupt) -> SetupOutcome:
    request.narrate(STILL_PARKED_LINE.format(branch=request.branch, nodes=saved.node))
    return SetupOutcome("park")


def _executor(request: SetupRequest, sessions: NodeSessions, screen_state: ScreenState) -> Executor:
    graph = request.graph
    plugin_dir = request.plugin_dir
    worktree = request.worktree
    contracts = graph_contracts(graph, plugin_dir)
    usage_sink = ScreenReplySink(
        sessions, repo_root=worktree, state_dir=request.state_dir, branch=request.branch
    )
    prompt_builder = ScreenPromptBuilder(
        graph,
        plugin_dir=plugin_dir,
        state=screen_state,
        engine=request.engine,
        branch=request.branch,
    )
    if request.terminal is not None:
        return TerminalExecutor(
            contracts=contracts,
            prompt_builder=prompt_builder,
            usage_sink=usage_sink,
            cwd=worktree,
            drive=request.terminal,
        )
    return ClaudeExecutor(
        command=request.command,
        plugin_dir=plugin_dir,
        plugin_name=read_plugin_name(plugin_dir),
        cwd=worktree,
        contracts=contracts,
        inactivity_limit_seconds=NODE_INACTIVITY_LIMIT_SECONDS,
        usage_sink=usage_sink,
        stream_sink=sessions,
        agent_prompt_builder=prompt_builder,
        session_args=session_args(
            request.shared_args, plugin_dir, plugin_dir_added=request.plugin_dir_added
        ),
        agent_args=agent_args(contracts, read_mcp_servers(worktree), request.scratch),
        env=session_env(request.environ, venv=request.venv),
    )


async def _act(
    request: SetupRequest, walker: Walker, sessions: NodeSessions, exit_: RunExit
) -> SetupKind:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        request.narrate(SETUP_PASSED_NARRATION)
        return "passed"
    if isinstance(exit_, Interrupt):
        node = graph.nodes.get(exit_.node)
        if exit_.binding == SCREEN_PARK_BINDING and isinstance(node, FunctionNode):
            request.narrate(_parked_line(request))
            return "park"
        if exit_.binding == SCREEN_PARK_BINDING and isinstance(node, DispatchNode):
            await _screen_halt(request, node, sessions.launch_result(node.id))
            return "park"
        if exit_.binding == ASK_BINDING and isinstance(node, FunctionNode):
            await _park(request, node, sessions.launch_result(node.id))
            return "park"
    if isinstance(exit_, Stop):
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode) and node.function == CHECK_DOCS_CHECKLIST:
            result = sessions.launch_result(node.id)
            if isinstance(result, Completed) and result.detail:
                raise RecordError(NO_CHECKLIST.format(path=result.detail))
    if isinstance(exit_, Halt) and exit_.reason == "stop":
        kind = await act_on_exit(
            PlanningOutcome("stop_file"),
            graph=graph,
            repo_root=request.worktree,
            main_repo=request.main_repo,
            state_dir=state_dir,
            branch=branch,
            wrapper=commit_wrapper_path(request.main_repo),
            observations=request.observations,
            narrate=request.narrate,
            now=datetime.now(UTC),
            reentry_command=REENTRY_COMMANDS[request.engine],
        )
        if kind == "stop":
            return "stop"
    pending = await pending_node(walker)
    if isinstance(exit_, Halt) and exit_.reason in ("pause", "undelivered"):
        await asyncio.to_thread(
            write_pause,
            request.worktree,
            state_dir,
            branch,
            phase=SETUP_PAUSE_PHASE,
            next_step=SETUP_PAUSE_NEXT_STEP.format(node=pending),
            now=datetime.now(UTC),
        )
        request.narrate(PAUSED_LINE.format(branch=branch, phase=SETUP_PAUSE_PHASE))
        return "pause" if exit_.reason == "pause" else "undelivered"
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else pending
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )


async def _park(request: SetupRequest, node: FunctionNode, result: NodeResult | None) -> None:
    flow = request.graph.flow
    branch = request.branch
    state_dir = request.state_dir
    raised_by = f"{flow} {node.id}"
    standing = read_open_questions(request.worktree, state_dir, branch)
    if any(question.raised_by == raised_by + RAISED_BY_SUFFIX for question in standing):
        request.narrate(ALREADY_PARKED_NARRATION.format(node=node.id))
        return
    title, body = _question(node, result, branch)
    await asyncio.to_thread(
        write_park,
        request.worktree,
        state_dir,
        branch,
        raised_by=raised_by,
        title=title,
        body=body,
    )
    request.narrate(_parked_line(request))


def _question(node: FunctionNode, result: NodeResult | None, branch: str) -> tuple[str, str]:
    if isinstance(result, Completed) and result.detail:
        asked = (node.function, result.outcome)
        if asked == (CHECK_TASK_PROMPT, MISSING_OUTCOME):
            body = MISSING_PROMPT_BODY.format(path=result.detail, branch=branch)
            return MISSING_PROMPT_TITLE, body
        if asked == (CHECK_REVIEW_FILE, MISSING_OUTCOME):
            body = _render(MISSING_REVIEW_TEMPLATE, {"path": result.detail, "branch": branch})
            return MISSING_REVIEW_TITLE, body
        if asked == (CHECK_TREE, MODIFIED_OUTCOME):
            paths = [encodable_line(path) for path in result.detail.split("\n")]
            more = len(paths) - MODIFIED_PATHS_SHOWN
            values = {
                "paths": "\n".join(paths[:MODIFIED_PATHS_SHOWN]),
                "more": MORE_PATHS.format(count=more) if more > 0 else "",
                "branch": branch,
            }
            return MODIFIED_TREE_TITLE, _render(MODIFIED_TREE_TEMPLATE, values)
    park = function_failure_park(node, result)
    return park.title, park.body


@functools.cache
def _template(name: str) -> str:
    resource = files("devscene_flow_host.host") / SETUP_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def _render(name: str, values: Mapping[str, str]) -> str:
    pattern = re.compile("<(" + "|".join(re.escape(token) for token in values) + ")>")
    return pattern.sub(lambda match: values[match.group(1)], _template(name))


async def _screen_halt(
    request: SetupRequest, node: DispatchNode, result: NodeResult | None
) -> None:
    standing = read_open_questions(request.worktree, request.state_dir, request.branch)
    if any((question.raised_by or "").startswith(SCREEN_ORIGIN) for question in standing):
        request.narrate(ALREADY_PARKED_NARRATION.format(node=SCREEN_ORIGIN))
        return
    reason: str | None = None
    if isinstance(result, Failed):
        reason = result.reason or None
    elif isinstance(result, Completed):
        reason = result.detail or None
    await asyncio.to_thread(
        write_park,
        request.worktree,
        request.state_dir,
        request.branch,
        raised_by=SCREEN_ORIGIN,
        title=SCREEN_HALT_TITLE,
        body=SCREEN_HALT_BODY.format(node=node.id, agent=node.agent, reason=reason or NOT_CAPTURED),
    )
    request.narrate(_parked_line(request))


def _parked_line(request: SetupRequest) -> str:
    directory = f"{request.state_dir}/{CLARIFICATIONS_DIRECTORY}/{request.branch}"
    return PARKED_LINE.format(branch=request.branch, directory=directory)
