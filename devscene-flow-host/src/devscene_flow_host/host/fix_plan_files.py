"""Which uncommitted files of a user-review round's fix planning are the user's own and which are
the run's, in a round typed in a terminal: `fix_plan_run_files`, `read_fix_plan_start`, and
`GuardedFixPlanFunctions`, which keeps a fix-planning commit off the user's files.

The rule:
- `host/run_files.py` owns the judgement, its three situations, the record's shape and what cannot
  be told apart. This module gives it the fix-planning row's `RunFiles`, over the graph bound to the
  round (`host/fix_plan_graph.py` → `bind_review_round`).
- The kinds' paths are what each commit stages, as
  `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact` lists it, less the review file in
  `fix-plan`.
- The writer's paths are `host/fix_plan_dispatch.py` → `writer_files`, which names the round's notes
  and answers record one by one, as they are on disk and at `HEAD`. So a caller builds the
  `RunFiles` anew for each judgement and each `vouch`: one built earlier misses a file written
  since. A gate's path is its findings folder of the round.
- The caller calls `read_fix_plan_start` before the walk is started or continued. It is `read_start`
  but for a walk another route left where `host/fix_plan_entry.py` → `interrupted_paths` is `()`:
  that route had committed everything, so the situation is `unknown` and every changed file is the
  user's.
- Branch `b`'s record is
  `<repo_root>/<stateDir>/.flow_walker_state/fix_plan_files/<quote(b, safe="")>.json`.
- `GuardedFixPlanFunctions` answers `Failed("agent", …)` for a commit that would hold a file of the
  user's, or whose check raised, and does not run it. Before `commit_fix_plan` it then calls
  `before_final_commit`, whose exception propagates with nothing committed. Every other function
  passes through.

Deliberately not covered:
- A changed review file, which `commit_fix_plan` stages: `before_final_commit` is the caller's check
  of it.
- A hand edit of the flow-progress ledger, as in `host/planning_files.py`.
- What `host/run_files.py` leaves out.
"""

import asyncio
from collections.abc import Callable, Collection, Mapping
from dataclasses import replace
from functools import partial
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Final

from graphscene import Call, DispatchNode, Failed, FlowGraph, FunctionHost, NodeResult, Walker

from devscene_flow_host.host.fix_plan_dispatch import writer_files
from devscene_flow_host.host.fix_plan_entry import interrupted_paths
from devscene_flow_host.host.fix_plan_functions import (
    COMMIT_FIX_PLAN,
    COMMIT_FIX_PLAN_DRAFT,
    COMMIT_FIX_PLAN_ROUND,
    COMMIT_LESSONS,
    FIX_PLAN_ARTIFACT,
    FIX_PLAN_ROUND_ARTIFACT,
    FIX_PLAN_ROUND_PARTIAL_ARTIFACT,
    LESSONS_ARTIFACT,
)
from devscene_flow_host.host.fix_plan_graph import FILES_PATH, INDEX_PATH, WRITER_NODE
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.run_files import (
    RunFiles,
    RunStart,
    read_start,
    users_files,
    users_files_refusal,
)
from devscene_flow_host.records.branch_artifacts import LESSONS_PATH, PLAN_REVISIONS_FOLDER
from devscene_flow_host.records.machine_paths import machine_path_cleaner

FIX_PLAN_FILES_DIRECTORY: Final = "fix_plan_files"
UNCHECKED_FILES_CAUSE: Final = "the fix plan's files could not be checked for your changes: {cause}"

_GUARDED_KINDS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_LESSONS: LESSONS_ARTIFACT,
        COMMIT_FIX_PLAN_DRAFT: FIX_PLAN_ROUND_PARTIAL_ARTIFACT,
        COMMIT_FIX_PLAN_ROUND: FIX_PLAN_ROUND_ARTIFACT,
        COMMIT_FIX_PLAN: FIX_PLAN_ARTIFACT,
    }
)


def fix_plan_run_files(
    graph: FlowGraph, repo_root: Path, state_dir: str, branch: str, review_round: int
) -> RunFiles:
    plan = tuple(
        render_path(graph.paths[key], state_dir, branch) for key in (INDEX_PATH, FILES_PATH)
    )
    revisions = render_path(PLAN_REVISIONS_FOLDER, state_dir, branch)
    gates = {
        name: render_path(node.findings_folder, state_dir, branch)
        for name, node in graph.nodes.items()
        if isinstance(node, DispatchNode) and node.findings_folder is not None
    }
    round_paths = (*plan, *gates.values(), revisions)
    # The final commit stages each gate's folder of every round.
    every_round = tuple(f"{PurePosixPath(folder).parent}/" for folder in gates.values())
    return RunFiles(
        flow=graph.flow,
        directory=FIX_PLAN_FILES_DIRECTORY,
        commit_paths={
            LESSONS_ARTIFACT: (render_path(LESSONS_PATH, state_dir, branch),),
            FIX_PLAN_ROUND_ARTIFACT: round_paths,
            FIX_PLAN_ROUND_PARTIAL_ARTIFACT: round_paths,
            FIX_PLAN_ARTIFACT: (*plan, *every_round, revisions),
        },
        node_paths={
            WRITER_NODE: writer_files(graph, repo_root, state_dir, branch, review_round),
            **{name: (folder,) for name, folder in gates.items()},
        },
    )


def read_fix_plan_start(
    walker: Walker, repo_root: Path, state_dir: str, branch: str, review_round: int
) -> RunStart:
    files = fix_plan_run_files(walker.graph, repo_root, state_dir, branch, review_round)
    start = read_start(files, repo_root, state_dir, branch)
    if start.situation == "other_route" and not interrupted_paths(walker, state_dir, branch):
        return replace(start, situation="unknown")
    return start


class GuardedFixPlanFunctions:
    """`taken` is read at each call, so the caller may pass a set it still adds to.
    `before_final_commit` runs in a thread."""

    def __init__(
        self,
        inner: FunctionHost,
        start: RunStart,
        *,
        graph: FlowGraph,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        home: str | None,
        taken: Collection[str],
        before_final_commit: Callable[[], None],
    ) -> None:
        self._inner = inner
        self._start = start
        self._graph = graph
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._taken = taken
        self._before_final_commit = before_final_commit
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        kind = _GUARDED_KINDS.get(call.function)
        if kind is not None:
            refusal = await users_files_refusal(
                partial(self._users_files, kind),
                unchecked_cause=UNCHECKED_FILES_CAUSE,
                take_out_paths=self._take_out_paths,
            )
            if refusal is not None:
                return Failed("agent", refusal)
        if call.function == COMMIT_FIX_PLAN:
            await asyncio.to_thread(self._before_final_commit)
        return await self._inner.run(call)

    def _users_files(self, kind: str) -> tuple[str, ...]:
        repo_root, state_dir, branch = self._repo_root, self._state_dir, self._branch
        files = fix_plan_run_files(self._graph, repo_root, state_dir, branch, self._review_round)
        return users_files(
            files, repo_root, state_dir, branch, self._start, kind=kind, taken=self._taken
        )
