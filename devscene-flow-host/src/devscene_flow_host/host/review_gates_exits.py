"""`act_on_review_gates_exit`: what the run driver does once a walk of `user_review_run_gates` has
stopped — the hand-off, the parks, the pauses and the stops — returning the stop kind and the
hand-off entry.

The rule:
- An `End` reads the ledger's `USER_REVIEW_RUN_GATES_ENTRY` (`RG`) mark: resolved is
  `("handed_off", None)`; open, which only the `fix` arm and the launcher's `in-session` answer
  reach, narrates `HAND_OFF_LINE` and is `("handed_off", RG)`.
- A `Stop` bound `ESCALATE_BINDING` at a node of `ROUND_FIX_STOP_NODES`,
  `run_gates_run.LOOP_STOP_NODES` with `REVIEW_NODE` and `LIMIT_NODE`, is tested before the
  round-cap and `GATES_PARK_REASONS` tests, which share `blocker`, `error` and `cap` with it. It
  re-resolves the gate round from the tree under `review_gate_key(review_round)` and is
  `loop_exits.act_on_loop_exit` over a `run` `LoopOutcome` carrying `failed_review`, with row
  `review_gate_fix_row(review_round, <gate round>)` and `round_line` `RUN_GATES_PARK_LINE` of
  `review_round`; the stop kind it returns comes with no entry.
- Each park's text:
  - `<ask>` at a function node is `call_failures.function_failure_park`'s title and text over the
    node's `launch_result`;
  - a `Stop` with `ROUND_CAP_OUTCOME` is `host/run_gates_run.py` → `round_cap_exit_park`'s with
    `review_gate_key(review_round)`;
  - a `Stop` whose reason is in `GATES_PARK_REASONS` is `host/run_gates_run.py` →
    `gates_exit_park`'s with `review_gate_key(review_round)` and `entry` `RG`.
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
    KillSwitchSignals,
    act_on_halt,
)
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
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    USER_REVIEW_ENGINE,
    USER_REVIEW_RUN_GATES_ENTRY,
    read_ledger_entries,
)
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.round_parks import RUN_GATES_PARK_LINE
from devscene_flow_host.records.test_fix_plans import review_gate_key

HAND_OFF_LINE: Final = "G: the engine session runs this round's Run gates from here"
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
) -> tuple[StopKind, str | None]:
    reentry_command = REENTRY_COMMANDS[USER_REVIEW_ENGINE]
    if isinstance(exit_, End):
        entries = read_ledger_entries(repo_root, state_dir, branch)
        entry = USER_REVIEW_RUN_GATES_ENTRY
        mark = next((found.mark for found in entries if found.id == entry), None)
        if mark in RESOLVED_VALUES:
            return "handed_off", None
        narrate(HAND_OFF_LINE)
        return "handed_off", entry
    if isinstance(exit_, Halt) and exit_.reason in ("stop", "pause", "undelivered"):
        kind = await act_on_halt(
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
        return kind, None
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
    )
    if isinstance(exit_, Interrupt) and exit_.binding == ASK_BINDING:
        node = graph.nodes.get(exit_.node)
        if isinstance(node, FunctionNode):
            park = function_failure_park(node, sessions.launch_result(node.id))
            await parks.write(node.id, park.title, park.body)
            return "park", None
    if isinstance(exit_, Stop) and exit_.binding == ESCALATE_BINDING:
        if exit_.node in ROUND_FIX_STOP_NODES:
            resolved = await asyncio.to_thread(
                resolve_gate_round, repo_root, state_dir, branch, review_gate_key(review_round)
            )
            kind = await act_on_loop_exit(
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
            return kind, None
        if exit_.reason == ROUND_CAP_OUTCOME:
            await parks.round_cap(exit_)
            return "park", None
        if exit_.reason in GATES_PARK_REASONS:
            await parks.gates(exit_)
            return "park", None
        kind = await act_on_exit(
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
        return kind, None
    node_id = exit_.node if isinstance(exit_, (Interrupt, Stop)) else NO_NODE
    raise ValueError(
        UNBOUND_EXIT.format(flow=graph.flow, exit=f"{type(exit_).__name__} at '{node_id}'")
    )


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

    async def round_cap(self, exit_: Stop) -> None:
        park = await round_cap_exit_park(
            self._repo_root, self._state_dir, self._branch, self._gate_key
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
        )
        await self.write(exit_.node, park.title, park.body)

    async def write(self, node: str, title: str, body: str) -> None:
        clean = machine_path_cleaner(
            worktree=str(self._repo_root), main_repo=str(self._main_repo), home=self._home
        )
        line = RUN_GATES_PARK_LINE.format(number=self._review_round)
        await asyncio.to_thread(
            write_park,
            self._repo_root,
            self._state_dir,
            self._branch,
            raised_by=f"{self._graph.flow} {node}",
            title=title,
            body=f"{line}\n\n{clean(body)}",
        )
        directory = f"{self._state_dir}/{CLARIFICATIONS_DIRECTORY}/{self._branch}"
        self._narrate(PARKED_LINE.format(branch=self._branch, directory=directory))
