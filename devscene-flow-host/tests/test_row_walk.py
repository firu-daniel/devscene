"""The rule this file exists to enforce: `host/run_control.py` → `KillSwitchSignals` requests STOP
for the main checkout's kill switch as well as the run copy's `STOP`; and in `host/row_walk.py`,
`HeldPushSignals` requests a pause once a push is held, and `raise_after_held_push` raises for that
pause alone;
`open_park_nodes` finds an open question by its exact raiser,
`<flow> <node> (script-driven planning)`, in question order and without duplicates;
`park_once` writes one park per raiser and, while it is open, narrates the text
it was given and writes nothing; `pending_node` is the saved call's or dispatch's node, else `none`;
and `act_on_halt` records a PAUSE halt under the given phase and the pending node, and names the
command it was given, the task engine's by default, in the STOP line.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json`, read only. Every
record is planted under `tmp_path`; every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- PAUSE, the time check and what they record: `tests/test_run_control.py`.
- A park file's bytes: `tests/test_run_records.py`.
- What else `act_on_halt` does at a stop, and its kill-switch, budget and undelivered halts:
  `tests/test_run_gates_run.py` and `tests/test_statistics_run.py`, through the runners.
- What each runner does with these: those two files and `tests/test_setup_run.py`.
"""

import asyncio
import json
from functools import partial
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Dispatch, FlowGraph, Halt, RunSignals, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushError, HeldPushLatch
from devscene_flow_host.host.row_walk import (
    HeldPushSignals,
    act_on_halt,
    open_park_nodes,
    park_once,
    pending_node,
    raise_after_held_push,
)
from devscene_flow_host.host.run_control import FileRunSignals, KillSwitchSignals
from devscene_flow_host.host.walking import open_walker

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_STATE: Final = "state"
_BRANCH: Final = "feat_x"
_QUESTIONS: Final = Path(_STATE, "clarifications", _BRANCH)


def _graph() -> FlowGraph:
    return load_graph_file(_GRAPH)


def _checkout(root: Path) -> Path:
    (root / _STATE).mkdir(parents=True)
    config = {
        "defaultBranch": "main",
        "stateDir": _STATE,
        "scriptsDir": "scripts",
        "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
    }
    (root / "devscene.config.json").write_text(json.dumps(config), encoding="utf-8")
    return root


def _question(root: Path, index: int, raised_by: str) -> None:
    directory = root / _QUESTIONS
    directory.mkdir(parents=True, exist_ok=True)
    text = f"# A question\n\nRaised by: {raised_by}\n\n## Q1 — A question\n"
    (directory / f"question_{index}.md").write_text(text, encoding="utf-8")


def _answer(root: Path, index: int) -> None:
    (root / _QUESTIONS / f"answer_{index}.md").write_text("Yes.\n", encoding="utf-8")


def _park(root: Path, node: str, already_parked: str) -> list[str]:
    lines: list[str] = []
    asyncio.run(
        park_once(
            graph=_graph(),
            node=node,
            title="The gates failed",
            body="Fix them.\n",
            repo_root=root,
            state_dir=_STATE,
            branch=_BRANCH,
            narrate=lines.append,
            already_parked=already_parked,
        )
    )
    return lines


def _question_files(root: Path) -> list[str]:
    return sorted(path.name for path in (root / _QUESTIONS).iterdir())


# --- KillSwitchSignals --------------------------------------------------------------------------


def test_stop_is_requested_for_the_main_checkouts_kill_switch_alone(tmp_path: Path) -> None:
    main = _checkout(tmp_path / "main")
    copy = _checkout(tmp_path / "copy")
    signals: RunSignals = KillSwitchSignals(FileRunSignals(copy, _STATE), main)
    assert signals.stop_requested() is False

    (main / _STATE / "AUTONOMOUS_STOP").write_text("", encoding="utf-8")
    assert not (copy / _STATE / "STOP").exists()
    assert signals.stop_requested() is True


def test_stop_is_requested_for_the_run_copys_stop_file_alone(tmp_path: Path) -> None:
    main = _checkout(tmp_path / "main")
    copy = _checkout(tmp_path / "copy")
    (copy / _STATE / "STOP").write_text("", encoding="utf-8")
    assert KillSwitchSignals(FileRunSignals(copy, _STATE), main).stop_requested() is True


def test_a_pause_and_what_halted_it_pass_through(tmp_path: Path) -> None:
    main = _checkout(tmp_path / "main")
    copy = _checkout(tmp_path / "copy")
    signals = KillSwitchSignals(FileRunSignals(copy, _STATE), main)
    assert signals.pause_requested([]) is False
    assert signals.halted_by is None

    (copy / _STATE / "PAUSE").write_text("", encoding="utf-8")
    assert signals.pause_requested([]) is True
    assert signals.halted_by == "pause"
    assert signals.time_stop is None


# --- a held push --------------------------------------------------------------------------------


def test_a_held_push_requests_a_pause_and_leaves_stop_as_it_is(tmp_path: Path) -> None:
    copy = _checkout(tmp_path / "copy")
    latch = HeldPushLatch()
    signals: RunSignals = HeldPushSignals(FileRunSignals(copy, _STATE), latch)
    assert (signals.stop_requested(), signals.pause_requested([])) == (False, False)

    latch.note()
    assert (signals.stop_requested(), signals.pause_requested([])) == (False, True)

    (copy / _STATE / "STOP").write_text("", encoding="utf-8")
    assert signals.stop_requested() is True


def test_a_pause_file_still_pauses_with_no_held_push(tmp_path: Path) -> None:
    copy = _checkout(tmp_path / "copy")
    (copy / _STATE / "PAUSE").write_text("", encoding="utf-8")
    signals = HeldPushSignals(FileRunSignals(copy, _STATE), HeldPushLatch())
    assert signals.pause_requested([]) is True


def test_only_a_pause_with_a_held_push_raises() -> None:
    latch = HeldPushLatch()
    raise_after_held_push(Halt("pause", ""), latch)

    latch.note()
    raise_after_held_push(Halt("stop", ""), latch)
    raise_after_held_push(Halt("undelivered", ""), latch)
    with pytest.raises(HeldPushError) as raised:
        raise_after_held_push(Halt("pause", ""), latch)
    assert raised.value.paths == ()


# --- open_park_nodes ----------------------------------------------------------------------------


def test_an_open_question_is_found_by_its_exact_raiser(tmp_path: Path) -> None:
    _question(tmp_path, 1, "task_run_gates gates (script-driven planning)")
    assert open_park_nodes(_graph(), tmp_path, _STATE, _BRANCH) == ("gates",)


def test_a_question_another_flow_raised_at_the_same_node_id_is_not_found(tmp_path: Path) -> None:
    _question(tmp_path, 1, "task_plan_writing gates (script-driven planning)")
    _question(tmp_path, 2, "task_run_gates gates")
    assert open_park_nodes(_graph(), tmp_path, _STATE, _BRANCH) == ()


def test_open_nodes_are_in_question_order_without_duplicates_or_answered_ones(
    tmp_path: Path,
) -> None:
    _question(tmp_path, 1, "task_run_gates flip (script-driven planning)")
    _answer(tmp_path, 1)
    _question(tmp_path, 2, "task_run_gates push (script-driven planning)")
    _question(tmp_path, 3, "task_run_gates gates (script-driven planning)")
    _question(tmp_path, 4, "task_run_gates push (script-driven planning)")
    assert open_park_nodes(_graph(), tmp_path, _STATE, _BRANCH) == ("push", "gates")


def test_a_branch_with_no_questions_has_no_open_park(tmp_path: Path) -> None:
    assert open_park_nodes(_graph(), tmp_path, _STATE, _BRANCH) == ()


# --- park_once ----------------------------------------------------------------------------------


def test_a_second_park_at_the_same_node_writes_nothing_and_narrates_the_given_text(
    tmp_path: Path,
) -> None:
    parked = "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
    assert _park(tmp_path, "gates", "still open {as given}") == [parked]
    question = tmp_path / _QUESTIONS / "question_1.md"
    text = question.read_text(encoding="utf-8")
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in text

    assert _park(tmp_path, "gates", "still open {as given}") == ["still open {as given}"]
    assert _question_files(tmp_path) == ["question_1.md"]
    assert question.read_text(encoding="utf-8") == text


def test_a_park_is_written_again_once_the_first_is_answered(tmp_path: Path) -> None:
    _park(tmp_path, "gates", "still open")
    _answer(tmp_path, 1)
    assert _park(tmp_path, "gates", "still open") == [
        "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
    ]
    assert _question_files(tmp_path) == ["answer_1.md", "question_1.md", "question_2.md"]


# --- pending_node -------------------------------------------------------------------------------


def test_the_pending_node_of_a_saved_call_is_its_node(tmp_path: Path) -> None:
    walker = open_walker(_checkout(tmp_path), _BRANCH, _graph())
    assert isinstance(walker.start(), Call)
    assert asyncio.run(pending_node(walker)) == "resolve"


def test_the_pending_node_of_a_saved_dispatch_is_its_node(tmp_path: Path) -> None:
    walker = open_walker(_checkout(tmp_path), _BRANCH, _graph())
    walker.start()
    assert isinstance(walker.next("answer"), Dispatch)
    assert asyncio.run(pending_node(walker)) == "write"


def test_a_fresh_walk_has_no_pending_node(tmp_path: Path) -> None:
    walker = open_walker(_checkout(tmp_path), _BRANCH, _graph())
    assert asyncio.run(pending_node(walker)) == "none"


# --- act_on_halt --------------------------------------------------------------------------------


def test_a_standing_pause_is_recorded_under_the_given_phase_and_the_pending_node(
    tmp_path: Path,
) -> None:
    main = _checkout(tmp_path / "main")
    copy = _checkout(tmp_path / "copy")
    (copy / _STATE / "PAUSE").write_text("", encoding="utf-8")
    walker = open_walker(copy, _BRANCH, _graph())
    walker.start()
    signals = KillSwitchSignals(FileRunSignals(copy, _STATE), main)
    assert signals.pause_requested([]) is True
    lines: list[str] = []

    kind = asyncio.run(
        act_on_halt(
            Halt("pause", ""),
            graph=_graph(),
            walker=walker,
            signals=signals,
            phase="X",
            repo_root=copy,
            main_repo=main,
            state_dir=_STATE,
            branch=_BRANCH,
            observations=Observations(),
            narrate=lines.append,
        )
    )

    assert kind == "pause"
    record = (copy / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "\n- phase: X\n- next step: call resolve\n" in record
    assert lines == ["PAUSED: feat_x — X"]


def _stop_lines(root: Path, command: str | None) -> list[str]:
    copy = _checkout(root)
    lines: list[str] = []
    act = partial(
        act_on_halt,
        Halt("stop", ""),
        graph=_graph(),
        walker=open_walker(copy, _BRANCH, _graph()),
        signals=KillSwitchSignals(FileRunSignals(copy, _STATE), copy),
        phase="X",
        repo_root=copy,
        main_repo=copy,
        state_dir=_STATE,
        branch=_BRANCH,
        observations=Observations(),
        narrate=lines.append,
    )
    assert asyncio.run(act() if command is None else act(reentry_command=command)) == "stop"
    return lines


def test_a_stop_names_the_command_it_was_given(tmp_path: Path) -> None:
    assert _stop_lines(tmp_path, "/devscene:given") == [
        "Halted by STOP file at state/STOP. Delete the file and re-run /devscene:given to continue."
    ]


def test_a_stop_names_the_task_engines_command_by_default(tmp_path: Path) -> None:
    assert _stop_lines(tmp_path, None) == [
        "Halted by STOP file at state/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue."
    ]
