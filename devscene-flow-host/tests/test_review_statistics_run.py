"""The rule this file exists to enforce: `host/review_statistics_run.py` →
`run_review_statistics_row` drives a round's `user_review_branch_statistics` graph once per drive.
A written, changed file is one `statistics-update` commit; a `not_written` return, a return that
fails its schema on every attempt, and a `written` return that left the file as `HEAD` holds it
each tick `R5s` alone and write no question file. A saved `Call` at `commit` is discarded and the
writer runs again while `HEAD` keeps `R5s` open, and is kept once `R5s` is resolved there; a saved
`Call` at `tick` runs the tick alone; STOP before `write` dispatches nothing. And
`unfinished_statistics_paths` names the statistics file only while `HEAD`'s ledger has `RG`
resolved and `R5s` open.

The graph is the real `cli/templates/scripts/flows/user_review_branch_statistics.graph.json` and
the plugin the real `plugin/`, both read only. The worktree, a git repository whose `HEAD` holds the
planted ledger and statistics file, and the main checkout are planted under `tmp_path`. The writer
is `fake_planning_agent`, its sessions counted from its call log. The commit wrapper is
`drive_scripts.return_block`, or, behind a planted `nothing` file, a wrapper answering exit `3`
nothing-to-commit that logs its own calls. Every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Whether the row runs and where the drive hands off, and the setup row's use of the paths:
  `host/engine_run.py`, Task 13, `tests/test_engine_run.py`.
- The end-to-end drives: Tasks 14 and 15.
- A real model session.
"""

import asyncio
import json
import os
import shlex
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, load_graph_file

import fake_planning_agent
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_statistics_run import (
    REWRITE_LINE,
    run_review_statistics_row,
    unfinished_statistics_paths,
)
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from drive_scripts import drive_record, return_block
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = (
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "user_review_branch_statistics.graph.json"
)
_PLUGIN_DIR: Final = _ROOT / "plugin"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_WRITER: Final = "statistics-plan-writer"
_FILE: Final = "harness-runs/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] RG.     Gates\n- [ ] R5s.    Statistics\n"
_TICKED_LEDGER: Final = "# Flow progress\n\n- [x] RG.     Gates\n- [x] R5s.    Statistics\n"
_GATES_OPEN_LEDGER: Final = "# Flow progress\n\n- [ ] RG.     Gates\n- [ ] R5s.    Statistics\n"
_COMMITTED_FILE: Final = "# Statistics\n"
_UPDATED_FILE: Final = "# Statistics\n\nRound 1\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_WRITTEN: Final = {
    "outcome": "written",
    "statistics_file": _FILE,
    "story_points_total": 10,
    "issue_cost_total": 2,
    "story_plan_tasks": 1,
    "user_review_issues": 1,
    "success_rate": "80%",
    "status": "post-user-review",
}
_WRITTEN_ENTRY: Final = {"return": _WRITTEN, "writes": {_FILE: _UPDATED_FILE}}
_NOT_WRITTEN_ENTRY: Final = {"return": {"outcome": "not_written", "cause": "no story index"}}
_HEARTBEAT: Final = "[D · statistics · iter 0] → statistics-plan-writer"
_COMMIT: Final = "commit-on-branch.sh --artifact statistics-update --flip R5s --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry R5s --push"


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _Row:
    def __init__(
        self,
        tmp_path: Path,
        returns: Sequence[Mapping[str, object]] = (),
        *,
        ledger: str = _OPEN_LEDGER,
    ) -> None:
        """`returns` is the writer's script, one entry per session; `ledger` is what `HEAD` and
        the worktree hold."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.record = tmp_path / "record"
        self.record.mkdir()
        (tmp_path / "scratch").mkdir()
        config = json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"})
        _write(self.main / "devscene.config.json", config)
        _write(self.worktree / "devscene.config.json", config)
        _write(self.worktree / _LEDGER_REL, ledger)
        _write(self.worktree / _FILE, _COMMITTED_FILE)
        git(self.worktree, "init", "-q", "-b", _BRANCH)
        commit(self.worktree, [self.worktree / _STATE], "plant")
        self._nothing_log = self.record / "nothing.log"
        nothing_log = shlex.quote(str(self._nothing_log))
        wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if [ -f "$(dirname "$0")/nothing" ]; then\n'
            f"  printf '%s\\n' \"commit-on-branch.sh ${{*:3}}\" >>{nothing_log}\n"
            '  echo "error: nothing to commit"; exit 3\n'
            "fi\n" + return_block(_LEDGER_REL, self.record),
        )
        wrapper.chmod(0o755)
        self._calls_log = tmp_path / "calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {"calls_log": str(self._calls_log), "returns": {_WRITER: [dict(r) for r in returns]}},
        )
        self.lines: list[str] = []

    def drive(self) -> RowOutcome:
        self.lines = []
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": ""},
            plugin_dir=_PLUGIN_DIR,
            plugin_dir_added=False,
            command=self._command,
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_review_statistics_row(request, worked_in_this_drive=False))

    def save_call(self, outcome: str) -> str:
        """Saves the walk at the call `outcome` leads `write` to, and returns its node."""
        walker = open_walker(self.worktree, _BRANCH, load_graph_file(_GRAPH))
        walker.start("write")
        saved = walker.next(outcome, "write")
        assert isinstance(saved, Call)
        return saved.node

    def answer_nothing_to_commit(self) -> None:
        _write(self.main / "tools" / "nothing", "")

    def prompts(self) -> list[object]:
        return [call["prompt"] for call in fake_planning_agent.read_calls(self._calls_log)]

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def nothing_calls(self) -> list[str]:
        if not self._nothing_log.exists():
            return []
        return self._nothing_log.read_text(encoding="utf-8").splitlines()

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


# --- one drive ----------------------------------------------------------------------------------


def test_a_written_file_is_committed_and_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    assert row.drive() == RowOutcome("handed_off")
    assert row.prompts() == [
        "Update branch statistics. Branch: feat_x. Story index: "
        "harness-runs/story_plans/feat_x_story_plan.md. User reviews: all "
        "harness-runs/user_reviews/feat_x_review*.md. Output: "
        "harness-runs/branch_statistics/feat_x/statistics.md."
    ]
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert row.lines[0] == _HEARTBEAT
    assert REWRITE_LINE not in row.lines


@pytest.mark.parametrize(
    ("returns", "sessions"),
    [
        ([_NOT_WRITTEN_ENTRY], 1),
        ([{"return": {"outcome": "written"}}] * 3, 3),
        ([{"return": _WRITTEN}], 1),
    ],
    ids=["not_written", "schema_failure", "written_as_head_holds_it"],
)
def test_a_return_with_nothing_to_commit_ticks_r5s_alone(
    tmp_path: Path, returns: Sequence[Mapping[str, object]], sessions: int
) -> None:
    row = _Row(tmp_path, returns)
    assert row.drive() == RowOutcome("handed_off")
    assert len(row.prompts()) == sessions
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []


# --- the re-entry rule --------------------------------------------------------------------------


def test_a_saved_commit_with_r5s_open_in_head_writes_again(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    assert row.save_call("written") == "commit"
    assert row.drive() == RowOutcome("handed_off")
    assert len(row.prompts()) == 1
    assert row.lines[:2] == [
        "D: the branch statistics written before the drive stopped were not committed; "
        "writing them again",
        _HEARTBEAT,
    ]
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER


def test_a_saved_commit_with_r5s_resolved_in_head_finds_it_landed(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY], ledger=_TICKED_LEDGER)
    assert row.save_call("written") == "commit"
    row.answer_nothing_to_commit()
    assert row.drive() == RowOutcome("handed_off")
    assert row.prompts() == []
    assert row.nothing_calls() == [_COMMIT]
    assert row.commits() == []
    assert REWRITE_LINE not in row.lines


def test_a_saved_tick_runs_the_tick_with_no_writer_session(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    assert row.save_call("not_written") == "tick"
    assert row.drive() == RowOutcome("handed_off")
    assert row.prompts() == []
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert REWRITE_LINE not in row.lines


def test_stop_before_write_dispatches_no_writer(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY])
    _write(row.worktree / _STATE / "STOP", "")
    assert row.drive().kind == "stop"
    assert row.prompts() == []
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


# --- the paths a stopped drive leaves ------------------------------------------------------------


@pytest.mark.parametrize(
    ("ledger", "expected"),
    [
        (_OPEN_LEDGER, ("harness-runs/branch_statistics/feat_x/statistics.md",)),
        (_GATES_OPEN_LEDGER, ()),
        (_TICKED_LEDGER, ()),
    ],
    ids=["rg_resolved_r5s_open", "rg_open", "r5s_resolved"],
)
def test_the_unfinished_paths_follow_heads_ledger(
    tmp_path: Path, ledger: str, expected: tuple[str, ...]
) -> None:
    _write(tmp_path / _LEDGER_REL, ledger)
    git(tmp_path, "init", "-q", "-b", _BRANCH)
    commit(tmp_path, [tmp_path / _LEDGER_REL], "plant")
    assert unfinished_statistics_paths(tmp_path, _STATE, _BRANCH) == expected


def test_no_committed_ledger_leaves_no_unfinished_path(tmp_path: Path) -> None:
    _write(tmp_path / "README.md", "x\n")
    git(tmp_path, "init", "-q", "-b", _BRANCH)
    commit(tmp_path, [tmp_path / "README.md"], "plant")
    _write(tmp_path / _LEDGER_REL, _OPEN_LEDGER)
    assert unfinished_statistics_paths(tmp_path, _STATE, _BRANCH) == ()
