"""The rule this file exists to enforce: `host/clarification_digest_run.py` →
`run_clarification_digest_row` drives the `task_clarification_digest` row to its exit and acts on
it, with no agent session. A run writes the digest, the request's `HOME` taken out of it, commits it
and hands off; a branch with no question only ticks; a refused commit ticks the entry alone and asks
nothing; a refused tick parks once at `tick`, stays parked unanswered, and once answered re-runs the
tick alone; a saved call at `commit` is continued, so nothing is written again; a pause names the
pending node under phase `D`; a node that dispatches is a `ValueError` naming it.

The graph is the real `cli/templates/scripts/flows/task_clarification_digest.graph.json`, read only.
The worktree, a git repository, and the main checkout are planted under `tmp_path`. The commit
wrapper is `drive_scripts.return_block` behind a refusal of each artifact kind a planted `refuse`
file lists; a refused call is not in the record. Each drive binds a new `Observations`, as the run
driver does. Every expected value is a literal written from the task plan's rules, never taken from
the output of the code under test.

Deliberately not covered:
- The log lines, the write, the commit and the tick themselves:
  `tests/test_clarification_digest_step.py`.
- STOP, the kill switch, the budget and foreign answered pairs: `tests/test_statistics_run.py`,
  through the same `run_single_row`.
- Whether the engine runs the row, and where it hands off: the engine's own suites.
"""

import asyncio
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

import pytest
from graphscene import Call, FlowGraph, load_graph, load_graph_file

from devscene_flow_host.host.clarification_digest_run import run_clarification_digest_row
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from drive_scripts import drive_record, return_block
from round_fixtures import commit, git

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/task_clarification_digest.graph.json"
)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_DIGEST: Final = "harness-runs/clarification_digests/feat_x.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] Do.     Observations\n- [ ] Dc.     Digest\n"
_TICKED_LEDGER: Final = "# Flow progress\n\n- [x] Do.     Observations\n- [x] Dc.     Digest\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_COMMIT: Final = "commit-on-branch.sh --artifact clarification-digest --flip Dc --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry Dc --push"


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
    def __init__(self, tmp_path: Path) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.home = tmp_path / "home"
        self.record = tmp_path / "record"
        self.record.mkdir()
        config = json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"})
        _write(self.main / "devscene.config.json", config)
        planted = _write(self.worktree / "devscene.config.json", config)
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        _write(self.worktree / _LEDGER_REL, _OPEN_LEDGER)
        self._wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if grep -qx -- "$4" "$(dirname "$0")/refuse" 2>/dev/null; then\n'
            '  echo "error: refused"; exit 1\n'
            "fi\n" + return_block(_LEDGER_REL, self.record),
        )
        self._wrapper.chmod(0o755)
        self.lines: list[str] = []

    def ask(self, question: str, answer: str) -> None:
        _write(self.worktree / _CLARIFICATIONS / "question_1.md", question)
        _write(self.worktree / _CLARIFICATIONS / "answer_1.md", answer)

    def refuse(self, *kinds: str) -> None:
        _write(self.main / "tools" / "refuse", "".join(f"{kind}\n" for kind in kinds))

    def drive(self, graph: FlowGraph | None = None) -> RowOutcome:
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
                home=str(self.home),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
            )
        )
        observations.start()
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=graph or load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=observations,
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": "", "HOME": str(self.home)},
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_clarification_digest_row(request))

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def digest(self) -> str | None:
        path = self.worktree / _DIGEST
        return path.read_text(encoding="utf-8") if path.exists() else None

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


def test_a_run_writes_commits_and_hands_off_with_no_session(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask(f"Read {row.home}/notes.md?\n", "The first.\n")
    assert row.drive() == RowOutcome("handed_off", ())
    digest = row.digest()
    assert digest is not None
    assert digest.startswith("## question_1\n")
    assert "\nRead ~/notes.md?\n" in digest
    assert "\nThe first.\n" in digest
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == ["question_1.md"]
    assert list((tmp_path / "logs").rglob("*.stream.jsonl")) == []


def test_a_branch_with_no_question_only_ticks(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.digest() is None
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []


def test_a_refused_commit_ticks_the_entry_alone_and_asks_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask("Which one?\n", "The first.\n")
    row.refuse("clarification-digest")
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert (
        "D: the clarification digest was not committed: "
        "commit-on-branch.sh --artifact clarification-digest exited 1: refused"
    ) in row.lines
    assert row.questions() == ["question_1.md"]


def test_a_refused_tick_parks_once_and_its_answer_re_runs_the_tick_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.refuse("ledger-flip")
    assert row.drive() == RowOutcome("park", ())
    assert row.commits() == []
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at tick (tick_clarification_digest)\n\n"
        "Raised by: task_clarification_digest tick (script-driven planning)\n"
    )
    assert "commit-on-branch.sh --artifact ledger-flip exited 1: refused" in question
    assert row.lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"

    assert row.drive() == RowOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at tick is still unanswered; no node ran"]
    assert row.questions() == ["question_1.md"]

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.refuse()
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    # The park's own question is on disk, so a drive that ran `write` again would digest it.
    assert row.digest() is None


def test_a_saved_commit_is_continued_and_nothing_is_written_again(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask("Which one?\n", "The first.\n")
    walker = open_walker(row.worktree, _BRANCH, load_graph_file(_GRAPH))
    walker.start("write")
    saved = walker.next("written", "write")
    assert isinstance(saved, Call)
    assert saved.node == "commit"
    assert row.drive() == RowOutcome("handed_off")
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert row.digest() is None


def test_a_pause_standing_before_write_runs_nothing_and_records_phase_d(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(row.worktree / _STATE / "PAUSE", "")
    assert row.drive() == RowOutcome("pause")
    assert row.commits() == []
    progress = (row.worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: D\n- next step: call write\n" in progress
    assert row.lines == ["PAUSED: feat_x — D"]


def test_a_node_that_dispatches_is_a_value_error_naming_it(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    graph: dict[str, Any] = json.loads(_GRAPH.read_text(encoding="utf-8"))
    graph["nodes"]["write"] = {
        "kind": "dispatch",
        "agent": "statistics-plan-writer",
        "heartbeat": "[D · iter {iteration}] → statistics-plan-writer",
        "outcomes": graph["nodes"]["write"]["outcomes"],
    }
    with pytest.raises(ValueError) as raised:
        row.drive(load_graph(graph))
    assert str(raised.value) == (
        "the clarification digest row dispatches no agent, and node 'write' asked for one"
    )
    assert row.commits() == []
