"""The rule this file exists to enforce: `check_task_prompt` has no effect, and answers
`Completed("present")` only for a regular file at `PROMPT_PATH_TEMPLATE`'s rendered path, and
`Completed("missing", <that path relative to the repository root>)` otherwise; `SetupFunctions`
provides only `check_task_prompt` and raises `LookupError` for any other function.

Every prompt is planted under `tmp_path`. Every expected value is a literal written from the task
plan's contract, never taken from the code under test.

Deliberately not covered:
- The park a `missing` leads to: `tests/test_setup_run.py`.
"""

import asyncio
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed

from devscene_flow_host.host.setup_functions import SetupFunctions

_PROMPT = "state/task_prompts/feat_x_task_prompt.md"


def _host(root: Path) -> SetupFunctions:
    return SetupFunctions(repo_root=root, state_dir="state", branch="feat_x")


def _call(function: str) -> Call:
    return Call("check_task_prompt", function, MappingProxyType({}), {}, (), ())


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


def test_only_check_task_prompt_is_provided(tmp_path: Path) -> None:
    host = _host(tmp_path)

    assert host.provides("check_task_prompt")
    assert not host.provides("commit_plan_round")
    assert not host.provides("")


def test_an_unknown_function_raises_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError):
        asyncio.run(_host(tmp_path).run(_call("commit_plan_round")))
