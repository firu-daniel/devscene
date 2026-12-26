"""Which uncommitted plan and review files are the user's own and which are the run's, in a task run
typed in a terminal: `users_planning_files`, `vouch`, the per-branch record between two calls, and
`GuardedPlanningFunctions`, which keeps a planning commit off the user's files.

The rule:
- `host/run_files.py` owns the judgement, its three situations, the record's shape and what cannot
  be told apart. This module gives it the planning row's `RunFiles`.
- `PLANNING_COMMIT_PATHS` is a copy of what each planning commit stages, as
  `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact` lists it. Only files under these
  paths are judged. `_NODE_PATHS` is what each dispatch node's agent writes.
- The caller calls `read_planning_start` before the walk is started or continued.
- Branch `b`'s record is
  `<repo_root>/<stateDir>/.flow_walker_state/planning_files/<quote(b, safe="")>.json`.
- `GuardedPlanningFunctions` answers `Failed("agent", …)` for a planning commit that would hold a
  file of the user's, or whose check raised, and does not run it. Every other function passes
  through.

Deliberately not covered:
- A hand edit of the flow-progress ledger: the ledger is the run's own record, and its documented
  repair is such an edit.
- What `host/run_files.py` leaves out.
"""

from collections.abc import Collection, Mapping
from functools import partial
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Failed, FunctionHost, NodeResult

from devscene_flow_host.host import run_files
from devscene_flow_host.host.phases import PLANNING_PHASE
from devscene_flow_host.host.planning_entry import (
    PLAN_WRITER_ENTRY,
    UI_REVIEW_ENTRY,
    UI_WRITER_ENTRY,
)
from devscene_flow_host.host.planning_functions import (
    COMMIT_PLAN_ROUND,
    COMMIT_TASK_PLAN,
    COMMIT_UI_TEST_PLAN,
)
from devscene_flow_host.records.branch_artifacts import (
    ARCHITECTURE_PLAN_REVIEWS,
    PARITY_PLAN_REVIEWS,
    PLAN_REVISIONS_FOLDER,
    STORY_PATH,
    TASK_PLAN_REVIEWS,
    TASK_PLANS_FOLDER,
    UI_TEST_FILES_TEMPLATE,
    UI_TEST_INDEX,
    UI_TEST_PLAN_REVIEWS,
)
from devscene_flow_host.records.machine_paths import machine_path_cleaner

PLANNING_FILES_DIRECTORY: Final = "planning_files"
USERS_FILES_CAUSE: Final = run_files.USERS_FILES_CAUSE
UNCHECKED_FILES_CAUSE: Final = "the plan files could not be checked for your changes: {cause}"

PlanningFiles = run_files.RunFilesRecord
PlanningStart = run_files.RunStart

_PLAN_ROUND_PATHS: Final = (
    STORY_PATH,
    TASK_PLANS_FOLDER,
    TASK_PLAN_REVIEWS,
    PARITY_PLAN_REVIEWS,
    ARCHITECTURE_PLAN_REVIEWS,
    PLAN_REVISIONS_FOLDER,
)
PLANNING_COMMIT_PATHS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        "plan-round": _PLAN_ROUND_PATHS,
        "plan-round-partial": _PLAN_ROUND_PATHS,
        "task-plan": (*_PLAN_ROUND_PATHS, UI_TEST_PLAN_REVIEWS),
        "ui-test-plan": (UI_TEST_INDEX, UI_TEST_FILES_TEMPLATE),
    }
)
_NODE_PATHS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        PLAN_WRITER_ENTRY: (STORY_PATH, TASK_PLANS_FOLDER, PLAN_REVISIONS_FOLDER),
        "business_parity_review": (PARITY_PLAN_REVIEWS,),
        "architecture_review": (ARCHITECTURE_PLAN_REVIEWS,),
        "plan_review": (TASK_PLAN_REVIEWS,),
        UI_WRITER_ENTRY: (UI_TEST_INDEX, UI_TEST_FILES_TEMPLATE),
        UI_REVIEW_ENTRY: (UI_TEST_PLAN_REVIEWS,),
    }
)
_GUARDED_KINDS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_PLAN_ROUND: "plan-round",
        COMMIT_UI_TEST_PLAN: "ui-test-plan",
        COMMIT_TASK_PLAN: "task-plan",
    }
)


def planning_files_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    files = _planning_run_files(state_dir, branch)
    return run_files.run_files_path(files, repo_root, state_dir, branch)


class PlanningFilesStore(run_files.RunFilesStore):
    """Branch `branch`'s planning files record."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        super().__init__(_planning_run_files(state_dir, branch), repo_root, state_dir, branch)


def read_planning_start(repo_root: Path, state_dir: str, branch: str) -> PlanningStart:
    files = _planning_run_files(state_dir, branch)
    return run_files.read_start(files, repo_root, state_dir, branch)


def users_planning_files(
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: PlanningStart,
    *,
    kind: str,
    taken: Collection[str],
) -> tuple[str, ...]:
    """`taken` is the nodes whose agents' returns this call took."""
    files = _planning_run_files(state_dir, branch)
    return run_files.users_files(files, repo_root, state_dir, branch, start, kind=kind, taken=taken)


def vouch(
    repo_root: Path,
    state_dir: str,
    branch: str,
    start: PlanningStart,
    *,
    out: Collection[str],
    taken: Collection[str],
) -> None:
    files = _planning_run_files(state_dir, branch)
    run_files.vouch(files, repo_root, state_dir, branch, start, out=out, taken=taken)


class GuardedPlanningFunctions:
    """`taken` is read at each call, so the caller may pass a set it still adds to."""

    def __init__(
        self,
        inner: FunctionHost,
        start: PlanningStart,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        taken: Collection[str],
    ) -> None:
        self._inner = inner
        self._users_files = partial(
            users_planning_files, repo_root, state_dir, branch, start, taken=taken
        )
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        kind = _GUARDED_KINDS.get(call.function)
        if kind is not None:
            refusal = await run_files.users_files_refusal(
                partial(self._users_files, kind=kind),
                unchecked_cause=UNCHECKED_FILES_CAUSE,
                take_out_paths=self._take_out_paths,
            )
            if refusal is not None:
                return Failed("agent", refusal)
        return await self._inner.run(call)


def _planning_run_files(state_dir: str, branch: str) -> run_files.RunFiles:
    return run_files.RunFiles(
        flow=PLANNING_PHASE.flow,
        directory=PLANNING_FILES_DIRECTORY,
        commit_paths=_filled(PLANNING_COMMIT_PATHS, state_dir, branch),
        node_paths=_filled(_NODE_PATHS, state_dir, branch),
    )


def _filled(
    templates: Mapping[str, tuple[str, ...]], state_dir: str, branch: str
) -> dict[str, tuple[str, ...]]:
    return {
        name: tuple(path.format(state_dir=state_dir, branch=branch) for path in paths)
        for name, paths in templates.items()
    }
