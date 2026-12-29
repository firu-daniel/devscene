"""The rule this file exists to enforce: the interactive tests of a task run typed in a terminal
neither discard nor commit a change the user made, but for the three the list below names.

Every case runs twice: in a run copy, and with the main checkout as the worktree. It starts at a
branch whose reviews are done, with `E` open. The user has:
- changes the tests have no business with, all at once: a changed, a staged, a new and a deleted
  source file, and a new file in the round's folder. Round 1 has a passed and a failed test, round 2
  passes, and the run goes on to its end. The bytes and the staged state of each are compared before
  and after every call;
- an edit in the UI-test index while a test that passes is out: asked about, and again while it
  stands. Once the user committed it the pass is committed, and the test is not run again;
- an edit in a finding of a failed test, made after its tester returned: the test runs again, the
  edit is in no commit, and its copy is kept.

What cannot be told apart, with the case that shows it:
- A file of the user's in the round's folder that has a name of the test going out is moved away,
  and its copy kept: `test_a_file_with_a_name_of_the_test_going_out_is_moved_away`.
- So is one that stands where the round's merged index is written:
  `test_a_file_where_the_merged_index_goes_is_moved_away`.
- An edit of a tester's file, made while that tester is still out, counts as the tester's and goes
  into the commit, with no copy:
  `test_an_edit_made_while_the_tester_is_out_goes_into_the_findings_commit`.
Every copy is under `state/scratch/`.

The runs are `task_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules and the commit-message policy, or a
file as its tester wrote it, never taken from the output of the code under test.

Deliberately not covered:
- The session's fix commits, which take every changed file. The first case commits its fix without
  the user's changes, so that they are there in round 2 too.
- An edit in a finding made after a cut session: `test_terminal_tests_interruptions.py`.
- Whose a file is, name by name: `test_test_dispatch.py` and `test_test_round_functions.py`.
- An edit of the ledger or of the task prompt: the suites of the other steps.
- The real commit wrapper: the `cli` suite's.
"""

import hashlib
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, TextIO, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
import terminal_docs_run
from devscene_flow_host.commands.flow_walker import main
from docs_catalog_drive_run import ScriptedAnswer
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import commit, git
from task_planning_run import (
    LEDGER,
    OBSERVATIONS,
    UI_INDEX,
    UI_TESTER,
    TaskPlanningRun,
    answers_in_a_terminal,
    outcome_of,
)
from terminal_docs_run import Action, drive_session

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

_PAGE: Final = "app/page.txt"
_BLANK: Final = UiFinding("The page is blank")
_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_FINDING: Final = f"{_FOLDER}/finding_t1_1.md"
_TEST_INDEX: Final = f"{_FOLDER}/qa_review_0_t1.md"
_SET_ASIDE: Final = "state/scratch/set-aside-feat_x"

_CHANGED: Final = "src/changed.py"
_STAGED: Final = "src/staged.py"
_DELETED: Final = "src/deleted.py"
_NEW: Final = "src/new.py"
_NOTES: Final = f"{_FOLDER}/notes.md"
_WORK: Final[Mapping[str, str]] = {
    _CHANGED: "changed\n",
    _STAGED: "staged\n",
    _DELETED: "deleted\n",
}
# A carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = "MINE\r\nno newline at the end"
_MY_COMMIT: Final = "my own commit"

_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)


# --- the commits, as literals ---------------------------------------------------------------------


def _passed(test: int, folder: str = _FOLDER) -> _Commit:
    files = (f"{folder}/qa_review_0_t{test}.md", UI_INDEX)
    return f"chore: Mark UI test {test} passing for feat_x", files


def _found(test: int) -> _Commit:
    """The commit of a round in which `test` alone failed, with one finding."""
    names = (f"finding_t{test}_1.md", "qa_review_0.md", f"qa_review_0_t{test}.md")
    return "chore: add code review for feat_x", tuple(f"{_FOLDER}/{name}" for name in names)


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _flip("P0")
_FIXED: Final[_Commit] = ("fix: QA finding 1 — The page is blank", (_PAGE, _MERGED))


# --- the run --------------------------------------------------------------------------------------


def _planted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> TaskPlanningRun:
    run = TaskPlanningRun(tmp_path, monkeypatch, main_checkout=main_checkout)
    assert (run.main_repo == run.copy) == main_checkout
    run.commit_reviews(_WORK, tests_open=True)
    run.gates(ends("pass"))
    return run


def _fails(test: int) -> ScriptedAnswer:
    return fake_interactive_tests.tester_answers(test, findings=[_BLANK])


def _passes(test: int, round_number: int = 1) -> ScriptedAnswer:
    return fake_interactive_tests.tester_answers(test, round_number=round_number)


def _testers(*tests: ScriptedAnswer) -> dict[str, list[ScriptedAnswer]]:
    return answers_in_a_terminal({}, tests=tests)


def _write_mine(run: TaskPlanningRun, relative: str) -> None:
    run.write(relative, _MINE)


def _appends_mine(run: TaskPlanningRun, relative: str) -> str:
    """The text it then has."""
    text = run.read(relative) + "\nMINE"
    run.write(relative, text)
    return text


def _commits(run: TaskPlanningRun) -> list[_Commit]:
    """Those after the UI-test plan's."""
    outcome = outcome_of(run)
    assert set(outcome.observations) <= {(OBSERVATIONS,)}
    found = [(each.subject, each.files) for each in outcome.commits]
    assert [subject for subject, _ in found[:3]] == ["fixture", "reviews", "ui tests"]
    return found[3:]


def _sent(run: TaskPlanningRun) -> list[int]:
    """The test of each tester sent out."""
    prompts = [each.prompt for each in run.started if each.agent == UI_TESTER]
    return [int(n) for each in prompts for n in re.findall(r"^test_ids: (\d+)$", each, re.M)]


def _copies(run: TaskPlanningRun) -> dict[str, bytes]:
    """What was set aside, by its path in the checkout."""
    folder = run.copy / _SET_ASIDE
    return {
        "/".join(path.relative_to(folder).parts[1:]): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file()
    }


def _assert_blob(run: TaskPlanningRun, revision: str, text: str) -> None:
    """`revision` is `<commit>:<path>`, or `:<path>` for git's index. The id is git's own of the
    bytes, so no line ending is lost on the way."""
    data = text.encode("utf-8")
    expected = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()
    assert git(run.copy, "rev-parse", revision).strip() == expected


def _assert_done(action: Action) -> None:
    assert (action.kind, action.next_entry) == ("done", None), action


def _assert_hands_the_fixes_over(run: TaskPlanningRun, action: Action) -> None:
    assert (action.next_entry, action.findings) == ("E", run.copy / _MERGED), action


# --- changes the tests have no business with ------------------------------------------------------

_MY_STATUS: Final = (
    f" D {_DELETED}",
    f" M {_CHANGED}",
    f"?? {_NEW}",
    f"?? {_NOTES}",
    f"M  {_STAGED}",
)


def _makes_my_changes(run: TaskPlanningRun) -> None:
    for relative in (_CHANGED, _STAGED, _NEW, _NOTES):
        _write_mine(run, relative)
    git(run.copy, "add", "--", _STAGED)
    (run.copy / _DELETED).unlink()


def _assert_mine_stand(run: TaskPlanningRun) -> None:
    for relative in (_CHANGED, _STAGED, _NEW, _NOTES):
        assert (run.copy / relative).read_bytes() == _MINE.encode("utf-8"), relative
    assert not run.exists(_DELETED)
    mine = (_CHANGED, _STAGED, _DELETED, _NEW, _NOTES)
    status = git(run.copy, "status", "--porcelain", "--untracked-files=all", "--", *mine)
    assert sorted(status.splitlines()) == list(_MY_STATUS)
    _assert_blob(run, f":{_STAGED}", _MINE)
    _assert_blob(run, f":{_CHANGED}", _WORK[_CHANGED])


def _compares_around_every_call(run: TaskPlanningRun, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The verb of each call made from here on, as the calls are made."""
    calls: list[str] = []

    def checked(argv: Sequence[str], *, stdout: TextIO, stderr: TextIO, cwd: Path) -> int:
        _assert_mine_stand(run)
        status = main(argv, stdout=stdout, stderr=stderr, cwd=cwd)
        _assert_mine_stand(run)
        calls.append(argv[0])
        return status

    monkeypatch.setattr(terminal_docs_run, "main", checked)
    return calls


@_in_every_checkout
def test_changes_the_tests_have_no_business_with_stay_as_the_user_has_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens", "It lists"]):
        _makes_my_changes(run)
        calls = _compares_around_every_call(run, monkeypatch)

        action = drive_session(run, "task", _testers(_passes(1), _fails(2)))
        _assert_hands_the_fixes_over(run, action)

        round_1 = [_passed(1), _found(2)]
        assert _commits(run) == round_1
        assert calls == ["run", "returned", "returned"]

        run.write(_PAGE, "fixed\n")
        run.write(_MERGED, run.read(_MERGED).replace("[ ]", "[x]"))
        git(run.copy, "add", "--", _PAGE, _MERGED)
        git(run.copy, "commit", "-q", "-m", _FIXED[0], "--only", "--", _PAGE, _MERGED)

        _assert_done(drive_session(run, "task", _testers(_passes(2, round_number=2))))

    assert calls[3:5] == ["run", "returned"]
    assert _commits(run) == [
        *round_1,
        _FIXED,
        _passed(2, f"{_FOLDER}_2"),
        _flip("E"),
        _flip("G"),
    ]
    _assert_mine_stand(run)
    assert sorted(outcome_of(run).uncommitted) == list(_MY_STATUS)
    assert _copies(run) == {}
    assert _sent(run) == [1, 2, 2]
    assert outcome_of(run).clarifications == {}


# --- the UI-test index ----------------------------------------------------------------------------


@_in_every_checkout
def test_an_edit_in_the_index_is_asked_about_while_it_stands_and_the_test_is_not_run_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens"]):
        mine = run.read(UI_INDEX).replace("\n\nThe branch changes one page", "\n\nMINE. It changes")
        assert "MINE" in mine

        edits = {1: lambda: run.write(UI_INDEX, mine)}
        action = drive_session(run, "task", _testers(_passes(1)), while_out=edits)

        commits: list[_Commit] = []
        # Answered with the edit still there, it is asked about again.
        for n in (1, 2):
            if n == 2:
                action = drive_session(run, "task", _testers(), replies=["Done.\n"])
                commits.append(_SCREENED)
            assert action.kind == "ask", action
            [(question, _)] = action.questions
            assert question.name == f"question_{n}.md"
            assert (
                f"the commit of UI test 1's pass takes {UI_INDEX} whole, and that file holds a "
                "change besides the test's tick that no commit holds. Commit or take back that "
                "change, then answer."
            ) in question.read_text(encoding="utf-8")
            assert _commits(run) == commits
            assert run.read(UI_INDEX) == mine

        commit(run.copy, [run.copy / UI_INDEX], _MY_COMMIT)
        commits.append((_MY_COMMIT, (UI_INDEX,)))
        _assert_done(drive_session(run, "task", _testers(), replies=["Done.\n"]))

    assert _commits(run) == [*commits, _SCREENED, _passed(1), _flip("E"), _flip("G")]
    _assert_blob(run, f"HEAD:{UI_INDEX}", mine.replace("1. [ ] **Test 1**", "1. [x] **Test 1**"))
    assert _sent(run) == [1]
    assert _copies(run) == {}
    assert outcome_of(run).uncommitted == ()


# --- a finding of a failed test -------------------------------------------------------------------


@_in_every_checkout
def test_an_edit_in_a_finding_is_kept_as_a_copy_and_the_test_runs_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    failed = _fails(1)
    mine: list[str] = []
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens", "It lists"]):
        # Test 1's tester returned before test 2's went out.
        edits = {2: lambda: mine.append(_appends_mine(run, _FINDING))}
        answers = _testers(failed, _passes(2), failed)
        action = drive_session(run, "task", answers, while_out=edits)

    _assert_hands_the_fixes_over(run, action)
    assert _sent(run) == [1, 2, 1]
    assert _commits(run) == [_passed(2), _found(1)]
    _assert_blob(run, f"HEAD:{_FINDING}", failed.writes[_FINDING])
    assert _copies(run) == {
        _FINDING: mine[0].encode("utf-8"),
        _TEST_INDEX: failed.writes[_TEST_INDEX].encode("utf-8"),
    }
    assert outcome_of(run).uncommitted == ()


# --- what cannot be told apart --------------------------------------------------------------------


@_in_every_checkout
def test_a_file_with_a_name_of_the_test_going_out_is_moved_away(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    passed = _passes(1)
    finding = f"{_FOLDER}/finding_t1_7.md"
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens"]):
        for relative in (_TEST_INDEX, finding):
            _write_mine(run, relative)
        _assert_done(drive_session(run, "task", _testers(passed)))

    assert _commits(run) == [_passed(1), _flip("E"), _flip("G")]
    _assert_blob(run, f"HEAD:{_TEST_INDEX}", passed.writes[_TEST_INDEX])
    assert not run.exists(finding)
    mine = _MINE.encode("utf-8")
    assert _copies(run) == {_TEST_INDEX: mine, finding: mine}
    assert outcome_of(run).uncommitted == ()


@_in_every_checkout
def test_a_file_where_the_merged_index_goes_is_moved_away(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens"]):
        _write_mine(run, _MERGED)
        action = drive_session(run, "task", _testers(_fails(1)))

    _assert_hands_the_fixes_over(run, action)
    assert _commits(run) == [_found(1)]
    merged = git(run.copy, "show", f"HEAD:{_MERGED}")
    assert "1. [ ] **Finding 1** — The page is blank _(layer: app)_\n" in merged
    assert "MINE" not in merged
    assert _copies(run) == {_MERGED: _MINE.encode("utf-8")}
    assert outcome_of(run).uncommitted == ()


@_in_every_checkout
def test_an_edit_made_while_the_tester_is_out_goes_into_the_findings_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    mine: list[str] = []
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens"]):
        edits = {1: lambda: mine.append(_appends_mine(run, _FINDING))}
        action = drive_session(run, "task", _testers(_fails(1)), while_out=edits)

    _assert_hands_the_fixes_over(run, action)
    assert _sent(run) == [1]
    assert _commits(run) == [_found(1)]
    _assert_blob(run, f"HEAD:{_FINDING}", mine[0])
    assert _copies(run) == {}
    assert outcome_of(run).uncommitted == ()
