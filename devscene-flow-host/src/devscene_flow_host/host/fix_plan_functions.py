"""The fix-planning graph's function nodes as one GraphScene `FunctionHost`, `FixPlanFunctions`,
with `FIX_PLAN_FUNCTIONS`, the table of their step-mode outcomes, and `commit_review_round`, a
fix-plan round's commit.

The rule:
- Every commit a function makes goes through `commit_artifact` with `push=False`; the push is the
  `push_branch` node the graph routes to. `<n>` below is the user-review round, `review_round`, and
  `<k>` the review round inside it.
- `commit_review_round` is the one place a fix-plan round's commit is made: `fix-plan-round --round
  <n> --iteration <k>`, or `fix-plan-round-partial` when `partial`, with `--flip` when given and
  `--push` only when asked.
- `commit_lessons` is a `lessons` commit.
- `commit_fix_plan_draft` is a partial round commit whose `<k>` is one past the highest
  `review_<k>.md` in the findings folders of the graph's dispatch nodes, `0` with none: the number
  the review that follows takes. The draft is committed before that review because a plan counts as
  written only once it is in `HEAD`: a stop, a pause or a lost session during the review then never
  costs a written plan.
- `commit_fix_plan_round` is a round commit whose `<k>` is the number of the last `RoundPassage` in
  `Call.passed`, with `--flip <args.flip>` when the node gives one. A call carrying no
  `RoundPassage` is `Failed("agent", …)`.
- `commit_fix_plan` is `fix-plan --round <n> --flip <args.flip>`; a call giving no flip is
  `Failed("agent", …)`.
- An `args.flip` outside `FIX_PLANNING_ENTRIES` is `Failed("agent", …)`, before any effect.
- Results are mapped by `host/planning_functions.py` → `commit_failure`, `commit_outcome` and
  `push_outcome`, so nothing to commit is `committed`, and a refused push's `PushPointError`
  propagates. An unknown function raises `LookupError`; any other exception propagates.
- The graph is bound to the user-review round: its findings folders hold no placeholder but
  `{state_dir}` and `{branch}`. The wrapper and the push script are the caller's, resolved in the
  main checkout; this module resolves no script or path from the run copy's configuration.

Deliberately not covered:
- Binding the graph to a round, and which call runs when: the caller's.
- The last failed round's commit when the limit is reached, and a halt's partial commit: no node
  makes either, so the module acting on the walk's exit calls `commit_review_round`.
"""

import asyncio
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, DispatchNode, Failed, FlowGraph, NodeResult, RoundPassage

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitResult,
    commit_artifact,
    landed_wrong_reason,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    FLIP_ARG,
    PUSH_BRANCH,
    PUSHED_OUTCOME,
    commit_failure,
    commit_outcome,
    push_outcome,
)
from devscene_flow_host.host.push_points import PushPointError, push_branch
from devscene_flow_host.records.ledger import FIX_PLANNING_ENTRIES
from devscene_flow_host.records.round_files import next_review_index

COMMIT_LESSONS: Final = "commit_lessons"
COMMIT_FIX_PLAN_DRAFT: Final = "commit_fix_plan_draft"
COMMIT_FIX_PLAN_ROUND: Final = "commit_fix_plan_round"
COMMIT_FIX_PLAN: Final = "commit_fix_plan"
FIX_PLAN_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_LESSONS: COMMITTED_OUTCOME,
        COMMIT_FIX_PLAN_DRAFT: COMMITTED_OUTCOME,
        COMMIT_FIX_PLAN_ROUND: COMMITTED_OUTCOME,
        COMMIT_FIX_PLAN: COMMITTED_OUTCOME,
        PUSH_BRANCH: PUSHED_OUTCOME,
    }
)
LESSONS_ARTIFACT: Final = "lessons"
FIX_PLAN_ARTIFACT: Final = "fix-plan"
FIX_PLAN_ROUND_ARTIFACT: Final = "fix-plan-round"
FIX_PLAN_ROUND_PARTIAL_ARTIFACT: Final = "fix-plan-round-partial"


async def commit_review_round(
    wrapper: Path,
    repo_root: Path,
    review_round: int,
    iteration: int,
    *,
    partial: bool,
    flip: str | None = None,
    push: bool,
) -> CommitResult:
    return await commit_artifact(
        wrapper,
        repo_root,
        FIX_PLAN_ROUND_PARTIAL_ARTIFACT if partial else FIX_PLAN_ROUND_ARTIFACT,
        round_number=review_round,
        iteration=iteration,
        flip=flip,
        push=push,
    )


class FixPlanFunctions:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        commit_wrapper: Path,
        push_script: Path,
        observations: Observations,
    ) -> None:
        self._repo_root = repo_root
        self._review_round = review_round
        self._wrapper = commit_wrapper
        self._push_script = push_script
        self._observations = observations
        self._findings_folders = tuple(
            repo_root / render_path(node.findings_folder, state_dir, branch)
            for node in graph.nodes.values()
            if isinstance(node, DispatchNode) and node.findings_folder is not None
        )

    def provides(self, function: str) -> bool:
        return function in FIX_PLAN_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in FIX_PLAN_FUNCTIONS:
            raise LookupError(f"FixPlanFunctions provides no function '{call.function}'")
        try:
            return await self._run(call)
        except PushPointError:
            raise
        except CommitPointError as error:
            return commit_failure(error)

    async def _run(self, call: Call) -> NodeResult:
        if call.function == PUSH_BRANCH:
            pushed = await push_branch(self._push_script, self._repo_root)
            return push_outcome(pushed, self._observations)
        if call.function == COMMIT_LESSONS:
            result = await commit_artifact(
                self._wrapper, self._repo_root, LESSONS_ARTIFACT, push=False
            )
            return commit_outcome(landed_wrong_reason(result, flip=None))
        if call.function == COMMIT_FIX_PLAN_DRAFT:
            iteration = await asyncio.to_thread(self._next_review)
            return await self._commit_round(iteration, partial=True, flip=None)
        flip = call.args.get(FLIP_ARG)
        if flip not in FIX_PLANNING_ENTRIES and (
            flip is not None or call.function == COMMIT_FIX_PLAN
        ):
            return Failed("agent", f"{call.function} at '{call.node}' flips no fix-planning entry")
        if call.function == COMMIT_FIX_PLAN_ROUND:
            rounds = [passage for passage in call.passed if isinstance(passage, RoundPassage)]
            if not rounds:
                return Failed("agent", f"{call.function} at '{call.node}' carries no closed round")
            return await self._commit_round(rounds[-1].number, partial=False, flip=flip)
        result = await commit_artifact(
            self._wrapper,
            self._repo_root,
            FIX_PLAN_ARTIFACT,
            round_number=self._review_round,
            flip=flip,
            push=False,
        )
        return commit_outcome(landed_wrong_reason(result, flip=flip))

    def _next_review(self) -> int:
        return max((next_review_index(folder) for folder in self._findings_folders), default=0)

    async def _commit_round(self, iteration: int, *, partial: bool, flip: str | None) -> NodeResult:
        result = await commit_review_round(
            self._wrapper,
            self._repo_root,
            self._review_round,
            iteration,
            partial=partial,
            flip=flip,
            push=False,
        )
        return commit_outcome(landed_wrong_reason(result, flip=flip))
