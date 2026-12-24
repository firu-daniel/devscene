"""The rule this file exists to enforce: a user-review round of `devscene-run-driver` whose unpushed
commits change a workflow file parks with one question naming the files and nothing pushed or
refused, and once those commits are on the remote it finishes with no agent session and no commit
repeated.
- It parks at the drive's start with a fix still open, at the commit of each closing step, and with
  every ledger entry closed.
- An answer another row has not used yet is on the `held:` line of each park, stays at the top
  level, and is used by the drive that gets past the held push.
- An answer given before the push asks again, runs no agent and pushes nothing. STOP asks nothing.
  In a GitHub job the push is refused and recorded, and the drive is a fault.
- Only a commit made while a workflow change is unpushed is told to hold its push.

Each case runs over `review_complete_drive_run.py`'s planted round 2, with real commits and
`held_push_remote.py`'s bare remote. Every expected value is a literal written from the task plan's
rules, never taken from the code under test.

The commits beside the round's own steps:
- `_SCREENED`, one per file the setup row screens: round 1's review and the planted answer in the
  first drive that gets to it, then the held push's own answer.
- `_OBSERVED` at the end of a drive that parked, or that screened a file after the round's
  observations step was closed. After a park at that step's own commit, the resumed drive enters
  the step again at its commit, which then carries the observation of the answer's screen.

Deliberately not covered:
- The real `push-branch.sh` and `commit-on-branch.sh`, and the watcher: the `cli` suite's.
  `_archive` moves the pairs the watcher would.
- The kill switch and PAUSE: `tests/test_held_push_drive.py`.
- A fix plan still to be written: `tests/test_engine_held_push.py` holds the engine's checks.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

import pytest

from fix_item_drive_run import IMPLEMENTER, LAYER_REVIEWER
from fix_plan_drive_run import LEDGER, PAIRS
from held_push_remote import WORKFLOW_SUBJECT, HeldPushRemote
from review_complete_drive_run import ReviewCompleteRun
from review_gates_drive_run import GatesDrive
from review_statistics_drive_run import STATISTICS_WRITER, written
from round_fixtures import git

_FILES: Final = (".github/workflows/ci.yml", ".github/workflows/release.yml")
_FIX_PLAN: Final = "state/user_reviews/feat_x_fix_plan_2.md"
_PARKS: Final = (3, "stopped: park\n", "")

_SCREENED: Final = "chore: Flow progress R0 for feat_x"
_FIXED: Final = "fix: User review finding 1 — Centre the button."
_FIXES_TICK: Final = "chore: Flow progress R3 for feat_x"
_GATES_TICK: Final = "chore: Flow progress RG for feat_x"
_STATISTICS: Final = "chore: Update branch statistics for feat_x"
_OBSERVED: Final = "chore: Log improvement observations for feat_x"
_DIGESTED: Final = "chore: Record clarification digest for feat_x"
_COMPLETED: Final = "chore: Add run summary for feat_x"
_CLOSING: Final = [_STATISTICS, _OBSERVED, _DIGESTED, _COMPLETED]

_WRITES_STATISTICS: Final = written("# Branch statistics\n\nstatus: post-user-review\n")
_WRITES_FIX: Final[Mapping[str, object]] = {"writes": {"src/a.py": "a = 2\n"}}

# What the round has left to do: a fix and everything after it, the four closing steps, or nothing.
_Left = Literal["fixes", "closing", "nothing"]
_SESSIONS: Final[Mapping[_Left, list[str]]] = {
    "fixes": [IMPLEMENTER, LAYER_REVIEWER, STATISTICS_WRITER],
    "closing": [STATISTICS_WRITER],
    "nothing": [],
}
_COMMITS: Final[Mapping[_Left, list[str]]] = {
    "fixes": [_SCREENED, _SCREENED, _FIXED, _FIXES_TICK, _GATES_TICK, *_CLOSING],
    "closing": [_SCREENED, _SCREENED, *_CLOSING],
    "nothing": [_SCREENED, _SCREENED, _OBSERVED],
}


@dataclass(frozen=True)
class _HeldRound:
    run: ReviewCompleteRun
    remote: HeldPushRemote
    base: str

    def drive(self, implementer: Mapping[str, object] = _WRITES_FIX) -> GatesDrive:
        """Scripts every agent on every drive, so a repeated session is seen, not a failed one."""
        return self.run.statistics_drive(
            writer=[_WRITES_STATISTICS], implementer=[implementer]
        ).drive

    def subjects(self) -> list[str]:
        """The subjects of the commits made since the run was planted, oldest first."""
        listed = git(self.run.copy, "log", "--reverse", "--format=%s", f"{self.base}..HEAD")
        return listed.splitlines()

    def head(self) -> str:
        return git(self.run.copy, "rev-parse", "HEAD").strip()

    def before_the_workflow_commit(self) -> str:
        return git(self.run.copy, "rev-parse", f"HEAD^{{/^{WORKFLOW_SUBJECT}}}^").strip()

    def assert_asks_for_the_push(self, n: int) -> None:
        question = self.run.question(n)
        assert "\nRaised by: held-push (script-driven planning)\n" in question
        assert "\n" + "\n".join(_FILES) + "\n" in question


def _held_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, left: _Left = "closing"
) -> _HeldRound:
    """An archived question 3, which the planted digest lacks, gives every round a digest to
    commit."""
    run = ReviewCompleteRun(tmp_path, monkeypatch, r5s_open=left != "nothing")
    if left == "nothing":
        run.tick("R5")
    if left == "fixes":
        _open_the_fix(run)
    run.clarify(
        {
            "answered/question_3.md": "Which layer?\n",
            "answered/answer_3.md": "The app.\n",
        }
    )
    remote = HeldPushRemote(tmp_path, run.copy, tmp_path / "main" / "bin", branch="feat_x")
    return _HeldRound(run, remote, remote.remote_tip())


def _open_the_fix(run: ReviewCompleteRun) -> None:
    plan = run.read(_FIX_PLAN)
    assert plan.count("[x]") == 1
    run.write(_FIX_PLAN, plan.replace("[x]", "[ ]"))
    ledger = run.read(LEDGER)
    for entry in ("R3", "RG"):
        assert ledger.count(f"- [x] {entry}.") == 1
        ledger = ledger.replace(f"- [x] {entry}.", f"- [ ] {entry}.")
    run.write(LEDGER, ledger)
    run.commit(_FIX_PLAN, LEDGER)


def _archive(run: ReviewCompleteRun, drive: GatesDrive) -> None:
    """Moves every answered pair the drive's `held:` line does not name, as the watcher does."""
    lines = drive.answer[1].splitlines()
    held = [n for line in lines if line.startswith("held:") for n in line.split()[1:]]
    folder = run.copy / PAIRS
    for answer in sorted(folder.glob("answer_*.md")):
        n = answer.stem.removeprefix("answer_")
        if n not in held:
            for name in (f"question_{n}.md", answer.name):
                (folder / name).rename(folder / "answered" / name)


# --- a round with no workflow commit ------------------------------------------------------------


@pytest.mark.parametrize("left", ["fixes", "closing", "nothing"])
def test_with_no_workflow_commit_the_round_finishes_and_no_commit_holds_its_push(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, left: _Left
) -> None:
    held = _held_round(tmp_path, monkeypatch, left)

    drive = held.drive()

    assert drive.answer == (0, "consumed:\nnext: done\n", "")
    assert held.subjects() == _COMMITS[left]
    assert drive.agents() == _SESSIONS[left]
    assert held.remote.remote_tip() == held.head()
    assert held.remote.holding_commits() == []
    assert held.remote.refusals() == []
    assert held.run.questions() == []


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
    left: _Left = "closing"


_PARK_CASES: Final = [
    pytest.param(
        _Park(
            None,
            None,
            [WORKFLOW_SUBJECT, _OBSERVED],
            [_SCREENED, *_COMMITS["fixes"]],
            left="fixes",
        ),
        id="start-with-a-fix-open",
    ),
    pytest.param(
        _Park(
            "statistics-update",
            None,
            [WORKFLOW_SUBJECT, _SCREENED, _SCREENED, _STATISTICS, _OBSERVED],
            [_SCREENED, _OBSERVED, _DIGESTED, _COMPLETED],
        ),
        id="statistics",
    ),
    pytest.param(
        _Park(
            "observations",
            "statistics-update",
            [_SCREENED, _SCREENED, _STATISTICS, WORKFLOW_SUBJECT, _OBSERVED, _OBSERVED],
            [_SCREENED, _OBSERVED, _DIGESTED, _COMPLETED],
        ),
        id="observations",
    ),
    pytest.param(
        _Park(
            "clarification-digest",
            "observations",
            [
                _SCREENED,
                _SCREENED,
                _STATISTICS,
                _OBSERVED,
                WORKFLOW_SUBJECT,
                _DIGESTED,
                _OBSERVED,
            ],
            [_SCREENED, _COMPLETED, _OBSERVED],
        ),
        id="digest",
    ),
    pytest.param(
        _Park(
            "run-summary",
            "clarification-digest",
            [
                _SCREENED,
                _SCREENED,
                _STATISTICS,
                _OBSERVED,
                _DIGESTED,
                WORKFLOW_SUBJECT,
                _COMPLETED,
                _OBSERVED,
            ],
            [_SCREENED, _OBSERVED],
        ),
        id="round-complete",
    ),
    pytest.param(
        _Park(
            None,
            None,
            [WORKFLOW_SUBJECT, _OBSERVED],
            [_SCREENED, *_COMMITS["nothing"]],
            left="nothing",
        ),
        id="every-entry-closed",
    ),
]


@pytest.mark.parametrize("park", _PARK_CASES)
def test_a_held_push_parks_and_the_round_finishes_after_a_push_by_hand(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, park: _Park
) -> None:
    held = _held_round(tmp_path, monkeypatch, park.left)
    if park.left_by is None:
        held.remote.commit_workflow(_FILES)
    else:
        held.remote.commit_workflow_after(park.left_by, _FILES)
    if park.at is not None:
        held.remote.checks_fail_until(park.at)

    parked = held.drive()

    assert parked.answer == _PARKS
    assert held.subjects() == park.parked
    assert held.run.questions() == ["question_4.md"]
    held.assert_asks_for_the_push(4)
    assert held.remote.refusals() == []
    assert held.remote.remote_tip() == held.before_the_workflow_commit()
    if park.at is not None:
        assert held.remote.holding_commits()[0] == park.at

    held.remote.push_by_hand()
    held.run.answer(4, "Pushed.\n")
    resumed = held.drive()

    assert resumed.answer == (0, "consumed: 4\nnext: done\n", "")
    assert held.subjects() == [*park.parked, *park.resumed]
    assert [*parked.agents(), *resumed.agents()] == _SESSIONS[park.left]
    assert held.run.questions() == ["question_4.md"]
    assert held.remote.remote_tip() == held.head()
    assert held.remote.refusals() == []


@pytest.mark.parametrize("park", _PARK_CASES)
def test_the_resumed_round_commits_what_a_round_with_no_workflow_commit_does(park: _Park) -> None:
    """Holds the literals above to the rule: beside the workflow commit and the observations, only
    the screen of the held push's answer is added."""
    beside = {WORKFLOW_SUBJECT, _OBSERVED}
    subjects = [subject for subject in [*park.parked, *park.resumed] if subject not in beside]
    subjects.remove(_SCREENED)
    assert sorted(subjects) == sorted(s for s in _COMMITS[park.left] if s not in beside)


# --- the answers --------------------------------------------------------------------------------


def test_a_fixs_unused_answer_is_held_at_each_park_and_used_once_the_push_is_made(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_round(tmp_path, monkeypatch, "fixes")
    blocked = held.drive({"return": {"outcome": "blocker", "blocker": "which shade?"}})
    assert blocked.answer == _PARKS
    assert held.run.questions() == ["question_4.md"]
    assert "on Finding 1 of user-review round 2." in held.run.question(4)
    held.run.answer(4, "The darker shade.\n")
    held.remote.commit_workflow(_FILES)

    first = held.drive()

    assert first.answer == (3, "stopped: park\nheld: 4\n", "")
    held.assert_asks_for_the_push(5)
    _archive(held.run, first)
    assert held.run.questions() == ["question_4.md", "question_5.md"]

    held.run.answer(5, "Not pushed yet.\n")
    second = held.drive()

    assert second.answer == (3, "stopped: park\nconsumed: 5\nheld: 4\n", "")
    held.assert_asks_for_the_push(6)
    _archive(held.run, second)
    assert held.run.questions() == ["question_4.md", "question_6.md"]
    assert [*first.agents(), *second.agents()] == []
    assert held.remote.remote_tip() == held.before_the_workflow_commit()
    assert held.remote.refusals() == []

    held.remote.push_by_hand()
    held.run.answer(6, "Pushed.\n")
    last = held.drive()

    assert last.answer == (0, "consumed: 6 4\nnext: done\n", "")
    assert last.agents() == _SESSIONS["fixes"]
    (prompt,) = last.prompts(IMPLEMENTER)
    assert "\nThe darker shade.\n" in prompt
    assert held.subjects().count(_FIXED) == 1
    assert held.remote.remote_tip() == held.head()
    assert held.remote.refusals() == []


def test_an_answer_with_no_push_asks_again_and_runs_and_pushes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_round(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    assert held.drive().answer == _PARKS
    held.run.answer(4, "Go on.\n")

    again = held.drive()

    assert again.answer == (3, "stopped: park\nconsumed: 4\n", "")
    assert held.run.questions() == ["question_4.md", "question_5.md"]
    held.assert_asks_for_the_push(5)
    assert again.agents() == []
    assert held.remote.remote_tip() == held.base
    assert held.remote.refusals() == []


# --- STOP, and a GitHub job ---------------------------------------------------------------------


def test_stop_with_a_held_push_stops_the_drive_and_asks_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_round(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    held.run.write("state/STOP", "")

    drive = held.drive()

    assert drive.answer == (3, "stopped: stop\n", "")
    assert held.run.questions() == []
    assert drive.agents() == []
    assert held.remote.remote_tip() == held.base
    assert held.remote.refusals() == []


def test_in_a_github_job_the_push_is_refused_and_recorded_and_the_drive_is_a_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_round(tmp_path, monkeypatch)
    held.remote.commit_workflow(_FILES)
    monkeypatch.setenv("HARNESS_JOB_MODE", "1")

    drive = held.drive()

    status, stdout, stderr = drive.answer
    assert (status, stdout) == (2, "")
    assert stderr.startswith("run-driver: publish: refused: ")
    assert held.run.questions() == []
    assert drive.agents() == []
    assert held.remote.holding_commits() == []
    refusals = held.remote.refusals()
    assert refusals
    assert all(line.endswith(f"changed: {', '.join(_FILES)}") for line in refusals)
    assert held.remote.remote_tip() == held.base
