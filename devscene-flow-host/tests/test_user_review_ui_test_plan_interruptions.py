"""The rule this file exists to enforce: a UI-test plan update that was interrupted lands once,
whole, in a later `devscene-run-driver --engine user_review` drive. That drive does not park on what
the interruption left, and no half-written plan reaches a commit.

- Cut off while the writer runs, by a STOP, a PAUSE, three undelivered runs or a kill: the next
  drive starts the writer from the committed plan, with the saved walk kept or discarded.
- Cut off after the writer returned: the next drive commits what it left with no writer, or, with
  the walk discarded, starts the writer again.
- `RU`'s tick, left on disk alone by a kill, reaches no commit but the update's own.
- A refused commit parks, and its answer makes that commit with no writer.
- In a fresh clone, plan files that are only part of what the writer left are never committed.
- A drive that landed fixes stops before a writer that does not fit the job's time. The next drive
  runs the update first, whatever time it has left, then stops on the budget before the round's
  Run gates.
- A person's edit parks the launch and stays: of the plan while no update is unfinished, of a source
  file always.

Each case runs `ui_test_plan_drive_run.py`'s planted run with its real restore. A drive is cut off
at an agent's session or a commit, never after a time. Every expected value is a literal written
from the task plan.

Deliberately not covered:
- Uninterrupted drives and what a park says: `tests/test_user_review_ui_test_plan_drive.py`.
- Which entry each saved walk takes, and a PAUSE while a writer finishes:
  `tests/test_ui_test_plan_run.py`.
- The state bundle itself: the `cli` suite's. Its result is planted here.
"""

import shutil
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final

import pytest

from fix_item_drive_run import IMPLEMENTER, LAYER_REVIEWER, Fix
from fix_plan_drive_run import LEDGER, Cut, Drive
from round_fixtures import git
from ui_test_plan_drive_run import UI_TESTS_WRITER, UiTestPlanRun, returned

_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_TEST_1: Final = "state/ui_test_plans/feat_x/test_1.md"
_TEST_2: Final = "state/ui_test_plans/feat_x/test_2.md"
_TEST_9: Final = "state/ui_test_plans/feat_x/test_9.md"
_PLANS: Final = "state/ui_test_plans"
_WALKS: Final = "state/.flow_walker_state"
_PLAN: Final = {_INDEX: "one test\n", _TEST_1: "the first test\n"}

_UPDATE: Final = "chore: Add UI-test plan for feat_x"
_TICK: Final = "chore: Flow progress RU for feat_x"
_TREE_TITLE: Final = "# The working copy has modified files"
_HANDED_OFF: Final = (0, "consumed:\nnext: RG\n", "")
_PARKED: Final = (3, "stopped: park\n", "")

_BUTTON: Final = Fix(1, "Centre the button")
_FIXED: Final[dict[str, object]] = {"writes": {"src/button.py": "button\n"}}

_HALF: Final = "half-written"
_LEFT: Final = {path: f"{_HALF}\n" for path in (_INDEX, _TEST_1, _TEST_9)}
_NEW: Final = {_INDEX: "two tests\n", _TEST_2: "the second test\n"}
_LANDED: Final = (_UPDATE, (LEDGER, _TEST_2, _INDEX))

_WALK = pytest.mark.parametrize("discarded", [False, True], ids=["walk-kept", "walk-discarded"])


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, plan: Mapping[str, str] = _PLAN
) -> UiTestPlanRun:
    run = UiTestPlanRun(tmp_path, monkeypatch, _BUTTON, plan=plan)
    run.restore_for_real()
    return run


def _overloaded(*also: str) -> dict[str, object]:
    """A writer cut short after half its edits; `also` is the empty files it leaves beside them."""
    return {
        "is_error": True,
        "return": {"outcome": "blocker", "blocker": "API Error: 529"},
        "writes": {**_LEFT, **dict.fromkeys(also, "")},
    }


def _discard_walk(run: UiTestPlanRun) -> None:
    """The update's walk alone: the record of the started update stays."""
    shutil.rmtree(run.copy / _WALKS / "user_review_ui_test_plan")


def _plan(run: UiTestPlanRun) -> dict[str, str]:
    return {path: text.decode("utf-8") for path, text in run.files(_PLANS).items()}


def _landed(run: UiTestPlanRun) -> list[tuple[str, tuple[str, ...]]]:
    """Every commit of the branch that updates the plan or ticks `RU`, oldest first."""
    found = []
    for line in git(run.copy, "log", "--reverse", "--format=%H %s").splitlines():
        sha, _, subject = line.partition(" ")
        if subject in (_UPDATE, _TICK):
            files = git(run.copy, "show", "--format=", "--name-only", "--no-renames", sha)
            found.append((subject, tuple(sorted(files.splitlines()))))
    return found


def _assert_in_no_commit(run: UiTestPlanRun, text: str) -> None:
    assert git(run.copy, "log", "--all", "--format=%s", f"-S{text}") == ""


def _assert_first_ticked_by(run: UiTestPlanRun, subject: str, *drives: Drive) -> None:
    """The first commit of `drives` that carries `RU`'s tick is the one named `subject`."""
    commits = [commit for drive in drives for commit in drive.commits]
    ticked = [commit.subject for commit in commits if run.marks(commit.sha)["RU"] == "x"]
    assert ticked[:1] == [subject]


# --- Cut off while the writer runs ---------------------------------------------------------------


def _stopped(run: UiTestPlanRun) -> Drive:
    drive = run.drive(implementer=[_FIXED], ui_tests_writer=[_overloaded("state/STOP")])
    assert drive.answer == (3, "stopped: stop\n", "")
    assert drive.agents() == [IMPLEMENTER, LAYER_REVIEWER, UI_TESTS_WRITER]
    run.remove("state/STOP")
    return drive


def _paused(run: UiTestPlanRun) -> Drive:
    drive = run.drive(implementer=[_FIXED], ui_tests_writer=[_overloaded("state/PAUSE")])
    assert drive.answer == (3, "stopped: pause\n", "")
    assert drive.agents() == [IMPLEMENTER, LAYER_REVIEWER, UI_TESTS_WRITER]
    run.remove("state/PAUSE")
    return drive


def _undelivered(run: UiTestPlanRun) -> Drive:
    drive = run.drive(implementer=[_FIXED], ui_tests_writer=[_overloaded()] * 3)
    assert drive.answer == (3, "stopped: undelivered\n", "")
    assert drive.agents() == [IMPLEMENTER, LAYER_REVIEWER, *[UI_TESTS_WRITER] * 3]
    return drive


def _killed(run: UiTestPlanRun) -> Drive:
    drive = run.killed_drive(Cut(UI_TESTS_WRITER, leaving=_LEFT), implementer=[_FIXED])
    assert drive.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert run.read(_INDEX) == f"{_HALF}\n"
    return drive


@_WALK
@pytest.mark.parametrize("committed", [_PLAN, {}], ids=["committed-plan", "first-plan"])
@pytest.mark.parametrize(
    "cut_off", [_stopped, _paused, _undelivered, _killed], ids=["stop", "pause", "overload", "kill"]
)
def test_a_writer_cut_off_is_started_again_from_the_committed_plan(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    cut_off: Callable[[UiTestPlanRun], Drive],
    committed: Mapping[str, str],
    discarded: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, committed)
    earlier = cut_off(run)
    assert _landed(run) == []
    if discarded:
        _discard_walk(run)
    seen = tmp_path / "seen"
    seen.mkdir()
    # Copied by the writer's session before it writes anything.
    captures = {path: str(seen / Path(path).name) for path in (_INDEX, _TEST_1, _TEST_9)}

    resumed = run.drive(ui_tests_writer=[{**returned(_NEW), "captures": captures}])

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == [UI_TESTS_WRITER]
    assert {path.name: path.read_text(encoding="utf-8") for path in seen.iterdir()} == {
        Path(path).name: text for path, text in committed.items()
    }
    assert _landed(run) == [_LANDED]
    assert _plan(run) == {**committed, **_NEW}
    _assert_first_ticked_by(run, _UPDATE, earlier, resumed)
    _assert_in_no_commit(run, _HALF)
    assert run.questions() == []


# --- Cut off after the writer returned -----------------------------------------------------------


def _stopped_before_the_commit(run: UiTestPlanRun) -> Drive:
    session = returned({**_NEW, "state/STOP": ""})
    drive = run.drive(implementer=[_FIXED], ui_tests_writer=[session])
    assert drive.answer == (3, "stopped: stop\n", "")
    run.remove("state/STOP")
    return drive


def _killed_at_the_commit(run: UiTestPlanRun) -> Drive:
    drive = run.killed_drive("ui-test-plan", implementer=[_FIXED], ui_tests_writer=[returned(_NEW)])
    # The real wrapper ticks before it commits; the planted one is killed ahead of both.
    ledger = run.read(LEDGER)
    assert "\n- [ ] RU. " in ledger
    run.write(LEDGER, ledger.replace("\n- [ ] RU. ", "\n- [x] RU. "))
    return drive


@_WALK
@pytest.mark.parametrize(
    "cut_off", [_stopped_before_the_commit, _killed_at_the_commit], ids=["stop", "kill"]
)
def test_an_update_cut_off_before_its_commit_lands_once_with_its_tick(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    cut_off: Callable[[UiTestPlanRun], Drive],
    discarded: bool,
) -> None:
    run = _run(tmp_path, monkeypatch)
    earlier = cut_off(run)
    assert earlier.agents() == [IMPLEMENTER, LAYER_REVIEWER, UI_TESTS_WRITER]
    assert _landed(run) == []
    assert run.marks("HEAD")["RU"] == " "
    if discarded:
        _discard_walk(run)

    resumed = run.drive(ui_tests_writer=[returned(_NEW)] if discarded else [])

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == ([UI_TESTS_WRITER] if discarded else [])
    assert _landed(run) == [_LANDED]
    assert _plan(run) == {**_PLAN, **_NEW}
    _assert_first_ticked_by(run, _UPDATE, earlier, resumed)


def test_a_kill_between_the_lone_tick_and_its_commit_makes_the_commit_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    killed = run.killed_drive(
        "ledger-flip RU", implementer=[_FIXED], ui_tests_writer=[returned({})]
    )
    assert "\n- [x] RU. " in run.read(LEDGER)
    assert run.marks("HEAD")["RU"] == " "

    resumed = run.drive()

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == []
    assert _landed(run) == [(_TICK, (LEDGER,))]
    assert _plan(run) == _PLAN
    _assert_first_ticked_by(run, _TICK, killed, resumed)


def test_a_refused_commit_parks_and_its_answer_makes_it_with_no_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)

    parked = run.drive(
        implementer=[_FIXED], ui_tests_writer=[returned(_NEW)], refusing="ui-test-plan"
    )

    assert parked.answer == _PARKED
    assert run.questions() == ["question_1.md"]
    assert "\nRaised by: user_review_ui_test_plan commit_update (" in run.question(1)
    assert _landed(run) == []

    run.answer(1, "Try again\n")
    resumed = run.drive()

    assert resumed.answer == (0, "consumed: 1\nnext: RG\n", "")
    assert resumed.agents() == []
    assert _landed(run) == [_LANDED]
    assert _plan(run) == {**_PLAN, **_NEW}


# --- A fresh clone -------------------------------------------------------------------------------


def test_a_clone_holding_part_of_the_writers_files_runs_the_writer_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.publish_for_real()
    lost = {_INDEX: "a lost index\n", _TEST_9: "a lost test\n"}
    run.killed_drive("ui-test-plan", implementer=[_FIXED], ui_tests_writer=[returned(lost)])
    head = git(run.copy, "rev-parse", "HEAD")
    # A state bundle carries the ignored and the untracked files, never a changed tracked one.
    carried = {
        path: text.decode("utf-8")
        for path, text in run.files(_WALKS, f"{_PLANS}/feat_x").items()
        if path != _TEST_1
    }
    assert f"{_WALKS}/open_ui_test_update/feat_x.json" in carried
    assert f"{_WALKS}/user_review_ui_test_plan/feat_x.json" in carried
    run.clone_afresh()
    assert git(run.copy, "rev-parse", "HEAD") == head
    for path, text in carried.items():
        run.write(path, text)
    assert _plan(run) == {**_PLAN, _TEST_9: "a lost test\n"}

    resumed = run.drive(ui_tests_writer=[returned(_NEW)])

    assert resumed.answer == _HANDED_OFF
    assert resumed.agents() == [UI_TESTS_WRITER]
    assert _landed(run) == [_LANDED]
    assert _plan(run) == {**_PLAN, **_NEW}
    _assert_in_no_commit(run, "a lost")


def test_a_landed_update_starts_no_writer_in_a_fresh_clone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.publish_for_real()
    landed = run.drive(implementer=[_FIXED], ui_tests_writer=[returned(_NEW)])
    assert landed.answer == _HANDED_OFF
    run.clone_afresh()
    assert not (run.copy / _WALKS).exists()

    again = run.drive()

    assert again.answer == _HANDED_OFF
    assert again.agents() == []
    assert _landed(run) == [_LANDED]
    assert _plan(run) == {**_PLAN, **_NEW}


# --- The time limit ------------------------------------------------------------------------------


def _out_of_time_before_the_writer(run: UiTestPlanRun, monkeypatch: pytest.MonkeyPatch) -> None:
    # Room for the fixes' own tick, which needs 60 seconds, and none for the writer's 1080.
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", str(int(time.time()) + 600))
    stopped = run.drive(implementer=[_FIXED], ui_tests_writer=[returned(_NEW)])
    assert stopped.answer == (3, "stopped: budget\n", "")
    assert stopped.agents() == [IMPLEMENTER, LAYER_REVIEWER]
    assert run.marks("HEAD")["R3"] == "x"
    assert _landed(run) == []


def test_a_job_out_of_time_after_its_fixes_updates_the_plan_first_in_the_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.publish_for_real()
    _out_of_time_before_the_writer(run, monkeypatch)
    head = git(run.copy, "rev-parse", "HEAD")
    run.clone_afresh()
    assert git(run.copy, "rev-parse", "HEAD") == head
    assert run.read("src/button.py") == "button\n"

    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", "1")
    resumed = run.drive(ui_tests_writer=[returned(_NEW)])

    # The round's Run gates row, which runs after a row that worked, keeps the budget.
    assert resumed.answer == (3, "stopped: budget\n", "")
    assert resumed.agents() == [UI_TESTS_WRITER]
    assert _landed(run) == [_LANDED]


# --- A person's edits ----------------------------------------------------------------------------


def _modified_files(question: str) -> list[str]:
    """The run copy's paths a working-copy park names, of those these cases modify."""
    assert question.splitlines()[0] == _TREE_TITLE
    return [path for path in ("src/a.py", _INDEX, _TEST_1) if path in question]


def test_a_persons_plan_edit_parks_before_the_first_update(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    _out_of_time_before_the_writer(run, monkeypatch)
    run.write(_INDEX, "a person's edit\n")

    parked = run.drive(ui_tests_writer=[returned(_NEW)])

    assert parked.answer == _PARKED
    assert parked.agents() == []
    assert _modified_files(run.question(1)) == [_INDEX]
    assert _plan(run) == {**_PLAN, _INDEX: "a person's edit\n"}
    _assert_in_no_commit(run, "a person's edit")


def test_a_persons_plan_edit_parks_after_the_questions_edits_were_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    asks = {
        "return": {
            "outcome": "questions",
            "questions": ["Which screen shows the button?"],
            "ui_test_index": _INDEX,
        },
        "writes": {_INDEX: "an edit before the question\n"},
    }
    asked = run.drive(implementer=[_FIXED], ui_tests_writer=[asks])
    assert asked.answer == _PARKED
    assert _landed(run) == [(_UPDATE, (_INDEX,))]
    run.answer(1, "The settings screen\n")
    run.write(_INDEX, "a person's edit\n")

    parked = run.drive(ui_tests_writer=[returned(_NEW)])

    assert parked.answer == (3, "stopped: park\nheld: 1\n", "")
    assert parked.agents() == []
    assert run.questions() == ["question_1.md", "question_2.md"]
    assert _modified_files(run.question(2)) == [_INDEX]
    assert _plan(run) == {**_PLAN, _INDEX: "a person's edit\n"}
    _assert_in_no_commit(run, "a person's edit")


def test_a_modified_source_file_parks_beside_an_unfinished_update(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    _killed(run)
    run.write("src/a.py", "a person's edit\n")

    parked = run.drive(ui_tests_writer=[returned(_NEW)])

    assert parked.answer == _PARKED
    assert parked.agents() == []
    assert _modified_files(run.question(1)) == ["src/a.py"]
    assert run.read("src/a.py") == "a person's edit\n"
    _assert_in_no_commit(run, "a person's edit")
