"""The rule this file exists to enforce: `host/single_row.py` → `run_single_row` drives any one-walk
row to its exit with only what the caller gives. A graph of function nodes ends `handed_off` with no
session and no executor built; a saved `Call` is continued, so the node before it does not run
again; a failed function parks once, stays parked unanswered, and once answered is re-run alone; a
pause names the pending node under the caller's phase; and a held push stops the row past the call
that met it with `HeldPushError`, writing no pause, unless STOP or the row's end comes first.

The graph is planted here, two function nodes `first` and `second`, its functions a scripted host
that records each call. The worktree and the main checkout are planted under `tmp_path`. The
executor given fails the test if it is ever built. Every expected value is a literal written from
the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- A row that dispatches, STOP, the kill switch, the budget, an undelivered dispatch and foreign
  answered pairs: `tests/test_statistics_run.py`, through the same runner.
- The `already_parked` text: it is narrated only when a question opens while the walk runs.
- The `ValueError` for an exit the row does not act on.
"""

import asyncio
import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, Executor, Failed, FlowGraph, NodeResult, load_graph

from devscene_flow_host.host.node_sessions import NodeSessions
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushError, HeldPushLatch
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, run_single_row
from devscene_flow_host.host.walking import open_walker

_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"


def _graph() -> FlowGraph:
    return load_graph(
        {
            "formatVersion": 6,
            "flow": "planted_row",
            "description": "Two function nodes, each parking at itself when its call fails.",
            "vocabulary": {
                "outcomes": {"done": {}, "error": {"held": True}},
                "bindings": {
                    "<ask>": {"primitive": "interrupt", "resumeOutcome": "answered"},
                    "<row_end>": {"primitive": "end"},
                },
                "predicates": {},
                "functions": {"do_first": {}, "do_second": {}},
            },
            "start": "first",
            "entries": ["first"],
            "counters": {},
            "paths": {},
            "reports": [],
            "nodes": {
                "first": {
                    "kind": "function",
                    "function": "do_first",
                    "outcomes": {
                        "done": {"to": "second"},
                        "error": {"binding": "<ask>", "resume": "first"},
                    },
                },
                "second": {
                    "kind": "function",
                    "function": "do_second",
                    "outcomes": {
                        "done": {"to": "row_end"},
                        "error": {"binding": "<ask>", "resume": "second"},
                    },
                },
                "row_end": {"kind": "terminal", "binding": "<row_end>"},
            },
        }
    )


class _Functions:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.failing: set[str] = set()
        self.during: dict[str, Callable[[], object]] = {}

    def provides(self, function: str) -> bool:
        return function in ("do_first", "do_second")

    async def run(self, call: Call) -> NodeResult:
        self.calls.append(call.function)
        if call.function in self.during:
            self.during[call.function]()
        if call.function in self.failing:
            return Failed("agent", "the disk is full")
        return Completed("done")


def _never_built(sessions: NodeSessions) -> Executor:
    raise AssertionError("the executor was built for a graph that dispatches nothing")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class _Row:
    def __init__(self, tmp_path: Path) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        config = json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"})
        _write(self.main / "devscene.config.json", config)
        _write(self.worktree / "devscene.config.json", config)
        (self.worktree / _STATE).mkdir()
        self.functions = _Functions()
        self.lines: list[str] = []

    def drive(self) -> RowOutcome:
        self.lines = []
        self.latch = HeldPushLatch()
        self.functions.calls = []
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=_graph(),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": ""},
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(
            run_single_row(
                request,
                functions=self.functions,
                latch=self.latch,
                executor=_never_built,
                pause_phase="X",
                already_parked="X: {node} is already parked",
            )
        )

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


def test_a_row_of_functions_hands_off_with_no_session(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.functions.calls == ["do_first", "do_second"]
    assert list((tmp_path / "logs").rglob("*.stream.jsonl")) == []
    assert row.questions() == []


def test_a_saved_call_is_continued(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    walker = open_walker(row.worktree, _BRANCH, _graph())
    walker.start("first")
    saved = walker.next("done", "first")
    assert isinstance(saved, Call)
    assert saved.node == "second"
    assert row.drive() == RowOutcome("handed_off")
    assert row.functions.calls == ["do_second"]


def test_a_failed_function_parks_once_and_its_answer_re_runs_it_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.functions.failing = {"do_second"}
    assert row.drive() == RowOutcome("park")
    assert row.functions.calls == ["do_first", "do_second"]
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at second (do_second)\n\n"
        "Raised by: planted_row second (script-driven planning)\n"
    )
    assert "the disk is full" in question
    assert row.lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"

    assert row.drive() == RowOutcome("park")
    assert row.functions.calls == []
    assert row.lines == ["PARKED: feat_x — the park at second is still unanswered; no node ran"]
    assert row.questions() == ["question_1.md"]

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.functions.failing = set()
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.functions.calls == ["do_second"]


def test_a_pause_names_the_pending_node_under_the_given_phase(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    pause = row.worktree / _STATE / "PAUSE"
    row.functions.during = {"do_first": lambda: _write(pause, "")}
    assert row.drive() == RowOutcome("pause")
    assert row.functions.calls == ["do_first"]
    progress = (row.worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: X\n- next step: call second\n" in progress
    assert row.lines[-1] == "PAUSED: feat_x — X"


def test_a_held_push_stops_the_row_past_its_call_and_writes_no_pause(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    pause = row.worktree / _STATE / "PAUSE"

    def hold() -> None:
        _write(pause, "")
        row.latch.note()

    row.functions.during = {"do_first": hold}
    with pytest.raises(HeldPushError):
        row.drive()
    assert row.functions.calls == ["do_first"]
    assert not (row.worktree / _STATE / "PAUSE_PROGRESS.md").exists()
    assert row.lines == []
    assert row.questions() == []

    pause.unlink()
    assert row.drive() == RowOutcome("handed_off")
    assert row.functions.calls == ["do_second"]


def test_a_stop_wins_over_a_held_push(tmp_path: Path) -> None:
    row = _Row(tmp_path)

    def hold() -> None:
        _write(row.worktree / _STATE / "STOP", "")
        row.latch.note()

    row.functions.during = {"do_first": hold}
    assert row.drive() == RowOutcome("stop")
    assert row.functions.calls == ["do_first"]


def test_a_push_held_at_the_last_call_still_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.functions.during = {"do_second": lambda: row.latch.note()}
    assert row.drive() == RowOutcome("handed_off")
    assert row.latch.held is True
