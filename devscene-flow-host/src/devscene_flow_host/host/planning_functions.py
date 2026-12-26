"""The planning graph's function nodes as one GraphScene `FunctionHost`, `PlanningFunctions`, with
`FUNCTIONS`, the table of their step-mode outcomes, `commit_round`, a round's commit, and
`commit_failure`, `commit_outcome` and `push_outcome`, the result mappings every commit and push
function node shares.

The rule:
- Every commit goes through `commit_artifact` with `push=False`; the push is the `push_branch`
  node the graph routes each commit's `committed` to.
- This module owns which artifact kind each planning commit is and which entry its `--flip` ticks,
  as the next three bullets state; each kind's subject and paths are
  `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`'s.
- `commit_plan_round` is `pd_act` → `prl_round_commit`
  (`cli/templates/scripts/lib/planning-driver-lib.sh`): the last
  `RoundPassage` in `Call.passed` gives the number, and `commit_round` makes the round's
  `plan-round --round <n>` commit, with `--flip <args.flip>` when the node gives one, then clears
  the kept revision findings. `last_round` is that number. A call carrying no `RoundPassage` is
  `Failed("agent", …)`.
- `commit_ui_test_plan` is a `ui-test-plan --flip P2` commit and `commit_task_plan` a `task-plan
  --flip P3` commit, always; `args.flip`, when given, names the flip instead.
- `flip_ledger` flips `args.entry` with `flip_ledger_entry`, then commits `ledger-flip --entry <e>`
  even when the flip changed nothing.
- An `args.flip` or `args.entry` outside `PLANNING_ENTRIES` is `Failed("agent", …)`, before any
  effect.
- A commit's result: `commit_failure` maps the wrapper's exit 4, `CommitRefLockError`, to
  `Failed("infra", …)`, left to GraphScene's attempt rules, and another `CommitPointError` or a
  `RecordError` to `Failed("agent", <its message>)`; `commit_outcome` maps a non-`None`
  landed-wrong reason to `Completed(LANDED_WRONG_OUTCOME, <reason>)` and otherwise, an exit-3
  nothing-to-commit included, to `Completed(COMMITTED_OUTCOME)`. A `PushPointError`, though a
  `CommitPointError`, is never turned into a `Failed`: a caller re-raises it before
  `commit_failure`.
- `push_branch` runs `push_points.push_branch` over the main checkout's `push_script`, and
  `push_outcome` maps its result: `pushed` is `Completed(PUSHED_OUTCOME)`; `failed` is
  `Completed(PUSHED_OUTCOME)` plus one `silent-failure` observation naming the line; `held` is
  `Completed(PUSH_HELD_OUTCOME, <the held paths, one per line>)`; `gone` is
  `Completed(BRANCH_GONE_OUTCOME, <line>)`; `refused` raises `PushPointError("push: refused:
  <line>")`, a driver fault that fails the run as the drive start's publish does
  (`host/drive_start.py`), never a park: a re-run would refuse the same send set again.
- A `Failed` result routes the node to `<ask>` resuming at itself, and answering the park re-runs
  the call (`host/call_failures.py`); any exception, `OSError` and a refused push's
  `PushPointError` included, propagates, and an unknown function raises `LookupError`.
  Cancellation re-raises after the child is killed.
- `FUNCTIONS` maps the four commit functions to `COMMITTED_OUTCOME` and `push_branch` to
  `PUSHED_OUTCOME`, the outcomes step mode records.
- The wrapper and the push script are the caller's, resolved in the main checkout; this module
  resolves no script or path from the run copy's configuration.

Deliberately not covered:
- Passing the host to a run, `CallRun` rows, and when the escalate act calls `commit_round`: the
  planning driver's.
- A pause's `plan-round-partial` commit and the `<ask>` / `<escalate>` parks: `host/run_exits.py`'s.
- `P0` and the ledger's creation: the fork's Setup acts.
"""

import asyncio
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, FlowGraph, NodeResult, RoundPassage

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    flip_ledger_entry,
    landed_wrong_reason,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_executor import clear_revision_findings
from devscene_flow_host.host.push_points import PushPointError, PushResult, push_branch
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import PLANNING_ENTRIES

COMMITTED_OUTCOME: Final = "committed"
LANDED_WRONG_OUTCOME: Final = "landed_wrong"
PUSHED_OUTCOME: Final = "pushed"
PUSH_HELD_OUTCOME: Final = "push_held"
BRANCH_GONE_OUTCOME: Final = "branch_gone"
COMMIT_PLAN_ROUND: Final = "commit_plan_round"
FLIP_LEDGER: Final = "flip_ledger"
COMMIT_UI_TEST_PLAN: Final = "commit_ui_test_plan"
COMMIT_TASK_PLAN: Final = "commit_task_plan"
PUSH_BRANCH: Final = "push_branch"
ENTRY_ARG: Final = "entry"
FLIP_ARG: Final = "flip"
FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_PLAN_ROUND: COMMITTED_OUTCOME,
        FLIP_LEDGER: COMMITTED_OUTCOME,
        COMMIT_UI_TEST_PLAN: COMMITTED_OUTCOME,
        COMMIT_TASK_PLAN: COMMITTED_OUTCOME,
        PUSH_BRANCH: PUSHED_OUTCOME,
    }
)

UI_TEST_INDEX_PATH: Final = "ui_test_index"
_UI_TEST_PLAN_FLIP: Final = PLANNING_ENTRIES[1]
_TASK_PLAN_FLIP: Final = PLANNING_ENTRIES[2]


async def commit_round(
    wrapper: Path,
    repo_root: Path,
    state_dir: str,
    branch: str,
    round_number: int,
    *,
    flip: str | None = None,
    push: bool = True,
) -> CommitResult:
    result = await commit_artifact(
        wrapper, repo_root, "plan-round", round_number=round_number, flip=flip, push=push
    )
    await asyncio.to_thread(clear_revision_findings, repo_root, state_dir, branch)
    return result


class PlanningFunctions:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        commit_wrapper: Path,
        push_script: Path,
        observations: Observations,
    ) -> None:
        self._graph = graph
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._wrapper = commit_wrapper
        self._push_script = push_script
        self._observations = observations
        self.last_round: int | None = None

    def provides(self, function: str) -> bool:
        return function in FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in FUNCTIONS:
            raise LookupError(f"PlanningFunctions provides no function '{call.function}'")
        try:
            return await self._run(call)
        except PushPointError:
            raise
        except (CommitPointError, RecordError) as error:
            return commit_failure(error)

    async def _run(self, call: Call) -> NodeResult:
        if call.function == PUSH_BRANCH:
            return await self._push_branch()
        if call.function == FLIP_LEDGER:
            return await self._flip_ledger(call)
        default = {COMMIT_UI_TEST_PLAN: _UI_TEST_PLAN_FLIP, COMMIT_TASK_PLAN: _TASK_PLAN_FLIP}
        flip = call.args.get(FLIP_ARG, default.get(call.function))
        if flip is not None and flip not in PLANNING_ENTRIES:
            return Failed("agent", f"{call.function} at '{call.node}' flips no planning entry")
        if call.function == COMMIT_PLAN_ROUND:
            return await self._commit_plan_round(call, flip)
        kind = "ui-test-plan" if call.function == COMMIT_UI_TEST_PLAN else "task-plan"
        result = await commit_artifact(self._wrapper, self._repo_root, kind, flip=flip, push=False)
        return commit_outcome(landed_wrong_reason(result, flip=flip))

    async def _commit_plan_round(self, call: Call, flip: str | None) -> NodeResult:
        rounds = [passage for passage in call.passed if isinstance(passage, RoundPassage)]
        if not rounds:
            return Failed("agent", f"{COMMIT_PLAN_ROUND} at '{call.node}' carries no closed round")
        number = rounds[-1].number
        result = await commit_round(
            self._wrapper,
            self._repo_root,
            self._state_dir,
            self._branch,
            number,
            flip=flip,
            push=False,
        )
        self.last_round = number
        return commit_outcome(landed_wrong_reason(result, flip=flip))

    async def _flip_ledger(self, call: Call) -> NodeResult:
        entry = call.args.get(ENTRY_ARG)
        if entry is None or entry not in PLANNING_ENTRIES:
            return Failed("agent", f"{FLIP_LEDGER} at '{call.node}' names no planning entry")
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, entry
        )
        result = await commit_artifact(
            self._wrapper, self._repo_root, "ledger-flip", entry=entry, push=False
        )
        return commit_outcome(landed_wrong_reason(result, flip=None))

    async def _push_branch(self) -> NodeResult:
        pushed = await push_branch(self._push_script, self._repo_root)
        return push_outcome(pushed, self._observations)


def commit_failure(error: CommitPointError | RecordError) -> Failed:
    if isinstance(error, CommitRefLockError):
        return Failed("infra", str(error))
    return Failed("agent", str(error))


def commit_outcome(landed_wrong: str | None) -> Completed:
    if landed_wrong is not None:
        return Completed(LANDED_WRONG_OUTCOME, landed_wrong)
    return Completed(COMMITTED_OUTCOME)


def push_outcome(pushed: PushResult, observations: Observations) -> Completed:
    if pushed.kind == "pushed":
        return Completed(PUSHED_OUTCOME)
    if pushed.kind == "failed":
        observations.add(
            "silent-failure",
            "A push node could not publish a landed commit",
            pushed.line,
            "the landed commit stays unpushed until the next push",
        )
        return Completed(PUSHED_OUTCOME)
    if pushed.kind == "held":
        return Completed(PUSH_HELD_OUTCOME, "\n".join(pushed.held_paths))
    if pushed.kind == "gone":
        return Completed(BRANCH_GONE_OUTCOME, pushed.line)
    raise PushPointError(f"push: refused: {pushed.line}")
