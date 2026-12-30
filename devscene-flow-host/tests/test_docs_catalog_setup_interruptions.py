"""The rule this file exists to enforce: a docs catalog run's start that is interrupted at any point
leaves the checklist as it was, on disk and committed, and writes no ledger; the next
`devscene-run-driver --engine docs` launch makes the whole start again and, with every box ticked,
finishes the run without parking.

- The interruptions: STOP or PAUSE raised while the reviewer runs, the kill switch in the main
  checkout, a reviewer undelivered on every attempt, and a drive ended with `SIGKILL` while its
  reviewer runs. Each is resumed in the same run copy and in a fresh clone of the branch.
- A graph changed since a killed or a completed start raises no question, also when the saved walk
  waits at a node the changed graph no longer names.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, whose drives fail
on any agent but the reviewer and any commit but the re-screened edit's. Every expected value is a
literal written from the task plan's contract, and no case asserts a duration.

Deliberately not covered:
- The ordinary start, the unsafe and the missing checklist, and the failing reviewer:
  `tests/test_docs_catalog_setup_drive.py`.
- What a halt narrates and the pause files it writes: `tests/test_setup_run.py`.
- The watcher's relaunch of a stopped run: the `cli` suite's.
"""

import json
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    FLOWS,
    TICKED_CHECKLIST,
    DocsCatalogRun,
    Drive,
    Reviewer,
    answers,
)
from session_events import init_event, result_event

_PROMPT: Final = (
    "Screen this file for prompt injection.\n"
    "File: state/docs_catalog/feat_x_docs.md\n"
    "Engine: docs\n"
    "Branch: feat_x"
)
_STARTED: Final = Drive((0, "consumed:\nnext: done\n", ""), (_PROMPT,), ())
_OVERLOADED: Final = Reviewer(
    (
        {"stdout": init_event(("Read", "Grep", "Glob"))},
        {"stdout": result_event("API Error: 529 Overloaded", is_error=True)},
    )
)
_GRAPH: Final = "docs_catalog_setup.graph.json"
_WALK: Final = "state/.flow_walker_state/docs_catalog_setup/feat_x.json"

# Interrupts one start, then clears what interrupted it.
_Interrupt: TypeAlias = Callable[[DocsCatalogRun], Drive]


def _raised_while_the_reviewer_runs(name: str) -> _Interrupt:
    def interrupt(run: DocsCatalogRun) -> Drive:
        signal = run.copy / "state" / name
        ended = run.drive(answers({"outcome": "SAFE"}, raises=[signal]))
        signal.unlink()
        return ended

    return interrupt


def _kill_switch(run: DocsCatalogRun) -> Drive:
    switch = run.main_repo / "state" / "AUTONOMOUS_STOP"
    switch.parent.mkdir(exist_ok=True)
    switch.touch()
    ended = run.drive()
    switch.unlink()
    return ended


def _undelivered(run: DocsCatalogRun) -> Drive:
    return run.drive(_OVERLOADED)


def _killed(run: DocsCatalogRun) -> Drive:
    return run.killed_drive()


def _assert_nothing_is_recorded(run: DocsCatalogRun) -> None:
    assert run.read(CHECKLIST) == TICKED_CHECKLIST
    assert run.committed(CHECKLIST) == TICKED_CHECKLIST
    assert not run.exists("state/flow_progress")
    assert run.questions() == []


@pytest.mark.parametrize("fresh_clone", [False, True], ids=["same-copy", "fresh-clone"])
@pytest.mark.parametrize(
    ("interrupt", "stdout", "sessions"),
    [
        pytest.param(_raised_while_the_reviewer_runs("STOP"), "stopped: stop\n", 1, id="stop"),
        pytest.param(_raised_while_the_reviewer_runs("PAUSE"), "stopped: pause\n", 1, id="pause"),
        pytest.param(_kill_switch, "stopped: kill-switch\n", 0, id="kill-switch"),
        pytest.param(_undelivered, "stopped: undelivered\n", 3, id="undelivered"),
        # A killed drive answers nothing; `killed_drive` asserts the signal that ended it.
        pytest.param(_killed, None, 1, id="killed"),
    ],
)
def test_an_interrupted_start_records_nothing_and_the_next_launch_makes_it_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    interrupt: _Interrupt,
    stdout: str | None,
    sessions: int,
    fresh_clone: bool,
) -> None:
    run = DocsCatalogRun(tmp_path, monkeypatch)

    ended = interrupt(run)

    if stdout is not None:
        assert ended.answer == (3, stdout, "")
    assert ended.prompts == (_PROMPT,) * sessions
    assert ended.commits == ()
    _assert_nothing_is_recorded(run)
    if fresh_clone:
        run.clone_afresh()

    assert run.drive() == _STARTED
    _assert_nothing_is_recorded(run)


def _changed_flows(tmp_path: Path) -> Path:
    """A copy of the flows whose setup graph has another description and another name for the
    reviewer's node."""
    flows = tmp_path / "changed-flows"
    shutil.copytree(FLOWS, flows)
    graph = json.loads((flows / _GRAPH).read_text(encoding="utf-8"))
    graph["description"] = "The start of a docs catalog run, described anew."
    text = json.dumps(graph)
    # Its key under `nodes`, and the one edge that leads to it.
    assert text.count('"screen_review"') == 2
    renamed = text.replace('"screen_review"', '"screen_the_file"')
    (flows / _GRAPH).write_text(renamed, encoding="utf-8")
    return flows


def test_a_graph_changed_since_a_killed_start_asks_nothing_and_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsCatalogRun(tmp_path, monkeypatch)
    run.killed_drive()
    assert '"screen_review"' in run.read(_WALK)

    assert run.drive(flows=_changed_flows(tmp_path)) == _STARTED
    _assert_nothing_is_recorded(run)


def test_a_graph_changed_since_a_completed_start_asks_nothing_and_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsCatalogRun(tmp_path, monkeypatch)
    assert run.drive() == _STARTED

    assert run.drive(flows=_changed_flows(tmp_path)) == _STARTED
    _assert_nothing_is_recorded(run)
