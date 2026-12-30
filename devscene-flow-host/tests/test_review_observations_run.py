"""The rule this file exists to enforce: `host/review_observations_run.py` →
`run_review_observations_row` runs the active user-review round's observations row over the real
graph in one call and writes its closing block once per round. A drive writes, makes one
`observations --flip R5o` commit and hands off; a refused commit ticks `R5o` alone; a refused tick
parks at `tick`, raised by `user_review_improvement_observations tick`, and its answer re-runs the
tick alone. A saved `Call` at `commit` with `R5o` open in `HEAD` restarts at `write`, narrating
`REWRITE_LINE`; with `R5o` resolved in `HEAD` nothing is written again. STOP before `write` names
the user-review engine's command; no active round is a `RecordError` worded `NO_ROUND`. And
`host/single_row.py` → `uncommitted_call` is false for a `Call` at another node, an `End`, an
unreadable walk and a resolved entry.

The graph is the real `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`,
read only. The worktree, a git repository whose `HEAD` holds the planted ledger and round 2's
records, and the main checkout are planted under `tmp_path`. The commit wrapper is
`drive_scripts.return_block` behind a refusal of each artifact kind a planted `refuse` file lists,
and, behind a planted `nothing` file, an exit `3` nothing-to-commit that logs its own calls. Each
drive binds a new `Observations` with no closing label, as a user-review drive does. Every
expected value is a literal written from the task plan's rules, never taken from the output of the
code under test.

Deliberately not covered:
- The phase-table row and the row's resolved check: `tests/test_phases.py` and
  `tests/test_engine_run.py`, Task 13.
- Whole drives and their interruptions: `tests/test_user_review_observations_drive.py` and
  `tests/test_user_review_observations_interruptions.py`, Tasks 14 and 15.
- The closing block, its commit and the tick themselves: `tests/test_observations_step.py`.
"""

import asyncio
import json
import os
import shlex
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, End, load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.review_observations_run import (
    REWRITE_LINE,
    run_review_observations_row,
)
from devscene_flow_host.host.single_row import RowOutcome, RowRequest, uncommitted_call
from devscene_flow_host.host.store import walk_state_path
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from drive_scripts import drive_record, return_block
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git, plant_review

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_improvement_observations.graph.json"
)
_FLOW: Final = "user_review_improvement_observations"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_FILE: Final = "harness-runs/improvement_observations/feat_x.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_OPEN_LEDGER: Final = (
    "# Flow progress\n\n- [x] R5s. Statistics\n- [ ] R5o. Improvement observations resolved\n"
)
_TICKED_LEDGER: Final = (
    "# Flow progress\n\n- [x] R5s. Statistics\n- [x] R5o. Improvement observations resolved\n"
)
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_ROUND_LABEL: Final = "# User-review fix round 2 — Fix 7\n"
_ROUNDS_HEADING: Final = "## A unit needed three or more review rounds\n"
_COMMIT: Final = "commit-on-branch.sh --artifact observations --flip R5o --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry R5o --push"
_STOP_LINE: Final = (
    "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
    "/devscene:branch-start-user-review-fix-autonomous to continue."
)


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _Row:
    def __init__(self, tmp_path: Path, *, ledger: str = _OPEN_LEDGER, rounds: bool = True) -> None:
        """`ledger` is what `HEAD` and the worktree hold; `rounds` plants round 2 as the active
        round, with one closing condition of each of two kinds."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.record = tmp_path / "record"
        self.record.mkdir()
        config = json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"})
        _write(self.main / "devscene.config.json", config)
        planted = _write(self.worktree / "devscene.config.json", config)
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        ledger_file = _write(self.worktree / _LEDGER_REL, ledger)
        commit(self.worktree, [ledger_file], "chore: Plant ledger")
        if rounds:
            self._plant_rounds()
        self._nothing_log = self.record / "nothing.log"
        nothing_log = shlex.quote(str(self._nothing_log))
        self._wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if [ -f "$(dirname "$0")/nothing" ]; then\n'
            f"  printf '%s\\n' \"commit-on-branch.sh ${{*:3}}\" >>{nothing_log}\n"
            '  echo "error: nothing to commit"; exit 3\n'
            "fi\n"
            'if grep -qx -- "$4" "$(dirname "$0")/refuse" 2>/dev/null; then\n'
            '  echo "error: refused"; exit 1\n'
            "fi\n" + return_block(_LEDGER_REL, self.record),
        )
        self._wrapper.chmod(0o755)
        self.lines: list[str] = []

    def _plant_rounds(self) -> None:
        """Rounds 1 and 2 opened; round 2's fix plan lists Finding 7, its architecture gate holds
        three review numbers and its business parity gate passed with no `FAIL`."""
        for name in ("feat_x_review.md", "feat_x_review_2.md"):
            opened = _write(self.worktree / _STATE / "user_reviews" / name, "# Review\n")
            commit(self.worktree, [opened], "chore: Plant review")
        index = _write(
            self.worktree / _STATE / "user_reviews" / "feat_x_fix_plan_2.md",
            "# Index\n\n## Phase 2 Readiness — Ordered Fix List\n\n1. [x] **Finding 7** — Fix 7\n",
        )
        arch = self.worktree / _STATE / "architecture_user_review_reviews/feat_x/user_review_2"
        parity = self.worktree / _STATE / "business_parity_user_review_reviews/feat_x/user_review_2"
        reviews = [
            plant_review(arch, 0, FAIL_BODY),
            plant_review(arch, 1, FAIL_BODY),
            plant_review(arch, 2, PASS_BODY),
            plant_review(parity, 0, PASS_BODY),
        ]
        commit(self.worktree, [index, *reviews], "chore: Plant")

    def refuse(self, *kinds: str) -> None:
        _write(self.main / "tools" / "refuse", "".join(f"{kind}\n" for kind in kinds))

    def answer_nothing_to_commit(self) -> None:
        _write(self.main / "tools" / "nothing", "")

    def request(self, observations: Observations | None = None) -> RowRequest:
        return RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=observations or Observations(),
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": ""},
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )

    def drive(self) -> RowOutcome:
        self.lines = []
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.worktree,
                main_repo=self.main,
                state_dir=_STATE,
                branch=_BRANCH,
                wrapper=self._wrapper,
                record=self._tmp_path / "logs" / "observations.json",
                home=str(self._tmp_path / "home"),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
                closing_label="",
            )
        )
        observations.start()
        return asyncio.run(
            run_review_observations_row(self.request(observations), worked_in_this_drive=False)
        )

    def save_commit_call(self) -> None:
        walker = open_walker(self.worktree, _BRANCH, load_graph_file(_GRAPH))
        walker.start("write")
        saved = walker.next("written", "write")
        assert isinstance(saved, Call)
        assert saved.node == "commit"

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def nothing_calls(self) -> list[str]:
        if not self._nothing_log.exists():
            return []
        return self._nothing_log.read_text(encoding="utf-8").splitlines()

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def text(self) -> str:
        path = self.worktree / _FILE
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


# --- one drive ----------------------------------------------------------------------------------


def test_a_drive_writes_commits_once_and_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert row.text().count(_ROUND_LABEL) == 1
    assert row.text().count(_ROUNDS_HEADING) == 1
    assert REWRITE_LINE not in row.lines
    assert row.questions() == []


def test_a_refused_commit_goes_to_the_tick_and_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.refuse("observations")
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []


def test_a_refused_tick_parks_at_tick_and_its_answer_re_runs_the_tick_alone(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    row.refuse("observations", "ledger-flip")
    assert row.drive() == RowOutcome("park", ())
    assert row.commits() == []
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at tick (tick_observations)\n\n"
        "Raised by: user_review_improvement_observations tick (script-driven planning)\n"
    )

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.refuse()
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert REWRITE_LINE not in row.lines


def test_stop_before_write_names_the_user_review_command(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(row.worktree / _STATE / "STOP", "")
    assert row.drive().kind == "stop"
    assert _STOP_LINE in row.lines
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


def test_no_active_round_is_a_record_error(tmp_path: Path) -> None:
    row = _Row(tmp_path, rounds=False)
    with pytest.raises(RecordError) as raised:
        row.drive()
    assert str(raised.value) == "no user-review round is active on 'feat_x'"
    assert row.commits() == []


# --- the re-entry rule --------------------------------------------------------------------------


def test_a_saved_commit_with_r5o_open_in_head_writes_again(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.save_commit_call()
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.lines[0] == (
        "D: the closing observations written before the drive stopped were not committed; "
        "writing them again"
    )
    assert row.commits() == [_COMMIT]
    assert row.text().count(_ROUND_LABEL) == 1
    assert row.ledger() == _TICKED_LEDGER


def test_a_saved_commit_with_r5o_resolved_in_head_writes_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_TICKED_LEDGER)
    row.save_commit_call()
    row.answer_nothing_to_commit()
    assert row.drive() == RowOutcome("handed_off", ())
    assert REWRITE_LINE not in row.lines
    assert row.nothing_calls() == [_COMMIT]
    assert row.commits() == []
    assert _ROUND_LABEL not in row.text()


# --- uncommitted_call ---------------------------------------------------------------------------


def test_a_saved_commit_with_r5o_open_is_an_uncommitted_call(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.save_commit_call()
    assert uncommitted_call(row.request(), "commit", "R5o") is True


def test_a_call_at_another_node_is_not_an_uncommitted_call(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.save_commit_call()
    assert uncommitted_call(row.request(), "tick", "R5o") is False


def test_an_end_is_not_an_uncommitted_call(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    walker = open_walker(row.worktree, _BRANCH, load_graph_file(_GRAPH))
    walker.start("write")
    walker.next("written", "write")
    assert isinstance(walker.next("committed", "commit"), End)
    assert uncommitted_call(row.request(), "commit", "R5o") is False


def test_an_unreadable_walk_is_not_an_uncommitted_call(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(walk_state_path(row.worktree, _STATE, _BRANCH, _FLOW), "not json\n")
    assert uncommitted_call(row.request(), "commit", "R5o") is False


def test_a_resolved_entry_is_not_an_uncommitted_call(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_TICKED_LEDGER)
    row.save_commit_call()
    assert uncommitted_call(row.request(), "commit", "R5o") is False
