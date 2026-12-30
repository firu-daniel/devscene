"""The rule this file exists to enforce: the interactive tests of a user-review round typed in a
terminal, and the fixes between their test rounds, neither discard nor commit a change the user
made. The round's review file is the exception: an edit of it is left out of the fixes' commits,
then screened and committed alone before the next agent goes out.

Every case starts at a round whose UI-test plan is updated, with `R4` open, on a branch that holds
an older failed test round. Each runs twice: in a run copy, and with the main checkout as the
worktree. The user has:
- changes the tests and the fixes have no business with, all at once: a changed, a staged, a new and
  a deleted source file, a new file in the folder of the round's list and one in the review folder
  of its finding, and a changed file of the older test round. Test 1 passes and test 2 fails, its
  finding is fixed, and the next test round passes. More changes of the same kinds, in other files,
  are made at the question of that fix's blocked implementer. The bytes and the staged state of each
  are compared before and after every call, up to the tick of `R4`;
- an edited review file and a newer one, both while the reviewer of the first of two fixes is out.
  They are screened once that fix is committed and before the second implementer goes out. The round
  goes on to its gates, and the newer file starts a round only once this one is over;
- an edit in the UI-test index while a test that passes is out: asked about, and once the user
  committed it the answer goes on in the same session, with the test not run again.

What the flow host cannot tell apart from its own files is the same as in a task run and in the
round's other fixes: `test_terminal_tests_users_changes.py` and
`test_terminal_fixes_users_changes.py` list it, with the case that shows each.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules and the commit-message policy, never
taken from the output of the code under test.

Deliberately not covered:
- What a round shares with a task run, an edited list of a failed test round included:
  `test_terminal_tests_users_changes.py`.
- What these fixes share with the round's other ones, a file both changed and an unsafe edit of the
  review file included: `test_terminal_fixes_users_changes.py`.
- The real commit wrapper: the `cli` suite's.
"""

import hashlib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, TextIO

import pytest

# The module, not its names: pytest would collect an imported `tester_answers` as a test.
import fake_interactive_tests
import terminal_docs_run
from devscene_flow_host.commands.flow_walker import main
from docs_catalog_drive_run import SCREEN_REVIEWER
from fake_interactive_tests import UiFinding
from fake_launcher import ends
from fix_plan_drive_run import REVIEW
from round_fixtures import commit, git
from round_planning_run import LAYER_REVIEWER, CommitFiles, RoundPlanningRun, outcome_of
from task_planning_run import (
    IMPLEMENTER,
    LEDGER,
    UI_INDEX,
    UI_TESTER,
    answers_in_a_terminal,
    implements,
    marked,
    set_aside_copies,
)
from terminal_docs_run import Action, drive_session

_PAGE: Final = "src/page.txt"
_BLANK: Final = UiFinding("The page is blank")
_EMPTY: Final = UiFinding("The list is empty")
_NEWER_REVIEW: Final = "state/user_reviews/feat_x_review_2.md"
_OLDER_FOLDER: Final = "state/qa_reviews/feat_x_qa_review"
# The round's own test rounds count on from the older one.
_FOLDER: Final = f"{_OLDER_FOLDER}_2"
_NEXT_FOLDER: Final = f"{_OLDER_FOLDER}_3"
_MERGED: Final = f"{_FOLDER}/qa_review_0.md"
_REVIEWS: Final = "state/qa_review_point_reviews/feat_x_qa_review_2"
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
    f"src/{name}{when}.py": f"{name}{when}\n"
    for name in ("changed", "staged", "deleted")
    for when in ("", "_later")
}
_MY_COMMIT: Final = "my own commit"

_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)


# --- the commits, as literals ---------------------------------------------------------------------


def _passed(test: int, folder: str) -> CommitFiles:
    files = (f"{folder}/qa_review_0_t{test}.md", UI_INDEX)
    return f"chore: Mark UI test {test} passing for feat_x", files


def _flip(entry: str) -> CommitFiles:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


def _found(test: int, findings: int = 1) -> CommitFiles:
    """The commit of a test round in which `test` alone failed."""
    files = (f"{_FOLDER}/finding_t{test}_{n}.md" for n in range(1, findings + 1))
    return (
        "chore: add code review for feat_x",
        (*files, _MERGED, f"{_FOLDER}/qa_review_0_t{test}.md"),
    )


def _fixed(finding: int, title: str) -> CommitFiles:
    files = (_PAGE, f"{_REVIEWS}/item_{finding}/review_0.md", _MERGED)
    return f"fix: QA finding {finding} — {title}", files


# A screened answer or input file adds a line to the ledger.
_SCREENED: Final = _flip("R0")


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

    written: tuple[str, ...]
    staged: str
    deleted: str
    status: tuple[str, ...]

    def make(self, run: RoundPlanningRun) -> None:
        for path in self.written:
            run.write(path, _MINE)
        git(run.copy, "add", "--", self.staged)
        (run.copy / self.deleted).unlink()

    def assert_stand(self, run: RoundPlanningRun) -> None:
        for path in self.written:
            assert (run.copy / path).read_bytes() == _MINE.encode("utf-8"), path
        assert not run.exists(self.deleted)
        mine = (*self.written, self.deleted)
        status = git(run.copy, "status", "--porcelain", "--untracked-files=all", "--", *mine)
        assert tuple(sorted(status.splitlines())) == self.status
        _assert_blob(run, f":{self.staged}", _MINE)


# A carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = "MINE\r\nno newline at the end"
_BEFORE_THE_ROUND: Final = _Changes(
    written=(
        "src/changed.py",
        "src/staged.py",
        "src/new.py",
        f"{_REVIEWS}/item_1/notes.md",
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
        f"?? {_REVIEWS}/item_1/notes.md",
        f"?? {_FOLDER}/notes.md",
        "M  src/staged.py",
    ),
)
# In files of their own: one the user had changed before the implementer went out and then changes
# again is asked about.
_DURING_THE_FIX: Final = _Changes(
    written=(
        "src/changed_later.py",
        "src/staged_later.py",
        "src/new_later.py",
        f"{_REVIEWS}/item_1/notes_later.md",
        f"{_FOLDER}/notes_later.md",
    ),
    staged="src/staged_later.py",
    deleted="src/deleted_later.py",
    status=(
        " D src/deleted_later.py",
        " M src/changed_later.py",
        "?? src/new_later.py",
        f"?? {_REVIEWS}/item_1/notes_later.md",
        f"?? {_FOLDER}/notes_later.md",
        "M  src/staged_later.py",
    ),
)


@dataclass
class _User:
    """Compares every change made so far around every call."""

    run: RoundPlanningRun
    made: list[_Changes] = field(default_factory=list)
    calls: list[str] = field(default_factory=list)

    def makes(self, changes: _Changes) -> None:
        changes.make(self.run)
        self.made.append(changes)

    def assert_all_stand(self) -> None:
        for changes in self.made:
            changes.assert_stand(self.run)

    def call(self, argv: Sequence[str], *, stdout: TextIO, stderr: TextIO, cwd: Path) -> int:
        self.assert_all_stand()
        status = main(argv, stdout=stdout, stderr=stderr, cwd=cwd)
        self.assert_all_stand()
        self.calls.append(argv[0])
        return status


@_in_every_checkout
def test_changes_the_tests_and_fixes_have_no_business_with_stay_as_the_user_has_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    half_made = {_PAGE: "half made\n"}
    answers = answers_in_a_terminal(
        {
            IMPLEMENTER: [
                implements(half_made, outcome="blocker", blocker="Which page?"),
                implements({_PAGE: "fixed\n"}),
            ]
        },
        tests=[
            fake_interactive_tests.tester_answers(1, round_number=2),
            fake_interactive_tests.tester_answers(2, findings=[_BLANK], round_number=2),
            fake_interactive_tests.tester_answers(2, round_number=3),
        ],
    )
    run = _planted(tmp_path, monkeypatch, main_checkout)
    with run.with_ui_tests(["It opens", "It lists"]), run.stops_after("R4"):
        before = run.head()
        user = _User(run)
        user.makes(_BEFORE_THE_ROUND)
        monkeypatch.setattr(terminal_docs_run, "main", user.call)

        action = drive_session(
            run,
            "user_review",
            answers,
            # One reply: a second question would end the drive.
            replies=["The first one.\n"],
            before_reply={1: lambda: user.makes(_DURING_THE_FIX)},
        )
        _assert_stopped_at_the_tick(run, action)

    # Two testers and the blocked implementer; then the answer's screen, the implementer, the
    # reviewer and the next test round's tester.
    assert user.calls == ["run", *["returned"] * 3, "run", *["returned"] * 4]
    assert run.commits_since(before) == [
        _passed(1, _FOLDER),
        _found(2),
        _SCREENED,
        _fixed(1, "The page is blank"),
        _passed(2, _NEXT_FOLDER),
        _flip("R4"),
    ]
    assert user.made == [_BEFORE_THE_ROUND, _DURING_THE_FIX]
    user.assert_all_stand()
    outcome = outcome_of(run)
    mine = (*_BEFORE_THE_ROUND.status, *_DURING_THE_FIX.status)
    assert sorted(outcome.uncommitted) == sorted(mine)
    assert set(outcome.clarifications) == {"question_1.md", "answer_1.md"}
    assert "\nWhich page?\n" in outcome.clarifications["question_1.md"]
    assert set_aside_copies(run) == half_made
    assert _sent(run) == [1, 2, 2]


# --- the review file ------------------------------------------------------------------------------


def _round_of(run: RoundPlanningRun) -> str:
    return run.read(LEDGER).splitlines()[0].partition("(engine: ")[2]


def _screened(run: RoundPlanningRun) -> list[str]:
    """The files the screen's reviewer was asked about, in order."""
    prompts = [each.prompt for each in run.started if each.agent == SCREEN_REVIEWER]
    return [prompt.splitlines()[1].removeprefix("File: ") for prompt in prompts]


@_in_every_checkout
def test_an_edited_review_file_is_screened_between_two_fixes_and_a_newer_one_waits_for_its_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    at_the_edit: list[list[CommitFiles]] = []

    def edits() -> None:
        at_the_edit.append(run.commits_since(before))
        run.write(REVIEW, _MINE)
        run.write(_NEWER_REVIEW, "1. The label is cut\n")

    tests = [
        fake_interactive_tests.tester_answers(1, findings=[_BLANK, _EMPTY], round_number=2),
        fake_interactive_tests.tester_answers(1, round_number=3),
    ]
    with run.with_ui_tests(["It opens"]):
        before = run.head()
        with run.stops_after("RG"):
            action = drive_session(
                run,
                "user_review",
                answers_in_a_terminal({}, tests=tests),
                # The tester, the first fix's implementer, then its reviewer.
                while_out={3: edits},
                fixes=[{_PAGE: "fix 1\n"}, {_PAGE: "fix 2\n"}],
            )
        assert (action.kind, action.reason) == ("stopped", "stop"), action

        assert at_the_edit == [[_found(1, 2)]]
        assert [each.agent for each in run.started] == [
            UI_TESTER,
            IMPLEMENTER,
            LAYER_REVIEWER,
            SCREEN_REVIEWER,
            SCREEN_REVIEWER,
            IMPLEMENTER,
            LAYER_REVIEWER,
            UI_TESTER,
        ]
        assert _screened(run) == [REVIEW, _NEWER_REVIEW]
        assert run.commits_since(before) == [
            _found(1, 2),
            _fixed(1, "The page is blank"),
            _SCREENED,
            _SCREENED,
            ("chore: Commit re-screened input edit for feat_x", (REVIEW,)),
            _fixed(2, "The list is empty"),
            _passed(1, _NEXT_FOLDER),
            _flip("R4"),
            _flip("RG"),
        ]
        _assert_blob(run, f"HEAD:{REVIEW}", _MINE)
        assert run.starts() == ["review_1_round_1"]
        assert _round_of(run) == "user_review, round 1)"
        outcome = outcome_of(run)
        assert outcome.uncommitted == (f"?? {_NEWER_REVIEW}",)
        assert outcome.clarifications == {}
        assert set_aside_copies(run) == {}

        run.resolve_closing_steps()
        action = drive_session(
            run, "user_review", answers_in_a_terminal({}), until="fix_plan_writer"
        )

    [writer] = action.agents
    assert f"User review: {_NEWER_REVIEW}." in writer.prompt
    assert _round_of(run) == "user_review, round 2)"


# --- the UI-test index ----------------------------------------------------------------------------


@_in_every_checkout
def test_an_edit_in_the_index_is_asked_about_and_the_answer_goes_on_once_it_is_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    at_the_question: list[tuple[list[CommitFiles], str]] = []
    with run.with_ui_tests(["It opens"]), run.stops_after("R4"):
        before = run.head()
        mine = run.read(UI_INDEX).replace("\n\nThe branch changes one page", "\n\nMINE. It changes")
        assert "MINE" in mine

        def commits_the_edit() -> None:
            at_the_question.append((run.commits_since(before), run.read(UI_INDEX)))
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
    assert run.commits_since(before) == [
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
