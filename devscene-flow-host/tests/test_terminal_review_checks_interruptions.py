"""The rule this file exists to enforce: a user-review round cut before or during its end-of-run
checks finishes them when it is started again, whichever way it ran before and runs next. A fix cut
short is committed once, no closing step is done again, and a question left open is asked again.

Every round starts with every entry up to `R5o` resolved and one check, so the drive that is cut
makes the last two closing commits itself:
- a process killed once a fix changed its file, before the commit: a session taken up both ways, and
  a headless drive taken up by a session;
- a session killed right after the commit of `R5`, before the first check;
- the question about a check that still fails: left open by a headless drive and asked by a session,
  left open by a session, answered, and gone on from by a headless drive, and asked again by the
  next command with nothing run in between;
- STOP, the kill switch and PAUSE, each placed beside the answer to that question: the next command
  stops before the answer's screen goes out;
- a finished round typed again whose check fails by then.

These commits a question or a stop adds, each a literal where it occurs: the user's own correction,
the answer's screen, and the observations of each call or drive that ends with some.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. How
often a check ran is counted by its own script. Every expected value is a literal written from the
task plan's rules, the step's rules and the commit-message policy, never taken from the output of
the code under test, and no case asserts a duration.

Deliberately not covered, with what proves each:
- A kill once the check passed again, at the commit of the fixes and right after it: the step's own
  code, which `test_terminal_closing_interruptions.py` →
  `test_a_run_killed_between_a_fix_and_its_commit_is_taken_up` and
  `test_a_run_killed_at_a_commit_is_taken_up` drive in all three orders.
- A headless drive taken up by a headless one: `test_user_review_end_of_run_drive.py` →
  `test_a_drive_killed_at_the_fix_commit_is_resumed_with_one_fix_commit` and
  `test_an_answered_park_stopped_by_stop_and_archived_checks_again_and_finishes`.
- A kill at or after the commit of `R5` in the other orders:
  `test_terminal_review_end_interruptions.py` → `test_a_round_killed_at_a_commit_is_taken_up`, after
  which either route comes to the checks as it does here.
- The step's other questions left open, a held push of the fixes among them:
  `test_terminal_closing_interruptions.py` →
  `test_a_question_left_open_is_asked_until_it_is_answered`. Answered on the route that asked:
  `test_terminal_review_checks_agreement.py`.
- A stop gone on from by a headless drive: it finds the answered question that
  `test_a_question_a_session_left_open_and_answered_is_gone_on_from_headless` has here.
- A change of the user's own: `test_terminal_review_checks_users_changes.py`.
- A newer review file: `test_terminal_round_starts.py`.
"""

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from fix_plan_drive_run import LEDGER, PAIRS
from observed_run import PlantedCheck
from round_fixtures import commit, git
from round_planning_run import RoundPlanningRun, outcome_of
from task_planning_run import OBSERVATIONS, SUMMARY, answers_in_a_terminal, marked
from terminal_docs_run import Action, drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_ALREADY_FINISHED: Final = "the run was already finished"
_REPLY: Final = "It is done.\n"
_FIXED_FILE: Final = "fixed.txt"
_ROUND_LINE: Final = "# Flow progress — feat_x   (engine: user_review, round 1)\n"

# A commit's subject and files.
_Landed: TypeAlias = tuple[str, tuple[str, ...]]

_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_UP_TO_THE_SECTION: Final[Sequence[_Landed]] = (
    ("chore: Flow progress R5c for feat_x", (LEDGER,)),
    ("chore: Add run summary for feat_x", (LEDGER, SUMMARY)),
)
_FIXED: Final[_Landed] = ("chore: Apply end-of-run fixes for feat_x", (_FIXED_FILE,))
_CORRECTED: Final[_Landed] = ("correct the file", (_FIXED_FILE,))
_REMOVED: Final[_Landed] = ("remove the file", (_FIXED_FILE,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final[_Landed] = ("chore: Flow progress R0 for feat_x", (LEDGER,))
# What a drive or a call had noticed when it ended.
_AT_THE_END: Final[_Landed] = ("chore: Log improvement observations for feat_x", (OBSERVATIONS,))

_COUNTED: Final = 'echo ran >>"$0.ran"\n'
_DIES_ONCE: Final = 'if [ -e "$0.dies" ]; then rm "$0.dies"; kill -9 "$PPID"; exit 1; fi\n'
# A fix made twice would show in the file.
_FIXED_ONCE: Final = PlantedCheck(
    "planted",
    f"{_COUNTED}[ -f {_FIXED_FILE} ]\n",
    f"{_COUNTED}echo fixed >>{_FIXED_FILE}\n{_DIES_ONCE}",
)
# Its fix changes the file, and the check still fails.
_HALF_FIXED: Final = PlantedCheck(
    "planted",
    f"{_COUNTED}grep -qx fixed {_FIXED_FILE} 2>/dev/null\n",
    f"{_COUNTED}echo half >{_FIXED_FILE}\n",
)


class _Round(RoundPlanningRun):
    """`planted` is how many commits there are before the round goes on."""

    planted: int


def _plant(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, check: PlantedCheck) -> _Round:
    run = _Round(tmp_path, monkeypatch, checks=[check])
    run.restore_at_start()
    run.plant_observed(typed=True)
    # The section reads the round's own commits from the one with this subject on.
    git(run.copy, "commit", "-q", "--amend", "-m", _LEDGER_SUBJECT)
    run.write(OBSERVATIONS, "# User-review fix round 1 — Fix 1\n")
    run.commit(OBSERVATIONS)
    run.planted = len(_ids(run))
    return run


def _ids(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _log(run: _Round) -> list[_Landed]:
    """The commits after the planted ones."""
    run.assert_no_refused_commit()
    return [
        (
            git(run.copy, "show", "-s", "--format=%B", sha).strip(),
            tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines()),
        )
        for sha in _ids(run)[run.planted :]
    ]


def _ran(run: RoundPlanningRun, script: str = "check") -> int:
    """How often the planted `check` or `fix` has run, on either route."""
    ran = run.main_repo / f"bin/planted-{script}.sh.ran"
    return len(ran.read_text(encoding="utf-8").splitlines()) if ran.exists() else 0


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """`HEAD` and every file of the run copy and of the main checkout outside `.git`."""
    # `run` clears the terminal record, an aid no answer depends on.
    record = run.copy / "state/.flow_walker_state/terminal_runs/feat_x.json"
    files = {
        path.relative_to(root.parent).as_posix(): path.read_bytes()
        for root in (run.copy, run.main_repo)
        for path in root.rglob("*")
        if path.is_file() and path != record and ".git" not in path.relative_to(root).parts
    }
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


def _assert_ended(
    run: _Round, commits: Sequence[_Landed], *, fixes: int = 1, asked: int = 0
) -> None:
    """`commits` are those after the section's, `fixes` is how often the fix ran, and `asked` how
    many questions the round asked."""
    assert _log(run) == [*_UP_TO_THE_SECTION, *commits]
    assert git(run.copy, "show", f"HEAD:{_FIXED_FILE}") == "fixed\n"
    assert _ran(run, "fix") == fixes
    assert len(list((run.copy / PAIRS).rglob("question_*.md"))) == asked
    assert run.questions() == []
    outcome = outcome_of(run)
    assert outcome.uncommitted == ()
    assert outcome.ledger.startswith(_ROUND_LINE)
    assert marked(outcome.ledger, " ") == ()


# --- going on -------------------------------------------------------------------------------------


def _type(run: RoundPlanningRun, *, replies: Sequence[str] = ()) -> Action:
    return drive_session(run, "user_review", answers_in_a_terminal({}), replies=replies)


def _typed_again(run: RoundPlanningRun) -> None:
    action = _type(run)
    assert action == Action("done", action.notes, summary=run.copy / SUMMARY)
    assert _ALREADY_FINISHED not in action.notes


def _headless(run: RoundPlanningRun) -> None:
    assert run.drive_headless(until="R5") == (0, "consumed:\nnext: done\n", ""), run.log()


def _pair(run: RoundPlanningRun) -> tuple[Path, Path]:
    return run.copy / PAIRS / "question_1.md", run.copy / PAIRS / "answer_1.md"


def _assert_asks(run: RoundPlanningRun) -> None:
    """The command typed asks the check's question alone."""
    action = _type(run)
    assert (action.kind, action.questions) == ("ask", (_pair(run),)), action
    assert run.question(1).startswith("# End-of-run check planted still fails\n")


def _correct_the_file(run: RoundPlanningRun) -> None:
    run.write(_FIXED_FILE, "fixed\n")
    commit(run.copy, [run.copy / _FIXED_FILE], "correct the file")


# --- a kill ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)
def test_a_round_killed_between_a_fix_and_its_commit_is_taken_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    was_headless: bool,
    go_on: Callable[[RoundPlanningRun], None],
) -> None:
    run = _plant(tmp_path, monkeypatch, _FIXED_ONCE)
    (run.main_repo / "bin/planted-fix.sh.dies").touch()
    if was_headless:
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", {})
    assert _log(run) == list(_UP_TO_THE_SECTION)
    assert outcome_of(run).uncommitted == (f"?? {_FIXED_FILE}",)

    go_on(run)

    _assert_ended(run, [_FIXED])


def test_a_session_killed_after_the_commit_of_r5_goes_on_to_the_checks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _plant(tmp_path, monkeypatch, _FIXED_ONCE)
    run.kill_at_commit("run-summary-R5", landed=True)
    drive_session_until_killed(run, "user_review", {})
    assert _log(run) == list(_UP_TO_THE_SECTION)
    assert _ran(run) == 0
    summary = run.read(SUMMARY)

    _typed_again(run)

    assert run.read(SUMMARY) == summary
    _assert_ended(run, [_FIXED])


# --- the question ---------------------------------------------------------------------------------


def test_a_question_a_headless_drive_left_open_is_asked_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _plant(tmp_path, monkeypatch, _HALF_FIXED)
    assert run.drive_headless(until="R5") == (3, "stopped: park\n", ""), run.log()
    ran = _ran(run)

    _assert_asks(run)
    assert _ran(run) == ran
    _correct_the_file(run)
    action = _type(run, replies=[_REPLY])

    assert (action.kind, action.next_entry) == ("done", None), action
    _assert_ended(run, [_FIXED, _CORRECTED, _AT_THE_END, _SCREENED, _AT_THE_END], asked=1)


def test_a_question_a_session_left_open_and_answered_is_gone_on_from_headless(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _plant(tmp_path, monkeypatch, _HALF_FIXED)
    _assert_asks(run)
    _correct_the_file(run)
    run.answer(1, _REPLY)

    assert run.drive_headless(until="R5") == (0, "consumed: 1\nnext: done\n", ""), run.log()

    _assert_ended(run, [_FIXED, _CORRECTED, _SCREENED, _AT_THE_END], asked=1)


def test_a_question_a_session_left_open_is_asked_again_with_nothing_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _plant(tmp_path, monkeypatch, _HALF_FIXED)
    _assert_asks(run)
    # The scripts' own counts are among them.
    files = _files(run)

    _assert_asks(run)

    assert _files(run) == files
    assert run.started == []


# --- the stops ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "reason", "made"),
    [
        pytest.param("STOP", "stop", [_AT_THE_END], id="STOP"),
        pytest.param("AUTONOMOUS_STOP", "kill-switch", [_AT_THE_END], id="kill-switch"),
        # A PAUSE is the user's own, and is no observation.
        pytest.param("PAUSE", "pause", [], id="PAUSE"),
    ],
)
def test_a_stop_beside_the_answer_runs_no_check_and_the_round_goes_on(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    made: Sequence[_Landed],
) -> None:
    run = _plant(tmp_path, monkeypatch, _HALF_FIXED)
    _assert_asks(run)
    _correct_the_file(run)
    run.answer(1, _REPLY)
    placed = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    placed.touch()
    ran = _ran(run)

    action = _type(run)

    assert (action.kind, action.reason) == ("stopped", reason), action
    assert action.go_on == f"Delete {placed}, then type {_TYPED} to go on."
    assert _ran(run) == ran
    assert run.started == []
    stopped = [_FIXED, _CORRECTED, *made]
    assert _log(run) == [*_UP_TO_THE_SECTION, *stopped]
    placed.unlink()

    _typed_again(run)

    assert _ran(run) == ran + 1
    _assert_ended(run, [*stopped, _AT_THE_END, _SCREENED, _AT_THE_END], asked=1)


# --- a finished round -----------------------------------------------------------------------------


def test_a_finished_round_typed_again_fixes_a_check_that_fails_now(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _plant(tmp_path, monkeypatch, _FIXED_ONCE)
    _typed_again(run)
    _assert_ended(run, [_FIXED])
    git(run.copy, "rm", "-q", "--", _FIXED_FILE)
    git(run.copy, "commit", "-q", "-m", _REMOVED[0])

    action = _type(run)

    assert action == Action("done", action.notes, summary=run.copy / SUMMARY)
    assert action.notes[-1] == _ALREADY_FINISHED
    _assert_ended(run, [_FIXED, _REMOVED, _FIXED], fixes=2)
