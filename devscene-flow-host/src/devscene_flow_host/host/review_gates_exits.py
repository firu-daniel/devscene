"""`act_on_review_gates_exit`: what the run driver does once a walk of `user_review_run_gates` has
stopped — the hand-off, the parks, the pauses and the stops — returning the stop kind; and
`park_users_files`, the park a round typed in a terminal raises when the user's changes hold its
gates back.

The rule:
- An `End` is `handed_off`, with no ledger read.
- A `Stop` bound `ESCALATE_BINDING` at a node of `ROUND_FIX_STOP_NODES`,
  `run_gates_run.LOOP_STOP_NODES` with `REVIEW_NODE` and `LIMIT_NODE`, is tested before the
  round-cap and `GATES_PARK_REASONS` tests, which share `blocker`, `error` and `cap` with it. It
  re-resolves the gate round from the tree under `review_gate_key(review_round)` and is
  `loop_exits.act_on_loop_exit` over a `run` `LoopOutcome` carrying `failed_review`, with row
  `review_gate_fix_row(review_round, <gate round>)` and `round_line` `RUN_GATES_PARK_LINE` of
  `review_round`.
- Each park's text:
  - `<ask>` at a function node is `call_failures.function_failure_park`'s title and text over the
    node's `launch_result`;
  - a `Stop` with `ROUND_CAP_OUTCOME` is `host/run_gates_run.py` → `round_cap_exit_park`'s with
    `review_gate_key(review_round)`;
  - a `Stop` whose reason is in `GATES_PARK_REASONS` is `host/run_gates_run.py` →
    `gates_exit_park`'s with `review_gate_key(review_round)` and `entry`
    `USER_REVIEW_RUN_GATES_ENTRY` (`RG`);
  - `park_users_files`' is `gates_parks.users_files_park`'s over the refusal, raised by the graph's
    start node, `resolve`. That is a function node, so its answer reaches no agent.
- With `typed`, for a round typed in a terminal, the round-cap park and a writer's questions name
  the gate round's `gate_verdict_path` as the file to delete for a fresh gate run, since such a
  round may keep a verdict without reading `.commit`. Without it they name its `gate_commit_path`.
- Every park is raised as `<flow> <node>`, its body `RUN_GATES_PARK_LINE` of `review_round`, a blank
  line, then the text above passed through `machine_path_cleaner`; it is written by
  `run_records.write_park`, never `park_once`, which goes by the raiser alone and so would let an
  earlier round's open park swallow this round's. Each narrates `run_exits.PARKED_LINE` and is
  `park`.
- A `branch_gone` `Stop` is `run_exits.act_on_exit` over a `run` `PlanningOutcome`; a `stop`,
  `pause` or `undelivered` `Halt` is `host/row_walk.py` → `act_on_halt` with phase
  `RUN_GATES_PAUSE_PHASE`. Both name `REENTRY_COMMANDS[USER_REVIEW_ENGINE]`.
- Any other exit is a `ValueError` worded `UNBOUND_EXIT`.

Deliberately not covered:
- A still-open park of the round before a walk, running the walk, and the `consumed` pairs: the
  caller's.
- When the user's changes hold the gates back: `host/terminal_gates.py` → `prepare_gates`.
- An `End` with `RG` still open, which is a fault: `host/engine_run.py`'s resolved check.
- The task run's Run gates exits: `host/run_gates_run.py`.
- The park texts: `host/gates_parks.py`, `host/call_failures.py` and `host/loop_exits.py`.
"""

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from graphscene import (
    End,
    FlowGraph,
    FunctionNode,
    Halt,
    Interrupt,
    RunExit,
    Stop,
    Walker,
)

from devscene_flow_host.host.call_failures import function_failure_park
from devscene_flow_host.host.commit_points import commit_wrapper_path
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER, LIMIT_NODE, REVIEW_NODE
from devscene_flow_host.host.fix_loop import review_gate_fix_row
from devscene_flow_host.host.gate_rounds import resolve_gate_round
from devscene_flow_host.host.gates_dispatch import GatesMemory
from devscene_flow_host.host.gates_parks import users_files_park
from devscene_flow_host.host.layer_reviews import FailedReview
from devscene_flow_host.host.loop_exits import act_on_loop_exit
from devscene_flow_host.host.loop_run import LoopOutcome
from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_run import PlanningOutcome
from devscene_flow_host.host.row_walk import (
    ASK_BINDING,
    NO_NODE,
    UNBOUND_EXIT,
    act_on_halt,
)
from devscene_flow_host.host.run_control import KillSwitchSignals
from devscene_flow_host.host.run_exits import PARKED_LINE, REENTRY_COMMANDS, StopKind, act_on_exit
from devscene_flow_host.host.run_gates import ROUND_CAP_OUTCOME
from devscene_flow_host.host.run_gates_run import (
    ESCALATE_BINDING,
    GATES_PARK_REASONS,
    LOOP_STOP_NODES,
    RUN_GATES_PAUSE_PHASE,
    gates_exit_park,
    round_cap_exit_park,
)
from devscene_flow_host.host.run_records import write_park
from devscene_flow_host.records.clarifications import CLARIFICATIONS_DIRECTORY
from devscene_flow_host.records.gate_lane import gate_verdict_path
from devscene_flow_host.records.ledger import USER_REVIEW_ENGINE, USER_REVIEW_RUN_GATES_ENTRY
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.round_parks import RUN_GATES_PARK_LINE
from devscene_flow_host.records.test_fix_plans import review_gate_key

ROUND_FIX_STOP_NODES: Final = (*LOOP_STOP_NODES, REVIEW_NODE, LIMIT_NODE)


async def act_on_review_gates_exit(
    exit_: RunExit,
    *,
    graph: FlowGraph,
    walker: Walker,
    signals: KillSwitchSignals,
    sessions: NodeSessions,
    memory: GatesMemory,
    repo_root: Path,
    main_repo: Path,
    home: str | None,
    state_dir: str,
    branch: str,
    review_round: int,
    observations: Observations,
    narrate: Callable[[str], None],
    failed_review: FailedReview | None = None,
    typed: bool = False,
) -> StopKind:
    reentry_command = REENTRY_COMMANDS[USER_REVIEW_ENGINE]
    if isinstance(exit_, End):
        return "handed_off"
    if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
        return await act_on_halt(
            exit_,
            graph=graph,
            walker=walker,
            signals=signals,
            phase=RUN_GATES_PAUSE_PHASE,
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            observations=observations,
            narrate=narrate,
            reentry_command=reentry_command,
        )
    parks = _Parks(
        graph=graph,
        sessions=sessions,
        memory=memory,
        repo_root=repo_root,
        main_repo=main_repo,
        home=home,
        state_dir=state_dir,
        branch=branch,
        review_round=review_round,
        narrate=narrate,
        typed=typed,
    )
    if isinstance(exit_, Interrupt) and exit_.binding == ASK_BINDING:
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            park = function_failure_park(node, sessions.launch_result(node.id))
            await parks.write(node.id, park.title, park.body)
            return "park"
    if isinstance(exit_, Stop) and exit_.binding == ESCALATE_BINDING:
        if exit_.node in ROUND_FIX_STOP_NODES:
            resolved = await asyncio.to_thread(
                resolve_gate_round, repo_root, state_dir, branch, review_gate_key(review_round)
            )
            return await act_on_loop_exit(
                LoopOutcome("run", exit=exit_, sessions=sessions, failed_review=failed_review),
                row=review_gate_fix_row(review_round, resolved.number),
                graph=graph,
                repo_root=repo_root,
                main_repo=main_repo,
                state_dir=state_dir,
                branch=branch,
                observations=observations,
                narrate=narrate,
                now=datetime.now(UTC),
                round_line=RUN_GATES_PARK_LINE.format(number=review_round),
            )
        if exit_.reason == ROUND_CAP_OUTCOME:
            await parks.round_cap(exit_)
            return "park"
        if exit_.reason in GATES_PARK_REASONS:
            await parks.gates(exit_)
            return "park"
        return await act_on_exit(
            PlanningOutcome("run", exit=exit_, sessions=sessions),
            graph=graph,
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            wrapper=commit_wrapper_path(main_repo),
            observations=observations,
            narrate=narrate,
            now=datetime.now(UTC),
            reentry_command=reentry_command,
        )
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )


async def park_users_files(
    refusal: str,
    *,
    graph: FlowGraph,
    repo_root: Path,
    main_repo: Path,
    home: str | None,
    state_dir: str,
    branch: str,
    review_round: int,
    narrate: Callable[[str], None],
) -> None:
    park = users_files_park(refusal)
    await _write_round_park(
        graph.start,
        park.title,
        park.body,
        graph=graph,
        repo_root=repo_root,
        main_repo=main_repo,
        home=home,
        state_dir=state_dir,
        branch=branch,
        review_round=review_round,
        narrate=narrate,
    )


async def _write_round_park(
    node: str,
    title: str,
    body: str,
    *,
    graph: FlowGraph,
    repo_root: Path,
    main_repo: Path,
    home: str | None,
    state_dir: str,
    branch: str,
    review_round: int,
    narrate: Callable[[str], None],
) -> None:
    clean = machine_path_cleaner(worktree=str(repo_root), main_repo=str(main_repo), home=home)
    line = RUN_GATES_PARK_LINE.format(number=review_round)
    await asyncio.to_thread(
        write_park,
        repo_root,
        state_dir,
        branch,
        raised_by=f"{graph.flow} {node}",
        title=title,
        body=f"{line}\n\n{clean(body)}",
    )
    directory = f"{state_dir}/{CLARIFICATIONS_DIRECTORY}/{branch}"
    narrate(PARKED_LINE.format(branch=branch, directory=directory))


class _Parks:
    def __init__(
        self,
        *,
        graph: FlowGraph,
        sessions: NodeSessions,
        memory: GatesMemory,
        repo_root: Path,
        main_repo: Path,
        home: str | None,
        state_dir: str,
        branch: str,
        review_round: int,
        narrate: Callable[[str], None],
        typed: bool,
    ) -> None:
        self._graph = graph
        self._sessions = sessions
        self._memory = memory
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._home = home
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._gate_key = review_gate_key(review_round)
        self._narrate = narrate
        self._typed = typed

    async def _rerun_file(self) -> str | None:
        """`rerun_file` of the tree's gate round, `None` for the default."""
        if not self._typed:
            return None
        resolved = await asyncio.to_thread(
            resolve_gate_round, self._repo_root, self._state_dir, self._branch, self._gate_key
        )
        return gate_verdict_path(self._state_dir, self._branch, self._gate_key, resolved.number)

    async def round_cap(self, exit_: Stop) -> None:
        park = await round_cap_exit_park(
            self._repo_root,
            self._state_dir,
            self._branch,
            self._gate_key,
            rerun_file=await self._rerun_file(),
        )
        await self.write(exit_.node, park.title, park.body)

    async def gates(self, exit_: Stop) -> None:
        park = await gates_exit_park(
            exit_,
            self._repo_root,
            self._state_dir,
            self._branch,
            self._gate_key,
            USER_REVIEW_RUN_GATES_ENTRY,
            self._memory,
            self._sessions,
            self._graph.counters[ITERATION_COUNTER].cap,
            rerun_file=await self._rerun_file(),
        )
        await self.write(exit_.node, park.title, park.body)

    async def write(self, node: str, title: str, body: str) -> None:
        await _write_round_park(
            node,
            title,
            body,
            graph=self._graph,
            repo_root=self._repo_root,
            main_repo=self._main_repo,
            home=self._home,
            state_dir=self._state_dir,
            branch=self._branch,
            review_round=self._review_round,
            narrate=self._narrate,
        )
