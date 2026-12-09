"""The `task_run_gates` graph's function nodes as one GraphScene `FunctionHost`,
`RunGatesFunctions`, with `RUN_GATES_FUNCTIONS`, the table of their step-mode outcomes, and
`RUN_GATES_EXEMPT`, the functions exempt from the boundary time check.

The rule: each function runs one effect, checks before it acts, and is safe to run again. The round
is derived from the tree by `host/gate_rounds.py` → `resolve_gate_round` with `TASK_GATE_KEY` on
every call, never carried in memory (G.0).
- `resolve_gate_round` has no effect. Arm `run` narrates `G: round <j> runs its gates` and answers
  `Completed(RUN_OUTCOME)`; `answer` narrates `G: round <j> is pending an answer; the engine session
  resumes at G.2` and `fix` `G: round <j>'s test fix plan is in flight; the engine session resumes
  at G.4`, each answering `Completed(HAND_OFF_OUTCOME)`.
- `run_gate_round` answers `Completed(INTERRUPTED_OUTCOME)` without launching on an arm other than
  `run`, so `resolve` re-decides. Otherwise it runs `host/gate_round.py` → `run_gate_round` with
  label `gate_label(TASK_GATE_KEY, j)` and the constructor's `read_process_table` (by default
  `gate_round.read_process_table`, the real `ps` read), mapping `pass` / `fail` / `in_session` /
  `interrupted` to `PASSED_OUTCOME` / `FAILED_OUTCOME` / `IN_SESSION_OUTCOME` /
  `INTERRUPTED_OUTCOME`.
- `flip_run_gates` is `Failed("agent", "flip_run_gates at '<node>': round <j> has no pass
  verdict")` unless the round's lane reads `pass`, before any effect. Then it flips
  `RUN_GATES_ENTRY` with `flip_ledger_entry` and always makes the unpushed `ledger-flip` commit with
  `--entry G`, mapped by `commit_outcome` over `landed_wrong_reason` with no flip, as
  `host/entry_loop.py` → `EntryLoopFunctions._flip` does; an entry already `[x]` reaches the commit
  and reads `committed`. A `committed` outcome narrates `G: ledger entry G ticked: <sha>
  <subject>`, `<sha>` `not reported` when the call printed none.
- `push_branch` runs `host/push_points.py` → `push_branch` mapped by `push_outcome`; a refused
  push's `PushPointError` propagates.
- A `GateRoundError`, another `CommitPointError` or a `RecordError` is mapped by `commit_failure`:
  a wrapper ref lock is `Failed("infra", …)`, the rest `Failed("agent", <its message>)`.
- The commit wrapper, the push script and the launcher come from the main checkout. An unknown
  function raises `ValueError`.

Deliberately not covered:
- The gate round's own launch and wait: `host/gate_round.py`'s.
- The walk, its signals, its exits, the pause record, and which target a hand-off leaves to: the
  row runner reads `G`'s mark after an `End`.
- Reading `RUN_GATES_EXEMPT`: the boundary rule's.
"""

import asyncio
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact,
    commit_wrapper_path,
    flip_ledger_entry,
    landed_wrong_reason,
)
from devscene_flow_host.host.gate_round import (
    GateRoundError,
    GateRoundKind,
    GateRoundRequest,
    ProcessTableReader,
    read_process_table,
    run_gate_round,
)
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, GateRound, resolve_gate_round
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    PUSH_BRANCH,
    PUSHED_OUTCOME,
    commit_failure,
    commit_outcome,
    push_outcome,
)
from devscene_flow_host.host.push_points import PushPointError, push_branch, push_script_path
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.gate_lane import gate_label, read_gate_lane
from devscene_flow_host.records.ledger import RUN_GATES_ENTRY

RESOLVE_GATE_ROUND: Final = "resolve_gate_round"
RUN_GATE_ROUND: Final = "run_gate_round"
FLIP_RUN_GATES: Final = "flip_run_gates"
RUN_OUTCOME: Final = "run"
HAND_OFF_OUTCOME: Final = "hand_off"
PASSED_OUTCOME: Final = "passed"
FAILED_OUTCOME: Final = "failed"
IN_SESSION_OUTCOME: Final = "in_session"
INTERRUPTED_OUTCOME: Final = "interrupted"
RUN_GATES_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        RESOLVE_GATE_ROUND: RUN_OUTCOME,
        RUN_GATE_ROUND: PASSED_OUTCOME,
        FLIP_RUN_GATES: COMMITTED_OUTCOME,
        PUSH_BRANCH: PUSHED_OUTCOME,
    }
)
RUN_GATES_EXEMPT: Final = frozenset({RUN_GATE_ROUND})
RUN_LINE: Final = "G: round {j} runs its gates"
ANSWER_LINE: Final = "G: round {j} is pending an answer; the engine session resumes at G.2"
FIX_LINE: Final = "G: round {j}'s test fix plan is in flight; the engine session resumes at G.4"
TICKED_LINE: Final = "G: ledger entry {entry} ticked: {sha} {subject}"
NO_PASS_ERROR: Final = "{function} at '{node}': round {j} has no pass verdict"
_LEDGER_FLIP_ARTIFACT: Final = "ledger-flip"
_NOT_REPORTED: Final = "not reported"
_ROUND_OUTCOMES: Final[Mapping[GateRoundKind, str]] = MappingProxyType(
    {
        "pass": PASSED_OUTCOME,
        "fail": FAILED_OUTCOME,
        "in_session": IN_SESSION_OUTCOME,
        "interrupted": INTERRUPTED_OUTCOME,
    }
)


class RunGatesFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        narrate: Callable[[str], None],
        environ: Mapping[str, str],
        observations: Observations,
        read_process_table: ProcessTableReader = read_process_table,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._narrate = narrate
        self._environ = environ
        self._observations = observations
        self._read_process_table = read_process_table

    def provides(self, function: str) -> bool:
        return function in RUN_GATES_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in RUN_GATES_FUNCTIONS:
            raise ValueError(f"RunGatesFunctions provides no function '{call.function}'")
        try:
            return await self._run(call)
        except PushPointError:
            raise
        except GateRoundError as error:
            return Failed("agent", str(error))
        except (CommitPointError, RecordError) as error:
            return commit_failure(error)

    async def _run(self, call: Call) -> NodeResult:
        if call.function == PUSH_BRANCH:
            pushed = await push_branch(push_script_path(self._main_repo), self._repo_root)
            return push_outcome(pushed, self._observations)
        gate_round = await asyncio.to_thread(
            resolve_gate_round, self._repo_root, self._state_dir, self._branch, TASK_GATE_KEY
        )
        if call.function == RESOLVE_GATE_ROUND:
            return self._resolve(gate_round)
        if call.function == RUN_GATE_ROUND:
            return await self._run_round(gate_round)
        return await self._flip(call, gate_round)

    def _resolve(self, gate_round: GateRound) -> NodeResult:
        j = gate_round.number
        if gate_round.arm == "run":
            self._narrate(RUN_LINE.format(j=j))
            return Completed(RUN_OUTCOME)
        line = ANSWER_LINE if gate_round.arm == "answer" else FIX_LINE
        self._narrate(line.format(j=j))
        return Completed(HAND_OFF_OUTCOME)

    async def _run_round(self, gate_round: GateRound) -> NodeResult:
        if gate_round.arm != "run":
            return Completed(INTERRUPTED_OUTCOME)
        result = await run_gate_round(
            GateRoundRequest(
                main_repo=self._main_repo,
                worktree=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                label=gate_label(TASK_GATE_KEY, gate_round.number),
                gate_round=gate_round.number,
                narrate=self._narrate,
                environ=self._environ,
            ),
            read_process_table=self._read_process_table,
        )
        return Completed(_ROUND_OUTCOMES[result.kind])

    async def _flip(self, call: Call, gate_round: GateRound) -> NodeResult:
        lane = read_gate_lane(
            self._repo_root,
            self._state_dir,
            self._branch,
            gate_label(TASK_GATE_KEY, gate_round.number),
            now=time.time(),
        )
        if lane.kind != "pass":
            return Failed(
                "agent",
                NO_PASS_ERROR.format(function=FLIP_RUN_GATES, node=call.node, j=gate_round.number),
            )
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, RUN_GATES_ENTRY
        )
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_FLIP_ARTIFACT,
            entry=RUN_GATES_ENTRY,
            push=False,
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            line = TICKED_LINE.format(
                entry=RUN_GATES_ENTRY,
                sha=result.commit_sha or _NOT_REPORTED,
                subject=result.subject or "",
            )
            self._narrate(line.rstrip())
        return outcome
