"""The setup graph's function node as one GraphScene `FunctionHost`, `SetupFunctions`, with
`SETUP_FUNCTIONS`, the table of its step-mode outcome.

The rule: `check_task_prompt` is `plugin/commands/branch-start-plan-autonomous.md` → step 4's
"Confirm the task prompt exists". It answers `Completed(PRESENT_OUTCOME)` when
`task_prompt_path` is a regular file, else `Completed(MISSING_OUTCOME, <that path relative to
repo_root, POSIX form>)`. It has no effect, so a re-run is always safe. The prompt is read from
the worktree, not the main checkout: it is the run's own input, not a trust input. An unknown
function raises `LookupError`; any other exception propagates.

Deliberately not covered:
- The park a `missing` leads to: `host/setup_run.py`'s.
- Step 4's run-mode parse and its prompt-injection screen.
"""

from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.agent_prompts import PROMPT_PATH_TEMPLATE

CHECK_TASK_PROMPT: Final = "check_task_prompt"
PRESENT_OUTCOME: Final = "present"
MISSING_OUTCOME: Final = "missing"
SETUP_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType({CHECK_TASK_PROMPT: PRESENT_OUTCOME})


def task_prompt_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    return repo_root / PROMPT_PATH_TEMPLATE.format(state_dir=state_dir, branch=branch)


class SetupFunctions:
    def __init__(self, *, repo_root: Path, state_dir: str, branch: str) -> None:
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch

    def provides(self, function: str) -> bool:
        return function in SETUP_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in SETUP_FUNCTIONS:
            raise LookupError(f"SetupFunctions provides no function '{call.function}'")
        path = task_prompt_path(self._repo_root, self._state_dir, self._branch)
        if path.is_file():
            return Completed(PRESENT_OUTCOME)
        return Completed(MISSING_OUTCOME, path.relative_to(self._repo_root).as_posix())
