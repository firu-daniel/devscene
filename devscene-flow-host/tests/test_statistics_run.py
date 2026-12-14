"""The rule this file exists to enforce: `host/statistics_run.py` → `run_statistics_row` drives the
`task_branch_statistics` row to one of its exits and acts on it. A written file is committed and
hands off; a `not_written` return, and a return that fails its schema on every attempt, tick the
entry alone and write no question file; a refused tick parks once, stays parked unanswered, and once
answered re-runs the tick alone; a saved call at `commit` commits with no new writer session and no
plugin file read; STOP and the kill switch halt between the writer and the commit, where PAUSE does
not; a PAUSE standing before `write` dispatches nothing and writes the `D` pause record; a budget
stop records its detail; an undelivered writer self-pauses. Only a pair raised by this flow's own
node answers its park or is consumed.

The graph is the real `cli/templates/scripts/flows/task_branch_statistics.graph.json` and the plugin
the real `plugin/`, both read only. The worktree and the main checkout are planted under `tmp_path`.
The writer is `fake_planning_agent`; STOP, PAUSE and the kill switch raised while it runs are files
its script writes. The commit wrapper is `drive_scripts.return_block` behind a refusal a planted
`refuse` file turns on; a refused call is not in the record. Every expected value is a literal
written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The log lines, the commit and the tick themselves: `tests/test_statistics_step.py`.
- Whether the engine runs the row, and where it hands off: the engine's own suites.
- The `ValueError` for an exit the graph cannot reach.
"""

import asyncio
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, load_graph_file

import fake_planning_agent
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.statistics_run import (
    StatisticsOutcome,
    StatisticsRequest,
    run_statistics_row,
)
from devscene_flow_host.host.walking import open_walker
from drive_scripts import drive_record, return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = (
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_branch_statistics.graph.json"
)
_PLUGIN_DIR: Final = _ROOT / "plugin"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_WRITER: Final = "statistics-plan-writer"
_FILE: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] G.      Gates\n- [ ] Ds.     Statistics\n"
_TICKED_LEDGER: Final = "# Flow progress\n\n- [x] G.      Gates\n- [x] Ds.     Statistics\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_WRITTEN: Final = {
    "outcome": "written",
    "statistics_file": _FILE,
    "story_points_total": 10,
    "issue_cost_total": 0,
    "story_plan_tasks": 1,
    "user_review_issues": 0,
    "success_rate": "n/a",
    "status": "pre-user-review",
}
_WRITES: Final = {_FILE: "# Statistics\n"}
_WRITTEN_ENTRY: Final = {"return": _WRITTEN, "writes": _WRITES}
_NOT_WRITTEN_ENTRY: Final = {"return": {"outcome": "not_written", "cause": "no story index"}}
_HEARTBEAT: Final = "[D · statistics · iter 0] → statistics-plan-writer"
_COMMIT: Final = "commit-on-branch.sh --artifact statistics --flip Ds --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry Ds --push"
_STOP_LINE: Final = (
    "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
    "/devscene:branch-start-plan-autonomous to continue."
)


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _Row:
    def __init__(self, tmp_path: Path, returns: Sequence[Mapping[str, object]] = ()) -> None:
        """`returns` is the writer's script, one entry per session."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.record = tmp_path / "record"
        self.record.mkdir()
        (tmp_path / "scratch").mkdir()
        config = json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"})
        _write(self.main / "devscene.config.json", config)
        _write(self.worktree / "devscene.config.json", config)
        _write(self.worktree / _LEDGER_REL, _OPEN_LEDGER)
        wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if [ -f "$(dirname "$0")/refuse" ]; then echo "error: refused"; exit 1; fi\n'
            + return_block(_LEDGER_REL, self.record),
        )
        wrapper.chmod(0o755)
        self._calls_log = tmp_path / "calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {"calls_log": str(self._calls_log), "returns": {_WRITER: [dict(r) for r in returns]}},
        )
        self.lines: list[str] = []

    def drive(
        self, *, plugin_dir: Path = _PLUGIN_DIR, environ: Mapping[str, str] | None = None
    ) -> StatisticsOutcome:
        self.lines = []
        request = StatisticsRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": "", **(environ or {})},
            plugin_dir=plugin_dir,
            plugin_dir_added=False,
            command=self._command,
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_statistics_row(request))

    def refuse(self, refused: bool) -> None:
        path = self.main / "tools" / "refuse"
        if refused:
            _write(path, "")
        else:
            path.unlink()

    def prompts(self) -> list[object]:
        return [call["prompt"] for call in fake_planning_agent.read_calls(self._calls_log)]

    def session_files(self) -> list[str]:
        planning = self._tmp_path / "logs" / "run.planning"
        return sorted(path.name for path in planning.glob("*.stream.jsonl"))

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))

    def plant_pair(self, index: int, raised_by: str) -> None:
        directory = self.worktree / _CLARIFICATIONS
        _write(
            directory / f"question_{index}.md",
            f"# Asked\n\nRaised by: {raised_by} (script-driven planning)\n\n## Q1 — Why?\n",
        )
        _write(directory / f"answer_{index}.md", "Go on.\n")

    def pause_progress(self) -> str:
        return (self.worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")


# --- the hand-offs ------------------------------------------------------------------------------


def test_a_written_file_is_committed_and_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    outcome = row.drive()
    assert (outcome.kind, outcome.consumed) == ("handed_off", ())
    assert row.session_files() == ["1-write.stream.jsonl"]
    assert row.prompts() == [
        "Write branch statistics. Branch: feat_x. Story index: "
        "harness-runs/story_plans/feat_x_story_plan.md. Output: "
        "harness-runs/branch_statistics/feat_x/statistics.md."
    ]
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert row.lines[0] == _HEARTBEAT


def test_not_written_ticks_the_entry_alone_and_asks_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_NOT_WRITTEN_ENTRY])
    assert row.drive().kind == "handed_off"
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert "D: no branch statistics: no story index" in row.lines
    assert row.questions() == []


def test_a_return_failing_its_schema_on_every_attempt_ticks_the_entry_alone(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [{"return": {"outcome": "written"}}] * 3)
    assert row.drive().kind == "handed_off"
    assert len(row.prompts()) == 3
    assert len(row.session_files()) == 3
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []


# --- the park -----------------------------------------------------------------------------------


def test_a_refused_tick_parks_once_and_its_answer_re_runs_the_tick_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_NOT_WRITTEN_ENTRY])
    row.refuse(True)
    outcome = row.drive()
    assert (outcome.kind, outcome.consumed) == ("park", ())
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at tick (tick_statistics)\n\n"
        "Raised by: task_branch_statistics tick (script-driven planning)\n"
    )
    assert "commit-on-branch.sh --artifact ledger-flip exited 1: refused" in question
    assert row.lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"

    assert row.drive() == StatisticsOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at tick is still unanswered; no node ran"]
    assert row.questions() == ["question_1.md"]

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.refuse(False)
    assert row.drive() == StatisticsOutcome("handed_off", (1,))
    assert len(row.prompts()) == 1
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER


def test_another_flows_answer_neither_re_runs_the_tick_nor_is_consumed(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_NOT_WRITTEN_ENTRY])
    row.refuse(True)
    row.drive()
    (row.worktree / _CLARIFICATIONS / "question_1.md").unlink()
    row.plant_pair(2, "tick")
    row.refuse(False)
    assert row.drive() == StatisticsOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at tick is still unanswered; no node ran"]
    assert row.commits() == []


def test_only_this_flows_pairs_are_consumed(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    row.plant_pair(1, "task_run_gates commit")
    row.plant_pair(2, "commit")
    row.plant_pair(3, "task_branch_statistics commit")
    outcome = row.drive()
    assert (outcome.kind, outcome.consumed) == ("handed_off", (3,))


# --- the halts ----------------------------------------------------------------------------------


def test_stop_while_the_writer_runs_leaves_the_commit_to_the_next_drive(tmp_path: Path) -> None:
    row = _Row(tmp_path, [{"return": _WRITTEN, "writes": {**_WRITES, "harness-runs/STOP": ""}}])
    assert row.drive().kind == "stop"
    assert len(row.session_files()) == 1
    assert row.lines[-1] == _STOP_LINE
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER

    (row.worktree / _STATE / "STOP").unlink()
    assert row.drive() == StatisticsOutcome("handed_off")
    assert len(row.prompts()) == 1
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER


def test_a_killed_drives_saved_commit_is_made_with_no_session_and_no_plugin(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    _write(row.worktree / _FILE, "# Statistics\n")
    walker = open_walker(row.worktree, _BRANCH, load_graph_file(_GRAPH))
    walker.start("write")
    saved = walker.next("written", "write")
    assert isinstance(saved, Call)
    assert saved.node == "commit"
    assert row.drive(plugin_dir=tmp_path / "no-plugin") == StatisticsOutcome("handed_off")
    assert row.prompts() == []
    assert row.commits() == [_COMMIT]


def test_the_kill_switch_while_the_writer_runs_is_kill_switch(tmp_path: Path) -> None:
    switch = tmp_path / "main" / _STATE / "AUTONOMOUS_STOP"
    row = _Row(tmp_path, [{"return": _WRITTEN, "writes": {**_WRITES, str(switch): ""}}])
    assert row.drive().kind == "kill_switch"
    assert row.lines[-1] == f"halted: the global kill switch {switch} is present"
    assert row.commits() == []


def test_a_pause_while_the_writer_runs_still_lands_the_commit(tmp_path: Path) -> None:
    row = _Row(tmp_path, [{"return": _WRITTEN, "writes": {**_WRITES, "harness-runs/PAUSE": ""}}])
    assert row.drive().kind == "handed_off"
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert not (row.worktree / _STATE / "PAUSE_PROGRESS.md").exists()


def test_a_pause_standing_before_write_dispatches_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    _write(row.worktree / _STATE / "PAUSE", "")
    assert row.drive() == StatisticsOutcome("pause")
    assert row.prompts() == []
    assert row.commits() == []
    assert "- phase: D\n- next step: call write\n" in row.pause_progress()
    assert row.lines == ["PAUSED: feat_x — D"]


def test_a_budget_stop_before_the_tick_records_its_detail_and_resumes_there(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [_NOT_WRITTEN_ENTRY])
    assert row.drive(environ={"HARNESS_JOB_DEADLINE_EPOCH": "1"}).kind == "budget"
    assert (
        "- phase: D\n- next step: call tick; 60s needed, 0s left before "
        "HARNESS_JOB_DEADLINE_EPOCH\n"
    ) in row.pause_progress()
    assert row.lines[-1] == "PAUSED: feat_x — D"
    assert row.commits() == []

    assert row.drive() == StatisticsOutcome("handed_off")
    assert len(row.prompts()) == 1
    assert row.commits() == [_TICK]


def test_an_undelivered_writer_writes_the_pause_record(tmp_path: Path) -> None:
    row = _Row(tmp_path, [{"return": {"cause": "API Error: 529"}, "is_error": True}] * 3)
    assert row.drive().kind == "undelivered"
    assert len(row.session_files()) == 3
    assert "- phase: D\n- next step: call write\n" in row.pause_progress()
    assert row.lines[-1] == "PAUSED: feat_x — D"
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER
