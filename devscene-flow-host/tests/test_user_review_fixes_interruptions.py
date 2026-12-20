"""The rule this file exists to enforce: a round's fixes that were interrupted go on from their
commits. The next `devscene-run-driver --engine user_review` drive starts at the first fix `HEAD`
holds open and runs it whole, every fix already committed stays, and nothing the interrupted fix
left in the working tree reaches a commit or parks the launch.

- A STOP, three undelivered runs and a kill at an agent or at the fix's commit all do so.
- A tick that is on disk alone counts for nothing: a fix so ticked is run, and `R3` gets its own
  commit, which is the first to carry its tick.
- The limit of five failed reviews counts those an earlier drive made. Only an answer starts it
  again, an answer the watcher archived included.
- With no fix unfinished, a modified source file is a person's and parks the launch.
- A job relaunched in its own checkout, the main one, undoes the interrupted fix's edits there too.
- A job out of time leaves everything the next one needs in the pushed branch, but for an
  unfinished fix's review files, which the state bundle carries.

Each case runs `fix_item_drive_run.py`'s planted run with its real restore. A drive is cut off at an
agent's session or a commit, never after a time. Every expected value is a literal written from the
task plan and `unit_loop_core.md`.

Deliberately not covered:
- Uninterrupted drives and what a park says: `tests/test_user_review_fixes_drive.py`.
- A lost walk when the fix left no review file and no tick: nothing then tells its edits from a
  person's.
- The state bundle itself, and the watcher's archiving: the `cli` suite's.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

import pytest

from fix_item_drive_run import APP, IMPLEMENTER, LAYER_REVIEWER, Fix, FixItemRun
from fix_plan_drive_run import LEDGER, PAIRS, Cut, Drive
from round_fixtures import git

_INDEX: Final = "state/user_reviews/feat_x_fix_plan.md"
_FINDING: Final = "state/user_reviews/feat_x_fix_plan/finding_{k}.md"
_REVIEWS: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_{k}"
_BUTTON_COMMIT: Final = "fix: User review finding 1 — Centre the button."
_COLOUR_COMMIT: Final = "fix: User review finding 2 — Soften the colour."
_FIXES_COMMIT: Final = "chore: Flow progress R3 for feat_x"
_TREE_TITLE: Final = "# The working copy has modified files"

_HANDED_OFF: Final = (0, "consumed:\nnext: RG\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_PAUSED: Final = (3, "stopped: pause\n", "")

_BUTTON: Final = Fix(1, "Centre the button")
_COLOUR: Final = Fix(2, "Soften the colour")

_HALF: Final = "half-written"
_LEFT: Final = {"src/a.py": f"{_HALF}\n", "src/left.py": f"{_HALF}\n"}
_BUTTON_WORK: Final[dict[str, object]] = {"writes": {"src/button.py": "button\n"}}
_COLOUR_WORK: Final[dict[str, object]] = {"writes": {"src/colour.py": "colour\n"}}
_HALF_WORK: Final[dict[str, object]] = {"writes": _LEFT}
_OVERLOADED: Final[dict[str, object]] = {
    "is_error": True,
    "return": {"outcome": "blocker", "blocker": "API Error: 529"},
    "writes": _LEFT,
}
_FAILS: Final[dict[str, object]] = {
    "return": {"outcome": "FAIL", "must_fix_count": 1},
    "review_text": f"# {APP} review — the fix — iteration 0\n\n## Must Fix\n1. **Half done**\n",
}

_WALK = pytest.mark.parametrize("lost", [False, True], ids=["walk-kept", "walk-lost"])


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *fixes: Fix) -> FixItemRun:
    run = FixItemRun(tmp_path, monkeypatch, *fixes)
    run.restore_for_real()
    return run


def _review_file(k: int, n: int) -> str:
    return f"{_REVIEWS.format(k=k)}/review_{n}.md"


def _fix_commits(*drives: Drive) -> list[tuple[str, tuple[str, ...]]]:
    return [
        (commit.subject, commit.files)
        for drive in drives
        for commit in drive.commits
        if "User review finding" in commit.subject
    ]


def _ticks(index: str) -> list[str]:
    """Each readiness entry's mark and finding, in plan order."""
    lines = [line for line in index.splitlines() if line[1:4] == ". ["]
    return [f"{line[4]}{line.split('**')[1][-1]}" for line in lines]


def _committed_ticks(run: FixItemRun) -> list[str]:
    return _ticks(git(run.copy, "show", f"HEAD:{_INDEX}"))


def _assert_kept(run: FixItemRun, *drives: Drive) -> None:
    """Every commit of `drives` is an ancestor of `HEAD`."""
    history = set(git(run.copy, "rev-list", "HEAD").split())
    made = [commit.sha for drive in drives for commit in drive.commits]
    assert made
    assert [sha for sha in made if sha not in history] == []


def _assert_nothing_half_written(run: FixItemRun) -> None:
    assert git(run.copy, "log", "--format=%s", f"-S{_HALF}") == ""
    assert run.read("src/a.py") == "a = 1\n"
    assert not (run.copy / "src/left.py").exists()
    assert _HALF not in run.read(_FINDING.format(k=1))


def _limit_lines(question: str) -> list[str]:
    return [line for line in question.splitlines() if line.startswith("Review limit: ")]


# --- Interrupted in the second of two fixes ------------------------------------------------------


def _stopped(run: FixItemRun) -> Drive:
    drive = run.drive(
        implementer=[_BUTTON_WORK, {"writes": {**_LEFT, "state/STOP": ""}}],
    )
    assert drive.answer == (3, "stopped: stop\n", "")
    run.remove("state/STOP")
    return drive


def _undelivered(run: FixItemRun) -> Drive:
    drive = run.drive(implementer=[_BUTTON_WORK, *[_OVERLOADED] * 3])
    assert drive.answer == (3, "stopped: undelivered\n", "")
    return drive


def _killed_in_the_implementer(run: FixItemRun) -> Drive:
    return run.killed_drive(Cut(IMPLEMENTER, 2, _LEFT), implementer=[_BUTTON_WORK])


def _killed_in_the_reviewer(run: FixItemRun) -> Drive:
    return run.killed_drive(Cut(LAYER_REVIEWER, 2), implementer=[_BUTTON_WORK, _HALF_WORK])


def _killed_at_the_commit(run: FixItemRun) -> Drive:
    drive = run.killed_drive("review_item 2", implementer=[_BUTTON_WORK, _HALF_WORK])
    assert _ticks(run.read(_INDEX)) == ["x1", "x2"]
    return drive


@dataclass(frozen=True)
class _Interruption:
    """`agents` is those of the interrupted drive's second fix; `reviews` the review files that fix
    had when the drive ended."""

    cause: Callable[[FixItemRun], Drive]
    agents: list[str] = field(default_factory=list)
    reviews: int = 0


@pytest.mark.parametrize(
    "interruption",
    [
        pytest.param(_Interruption(_stopped, [IMPLEMENTER]), id="stop"),
        pytest.param(_Interruption(_undelivered, [IMPLEMENTER] * 3), id="undelivered"),
        pytest.param(_Interruption(_killed_in_the_implementer), id="kill-implementer"),
        pytest.param(_Interruption(_killed_in_the_reviewer, [IMPLEMENTER]), id="kill-reviewer"),
        pytest.param(
            _Interruption(_killed_at_the_commit, [IMPLEMENTER, LAYER_REVIEWER], 1),
            id="kill-commit",
        ),
    ],
)
def test_an_interrupted_second_fix_is_run_whole_by_the_next_drive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, interruption: _Interruption
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON, _COLOUR)

    cut_off = interruption.cause(run)

    assert cut_off.agents() == [IMPLEMENTER, LAYER_REVIEWER, *interruption.agents]
    first = (_BUTTON_COMMIT, ("src/button.py", _review_file(1, 0), _INDEX))
    assert _fix_commits(cut_off) == [first]
    assert _committed_ticks(run) == ["x1", " 2"]

    resumed = run.drive(implementer=[_COLOUR_WORK])

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    (prompt,) = resumed.prompts(IMPLEMENTER)
    assert prompt.startswith(f"Implement 2. Soften the colour from {_FINDING.format(k=2)}.\n")
    reviews = [_review_file(2, n) for n in range(interruption.reviews + 1)]
    assert _fix_commits(resumed) == [(_COLOUR_COMMIT, ("src/colour.py", *reviews, _INDEX))]
    assert _committed_ticks(run) == ["x1", "x2"]
    _assert_nothing_half_written(run)
    _assert_kept(run, cut_off)


# --- The round's tick ----------------------------------------------------------------------------


def _assert_ticked_on_disk_alone(run: FixItemRun) -> None:
    assert "\n- [x] R3. " in run.read(LEDGER)
    assert run.marks("HEAD")["R3"] == " "


def _assert_one_commit_ticks(run: FixItemRun, earlier: Drive, resumed: Drive) -> None:
    """`R3`'s own commit, in `resumed`, is the first that carries its tick."""
    (tick,) = [each for each in resumed.commits if each.subject == _FIXES_COMMIT]
    assert tick.files == (LEDGER,)
    assert run.marks(tick.sha)["R3"] == "x"
    before = [*earlier.commits, *resumed.commits[: resumed.commits.index(tick)]]
    assert {run.marks(each.sha)["R3"] for each in before} == {" "}


def test_a_kill_between_the_rounds_tick_and_its_commit_makes_the_commit_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    killed = run.killed_drive("ledger-flip R3", implementer=[_BUTTON_WORK])
    assert [subject for subject, _ in _fix_commits(killed)] == [_BUTTON_COMMIT]
    _assert_ticked_on_disk_alone(run)

    resumed = run.drive()

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == []
    _assert_one_commit_ticks(run, killed, resumed)
    _assert_kept(run, killed)


def test_a_refused_tick_of_the_round_makes_its_commit_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    parked = run.drive(implementer=[_BUTTON_WORK], refusing="ledger-flip R3")
    assert parked.answer == _PARKED
    assert [subject for subject, _ in _fix_commits(parked)] == [_BUTTON_COMMIT]
    assert "\nRaised by: user_review_fixes close (" in run.question(1)
    run.answer(1, "Try again\n")
    _assert_ticked_on_disk_alone(run)

    resumed = run.drive()

    assert resumed.answer == (0, "consumed: 1\nnext: RG\n", "")
    assert resumed.agents() == []
    _assert_one_commit_ticks(run, parked, resumed)
    _assert_kept(run, parked)


# --- The limit -----------------------------------------------------------------------------------


@_WALK
def test_four_failed_reviews_and_a_kill_leave_one_more(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lost: bool
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    killed = run.killed_drive(
        Cut(IMPLEMENTER, 5, _LEFT), implementer=[_BUTTON_WORK] * 4, reviewer=[_FAILS] * 4
    )
    assert killed.agents() == [IMPLEMENTER, LAYER_REVIEWER] * 4
    if lost:
        run.lose_walk()

    resumed = run.drive(implementer=[_BUTTON_WORK] * 2, reviewer=[_FAILS] * 2)

    assert resumed.answer == _PARKED
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert _fix_commits(killed, resumed) == []
    assert run.questions() == ["question_1.md"]
    assert _limit_lines(run.question(1)) == [f"Review limit: app — {_review_file(1, 4)}"]
    _assert_nothing_half_written(run)


def _spend_the_limit(run: FixItemRun) -> None:
    parked = run.drive(implementer=[_BUTTON_WORK] * 5, reviewer=[_FAILS] * 5)
    assert parked.answer == _PARKED
    assert _limit_lines(run.question(1)) == [f"Review limit: app — {_review_file(1, 4)}"]


def test_a_spent_limit_asks_again_with_no_agent_when_its_question_was_removed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    _spend_the_limit(run)
    run.remove(f"{PAIRS}/question_1.md")

    again = run.drive(implementer=[_BUTTON_WORK])

    assert again.answer == _PARKED
    assert again.agents() == []
    assert run.questions() == ["question_1.md"]
    question = run.question(1)
    assert _limit_lines(question) == [f"Review limit: app — {_review_file(1, 4)}"]
    assert "reason `cap`, on Finding 1 of user-review round 1." in question


def test_an_answered_limit_is_spent_only_by_five_new_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    _spend_the_limit(run)
    run.answer(1, "Keep the old label\n")
    killed = run.killed_drive(
        Cut(IMPLEMENTER, 5, _LEFT), implementer=[_BUTTON_WORK] * 4, reviewer=[_FAILS] * 4
    )
    assert killed.agents() == [IMPLEMENTER, LAYER_REVIEWER] * 4

    resumed = run.drive(implementer=[_BUTTON_WORK] * 2, reviewer=[_FAILS] * 2)

    assert resumed.answer == (3, "stopped: park\nheld: 1\n", "")
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert run.questions() == ["question_1.md", "question_2.md"]
    assert _limit_lines(run.question(2)) == [f"Review limit: app — {_review_file(1, 9)}"]


def test_an_answer_archived_on_a_stop_reaches_its_fix_and_still_counts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    _spend_the_limit(run)
    run.answer(1, "Keep the old label\n")
    stopped = run.drive(implementer=[{"writes": {**_LEFT, "state/STOP": ""}}])
    assert stopped.answer == (3, "stopped: stop\n", "")
    run.remove("state/STOP")
    for name in ("question_1.md", "answer_1.md"):
        run.write(f"{PAIRS}/answered/{name}", run.read(f"{PAIRS}/{name}"))
        run.remove(f"{PAIRS}/{name}")

    # Four more failures would pass the limit if the answer no longer counted.
    resumed = run.drive(implementer=[_BUTTON_WORK] * 5, reviewer=[_FAILS] * 4)

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER] * 5
    assert "\nKeep the old label\n" in resumed.prompts(IMPLEMENTER)[0]
    assert [subject for subject, _ in _fix_commits(resumed)] == [_BUTTON_COMMIT]
    assert run.questions() == []
    _assert_nothing_half_written(run)


# --- The working tree ----------------------------------------------------------------------------


def _assert_parks_on_a_persons_edit(run: FixItemRun) -> None:
    run.write("src/a.py", "a person's edit\n")

    parked = run.drive(implementer=[_COLOUR_WORK])

    assert parked.answer == _PARKED
    assert parked.agents() == []
    question = run.question(1).splitlines()
    assert question[0] == _TREE_TITLE
    assert [line for line in question if "src/a.py" in line]
    assert run.read("src/a.py") == "a person's edit\n"
    assert git(run.copy, "show", "HEAD:src/a.py") == "a = 1\n"


def test_a_modified_source_file_parks_before_the_first_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _assert_parks_on_a_persons_edit(_run(tmp_path, monkeypatch, _BUTTON, _COLOUR))


def test_a_modified_source_file_parks_between_two_fixes_after_a_pause(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON, _COLOUR)
    work = {"writes": {"src/button.py": "button\n", "state/PAUSE": ""}}
    paused = run.drive(implementer=[work])
    assert paused.answer == _PAUSED
    assert [subject for subject, _ in _fix_commits(paused)] == [_BUTTON_COMMIT]
    run.remove("state/PAUSE")

    _assert_parks_on_a_persons_edit(run)


def test_a_fix_whose_walk_a_graph_change_discarded_is_still_undone_and_run_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    run.killed_drive(Cut(IMPLEMENTER, leaving=_LEFT))
    ledger = run.read(LEDGER).splitlines()
    (recorded,) = [line for line in ledger if line.startswith("- graph-hash: ")]
    older = f"- graph-hash: sha256:{'0' * 64}"
    run.write(LEDGER, run.read(LEDGER).replace(recorded, older))
    run.commit(LEDGER)
    asked = run.drive()
    assert asked.answer == _PARKED
    assert run.question(1).startswith("# The run's graphs changed since this run recorded them\n")
    assert run.read("src/a.py") == f"{_HALF}\n"
    run.answer(1, "continue\n")

    resumed = run.drive(implementer=[_BUTTON_WORK])

    assert resumed.answer == (0, "consumed: 1\nnext: RG\n", "")
    assert "chore: Record graph hash for feat_x" in [each.subject for each in resumed.commits]
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert _fix_commits(resumed) == [
        (_BUTTON_COMMIT, ("src/button.py", _review_file(1, 0), _INDEX))
    ]
    _assert_nothing_half_written(run)


# --- A GitHub job --------------------------------------------------------------------------------


def test_a_job_relaunched_in_its_checkout_commits_nothing_an_overloaded_fix_left(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = FixItemRun(tmp_path, monkeypatch, _BUTTON)
    run.restore_for_real(job_checkout=True)
    monkeypatch.setenv("HARNESS_JOB_MODE", "1")
    cut_off = run.drive(implementer=[_OVERLOADED] * 3)
    assert cut_off.answer == (3, "stopped: undelivered\n", "")
    assert run.read("src/a.py") == f"{_HALF}\n"

    resumed = run.drive(implementer=[_BUTTON_WORK])

    assert resumed.answer == _HANDED_OFF
    assert _fix_commits(cut_off, resumed) == [
        (_BUTTON_COMMIT, ("src/button.py", _review_file(1, 0), _INDEX))
    ]
    _assert_nothing_half_written(run)


def test_a_job_out_of_time_goes_on_at_the_next_fix_in_a_fresh_clone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON, _COLOUR)
    run.publish_for_real()
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", "1")

    stopped = run.drive(implementer=[_BUTTON_WORK, _COLOUR_WORK])

    assert stopped.answer == (3, "stopped: budget\n", "")
    assert stopped.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert [subject for subject, _ in _fix_commits(stopped)] == [_BUTTON_COMMIT]

    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")
    run.clone_afresh()
    assert not (run.copy / "state/.flow_walker_state").exists()
    _assert_kept(run, stopped)
    resumed = run.drive(implementer=[_COLOUR_WORK])

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert [subject for subject, _ in _fix_commits(resumed)] == [_COLOUR_COMMIT]


def test_an_unfinished_fixs_review_files_still_count_in_a_fresh_clone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch, _BUTTON)
    run.publish_for_real()
    run.killed_drive(
        Cut(IMPLEMENTER, 5, _LEFT), implementer=[_BUTTON_WORK] * 4, reviewer=[_FAILS] * 4
    )
    reviews = run.files(_REVIEWS.format(k=1))
    assert sorted(reviews) == [_review_file(1, n) for n in range(4)]
    run.clone_afresh()
    assert run.files(_REVIEWS.format(k=1)) == {}
    for path, text in reviews.items():
        run.write(path, text.decode("utf-8"))

    resumed = run.drive(implementer=[_BUTTON_WORK] * 2, reviewer=[_FAILS] * 2)

    assert resumed.answer == _PARKED
    assert resumed.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert _limit_lines(run.question(1)) == [f"Review limit: app — {_review_file(1, 4)}"]
