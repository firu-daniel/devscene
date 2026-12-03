"""The rule this file exists to enforce: `check_task_prompt` has no effect, and answers
`Completed("present")` only for a regular file at `PROMPT_PATH_TEMPLATE`'s rendered path, and
`Completed("missing", <that path relative to the repository root>)` otherwise; `SETUP_FUNCTIONS`
is `check_task_prompt` and the six screen functions, and `SetupFunctions` provides exactly those,
delegates each screen function to its `ScreenFunctions` — over `repo_root` as the main checkout
when none is given — and raises `LookupError` for any other function.

Every prompt is planted under `tmp_path`, and the screen script is `drive_scripts.py`'s fake.
Every expected value is a literal written from the task plan's contract, never taken from the code
under test.

Deliberately not covered:
- The park a `missing` leads to: `tests/test_setup_run.py`.
- Each screen function's outcomes: `tests/test_screen_functions.py`.
"""

import asyncio
import json
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed

from devscene_flow_host.host.screen_functions import ScreenState, ScreenTarget
from devscene_flow_host.host.setup_functions import SETUP_FUNCTIONS, SetupFunctions
from drive_scripts import plant_screen_script, screen_record

_PROMPT = "state/task_prompts/feat_x_task_prompt.md"
_SHA = "a" * 64
_SCREEN_FUNCTIONS = (
    "screen_plan",
    "screen_park",
    "screen_verdict",
    "record_screened",
    "commit_screened",
    "commit_rescreened",
)


def _host(root: Path) -> SetupFunctions:
    return SetupFunctions(repo_root=root, state_dir="state", branch="feat_x")


def _call(function: str) -> Call:
    return Call("check_task_prompt", function, MappingProxyType({}), {}, (), ())


def _plant_config(root: Path, scripts_dir: str) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": "state", "scriptsDir": scripts_dir}),
        encoding="utf-8",
    )


def test_a_planted_prompt_is_present(tmp_path: Path) -> None:
    prompt = tmp_path / _PROMPT
    prompt.parent.mkdir(parents=True)
    prompt.write_text("# Task\n")

    result = asyncio.run(_host(tmp_path).run(_call("check_task_prompt")))

    assert result == Completed("present")


def test_an_absent_prompt_is_missing_with_its_repo_relative_path(tmp_path: Path) -> None:
    result = asyncio.run(_host(tmp_path).run(_call("check_task_prompt")))

    assert result == Completed("missing", "state/task_prompts/feat_x_task_prompt.md")
    assert not (tmp_path / "state").exists()


def test_a_directory_at_the_prompt_path_is_missing(tmp_path: Path) -> None:
    (tmp_path / _PROMPT).mkdir(parents=True)

    result = asyncio.run(_host(tmp_path).run(_call("check_task_prompt")))

    assert result == Completed("missing", "state/task_prompts/feat_x_task_prompt.md")


def test_the_table_is_check_task_prompt_and_the_six_screen_functions() -> None:
    assert dict(SETUP_FUNCTIONS) == {
        "check_task_prompt": "present",
        "screen_plan": "clear",
        "screen_park": "parked",
        "screen_verdict": "safe",
        "record_screened": "recorded",
        "commit_screened": "committed",
        "commit_rescreened": "clean",
    }


def test_exactly_the_table_is_provided(tmp_path: Path) -> None:
    host = _host(tmp_path)

    assert host.provides("check_task_prompt")
    for function in _SCREEN_FUNCTIONS:
        assert host.provides(function)
    assert not host.provides("commit_plan_round")
    assert not host.provides("")


def test_an_unknown_function_raises_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError):
        asyncio.run(_host(tmp_path).run(_call("commit_plan_round")))


def test_with_no_main_repo_the_screen_runs_the_repo_roots_script(tmp_path: Path) -> None:
    root = tmp_path / "root"
    _plant_config(root, "scripts")
    plant_screen_script(root / "scripts", tmp_path / "records")

    result = asyncio.run(_host(root).run(_call("screen_plan")))

    assert result == Completed("clear")
    assert screen_record(tmp_path / "records") == [
        "prompt-injection-screen.sh plan --branch feat_x --engine task"
    ]


def test_the_given_main_repo_engine_and_screen_state_reach_the_screen(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    main = tmp_path / "main"
    _plant_config(main, "tools")
    plant_screen_script(
        main / "tools", tmp_path / "records", plan=f"screen {_PROMPT} {_SHA}\nplan: screen 1"
    )
    state = ScreenState()
    host = SetupFunctions(
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        main_repo=main,
        engine="user_review",
        screen_state=state,
    )

    result = asyncio.run(host.run(_call("screen_plan")))

    assert result == Completed("screen")
    assert state.target == ScreenTarget(_PROMPT, _SHA)
    assert screen_record(tmp_path / "records") == [
        "prompt-injection-screen.sh plan --branch feat_x --engine user_review"
    ]
