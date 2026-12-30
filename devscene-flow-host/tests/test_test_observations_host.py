"""The rule this file exists to enforce: a blocked interactive test, a dev server that could not be
checked and three or more failed rounds each reach the run's observations once, however often they
are noted. A blocked test and an unchecked server add nothing when a note of the session's already
reports the same under a heading of its own; a note about another test, or one that reports nothing
of the kind, and notes that cannot be read leave the entry in place. A user-review round's entries
carry its number and look at that round's notes alone.

The notes file and the observations file are planted under `tmp_path`. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- How the observations file is kept and committed: `tests/test_observations.py`.
- How the notes file is read into notes: `tests/test_session_notes.py`.
- A note that names the test or the server and calls something else blocked or unverified: it counts
  as a report, a limit the module states.
"""

from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.test_observations import (
    note_blocked,
    note_rounds,
    note_unchecked_server,
)

_HEADING: Final = "# Run driver — 2026-12-01T10:00:00Z\n\n"
_LABEL: Final = "# Task run (Phase D)\n"
_BLOCKED: Final = (
    "## UI test 3 was blocked\n"
    "- **category:** tooling-gap\n"
    "- **evidence:** the page never loaded\n"
    "- **cost this run:** one test without a verdict\n\n"
)
_UNCHECKED: Final = (
    "## The dev server of the interactive tests could not be checked\n"
    "- **category:** tooling-gap\n"
    "- **evidence:** the process table could not be read\n"
    "- **cost this run:** the tests ran against a server not known to be the run's own\n\n"
)
_ROUNDS: Final = (
    "## The interactive tests needed three or more QA rounds\n"
    "- **category:** optimization\n"
    "- **evidence:** 3 failed rounds\n"
    "- **cost this run:** 3 rounds of fixes and repeated tests\n\n"
)


def _target(tmp_path: Path) -> ObservationsTarget:
    return ObservationsTarget(
        repo_root=tmp_path / "copy",
        main_repo=tmp_path / "copy",
        state_dir="state",
        branch="feat_x",
        wrapper=tmp_path / "commit-on-branch.sh",
        record=tmp_path / "logs" / "observations.json",
        home=None,
        now=datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC),
        log=lambda _line: None,
    )


class _Run:
    def __init__(self, tmp_path: Path) -> None:
        self.root = tmp_path / "copy"
        self.root.mkdir()
        self.notes = self.root / "state/scratch/session_observations/feat_x.md"
        self.observations = Observations()
        self.observations.bind(_target(tmp_path))
        self.observations.start()

    def noted(self, problem: str, evidence: str) -> None:
        self.plant(f"## {problem}\n- **evidence:** {evidence}\n".encode())

    def plant(self, data: bytes) -> None:
        self.notes.parent.mkdir(parents=True)
        self.notes.write_bytes(data)

    def blocked(self, test: int = 3, cause: str = "the page never loaded") -> None:
        note_blocked(self.observations, self.root, "state", "feat_x", test=test, cause=cause)

    def unchecked_server(self) -> None:
        note_unchecked_server(self.observations, self.root, "state", "feat_x")

    def entries(self) -> str:
        path = self.root / "state/improvement_observations/feat_x.md"
        text = path.read_text(encoding="utf-8")
        assert text.startswith(_HEADING) and text.endswith(_LABEL)
        return text.removeprefix(_HEADING).removesuffix(_LABEL)


@pytest.fixture
def run(tmp_path: Path) -> _Run:
    return _Run(tmp_path)


def test_a_test_blocked_in_two_rounds_is_noted_once(run: _Run) -> None:
    run.blocked()
    run.blocked(cause="the login failed")
    assert run.entries() == _BLOCKED


def test_each_blocked_test_has_an_entry_of_its_own(run: _Run) -> None:
    run.blocked()
    run.blocked(test=13)
    assert run.entries() == _BLOCKED + _BLOCKED.replace("UI test 3 ", "UI test 13 ")


def test_an_unchecked_server_is_noted_once(run: _Run) -> None:
    run.unchecked_server()
    run.unchecked_server()
    assert run.entries() == _UNCHECKED


def test_three_failed_rounds_are_noted_once(run: _Run) -> None:
    note_rounds(run.observations, 3)
    note_rounds(run.observations, 3)
    assert run.entries() == _ROUNDS


def test_two_failed_rounds_add_nothing(run: _Run) -> None:
    note_rounds(run.observations, 2)
    assert run.entries() == ""


@pytest.mark.parametrize(
    ("problem", "evidence"),
    [
        ("Test 3 could not run", "Blocked: no account to log in with"),
        ("A test was blocked", "ui_test_3.md needs an account"),
        ("Tests 2, 3 and 5 were blocked", "no account"),
        ("Tests 1, 2, and 3 were blocked", "no account"),
        ("tests #2 & #3 blocked", "no account"),
        ("test-3 blocked", "no account"),
        ("ui_test3_blocked", "no account"),
        ("The latest 5 runs were blocked", "test 3 needs an account"),
    ],
    ids=[
        "heading",
        "evidence",
        "list",
        "comma-and",
        "ampersand",
        "hyphen",
        "underscores",
        "not-the-word-test",
    ],
)
def test_a_note_that_reports_the_test_as_blocked_adds_nothing(
    run: _Run, problem: str, evidence: str
) -> None:
    run.noted(problem, evidence)
    run.blocked()
    assert run.entries() == ""


@pytest.mark.parametrize(
    ("problem", "evidence"),
    [
        ("Test 2 was blocked", "it needs what test 3 creates"),
        ("Test 13 was blocked", "no account"),
        ("Test 3 was slow", "the page took a minute"),
        ("Test 3 was unblocked", "the account came late"),
        ("A test was blocked", "3 attempts were made"),
    ],
    ids=["another-test", "longer-number", "not-blocked", "unblocked", "no-test-named"],
)
def test_a_note_that_does_not_report_the_test_as_blocked_leaves_the_entry(
    run: _Run, problem: str, evidence: str
) -> None:
    run.noted(problem, evidence)
    run.blocked()
    assert run.entries() == _BLOCKED


@pytest.mark.parametrize(
    ("problem", "evidence"),
    [
        ("The tests began on trust", "liveness was not verified"),
        ("Dev-server state UNCHECKED", "no process list"),
        ("The dev server is unverified", "no process list"),
        ("The dev server answered", "We couldn't be sure or check it."),
        ("The dev server answered", "It can’t be confirmed."),
        ("The dev server answered", "This run cannot verify whose it is."),
    ],
    ids=["liveness", "unchecked", "unverified", "three-words-between", "apostrophe", "cannot"],
)
def test_a_note_that_reports_an_unverified_server_adds_nothing(
    run: _Run, problem: str, evidence: str
) -> None:
    run.noted(problem, evidence)
    run.unchecked_server()
    assert run.entries() == ""


@pytest.mark.parametrize(
    ("problem", "evidence"),
    [
        ("The dev server had to be started twice", "the first start ended at once"),
        ("The login was not verified", "no account"),
        ("The dev server did not start", "Check the port first."),
        ("The dev server was slow", "It did not start. Checked again later, it ran."),
        ("The dev server was slow", "not one of the four checked pages loaded"),
    ],
    ids=["started-twice", "no-server", "two-fields", "two-sentences", "four-words-between"],
)
def test_a_note_that_reports_no_unverified_server_leaves_the_entry(
    run: _Run, problem: str, evidence: str
) -> None:
    run.noted(problem, evidence)
    run.unchecked_server()
    assert run.entries() == _UNCHECKED


def test_notes_that_are_not_utf_8_count_as_none(run: _Run) -> None:
    run.plant(b"## Test 3 was blocked, dev server unverified\n- **evidence:** \xff\n")
    run.blocked()
    run.unchecked_server()
    assert run.entries() == _BLOCKED + _UNCHECKED


def test_notes_that_cannot_be_opened_count_as_none(run: _Run) -> None:
    run.notes.mkdir(parents=True)
    run.blocked()
    run.unchecked_server()
    assert run.entries() == _BLOCKED + _UNCHECKED


def _note_in_round(observations: Observations, root: Path, review_round: int) -> None:
    note_blocked(
        observations,
        root,
        "state",
        "feat_x",
        test=3,
        cause="the page never loaded",
        review_round=review_round,
    )
    note_unchecked_server(observations, root, "state", "feat_x", review_round=review_round)


def _of_round(review_round: int) -> str:
    ending = f" in user-review round {review_round}\n"
    return _BLOCKED.replace("was blocked\n", f"was blocked{ending}") + _UNCHECKED.replace(
        "could not be checked\n", f"could not be checked{ending}"
    )


def test_each_review_round_has_entries_of_its_own_beside_the_task_runs(run: _Run) -> None:
    run.blocked()
    run.unchecked_server()
    _note_in_round(run.observations, run.root, 1)
    _note_in_round(run.observations, run.root, 1)
    _note_in_round(run.observations, run.root, 2)
    assert run.entries() == _BLOCKED + _UNCHECKED + _of_round(1) + _of_round(2)


def test_a_second_session_of_a_review_round_adds_no_entry_again(tmp_path: Path) -> None:
    first = _Run(tmp_path)
    first.blocked()
    _note_in_round(first.observations, first.root, 1)
    path = first.root / "state/improvement_observations/feat_x.md"
    after_the_first = path.read_text(encoding="utf-8")
    assert "## UI test 3 was blocked in user-review round 1\n" in after_the_first

    second = Observations()
    second.bind(_target(tmp_path))
    second.start()
    _note_in_round(second, first.root, 1)
    text = path.read_text(encoding="utf-8")
    assert text.count("## UI test 3 was blocked in user-review round 1\n") == 1
    assert text.count("tests could not be checked in user-review round 1\n") == 1


def test_only_the_notes_of_the_review_round_itself_keep_its_entries_out(run: _Run) -> None:
    run.noted("Test 3 was blocked", "the dev server is unverified")
    of_round_1 = run.root / "state/scratch/session_observations/feat_x/user_review_1.md"
    of_round_1.parent.mkdir()
    of_round_1.write_bytes(run.notes.read_bytes())
    _note_in_round(run.observations, run.root, 1)
    assert run.entries() == ""
    _note_in_round(run.observations, run.root, 2)
    assert run.entries() == _of_round(2)
