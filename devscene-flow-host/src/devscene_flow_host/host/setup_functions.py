"""The setup graph's function nodes as one GraphScene `FunctionHost`, `SetupFunctions`, with
`SETUP_FUNCTIONS`, the table of their step-mode outcomes.

The rule: `check_task_prompt` is `plugin/commands/branch-start-plan-autonomous.md` → step 4's
"Confirm the task prompt exists". It answers `Completed(PRESENT_OUTCOME)` when
`task_prompt_path` is a regular file, else `Completed(MISSING_OUTCOME, <that path relative to
repo_root, POSIX form>)`. It has no effect, so a re-run is always safe. The prompt is read from
the worktree, not the main checkout: it is the run's own input, not a trust input. Every
`SCREEN_FUNCTIONS` name is delegated to one `ScreenFunctions` built over `repo_root`, `main_repo`
(`repo_root` when `None`), `state_dir`, `branch`, `engine` and `screen_state` (a fresh
`ScreenState()` when `None`). An unknown function raises `LookupError`; any other exception
propagates.

Deliberately not covered:
- The park a `missing` leads to, and the screen's reviewer dispatch and parks:
  `host/setup_run.py`'s.
- Step 4's run-mode parse.
"""

from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.agent_prompts import PROMPT_PATH_TEMPLATE
from devscene_flow_host.host.screen_functions import (
    SCREEN_FUNCTIONS,
    ScreenFunctions,
    ScreenState,
)

CHECK_TASK_PROMPT: Final = "check_task_prompt"
PRESENT_OUTCOME: Final = "present"
MISSING_OUTCOME: Final = "missing"
SETUP_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {CHECK_TASK_PROMPT: PRESENT_OUTCOME, **SCREEN_FUNCTIONS}
)


def task_prompt_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / PROMPT_PATH_TEMPLATE.format(state_dir=state_dir, branch=branch)


class SetupFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        main_repo: Path | None = None,
        engine: str = "task",
        screen_state: ScreenState | None = None,
    ) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._screen = ScreenFunctions(
            repo_root=repo_root,
            main_repo=repo_root if main_repo is None else main_repo,
            state_dir=state_dir,
            branch=branch,
            engine=engine,
            state=ScreenState() if screen_state is None else screen_state,
        )

    def provides(self, function: str) -> bool:
        return function in SETUP_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in SETUP_FUNCTIONS:
            raise LookupError(f"SetupFunctions provides no function '{call.function}'")
        if call.function in SCREEN_FUNCTIONS:
            return await self._screen.run(call)
        path = task_prompt_path(self._repo_root, self._state_dir, self._branch)
        if path.is_file():
            return Completed(PRESENT_OUTCOME)
        return Completed(MISSING_OUTCOME, path.relative_to(self._repo_root).as_posix())
