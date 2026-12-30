"""The rule this file exists to enforce: a round's fix planning that was interrupted goes on from
its commits. The next `devscene-run-driver --engine user_review` drive starts only the agents still
owed, every commit made before the interruption stays in the branch, an unfinished plan reaches no
commit, and the limit of five failed rounds counts the rounds already made.

- A STOP, a PAUSE and an overload commit what the agents finished before the drive ends.
- A driver killed with `SIGKILL` goes on with its saved walk kept, and with it lost. What it left
  modified does not park the next launch. With the walk lost, a plan whose writer returned and
  whose commit was not made is written again.
- A plan whose passing round is committed is committed with no agent started.
- The limit starts again only at an applied answer, which its writer is sent once.
- An answer archived before its plan was committed never makes the writer write the plan again.
- A job out of time leaves everything the next one needs in the pushed branch.
- An `R3` tick that a killed or refused commit left on disk alone reaches no other commit: the next
  drive makes `R3`'s own.

Each case runs `fix_plan_drive_run.py`'s planted run. A drive is cut off at an agent's session or a
commit, never after a time. Every expected value is a literal written from the task plan,
`ucl_artifact`'s table and the dispatch blocks of
`user_review_fix_plan_writing_instructions_core.md`.

Deliberately not covered:
- Uninterrupted drives and what a park says: `tests/test_user_review_fix_plan_drive.py`.
- Which entry each saved state takes: `tests/test_fix_plan_entry.py`.
- The watcher's own recovery of a killed run: the `cli` suite's.
"""

from pathlib import Path
from typing import Final

import pytest

from fix_plan_drive_run import (
    ARCHITECTURE,
    LEDGER,
    PARITY,
    PARKED_AT_GATES,
    REVIEW,
    WRITER,
    Cut,
    Drive,
    FixPlanRun,
)
from round_fixtures import git

_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_HALF_FINDING: Final = "state/user_reviews/feat_x_fix_plan/finding_9.md"
_LESSONS: Final = "state/lessons.md"
_ARCH_FILE: Final = "state/architecture_user_review_reviews/feat_x/user_review_1/review_{k}.md"
_NOTE: Final = "state/plan_revisions/feat_x/fix_plan_1_revision_{k}.md"

_LESSONS_COMMIT: Final = "chore: Record lessons for feat_x"
_DRAFT_COMMIT: Final = "chore: Fix plan 1 round {k} partial for feat_x"
_ROUND_COMMIT: Final = "chore: Fix plan 1 round {k} for feat_x"
_PLAN_COMMIT: Final = "chore: Add user-review fix plan for feat_x"
_FIXES_COMMIT: Final = "chore: Flow progress R3 for feat_x"

_PARKED: Final = (3, "stopped: park\n", "")
_WRITE: Final = (
    "Write the user-review fix plan. Branch: feat_x. "
    "User review: state/user_reviews/feat_x_review.md. "
    "Output: state/user_reviews/feat_x_fix_plan.md."
)

_FAIL: Final[dict[str, object]] = {"return": {"outcome": "FAIL", "must_fix_count": 1}}
_OVERLOADED: Final[dict[str, object]] = {
    "is_error": True,
    "return": {"outcome": "blocker", "blocker": "API Error: 529"},
}
_ASKS: Final[dict[str, object]] = {
    "return": {"outcome": "questions", "questions": ["Which screen is meant?"]}
}
_HALF: Final = "half-written"
_FIRST_WRITE_LEFT: Final = {
    _INDEX: f"# {_HALF}\n",
    _HALF_FINDING: f"{_HALF}\n",
    _LESSONS: f"- {_HALF}\n",
}
_REVISION_LEFT: Final = {**_FIRST_WRITE_LEFT, _NOTE.format(k=1): f"- {_HALF}\n"}

_WALK = pytest.mark.parametrize("lost", [False, True], ids=["walk-kept", "walk-lost"])


def _subjects(drive: Drive) -> list[str]:
    """The fix planning's commits, without the start's and the observations'."""
    planning = ("chore: Fix plan ", _LESSONS_COMMIT, _PLAN_COMMIT)
    return [each.subject for each in drive.commits if each.subject.startswith(planning)]


def _assert_kept(run: FixPlanRun, *drives: Drive) -> None:
    """Every commit of `drives` is an ancestor of `HEAD`."""
    history = set(git(run.copy, "rev-list", "HEAD").split())
    made = [commit.sha for drive in drives for commit in drive.commits]
    assert made
    assert [sha for sha in made if sha not in history] == []


def _assert_no_half_plan(run: FixPlanRun) -> None:
    assert git(run.copy, "log", "--format=%s", f"-S{_HALF}") == ""
    left = run.files("state/user_reviews", "state/plan_revisions")
    assert [path for path, text in left.items() if _HALF.encode() in text] == []
    assert run.read(_LESSONS) == "# Lessons\n"


def _revise(files: str, k: int) -> str:
    return (
        f"Revise the fix plan at {_INDEX} per review findings: {files}.\n"
        f"Revision note: {_NOTE.format(k=k)}"
    )


# --- Stops and pauses ----------------------------------------------------------------------------


@pytest.mark.parametrize(("file", "kind"), [("STOP", "stop"), ("PAUSE", "pause")])
def test_a_halt_while_the_writer_is_out_goes_on_at_the_reviewers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, file: str, kind: str
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch, parity=True)

    halted = run.drive(writer=[{"writes": {f"state/{file}": ""}}])

    assert halted.answer == (3, f"stopped: {kind}\n", "")
    assert halted.agents() == [WRITER]
    assert _subjects(halted) == [_DRAFT_COMMIT.format(k=0)]

    run.remove(f"state/{file}")
    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [ARCHITECTURE, PARITY]
    assert _subjects(resumed) == [_ROUND_COMMIT.format(k=0), _PLAN_COMMIT]
    _assert_kept(run, halted)


def test_a_pause_while_the_reviewers_are_out_goes_on_at_the_revision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch, parity=True)

    paused = run.drive(architecture=[{**_FAIL, "writes": {"state/PAUSE": ""}}])

    assert paused.answer == (3, "stopped: pause\n", "")
    assert paused.agents() == [WRITER, ARCHITECTURE, PARITY]
    assert _subjects(paused) == [_DRAFT_COMMIT.format(k=0), _ROUND_COMMIT.format(k=0)]

    run.remove("state/PAUSE")
    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [WRITER, ARCHITECTURE, PARITY]
    assert _subjects(resumed) == [
        _DRAFT_COMMIT.format(k=1),
        _ROUND_COMMIT.format(k=1),
        _PLAN_COMMIT,
    ]
    _assert_kept(run, paused)


def test_three_undelivered_writer_runs_go_on_at_the_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)

    overloaded = run.drive(writer=[_OVERLOADED] * 3)

    assert overloaded.answer == (3, "stopped: undelivered\n", "")
    assert overloaded.agents() == [WRITER] * 3
    assert _subjects(overloaded) == []

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [WRITER, ARCHITECTURE]
    assert resumed.prompts(WRITER) == [_WRITE]
    assert _subjects(resumed) == [
        _DRAFT_COMMIT.format(k=0),
        _ROUND_COMMIT.format(k=0),
        _PLAN_COMMIT,
    ]
    _assert_kept(run, overloaded)


@_WALK
def test_a_review_beside_an_undelivered_one_is_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch, parity=True)

    overloaded = run.drive(parity=[_OVERLOADED] * 3)

    assert overloaded.answer == (3, "stopped: undelivered\n", "")
    assert overloaded.agents() == [WRITER, ARCHITECTURE, PARITY, PARITY, PARITY]
    # The second partial commit carries the review that returned.
    assert _subjects(overloaded) == [_DRAFT_COMMIT.format(k=0)] * 2
    (saved,) = [each for each in overloaded.commits if _ARCH_FILE.format(k=0) in each.files]
    assert saved.files == (_ARCH_FILE.format(k=0),)
    if lost:
        run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [PARITY]
    assert _subjects(resumed) == [_ROUND_COMMIT.format(k=0), _PLAN_COMMIT]
    _assert_kept(run, overloaded)


# --- Lost sessions -------------------------------------------------------------------------------


def _run_with_lessons(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FixPlanRun:
    """A run whose lessons file git tracks, so a killed writer's lessons leave it modified."""
    run = FixPlanRun(tmp_path, monkeypatch)
    run.write(_LESSONS, "# Lessons\n")
    run.commit(_LESSONS)
    return run


@_WALK
def test_a_kill_during_the_first_write_writes_the_plan_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = _run_with_lessons(tmp_path, monkeypatch)
    killed = run.killed_drive(Cut(WRITER, leaving=_FIRST_WRITE_LEFT))
    assert run.read(_INDEX) == f"# {_HALF}\n"
    if lost:
        run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [WRITER, ARCHITECTURE]
    assert resumed.prompts(WRITER) == [_WRITE]
    assert _subjects(resumed) == [
        _DRAFT_COMMIT.format(k=0),
        _ROUND_COMMIT.format(k=0),
        _PLAN_COMMIT,
    ]
    _assert_no_half_plan(run)
    _assert_kept(run, killed)


@_WALK
def test_a_kill_during_a_revision_revises_the_committed_plan_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = _run_with_lessons(tmp_path, monkeypatch)
    killed = run.killed_drive(Cut(WRITER, 2, _REVISION_LEFT), architecture=[_FAIL])
    assert killed.agents() == [WRITER, ARCHITECTURE]
    assert _subjects(killed) == [_DRAFT_COMMIT.format(k=0), _ROUND_COMMIT.format(k=0)]
    assert run.read(_INDEX) == f"# {_HALF}\n"
    if lost:
        run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [WRITER, ARCHITECTURE]
    # A rebuilt round names its review files from the run copy's root.
    review = _ARCH_FILE.format(k=0)
    files = review if lost else f"{run.copy}/{review}"
    assert resumed.prompts(WRITER) == [_revise(files, 1)]
    assert _subjects(resumed) == [
        _DRAFT_COMMIT.format(k=1),
        _ROUND_COMMIT.format(k=1),
        _PLAN_COMMIT,
    ]
    _assert_no_half_plan(run)
    _assert_kept(run, killed)


@_WALK
def test_a_kill_between_the_writers_return_and_its_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = _run_with_lessons(tmp_path, monkeypatch)
    killed = run.killed_drive("lessons", writer=[{"writes": {_LESSONS: "# Lessons\n- new\n"}}])
    assert killed.agents() == [WRITER]
    assert _subjects(killed) == []
    if lost:
        run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    # Without the walk nothing says that the writer had returned.
    assert resumed.agents() == ([WRITER, ARCHITECTURE] if lost else [ARCHITECTURE])
    assert _subjects(resumed) == [
        *([] if lost else [_LESSONS_COMMIT]),
        _DRAFT_COMMIT.format(k=0),
        _ROUND_COMMIT.format(k=0),
        _PLAN_COMMIT,
    ]
    _assert_kept(run, killed)


@_WALK
def test_a_kill_during_a_review_keeps_the_committed_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    killed = run.killed_drive(Cut(ARCHITECTURE))
    assert _subjects(killed) == [_DRAFT_COMMIT.format(k=0)]
    plan = git(run.copy, "show", f"HEAD:{_INDEX}")
    if lost:
        run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [ARCHITECTURE]
    assert _subjects(resumed) == [_ROUND_COMMIT.format(k=0), _PLAN_COMMIT]
    assert git(run.copy, "show", f"HEAD:{_INDEX}") == plan
    _assert_kept(run, killed)


def test_a_kill_after_the_passing_rounds_commit_starts_no_agent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    killed = run.killed_drive("fix-plan")
    assert _subjects(killed) == [_DRAFT_COMMIT.format(k=0), _ROUND_COMMIT.format(k=0)]
    marks = run.marks("HEAD")
    assert (marks["R1"], marks["R2"]) == ("x", " ")
    run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == []
    (plan,) = [each for each in resumed.commits if each.subject == _PLAN_COMMIT]
    marks = run.marks(plan.sha)
    assert (marks["R1"], marks["R2"], marks["R3"]) == ("x", "x", " ")
    assert REVIEW in plan.files
    _assert_kept(run, killed)


# --- The limit -----------------------------------------------------------------------------------


def test_four_failed_rounds_and_a_lost_walk_leave_one_more(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    killed = run.killed_drive(Cut(WRITER, 5), architecture=[_FAIL] * 4)
    assert killed.agents() == [WRITER, ARCHITECTURE] * 4
    run.lose_walk()

    resumed = run.drive(architecture=[_FAIL] * 5)

    assert resumed.answer == _PARKED
    assert resumed.agents() == [WRITER, ARCHITECTURE]
    assert _subjects(resumed) == [_DRAFT_COMMIT.format(k=4), _ROUND_COMMIT.format(k=4)]
    assert run.questions() == ["question_1.md"]
    assert "5 review rounds of the fix plan" in run.question(1)
    _assert_kept(run, killed)


def test_a_spent_limit_asks_the_same_question_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    parked = run.drive(architecture=[_FAIL] * 5)
    assert parked.answer == _PARKED
    question = run.question(1)
    assert "5 review rounds of the fix plan" in question
    run.remove("state/clarifications/feat_x/question_1.md")
    run.lose_walk()

    resumed = run.drive()

    assert resumed.answer == _PARKED
    assert resumed.agents() == []
    assert _subjects(resumed) == []
    assert run.questions() == ["question_1.md"]
    assert run.question(1) == question
    _assert_kept(run, parked)


def test_the_limit_counts_from_an_applied_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    parked = run.drive(architecture=[_FAIL] * 5)
    assert parked.answer == _PARKED
    run.answer(1, "Leave the button where it is\n")
    # Round 5 is the first after the answer; the kill falls in round 6.
    killed = run.killed_drive(Cut(ARCHITECTURE, 2), architecture=[_FAIL])
    assert killed.agents() == [WRITER, ARCHITECTURE, WRITER]
    run.lose_walk()

    resumed = run.drive(architecture=[_FAIL] * 5)

    assert resumed.answer == (3, "stopped: park\nconsumed: 1\n", "")
    assert resumed.agents() == [ARCHITECTURE, *[WRITER, ARCHITECTURE] * 3]
    assert _subjects(resumed)[-1] == _ROUND_COMMIT.format(k=9)
    assert run.questions() == ["question_1.md", "question_2.md"]
    _assert_kept(run, parked, killed)


# --- An answer -----------------------------------------------------------------------------------


@_WALK
def test_an_answer_whose_plan_is_committed_is_consumed_and_not_sent_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    assert run.drive(writer=[_ASKS]).answer == _PARKED
    run.answer(1, "The settings screen\n")
    killed = run.killed_drive(Cut(ARCHITECTURE))
    (prompt,) = killed.prompts(WRITER)
    assert "The settings screen" in prompt
    if lost:
        run.lose_walk()

    resumed = run.drive(architecture=[_FAIL])

    assert resumed.answer == (3, "stopped: park\nconsumed: 1\n", "")
    assert resumed.agents() == [ARCHITECTURE, WRITER, ARCHITECTURE]
    assert [each for each in resumed.sessions if "The settings screen" in each.prompt] == []
    _assert_kept(run, killed)


def test_an_answer_archived_before_it_was_applied_never_writes_the_plan_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    parked = run.drive(architecture=[_FAIL] * 5)
    assert parked.answer == _PARKED
    question = run.question(1)
    run.answer(1, "Leave the button where it is\n")
    stopped = run.drive(writer=[{**_OVERLOADED, "writes": {"state/STOP": ""}}])
    assert stopped.answer == (3, "stopped: stop\n", "")
    # The watcher archives the pair on a stop.
    run.remove(
        "state/STOP",
        "state/clarifications/feat_x/question_1.md",
        "state/clarifications/feat_x/answer_1.md",
    )

    resumed = run.drive()

    assert resumed.answer == _PARKED
    assert resumed.agents() == []
    assert run.question(1) == question
    _assert_kept(run, parked)


# --- The fixes' tick -----------------------------------------------------------------------------


def _assert_ticked_on_disk_alone(run: FixPlanRun) -> None:
    assert "\n- [x] R3. " in run.read(LEDGER)
    assert run.marks("HEAD")["R3"] == " "


def _assert_one_commit_ticks(run: FixPlanRun, earlier: Drive, resumed: Drive) -> None:
    """`R3`'s own commit, in `resumed`, is the first that carries its tick."""
    (tick,) = [each for each in resumed.commits if each.subject == _FIXES_COMMIT]
    assert tick.files == (LEDGER,)
    assert run.marks(tick.sha)["R3"] == "x"
    before = [*earlier.commits, *resumed.commits[: resumed.commits.index(tick)]]
    assert {run.marks(each.sha)["R3"] for each in before} == {" "}


def test_a_kill_at_the_fixes_tick_makes_its_commit_in_the_next_drive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    killed = run.killed_drive("ledger-flip R3")
    assert _subjects(killed)[-1] == _PLAN_COMMIT
    _assert_ticked_on_disk_alone(run)

    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == []
    _assert_one_commit_ticks(run, killed, resumed)
    _assert_kept(run, killed)


def test_a_refused_fixes_tick_parks_and_makes_its_commit_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    parked = run.drive(refusing="ledger-flip R3")
    assert parked.answer == _PARKED
    assert run.questions() == ["question_1.md"]
    assert "\nRaised by: user_review_fixes close (" in run.question(1)
    run.answer(1, "Try again\n")
    _assert_ticked_on_disk_alone(run)

    resumed = run.drive()

    assert resumed.answer == (3, "stopped: park\nconsumed: 1\n", "")
    assert resumed.agents() == []
    _assert_one_commit_ticks(run, parked, resumed)
    _assert_kept(run, parked)


# --- A GitHub job --------------------------------------------------------------------------------


def test_a_job_out_of_time_goes_on_in_a_fresh_clone_at_the_reviewers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixPlanRun(tmp_path, monkeypatch)
    run.commit(REVIEW)
    run.publish_for_real()
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", "1")

    stopped = run.drive()

    assert stopped.answer == (3, "stopped: budget\n", "")
    assert stopped.agents() == [WRITER]
    assert _subjects(stopped) == [_DRAFT_COMMIT.format(k=0)]

    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")
    run.clone_afresh()
    assert not (run.copy / "state/.flow_walker_state").exists()
    assert git(run.copy, "status", "--porcelain") == ""
    resumed = run.drive()

    assert resumed.answer == PARKED_AT_GATES
    assert resumed.agents() == [ARCHITECTURE]
    assert _subjects(resumed) == [_ROUND_COMMIT.format(k=0), _PLAN_COMMIT]
    _assert_kept(run, stopped)
