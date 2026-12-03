"""`run_setup`: one drive of a setup row's walk, run with GraphScene's `start_run` /
`continue_run` to its `RunExit`, and acted on.

The rule:
- The entry, from the row's saved walk, a walk the store cannot read (its `ValueError`) counting
  as none:
  - a saved `Interrupt` at a `FunctionNode` of the graph, resuming at that node, with an answered
    pair whose `host/call_failures.py` → `setup_origin` is `(graph.flow, node)`, is continued with
    its `resume_outcome`, which re-runs the check;
  - the same `Interrupt` unanswered is `park`, narrating `run_exits.STILL_PARKED_LINE`; nothing is
    run or written (`harness-runs/lessons.md` → "A park is left only by its answer");
  - a saved `Call` is continued with `outcome=None`;
  - anything else, no walk and a saved `End` included, is `start_run` from the graph's start: a
    setup row runs on every launch.
- The run: `FileRunSignals`, a `FileDispatchCounter` never reset, `planning_limits()`,
  `call_failures.FAILURE_OUTCOME`, `SetupFunctions`, a `NodeSessions` as `sink` and `call_sink`
  closed in a `finally`, and an executor that raises `LookupError`: the setup graph dispatches no
  agent.
- Acting on the exit:
  - `End` is `passed`, narrating `SETUP_PASSED_NARRATION`;
  - an `Interrupt` at function node `N` is `park`. A park is checked before it is written: when an
    open question is raised by `<flow> <N>` followed by `run_records.RAISED_BY_SUFFIX`,
    `ALREADY_PARKED_NARRATION` is narrated and nothing written. Otherwise one park is written
    through `run_records.write_park`, raised by `<flow> <N>`: `MISSING_PROMPT_TITLE` /
    `MISSING_PROMPT_BODY` when the node's `launch_result` is `Completed(MISSING_OUTCOME, path)`,
    else `call_failures.function_failure_park`'s title and body; then `run_exits.PARKED_LINE`;
  - `Halt("stop")` is `run_exits.act_on_exit` over `PlanningOutcome("stop_file")`, as
    `engine_run` acts before its rows, and is `stop`;
  - `Halt("pause")` writes `run_records.write_pause` with phase `SETUP_PAUSE_PHASE` and next step
    `call <N>`, narrates `run_exits.PAUSED_LINE`, and is `pause`;
  - every other exit is a `ValueError` naming the exit and its node: the setup graph binds none.
- `consumed` is the indices, ascending, of every answered pair whose `setup_origin` names the
  graph's flow, whenever a walk ran; `session_rows` is the sessions' rows.

Deliberately not covered:
- The prompt-injection screen, the run mode, the ledger and pins: the engine's, after setup.
- That the watcher launches no drive while a top-level question is unanswered: the watcher's.
"""

import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, Literal

from graphscene import (
    Call,
    Completed,
    Dispatch,
    End,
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

from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    function_failure_park,
    setup_origin,
)
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome
from devscene_flow_host.host.run_control import (
    UNDELIVERED_LIMIT,
    FileDispatchCounter,
    FileRunSignals,
    planning_limits,
)
from devscene_flow_host.host.run_exits import (
    PARKED_LINE,
    PAUSED_LINE,
    STILL_PARKED_LINE,
    act_on_exit,
)
from devscene_flow_host.host.run_records import RAISED_BY_SUFFIX, write_park, write_pause
from devscene_flow_host.host.setup_functions import MISSING_OUTCOME, SetupFunctions
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.clarifications import (
    CLARIFICATIONS_DIRECTORY,
    read_answered_pairs,
    read_open_questions,
)

SETUP_PASSED_NARRATION: Final = "setup: passed"
ALREADY_PARKED_NARRATION: Final = (
    "setup: the park raised by {node} is still unanswered; not written again"
)
SETUP_PAUSE_PHASE: Final = "setup"
SETUP_PAUSE_NEXT_STEP: Final = "call {node}"
NO_AGENT: Final = "the setup graph dispatches no agent"
UNBOUND_EXIT: Final = "the setup walk of '{flow}' ended in {exit}, which its graph binds none of"
NO_NODE: Final = "none"
MISSING_PROMPT_TITLE: Final = "The task prompt is missing"
MISSING_PROMPT_BODY: Final = (
    "This run has no task prompt at `{path}`, so nothing can be planned.\n"
    "\n"
    "Supply it by the route this run was launched by:\n"
    "\n"
    "- **A local run.** The run's working copy is the one holding this question. Write the "
    "prompt there at `{path}` and commit it to `{branch}`, then answer. Do not drop it into "
    "the watcher's inbox: the watcher refuses a drop for a branch whose run is parked.\n"
    "- **A GitHub job.** The job checks out the branch, so the prompt reaches it only as a "
    "commit: commit it to `{branch}` at `{path}` and push.\n"
    "\n"
    "## Q1 — Has the task prompt been supplied?\n"
    "\n"
    "Answering re-runs the check; a prompt still missing parks again.\n"
)


@dataclass(frozen=True)
class SetupRequest:
    branch: str
    worktree: Path
    main_repo: Path
    state_dir: str
    graph: FlowGraph
    log_path: Path
    formatter: str
    observations: Observations
    narrate: Callable[[str], None]


@dataclass(frozen=True)
class SetupOutcome:
    kind: Literal["passed", "park", "pause", "stop"]
    consumed: tuple[int, ...] = ()
    session_rows: tuple[str, ...] = ()


class _NoAgentExecutor:
    async def run(self, dispatch: Dispatch) -> NodeResult:
        raise LookupError(NO_AGENT)


async def run_setup(request: SetupRequest) -> SetupOutcome:
    graph = request.graph
    worktree = request.worktree
    state_dir = request.state_dir
    branch = request.branch
    walker = open_walker(worktree, branch, graph)
    try:
        saved = await asyncio.to_thread(walker.current)
    except ValueError:
        saved = None

    pairs = read_answered_pairs(worktree, state_dir, branch)
    consumed = tuple(
        pair.index
        for pair in pairs
        if (origin := setup_origin(pair)) is not None and origin[0] == graph.flow
    )

    outcome: str | None = None
    continuing = False
    if (
        isinstance(saved, Interrupt)
        and isinstance(graph.nodes.get(saved.node), FunctionNode)
        and saved.resume == saved.node
    ):
        if not any(setup_origin(pair) == (graph.flow, saved.node) for pair in pairs):
            request.narrate(STILL_PARKED_LINE.format(branch=branch, nodes=saved.node))
            return SetupOutcome("park")
        outcome, continuing = saved.resume_outcome, True
    elif isinstance(saved, Call):
        continuing = True

    limits = planning_limits()
    sessions = NodeSessions(
        log_path=request.log_path,
        formatter=request.formatter,
        observations=request.observations,
        narrate=request.narrate,
        backoff_seconds=limits.backoff_seconds,
        undelivered_limit=UNDELIVERED_LIMIT,
    )
    signals = FileRunSignals(worktree, state_dir)
    counter = FileDispatchCounter(worktree, state_dir)
    functions = SetupFunctions(repo_root=worktree, state_dir=state_dir, branch=branch)
    executor = _NoAgentExecutor()
    exit_: RunExit
    try:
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

    kind = await _act(request, walker, sessions, exit_)
    return SetupOutcome(kind, consumed, sessions.rows)


async def _act(
    request: SetupRequest, walker: Walker, sessions: NodeSessions, exit_: RunExit
) -> Literal["passed", "park", "pause", "stop"]:
    graph = request.graph
    branch = request.branch
    state_dir = request.state_dir
    if isinstance(exit_, End):
        request.narrate(SETUP_PASSED_NARRATION)
        return "passed"
    if isinstance(exit_, Interrupt):
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            await _park(request, node, sessions.launch_result(node.id))
            return "park"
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
        )
        if kind == "stop":
            return "stop"
    pending = await _pending_node(walker)
    if isinstance(exit_, Halt) and exit_.reason == "pause":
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
        return "pause"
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
    if isinstance(result, Completed) and result.outcome == MISSING_OUTCOME and result.detail:
        title = MISSING_PROMPT_TITLE
        body = MISSING_PROMPT_BODY.format(path=result.detail, branch=branch)
    else:
        park = function_failure_park(node, result)
        title, body = park.title, park.body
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
