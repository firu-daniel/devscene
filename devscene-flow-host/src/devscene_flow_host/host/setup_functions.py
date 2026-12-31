"""The setup graph's function nodes as one GraphScene `FunctionHost`, `SetupFunctions`, with
`SETUP_FUNCTIONS`, the table of their step-mode outcomes.

The rule: each function runs one effect, checks before it acts, and is safe to run again.
- `check_task_prompt` is `plugin/commands/branch-start-plan-autonomous.md` → step 4's "Confirm the
  task prompt exists". It answers `Completed(PRESENT_OUTCOME)` when `task_prompt_path` is a regular
  file, else `Completed(MISSING_OUTCOME, <that path relative to repo_root, POSIX form>)`. It has no
  effect. The prompt is read from the worktree, not the main checkout: it is the run's own input,
  not a trust input.
- `check_review_file` answers `Completed(PRESENT_OUTCOME)` when `records/review_rounds.py` →
  `active_review_round` finds a round in the worktree, else
  `Completed(MISSING_OUTCOME, <review_path>)`. It has no effect.
- `check_docs_checklist` is `plugin/commands/branch-start-docs-autonomous.md` → step 4's "Confirm
  the checklist exists", the source of `DOCS_CHECKLIST`. It answers `Completed(PRESENT_OUTCOME)`
  when the checklist is a regular file in the worktree, else
  `Completed(MISSING_OUTCOME, <its repo-relative path>)`. It has no effect.
- `write_ledger` for the `task` engine answers `Completed(PRESENT_OUTCOME)` when
  `records/ledger.py` → `ledger_path` exists, computing no digest.
  Otherwise an empty `graph_files` is a `RecordError`; else it calls `host/ledger_creation.py` →
  `create_ledger` with the worktree's `read_config(repo_root).phases`, `remote_skipped` and
  `read_graph_hash(graph_files)`, and answers `Completed(WRITTEN_OUTCOME)`.
- `write_ledger` for the `user_review` engine calls `host/ledger_creation.py` →
  `write_round_ledger` with the same three values, an empty `graph_files` being the same
  `RecordError`. It answers `Completed(WRITTEN_OUTCOME)` when that wrote or replaced the ledger,
  and `Completed(PRESENT_OUTCOME)` when the ledger is already this round's.
- With `fixing_round`, the round whose fixes have begun, `write_ledger` for the `user_review` engine
  never calls `write_round_ledger`, which would drop that round's open fixes for a newer review
  file: it answers `Completed(PRESENT_OUTCOME)`, reading no graph file. That round's own review file
  missing is a `RecordError` naming it, since the screen would pass and the check after it refuse,
  without end.
- With `skips_interactive_tests`, which a headless drive sets, `write_ledger`, for either engine and
  whether the ledger was written or found, then calls `host/ledger_skips.py` →
  `skip_interactive_tests`, whatever `remote_skipped` holds, so an open interactive-test entry is
  marked skipped. Without it, as in a run typed in a terminal, that entry stays open, and one a
  headless drive marked skipped stays skipped. The outcome does not say whether the ledger was
  changed; `commit_ledger` follows either one and commits the change.
- `commit_ledger` is one `--artifact ledger` commit without `--push`. A non-`None`
  `landed_wrong_reason` answers `Completed(LANDED_WRONG_OUTCOME, <reason>)`, else
  `Completed(COMMITTED_OUTCOME)`, an exit-3 nothing-to-commit included.
- `check_tree` answers `Completed(MODIFIED_OUTCOME, <paths>)`, one repo-relative path per line, when
  `records/git_tracked.py` → `modified_tracked_files` names any file, else
  `Completed(UNMODIFIED_OUTCOME)`. It leaves out the branch's run reports record, and its
  improvement observations file unless `observations_edited` is given and returns `True`: the
  drive commits both when it ends, and the screen's reviewer session is noted in the observations
  before this check runs. `observations_edited` is called only when that file is among the
  modified ones. It also leaves out every path equal to one of `interrupted_paths` or under one,
  which an interrupted drive left modified; `WHOLE_TREE` among them leaves out every path. It has
  no effect.
- Around `write_ledger`, `commit_ledger` and `check_tree`: `CommitRefLockError` (wrapper exit 4) is
  `Failed("infra", <message>)` and is caught first; any other `CommitPointError`, or a
  `RecordError`, is `Failed("agent", <message>)`.
- Every `SCREEN_FUNCTIONS` name is delegated to one `ScreenFunctions` built over `repo_root`,
  `main_repo`, the main checkout, `state_dir`, `branch`, `engine`, `latch` and `screen_state` (a
  fresh `ScreenState()` when `None`).
- The commit wrapper comes from the main checkout, never the run copy. An unknown function raises
  `LookupError`; any other exception propagates.

Deliberately not covered:
- The park or fault a `missing` or a `modified` leads to, and the screen's reviewer dispatch and
  parks: `host/setup_run.py`'s.
- The graph nodes routing `write_ledger` and `commit_ledger`, and the drive passing `graph_files`
  and `remote_skipped` in.
- The ledger commit's push, which is not this node's: it is the drive-start publish of the `task`
  engine's planning row or the `user_review` engine's fix-planning row, so a drive whose setup row
  parks leaves the commit local until a later push.
- Which paths an interrupted drive may have left: `host/fix_plan_entry.py` → `interrupted_paths`
  while a round is planned, then `host/fix_item_entry.py` → `unfinished_fix`, and with no fix
  unfinished `host/open_ui_test_update.py` → `unfinished_update_paths`, and where it names none
  `host/open_test_round_fix.py` → `unfinished_test_round_fix`, then `host/open_review_gates.py` →
  `unfinished_gate_fix`, and with neither fix unfinished its `unfinished_gate_paths`, and where it
  names none
  `host/open_docs_step.py` → `unfinished_docs_paths`; and once the round is complete,
  `host/end_of_run_record.py` → `unfinished_end_of_run`.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    commit_artifact,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.ledger_creation import create_ledger, write_round_ledger
from devscene_flow_host.host.ledger_skips import skip_interactive_tests
from devscene_flow_host.host.observations import observations_path
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.screen_functions import (
    SCREEN_FUNCTIONS,
    ScreenFunctions,
    ScreenState,
)
from devscene_flow_host.host.screened_prompt import REVIEW_MISSING_CAUSE
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST, TASK_PROMPT
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import modified_tracked_files
from devscene_flow_host.records.graph_hash import read_graph_hash
from devscene_flow_host.records.ledger import TASK_ENGINE, USER_REVIEW_ENGINE, ledger_path
from devscene_flow_host.records.review_rounds import (
    active_review_round,
    has_review_round,
    review_path,
    round_review_path,
)
from devscene_flow_host.records.run_reports import run_reports_path

CHECK_TASK_PROMPT: Final = "check_task_prompt"
CHECK_REVIEW_FILE: Final = "check_review_file"
CHECK_DOCS_CHECKLIST: Final = "check_docs_checklist"
WRITE_LEDGER: Final = "write_ledger"
COMMIT_LEDGER: Final = "commit_ledger"
CHECK_TREE: Final = "check_tree"
PRESENT_OUTCOME: Final = "present"
MISSING_OUTCOME: Final = "missing"
WRITTEN_OUTCOME: Final = "written"
UNMODIFIED_OUTCOME: Final = "unmodified"
MODIFIED_OUTCOME: Final = "modified"
# The repository root as an interrupted path.
WHOLE_TREE: Final = "."
SETUP_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        CHECK_TASK_PROMPT: PRESENT_OUTCOME,
        CHECK_REVIEW_FILE: PRESENT_OUTCOME,
        CHECK_DOCS_CHECKLIST: PRESENT_OUTCOME,
        WRITE_LEDGER: WRITTEN_OUTCOME,
        COMMIT_LEDGER: COMMITTED_OUTCOME,
        CHECK_TREE: UNMODIFIED_OUTCOME,
        **SCREEN_FUNCTIONS,
    }
)
_LEDGER_ARTIFACT: Final = "ledger"
_NO_GRAPH_FILES: Final = "no graph files to hash for the ledger's graph-hash line"


def task_prompt_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / TASK_PROMPT.format(state_dir=state_dir, branch=branch)


class SetupFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        latch: HeldPushLatch,
        engine: str = TASK_ENGINE,
        screen_state: ScreenState | None = None,
        graph_files: Sequence[tuple[str, Path]] = (),
        remote_skipped: Sequence[str] = (),
        interrupted_paths: Sequence[str] = (),
        skips_interactive_tests: bool = True,
        observations_edited: Callable[[], bool] | None = None,
        fixing_round: int | None = None,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._engine = engine
        self._graph_files = tuple(graph_files)
        self._remote_skipped = tuple(remote_skipped)
        self._interrupted_paths = tuple(interrupted_paths)
        self._skips_interactive_tests = skips_interactive_tests
        self._observations_edited = observations_edited
        self._fixing_round = fixing_round
        self._screen = ScreenFunctions(
            repo_root=repo_root,
            main_repo=main_repo,
            state_dir=state_dir,
            branch=branch,
            engine=engine,
            state=ScreenState() if screen_state is None else screen_state,
            latch=latch,
        )

    def provides(self, function: str) -> bool:
        return function in SETUP_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in SETUP_FUNCTIONS:
            raise LookupError(f"SetupFunctions provides no function '{call.function}'")
        if call.function in SCREEN_FUNCTIONS:
            return await self._screen.run(call)
        if call.function in (WRITE_LEDGER, COMMIT_LEDGER, CHECK_TREE):
            try:
                if call.function == WRITE_LEDGER:
                    return await self._write_ledger()
                if call.function == CHECK_TREE:
                    return await asyncio.to_thread(self._check_tree)
                return await self._commit_ledger()
            except CommitRefLockError as error:
                return Failed("infra", str(error))
            except (CommitPointError, RecordError) as error:
                return Failed("agent", str(error))
        if call.function == CHECK_REVIEW_FILE:
            return self._check_review_file()
        if call.function == CHECK_DOCS_CHECKLIST:
            return self._check_docs_checklist()
        path = task_prompt_path(self._repo_root, self._state_dir, self._branch)
        if path.is_file():
            return Completed(PRESENT_OUTCOME)
        return Completed(MISSING_OUTCOME, path.relative_to(self._repo_root).as_posix())

    def _check_review_file(self) -> NodeResult:
        if active_review_round(self._repo_root, self._state_dir, self._branch) is None:
            return Completed(MISSING_OUTCOME, review_path(self._state_dir, self._branch))
        return Completed(PRESENT_OUTCOME)

    def _check_docs_checklist(self) -> NodeResult:
        checklist = DOCS_CHECKLIST.format(state_dir=self._state_dir, branch=self._branch)
        if (self._repo_root / checklist).is_file():
            return Completed(PRESENT_OUTCOME)
        return Completed(MISSING_OUTCOME, checklist)

    async def _write_ledger(self) -> NodeResult:
        written = await self._ensure_ledger()
        if self._skips_interactive_tests:
            await asyncio.to_thread(
                skip_interactive_tests, self._repo_root, self._state_dir, self._branch, self._engine
            )
        return Completed(WRITTEN_OUTCOME if written else PRESENT_OUTCOME)

    async def _ensure_ledger(self) -> bool:
        if self._engine == USER_REVIEW_ENGINE:
            if self._fixing_round is not None:
                self._require_own_review(self._fixing_round)
                return False
            if not self._graph_files:
                raise RecordError(_NO_GRAPH_FILES)
            return await asyncio.to_thread(self._write_round_ledger)
        if ledger_path(self._repo_root, self._state_dir, self._branch).exists():
            return False
        if not self._graph_files:
            raise RecordError(_NO_GRAPH_FILES)
        await asyncio.to_thread(self._create_ledger)
        return True

    def _require_own_review(self, number: int) -> None:
        if not has_review_round(self._repo_root, self._state_dir, self._branch, number):
            path = round_review_path(self._state_dir, self._branch, number)
            raise RecordError(REVIEW_MISSING_CAUSE.format(path=path))

    def _create_ledger(self) -> None:
        create_ledger(
            self._repo_root,
            self._state_dir,
            self._branch,
            self._engine,
            phases=read_config(self._repo_root).phases,
            remote_skipped=self._remote_skipped,
            digest=read_graph_hash(self._graph_files),
        )

    def _write_round_ledger(self) -> bool:
        return write_round_ledger(
            self._repo_root,
            self._state_dir,
            self._branch,
            phases=read_config(self._repo_root).phases,
            remote_skipped=self._remote_skipped,
            digest=read_graph_hash(self._graph_files),
        )

    def _check_tree(self) -> NodeResult:
        observations, run_reports = (
            path.relative_to(self._repo_root).as_posix()
            for path in (
                observations_path(self._repo_root, self._state_dir, self._branch),
                run_reports_path(self._repo_root, self._state_dir, self._branch),
            )
        )
        changed = modified_tracked_files(self._repo_root)
        committed_by_the_drive = {run_reports}
        if observations in changed and not self._user_edited_observations():
            committed_by_the_drive.add(observations)
        modified = [
            rel
            for rel in changed
            if rel not in committed_by_the_drive and not self._left_by_an_interrupted_drive(rel)
        ]
        if modified:
            return Completed(MODIFIED_OUTCOME, "\n".join(modified))
        return Completed(UNMODIFIED_OUTCOME)

    def _user_edited_observations(self) -> bool:
        return self._observations_edited is not None and self._observations_edited()

    def _left_by_an_interrupted_drive(self, rel: str) -> bool:
        return any(
            path in (WHOLE_TREE, rel) or rel.startswith(path.rstrip("/") + "/")
            for path in self._interrupted_paths
        )

    async def _commit_ledger(self) -> NodeResult:
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_ARTIFACT,
            push=False,
        )
        reason = landed_wrong_reason(result, flip=None)
        if reason is not None:
            return Completed(LANDED_WRONG_OUTCOME, reason)
        return Completed(COMMITTED_OUTCOME)
