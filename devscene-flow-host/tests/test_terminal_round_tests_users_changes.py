"""The rule this file exists to enforce: during the interactive tests of a user-review round typed
in a terminal, the flow host neither discards nor commits a change the user made. The session's
commits of the fixes are the one part of the tests that takes the user's files.

Every case starts at a round whose UI-test plan is updated, with `R4` open, on a branch that holds
an older failed test round, and ends at the tick of `R4`. Each runs twice: in a run copy, and with
the main checkout as the worktree. The user has:
- changes the tests have no business with, all at once: a changed, a staged, a new and a deleted
  source file, a new file in the folder of the round's own test round, and a changed file of the
  older one. Test 1 passes and test 2 fails, the session fixes its finding, and the next test round
  passes. Up to the hand-over at `R4` the bytes and the staged state of each are compared before and
  after every call. The session's commit of the fix then takes every one of them. Changes of the
  same kinds, made after that commit and before the next test round, are compared the same way up to
  the tick;
- an edit in the UI-test index while a test that passes is out: asked about, and once the user
  committed it the answer goes on in the same session, with the test not run again.

What the flow host cannot tell apart from its own files is the same as in a task run:
`test_terminal_tests_users_changes.py` lists it, with the case that shows each.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules and the commit-message policy, never
taken from the output of the code under test.

Deliberately not covered:
- What a round shares with a task run: `test_terminal_tests_users_changes.py`.
- The real commit wrapper: the `cli` suite's.
"""

import hashlib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, TextIO, TypeAlias

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
import terminal_docs_run
from devscene_flow_host.commands.flow_walker import main
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from round_fixtures import commit, git
from round_planning_run import RoundPlanningRun, outcome_of
from task_planning_run import (
    LEDGER,
    UI_INDEX,
    UI_TESTER,
    answers_in_a_terminal,
    marked,
    set_aside_copies,
)
from terminal_docs_run import Action, drive_session

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

_PAGE: Final = "src/page.txt"
_BLANK: Final = UiFinding("The page is blank")
_OLDER_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
# The round's own test rounds count on from the older one.
_FOLDER: Final = f"{_OLDER_FOLDER}_2"
_NEXT_FOLDER: Final = f"{_OLDER_FOLDER}_3"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_OLDER_FINDING: Final = f"{_OLDER_FOLDER}/finding_t1_1.md"
_OLDER: Final[Mapping[str, str]] = {
    **fake_interactive_tests.tester_answers(1, findings=[_BLANK]).writes,
    f"{_OLDER_FOLDER}/qa_review_0.md": (
        "## Context\n\nAn older test round.\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [ ] **Finding 1** — The page is blank _(layer: app)_\n\n"
        "## Must Fix\n\n### 1. The page is blank\n"
        "→ [finding_t1_1.md](feat_x_qa_review/finding_t1_1.md)\n"
    ),
}
_SOURCES: Final[Mapping[str, str]] = {
    f"src/{name}.py": f"{name}\n" for name in ("changed", "staged", "deleted", "deleted_later")
}
_MY_COMMIT: Final = "my own commit"

_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)


# --- the commits, as literals ---------------------------------------------------------------------


def _passed(test: int, folder: str) -> _Commit:
    files = (f"{folder}/qa_review_0_t{test}.md", UI_INDEX)
    return f"chore: Mark UI test {test} passing for feat_x", files


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


_FOUND: Final[_Commit] = (
    "chore: add code review for feat_x",
    (f"{_FOLDER}/finding_t2_1.md", _MERGED, f"{_FOLDER}/qa_review_0_t2.md"),
)


# --- the run --------------------------------------------------------------------------------------


def _planted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> RoundPlanningRun:
    run = RoundPlanningRun(tmp_path, monkeypatch, qa=True, layers=True, main_checkout=main_checkout)
    assert (run.main_repo == run.copy) == main_checkout
    planted = {**_OLDER, **_SOURCES}
    for path, text in planted.items():
        run.write(path, text)
    run.commit(*planted)
    run.plant_fixed(typed=True)
    ledger = run.read(LEDGER)
    assert ledger.count("- [ ] RU. ") == 1, ledger
    run.write(LEDGER, ledger.replace("- [ ] RU. ", "- [x] RU. "))
    run.commit(LEDGER)
    run.gates(ends("pass"))
    return run


def _head(run: RoundPlanningRun) -> str:
    return git(run.copy, "rev-parse", "HEAD").strip()


def _commits(run: RoundPlanningRun, before: str) -> list[_Commit]:
    """Those after the commit `before`."""
    run.assert_no_refused_commit()
    found = []
    for sha in git(run.copy, "rev-list", "--reverse", f"{before}..HEAD").splitlines():
        files = git(run.copy, "show", "--no-renames", "--format=", "--name-only", sha)
        subject = git(run.copy, "show", "--no-patch", "--format=%s", sha).strip()
        found.append((subject, tuple(files.splitlines())))
    return found


def _sent(run: RoundPlanningRun) -> list[int]:
    """The test of each tester sent out."""
    prompts = [each.prompt for each in run.started if each.agent == UI_TESTER]
    return [int(n) for each in prompts for n in re.findall(r"^test_ids: (\d+)$", each, re.M)]


def _assert_blob(run: RoundPlanningRun, revision: str, text: str) -> None:
    """`revision` is `<commit>:<path>`, or `:<path>` for git's index. The id is git's own of the
    bytes, so no line ending is lost on the way."""
    data = text.encode("utf-8")
    expected = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()
    assert git(run.copy, "rev-parse", revision).strip() == expected, revision


def _assert_stopped_at_the_tick(run: RoundPlanningRun, action: Action) -> None:
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    assert "R4" in marked(run.read(LEDGER), "x")
    assert run.starts() == []


# --- changes the tests have no business with ------------------------------------------------------


@dataclass(frozen=True)
class _Changes:
    """`written` holds `staged` too. `status` is git's, sorted."""

    text: str
    written: tuple[str, ...]
    staged: str
    deleted: str
    status: tuple[str, ...]

    def make(self, run: RoundPlanningRun) -> None:
        for path in self.written:
            run.write(path, self.text)
        git(run.copy, "add", "--", self.staged)
        (run.copy / self.deleted).unlink()

    def assert_stand(self, run: RoundPlanningRun) -> None:
        for path in self.written:
            assert (run.copy / path).read_bytes() == self.text.encode("utf-8"), path
        assert not run.exists(self.deleted)
        mine = (*self.written, self.deleted)
        status = git(run.copy, "status", "--porcelain", "--untracked-files=all", "--", *mine)
        assert tuple(sorted(status.splitlines())) == self.status
        _assert_blob(run, f":{self.staged}", self.text)


# A carriage return and no last newline show whether the bytes were rewritten.
_BEFORE_THE_FIX: Final = _Changes(
    text="MINE\r\nno newline at the end",
    written=(
        "src/changed.py",
        "src/staged.py",
        "src/new.py",
        f"{_FOLDER}/notes.md",
        _OLDER_FINDING,
    ),
    staged="src/staged.py",
    deleted="src/deleted.py",
    status=(
        " D src/deleted.py",
        " M src/changed.py",
        f" M {_OLDER_FINDING}",
        "?? src/new.py",
        f"?? {_FOLDER}/notes.md",
        "M  src/staged.py",
    ),
)
_AFTER_THE_FIX: Final = _Changes(
    text="MINE again\r\nno newline at the end",
    written=(
        "src/changed.py",
        "src/staged.py",
        "src/new_later.py",
        f"{_FOLDER}/notes_later.md",
        _OLDER_FINDING,
    ),
    staged="src/staged.py",
    deleted="src/deleted_later.py",
    status=(
        " D src/deleted_later.py",
        " M src/changed.py",
        f" M {_OLDER_FINDING}",
        "?? src/new_later.py",
        f"?? {_FOLDER}/notes_later.md",
        "M  src/staged.py",
    ),
)
# The fix, its layer review and its tick, and with them every file the user had changed.
_FIXED: Final[_Commit] = (
    "fix: QA finding 1 — The page is blank",
    (
        "src/changed.py",
        "src/deleted.py",
        "src/new.py",
        _PAGE,
        "src/staged.py",
        "state/qa_review_point_reviews/feat_x_qa_review_2/item_1/review_0.md",
        _OLDER_FINDING,
        f"{_FOLDER}/notes.md",
        _MERGED,
    ),
)


@dataclass
class _User:
    """Compares the changes around every call, and makes the later ones before the first call after
    the session's commit of the fix."""

    run: RoundPlanningRun
    changes: _Changes = _BEFORE_THE_FIX
    calls: list[str] = field(default_factory=list)

    def call(self, argv: Sequence[str], *, stdout: TextIO, stderr: TextIO, cwd: Path) -> int:
        subject = git(self.run.copy, "show", "--no-patch", "--format=%s", "HEAD").strip()
        if subject == _FIXED[0] and self.changes is _BEFORE_THE_FIX:
            self.changes = _AFTER_THE_FIX
            self.changes.make(self.run)
        self.changes.assert_stand(self.run)
        status = main(argv, stdout=stdout, stderr=stderr, cwd=cwd)
        self.changes.assert_stand(self.run)
        self.calls.append(argv[0])
        return status


@_in_every_checkout
def test_only_the_sessions_commit_of_a_fix_takes_the_users_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    tests = [
        fake_interactive_tests.tester_answers(1, round_number=2),
        fake_interactive_tests.tester_answers(2, findings=[_BLANK], round_number=2),
        fake_interactive_tests.tester_answers(2, round_number=3),
    ]
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens", "It lists"]), run.stops_after("R4"):
        before = _head(run)
        _BEFORE_THE_FIX.make(run)
        user = _User(run)
        monkeypatch.setattr(terminal_docs_run, "main", user.call)

        answers = answers_in_a_terminal({}, tests=tests)
        action = drive_session(run, "user_review", answers)
        assert (action.kind, action.next_entry) == ("done", "R4"), action
        assert action.findings == run.copy / _MERGED
        # Two testers returned.
        assert user.calls == ["run", "returned", "returned"]
        assert _commits(run, before) == [_passed(1, _FOLDER), _FOUND]

        user.calls.clear()
        action = drive_session(run, "user_review", answers, fixes=[{_PAGE: "fixed\n"}])
        # The hand-over again, then the next test round.
        assert user.calls == ["run", "run", "returned"]
        _assert_stopped_at_the_tick(run, action)

    assert _commits(run, before) == [
        _passed(1, _FOLDER),
        _FOUND,
        _FIXED,
        _passed(2, _NEXT_FOLDER),
        _flip("R4"),
    ]
    for path in _BEFORE_THE_FIX.written:
        _assert_blob(run, f"HEAD:{path}", _BEFORE_THE_FIX.text)
    _AFTER_THE_FIX.assert_stand(run)
    outcome = outcome_of(run)
    assert tuple(sorted(outcome.uncommitted)) == _AFTER_THE_FIX.status
    assert outcome.clarifications == {}
    assert set_aside_copies(run) == {}
    assert _sent(run) == [1, 2, 2]


# --- the UI-test index ----------------------------------------------------------------------------


@_in_every_checkout
def test_an_edit_in_the_index_is_asked_about_and_the_answer_goes_on_once_it_is_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    at_the_question: list[tuple[list[_Commit], str]] = []
    with run.with_ui_tests(["It opens"]), run.stops_after("R4"):
        before = _head(run)
        mine = run.read(UI_INDEX).replace("\n\nThe branch changes one page", "\n\nMINE. It changes")
        assert "MINE" in mine

        def commits_the_edit() -> None:
            at_the_question.append((_commits(run, before), run.read(UI_INDEX)))
            commit(run.copy, [run.copy / UI_INDEX], _MY_COMMIT)

        tests = [fake_interactive_tests.tester_answers(1, round_number=2)]
        action = drive_session(
            run,
            "user_review",
            answers_in_a_terminal({}, tests=tests),
            while_out={1: lambda: run.write(UI_INDEX, mine)},
            # One reply: a second question would end the drive.
            replies=["Done.\n"],
            before_reply={1: commits_the_edit},
        )
        _assert_stopped_at_the_tick(run, action)

    assert at_the_question == [([], mine)]
    outcome = outcome_of(run)
    assert set(outcome.clarifications) == {"question_1.md", "answer_1.md"}
    question = outcome.clarifications["question_1.md"]
    assert "\nInteractive tests: user-review round 1\n" in question
    assert (
        f"the commit of UI test 1's pass takes {UI_INDEX} whole, and that file holds a change "
        "besides the test's tick that no commit holds. Commit or take back that change, then "
        "answer."
    ) in question
    assert _commits(run, before) == [
        (_MY_COMMIT, (UI_INDEX,)),
        # The answer is screened before it is used, which adds a line to the ledger.
        _flip("R0"),
        _passed(1, _FOLDER),
        _flip("R4"),
    ]
    _assert_blob(run, f"HEAD:{UI_INDEX}", mine.replace("1. [ ] **Test 1**", "1. [x] **Test 1**"))
    assert _sent(run) == [1]
    assert set_aside_copies(run) == {}
    assert outcome.uncommitted == ()
