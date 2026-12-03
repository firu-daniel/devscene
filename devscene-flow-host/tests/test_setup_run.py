"""The rule this file exists to enforce: `host/setup_run.py` → `run_setup` passes a present task
prompt; parks a missing one once, raised by `task_setup check_task_prompt`, and never writes a
second park while that one is unanswered — neither from its saved interrupt, which runs nothing
and narrates the still-parked line, nor from a fresh walk meeting a standing question; re-runs
the check once the park is answered, reporting the answered setup pair as consumed; and acts on
STOP and PAUSE as `stop` and `pause`. Every walk it saves stays in the setup flow's own store.

The graph is the real `cli/templates/scripts/flows/task_setup.graph.json`, read only. The
configuration, the clarifications and the task prompt are planted under `tmp_path`. Every
expected value is a literal written from the task plan's contract, never taken from the code
under test.

Deliberately not covered:
- A failed call's park text: `tests/test_call_failures.py`.
- The engine's use of the outcome: `tests/test_engine_run.py`.
"""

import asyncio
import json
from pathlib import Path
from typing import Final

from graphscene import load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.setup_run import SetupOutcome, SetupRequest, run_setup

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_setup.graph.json"
)
_BRANCH: Final = "feat_x"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_WALKS: Final = "state/.flow_walker_state"
_SETUP_WALK: Final = "task_setup/feat_x.json"
_RAISED_BY_LINE: Final = "Raised by: task_setup check_task_prompt (script-driven planning)"
_STILL_PARKED: Final = (
    "PARKED: feat_x — the park at check_task_prompt is still unanswered; no node ran"
)
_ALREADY_PARKED: Final = (
    "setup: the park raised by check_task_prompt is still unanswered; not written again"
)


def _plant(tmp_path: Path, *, prompt: bool) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": "state", "scriptsDir": "bin"}),
        encoding="utf-8",
    )
    (root / _CLARIFICATIONS).mkdir(parents=True)
    if prompt:
        _write(root / _PROMPT, "# Task\n")
    return root


def _write(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _run(tmp_path: Path, root: Path, log: list[str]) -> SetupOutcome:
    request = SetupRequest(
        branch=_BRANCH,
        worktree=root,
        main_repo=root,
        state_dir="state",
        graph=load_graph_file(_GRAPH),
        log_path=tmp_path / "setup.log",
        formatter="true",
        observations=Observations(),
        narrate=log.append,
    )
    return asyncio.run(run_setup(request))


def _questions(root: Path) -> list[str]:
    return sorted(path.name for path in (root / _CLARIFICATIONS).glob("question_*.md"))


def _walks(root: Path) -> list[str]:
    walks = root / _WALKS
    return sorted(
        path.relative_to(walks).as_posix()
        for path in walks.rglob("*")
        if path.is_file() and not path.name.endswith(".lock")
    )


def test_a_present_prompt_passes_and_writes_no_question(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed")
    assert log == ["setup: passed"]
    assert _questions(root) == []
    assert _walks(root) == [_SETUP_WALK]


def test_a_missing_prompt_parks_once_raised_by_the_setup_node(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    text = (root / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    assert lines[0] == "# The task prompt is missing"
    assert lines[2] == _RAISED_BY_LINE
    assert "`state/task_prompts/feat_x_task_prompt.md`" in lines[4]
    assert "autonomous_inbox" not in text
    assert "commit it to `feat_x`, then answer" in text
    assert log == ["PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"]
    assert _walks(root) == [_SETUP_WALK]


def test_an_unanswered_saved_park_runs_nothing_and_writes_no_second_park(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    assert log == [_STILL_PARKED]
    assert _walks(root) == [_SETUP_WALK]


def test_an_answered_park_with_the_prompt_planted_passes_and_consumes_it(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    _write(root / _CLARIFICATIONS / "answer_1.md", "Supplied.\n")
    _write(root / _PROMPT, "# Task\n")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("passed", consumed=(1,))
    assert log == ["setup: passed"]
    assert _questions(root) == ["question_1.md"]
    assert _walks(root) == [_SETUP_WALK]


def test_an_answered_park_with_the_prompt_still_missing_parks_again(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=False)
    _run(tmp_path, root, [])
    _write(root / _CLARIFICATIONS / "answer_1.md", "Supplied.\n")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park", consumed=(1,))
    assert _questions(root) == ["question_1.md", "question_2.md"]
    lines = (root / _CLARIFICATIONS / "question_2.md").read_text(encoding="utf-8").split("\n")
    assert lines[0] == "# The task prompt is missing"
    assert lines[2] == _RAISED_BY_LINE
    assert _walks(root) == [_SETUP_WALK]


def test_a_standing_setup_question_with_no_saved_walk_is_not_written_again(
    tmp_path: Path,
) -> None:
    root = _plant(tmp_path, prompt=False)
    _write(
        root / _CLARIFICATIONS / "question_1.md",
        "# The task prompt is missing\n\n" + _RAISED_BY_LINE + "\n\n## Q1 — Supplied?\n",
    )
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("park")
    assert _questions(root) == ["question_1.md"]
    assert log == [_ALREADY_PARKED]


def test_a_stop_file_stops(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    _write(root / "state" / "STOP", "")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("stop")
    assert log == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue."
    ]
    assert _questions(root) == []


def test_a_pause_request_pauses_and_acknowledges(tmp_path: Path) -> None:
    root = _plant(tmp_path, prompt=True)
    _write(root / "state" / "PAUSE", "")
    log: list[str] = []

    assert _run(tmp_path, root, log) == SetupOutcome("pause")
    assert (root / "state" / "PAUSE_ACK").is_file()
    progress = (root / "state" / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: setup\n- next step: call check_task_prompt\n" in progress
    assert log == ["PAUSED: feat_x — setup"]
    assert _walks(root) == [_SETUP_WALK]
