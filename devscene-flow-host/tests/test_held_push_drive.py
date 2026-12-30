"""The rule this file exists to enforce: a task run of `devscene-run-driver` whose unpushed commits
change a workflow file parks with one question naming the files and nothing pushed or refused, stays
parked until those commits are on the remote, and then finishes with no agent session and no commit
repeated.
- It parks at the drive's start, at the commit of each closing step, and with every entry closed.
- An answer given before the push asks again, runs no agent and pushes nothing. A park of a
  `push_branch` node keeps its answer on the `held:` line until its node uses it.
- The kill switch, STOP and PAUSE stop the drive with no question. In a GitHub job the push is
  refused and recorded, and the drive is a fault.
- Only a commit made while a workflow change is unpushed is told to hold its push.

Each case runs the command over the shipped graphs and `plugin/`, read only, in a run
`observed_run.py` plants under `tmp_path`, with real commits and `held_push_remote.py`'s bare
remote. Every expected value is a literal written from the task plan's rules, never taken from the
code under test.

A parked drive also commits the observation its park adds, so each resumed run has one
`OBSERVATIONS_SUBJECT` more than the run with no workflow commit.

Deliberately not covered:
- The real `push-branch.sh` and `commit-on-branch.sh`: the `cli` suite's.
- The watcher's reading of the answer, and its archiving: the `cli` suite's. Here an answered
  question stays where it was written.
- A signal that appears during a drive, and the check after a row: `tests/test_engine_held_push.py`.
- A push that becomes held during the end-of-run step: `tests/test_run_driver_held_push.py`.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from held_push_remote import WORKFLOW_SUBJECT, HeldPushRemote
from observed_run import (
    BRANCH,
    DIGEST,
    DIGEST_SUBJECT,
    OBSERVATIONS_SUBJECT,
    STATISTICS_SUBJECT,
    WRITES_STATISTICS,
    Answer,
    ObservedRun,
    writes_plan,
)
from round_fixtures import git

_FILES: Final = (".github/workflows/ci.yml", ".github/workflows/release.yml")
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_HELD_PUSH: Final = "held-push (script-driven planning)"
_SUMMARY_SUBJECT: Final = "chore: Add run summary for feat_x"
_PLAN_ROUND_SUBJECT: Final = "chore: Plan round 0 for feat_x"
_TASK_PLAN_SUBJECT: Final = "chore: Add task plan for feat_x"
_STATISTICS_WRITER: Final = "statistics-plan-writer"
_PLANNERS: Final = [
    "architecture-reviewer",
    "business-parity-reviewer",
    "task-plan-reviewer",
    "task-plan-writer",
]
_DONE: Final = Answer(0, "consumed:\nnext: done\n", "")
_PARKS: Final = Answer(3, "stopped: park\n", "")
_CLOSING_SUBJECTS: Final = [
    STATISTICS_SUBJECT,
    OBSERVATIONS_SUBJECT,
    DIGEST_SUBJECT,
    _SUMMARY_SUBJECT,
]


@pytest.fixture(autouse=True)
def _no_job(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


@dataclass(frozen=True)
class _HeldRun:
    run: ObservedRun
    remote: HeldPushRemote
    base: str

    def subjects(self) -> list[str]:
        """The subjects of the commits made since the run was planted, oldest first."""
        listed = git(self.run.worktree, "log", "--reverse", "--format=%s", f"{self.base}..HEAD")
        return listed.splitlines()

    def head(self) -> str:
        return git(self.run.worktree, "rev-parse", "HEAD").strip()

    def questions(self) -> list[str]:
        """The questions this run wrote: the planted one is archived."""
        folder = self.run.worktree / _CLARIFICATIONS
        return sorted(path.name for path in folder.glob("question_*.md"))

    def question(self, n: int) -> str:
        path = self.run.worktree / _CLARIFICATIONS / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def answer(self, n: int) -> None:
        self.run.clarify({f"answer_{n}.md": "Q1: yes.\n"})

    def assert_asks_for_the_push(self, n: int) -> None:
        question = self.question(n)
        assert f"\nRaised by: {_HELD_PUSH}\n" in question
        assert "\n" + "\n".join(_FILES) + "\n" in question


def _with_remote(run: ObservedRun, tmp_path: Path) -> _HeldRun:
    remote = HeldPushRemote(tmp_path, run.worktree, run.main / "bin", branch=BRANCH)
    return _HeldRun(run, remote, remote.remote_tip())


def _closing_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, closed: bool = False
) -> _HeldRun:
    """Planned and reviewed, its four closing steps left to drive, or none when `closed`. An
    archived question gives every run a digest to commit."""
    run = ObservedRun(
        tmp_path,
        monkeypatch,
        {_STATISTICS_WRITER: [WRITES_STATISTICS]},
        planned=True,
        closed=closed,
        digest_open=not closed,
        complete_open=not closed,
    )
    run.land_fixed_reviews()
    run.clarify(
        {
            "answered/question_1.md": "Raised by: task-plan-writer\n\n## Q1 — Colour?\n",
            "answered/answer_1.md": "Q1: blue.\n",
        }
    )
    return _with_remote(run, tmp_path)


def _planning_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _HeldRun:
    """Nothing planned yet, and every step after the planning already closed."""
    run = ObservedRun(tmp_path, monkeypatch, {"task-plan-writer": [writes_plan()]}, closed=True)
    run.land_clean_reviews()
    return _with_remote(run, tmp_path)


# --- a run with no workflow commit --------------------------------------------------------------


def test_with_no_workflow_commit_the_run_finishes_and_no_commit_holds_its_push(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _closing_run(tmp_path, monkeypatch)

    assert held.run.drive() == _DONE, held.run.log()

    assert held.subjects() == _CLOSING_SUBJECTS
    assert held.run.sessions() == [_STATISTICS_WRITER]
    assert held.remote.remote_tip() == held.head()
    assert held.remote.holding_commits() == []
    assert held.remote.refusals() == []
    assert held.questions() == []


# --- each park and its resume -------------------------------------------------------------------


@dataclass(frozen=True)
class _Park:
    """Where a drive meets the held push: at the commit of `at`, or at its start with none.
    `left_by` is the kind whose commit the workflow commit follows, none when it is there before
    the drive. `parked` is what the parked drive commits, `resumed` what the next one does."""

    at: str | None
    left_by: str | None
    parked: list[str]
    resumed: list[str]
    closed: bool = False


_PARK_CASES: Final = [
    pytest.param(
        _Park(None, None, [WORKFLOW_SUBJECT, OBSERVATIONS_SUBJECT], _CLOSING_SUBJECTS),
        id="start",
    ),
    pytest.param(
        _Park(
            "statistics",
            None,
            [WORKFLOW_SUBJECT, STATISTICS_SUBJECT, OBSERVATIONS_SUBJECT],
            [OBSERVATIONS_SUBJECT, DIGEST_SUBJECT, _SUMMARY_SUBJECT],
        ),
        id="statistics",
    ),
    pytest.param(
        _Park(
            "observations",
            "statistics",
            [STATISTICS_SUBJECT, WORKFLOW_SUBJECT, OBSERVATIONS_SUBJECT, OBSERVATIONS_SUBJECT],
            [DIGEST_SUBJECT, _SUMMARY_SUBJECT],
        ),
        id="observations",
    ),
    pytest.param(
        _Park(
            "clarification-digest",
            "observations",
            [
                STATISTICS_SUBJECT,
                OBSERVATIONS_SUBJECT,
                WORKFLOW_SUBJECT,
                DIGEST_SUBJECT,
                OBSERVATIONS_SUBJECT,
            ],
            [_SUMMARY_SUBJECT],
        ),
        id="digest",
    ),
    pytest.param(
        _Park(
            "run-summary",
            "clarification-digest",
            [
                STATISTICS_SUBJECT,
                OBSERVATIONS_SUBJECT,
                DIGEST_SUBJECT,
                WORKFLOW_SUBJECT,
                _SUMMARY_SUBJECT,
                OBSERVATIONS_SUBJECT,
            ],
            [],
        ),
        id="run-complete",
    ),
    pytest.param(
        _Park(None, None, [WORKFLOW_SUBJECT, OBSERVATIONS_SUBJECT], [], closed=True),
        id="every-entry-closed",
    ),
]


@pytest.mark.parametrize("park", _PARK_CASES)
def test_a_held_push_parks_and_the_run_finishes_after_a_push_by_hand(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, park: _Park
) -> None:
    held = _closing_run(tmp_path, monkeypatch, closed=park.closed)
    if park.left_by is None:
        held.remote.commit_workflow(_FILES)
    else:
        held.remote.commit_workflow_after(park.left_by, _FILES)
    if park.at is not None:
        held.remote.checks_fail_until(park.at)

    assert held.run.drive() == _PARKS, held.run.log()

    assert held.subjects() == park.parked
    assert held.questions() == ["question_2.md"]
    held.assert_asks_for_the_push(2)
    assert held.remote.refusals() == []
    workflow_commit = git(held.run.worktree, "rev-parse", f":/^{WORKFLOW_SUBJECT}").strip()
    before_it = git(held.run.worktree, "rev-parse", f"{workflow_commit}^").strip()
    assert held.remote.remote_tip() == before_it
    if park.at is not None:
        assert held.remote.holding_commits()[0] == park.at

    held.remote.push_by_hand()
    held.answer(2)
    assert held.run.drive() == Answer(0, "consumed: 2\nnext: done\n", ""), held.run.log()

    assert held.subjects() == [*park.parked, *park.resumed]
    assert held.run.sessions() == ([] if park.closed else [_STATISTICS_WRITER])
    assert held.questions() == ["question_2.md"]
    assert held.remote.remote_tip() == held.head()
    assert held.remote.refusals() == []


@pytest.mark.parametrize("park", _PARK_CASES)
def test_the_resumed_run_commits_what_a_run_with_no_workflow_commit_does(park: _Park) -> None:
    """Holds the literals above to the rule: only the workflow commit and the park's observation
    are added."""
    assert park.parked[-1] == OBSERVATIONS_SUBJECT
    subjects = [*park.parked[:-1], *park.resumed]
    subjects.remove(WORKFLOW_SUBJECT)
    assert subjects == ([] if park.closed else _CLOSING_SUBJECTS)


def test_the_digest_of_a_resumed_run_also_holds_the_held_push_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _closing_run(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    assert held.run.drive() == _PARKS, held.run.log()
    held.remote.push_by_hand()
    held.answer(2)
    assert held.run.drive().status == 0, held.run.log()

    blocks = [
        line for line in held.run.committed(DIGEST).splitlines() if line.startswith("## question_")
    ]
    assert blocks == ["## question_1", "## question_2"]


# --- an answer given before the push ------------------------------------------------------------


def test_an_answer_with_no_push_asks_again_and_runs_and_pushes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _closing_run(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    assert held.run.drive() == _PARKS, held.run.log()
    held.answer(2)

    assert held.run.drive() == Answer(3, "stopped: park\nconsumed: 2\n", ""), held.run.log()

    assert held.questions() == ["question_2.md", "question_3.md"]
    held.assert_asks_for_the_push(3)
    assert held.run.sessions() == []
    assert held.remote.remote_tip() == held.base
    assert held.remote.refusals() == []


def test_a_push_node_park_answered_with_no_push_is_held_and_continues_at_its_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _planning_run(tmp_path, monkeypatch)
    held.remote.commit_workflow_after("plan-round", _FILES)

    assert held.run.drive() == _PARKS, held.run.log()
    assert held.questions() == ["question_1.md"]
    assert "\nRaised by: push_round_pass (script-driven planning)\n" in held.question(1)
    assert held.remote.remote_tip() == held.base

    held.answer(1)
    assert held.run.drive() == Answer(3, "stopped: park\nheld: 1\n", ""), held.run.log()
    assert held.questions() == ["question_1.md", "question_2.md"]
    held.assert_asks_for_the_push(2)
    assert held.remote.remote_tip() == held.base
    assert _TASK_PLAN_SUBJECT not in held.subjects()

    held.remote.push_by_hand()
    held.answer(2)
    # A planning answer is on the `consumed:` line only when a prompt carried it.
    assert held.run.drive() == Answer(0, "consumed: 2\nnext: done\n", ""), held.run.log()

    # The node after the push: the round's own commit and its sessions are not repeated.
    assert held.subjects().count(_PLAN_ROUND_SUBJECT) == 1
    assert held.subjects().count(_TASK_PLAN_SUBJECT) == 1
    assert sorted(map(str, held.run.sessions())) == _PLANNERS
    assert held.remote.remote_tip() == held.head()
    assert held.remote.refusals() == []


# --- the signals, and a GitHub job --------------------------------------------------------------


@pytest.mark.parametrize(
    ("signal", "word"),
    [
        ("copy/harness-runs/STOP", "stop"),
        ("main/harness-runs/AUTONOMOUS_STOP", "kill-switch"),
        ("copy/harness-runs/PAUSE", "pause"),
    ],
)
def test_a_signal_with_a_held_push_stops_the_drive_and_asks_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, signal: str, word: str
) -> None:
    held = _closing_run(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    path = tmp_path / signal
    path.parent.mkdir(exist_ok=True)
    path.write_text("", encoding="utf-8")

    assert held.run.drive() == Answer(3, f"stopped: {word}\n", ""), held.run.log()

    assert held.questions() == []
    assert held.run.sessions() == []
    assert held.remote.remote_tip() == held.base
    assert held.remote.refusals() == []


def test_in_a_github_job_the_push_is_refused_and_recorded_and_the_drive_is_a_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _closing_run(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    monkeypatch.setenv("HARNESS_JOB_MODE", "1")

    answer = held.run.drive()

    assert (answer.status, answer.stdout) == (2, ""), held.run.log()
    assert answer.stderr.startswith("run-driver: publish: refused: ")
    assert held.questions() == []
    assert held.remote.holding_commits() == []
    refusals = held.remote.refusals()
    assert refusals
    assert all(line.endswith(f"changed: {', '.join(_FILES)}") for line in refusals)
    assert held.remote.remote_tip() == held.base
