"""The rule this file exists to enforce: no failure of a user-review round's docs phase stops the
round or parks a later launch. Each is logged with its cause, `R5d` is ticked, the round ends
`next: done` with no question, and so does the launch after it, which would park on any tracked file
left modified.
- A survey that fails on every attempt, and a refused commit of the surveyed list, add no section:
  the earlier sections stay as they were, their open targets open.
- A document that cannot be written, or whose commit is refused twice, is `[-]` with its cause in a
  commit of the list. Its document is as `HEAD` holds it, the other targets are written, and the
  next round does not try it again.
- When no commit can carry a closed target's mark, the list goes back to `HEAD`'s, where the target
  is open, and the next round takes it over.
- A tracked file an agent changed beside its own document is returned to `HEAD`'s, and one log line
  names it.

Each case runs `review_docs_drive_run.py`'s planted run. Every expected list, line and commit is a
literal written from `plugin/instructions/docs_phase_instructions.md` and the task plan's rules,
never taken from the output of the code under test; commit ids alone are read from git.

Deliberately not covered:
- A drive that is stopped or killed, and an agent whose answer was never delivered.
- That a launch parks on a tracked file somebody else left modified.
- A review or a revision that fails: `tests/test_docs_documents_failures_drive.py`.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest

from docs_drive_run import (
    BASE_DOCUMENTS,
    GUIDE,
    GUIDE_TARGET,
    ROUND_2,
    SETUP,
    SETUP_TARGET,
    section_list,
    survey_section,
    surveys,
    target,
    writes,
)
from fix_plan_drive_run import LEDGER
from review_docs_drive_run import (
    LIST,
    REGISTER,
    DocsDrive,
    From,
    PlantedSection,
    ReviewDocsRun,
    leaving,
    moved,
    review_file,
    reviews,
    whole_branch_commands,
)
from review_statistics_drive_run import written
from round_fixtures import git

_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_ROUND_3: Final = "user_review round 3"
_WRITER: Final = "docs-writer"
_REVIEWER: Final = "docs-reviewer"
_STATISTICS_WRITER: Final = "statistics-plan-writer"

_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")
_USAGE: Final = "`usage` · update · docs/usage.md\n  - reason: a new option\n  - hints: src/b.py\n"
_TASK: Final = PlantedSection("task", (_LOGIN, (" ", _USAGE)))

_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_WRITE_GUIDE: Final = writes("docs/guide.md", _GUIDE_TEXT)
_WRITE_SETUP: Final = writes("docs/setup.md", _SETUP_TEXT)
_SURVEYS_OUTSIDE: Final = surveys(target("guide", "new", "src/guide.md", "a new command", ""))
_BLOCKED: Final = "src/a.py: permission denied"
# The writer stopped halfway through the document.
_SETUP_BLOCKED: Final[Mapping[str, object]] = {
    "return": {"outcome": "blocker", "blocker": _BLOCKED},
    "writes": {"docs/setup.md": "# Set"},
}
_HELD_REGISTER: Final = "- `login` on `feat_y` · a review could not be made · cause: none given\n"

_ROUND_3_STATISTICS: Final = "# Branch statistics\n\nstatus: post-user-review, round 3\n"

_SCREENED: Final = "chore: Flow progress R0 for feat_x"
_LISTED: Final = "chore: Record docs targets for feat_x"
_LIST_COMMIT: Final = (_LISTED, (LIST,))
_GUIDE_COMMIT: Final = ("docs: new Guide", ("docs/guide.md", LIST, review_file("guide")))
_SETUP_COMMIT: Final = ("docs: update Setup", ("docs/setup.md", LIST, review_file("setup")))
_TICK_COMMIT: Final = ("chore: Flow progress R5d for feat_x", (LEDGER,))

_PREFIX: Final = "[rounddocs-drive] "
_LIST_REFUSED: Final = (
    "commit-on-branch.sh --artifact docs-targets exited 1: this commit is refused"
)
_DOCUMENT_REFUSED: Final = (
    "commit refused — commit-on-branch.sh --artifact docs-document exited 1: this commit is refused"
)
_LIST_REFUSED_TWICE: Final = (
    f"{_PREFIX}D: the docs-targets commit was refused twice: {_LIST_REFUSED}"
)


def _put_back_line(path: str) -> str:
    return f"{_PREFIX}D: left uncommitted by the docs step, put back or unstaged: {path}"


def _skipped_line(slug: str, cause: str) -> str:
    return f"{_PREFIX}D: docs target {slug} skipped: {cause}"


def _put_back_lines(drive: DocsDrive) -> list[str]:
    return drive.lines(_put_back_line(""))


def _docs_commits(drive: DocsDrive) -> list[tuple[str, tuple[str, ...]]]:
    """The commits of the docs phase alone: the setup row's come before it, the closing entries'
    after it."""
    landed = [each for each in drive.landed() if each[0] != _SCREENED]
    closing = [subject for subject, _ in landed].index("chore: Update branch statistics for feat_x")
    return landed[:closing]


def _surveyed(run: ReviewDocsRun, drive: DocsDrive) -> str:
    """The commit the drive's section was surveyed at: the one its list landed on."""
    listed = [landed.sha for landed in drive.commits if landed.subject == _LISTED]
    return git(run.copy, "rev-parse", f"{listed[0]}~1").strip()


def _assert_done(run: ReviewDocsRun, drive: DocsDrive) -> None:
    assert drive.answer == _NEXT_DONE, drive.log
    marks = run.marks("HEAD")
    assert [marks[entry] for entry in ("R5d", "R5s", "R5o", "R5c", "R5")] == ["x"] * 5
    assert run.modified() == []
    assert run.questions() == []


def _assert_ended_and_the_next_launch_too(run: ReviewDocsRun, drive: DocsDrive) -> None:
    _assert_done(run, drive)
    after = run.docs_drive()
    _assert_done(run, after)
    assert after.agents() == []


def _drive_round_3(
    run: ReviewDocsRun,
    *,
    writer: Sequence[Mapping[str, object]] = (),
    reviewer: Sequence[Mapping[str, object]] = (),
) -> DocsDrive:
    run.plant_round(number=3)
    run.tick("RG")
    # Statistics equal to `HEAD`'s, round 2's, would be refused as not updated.
    drive = run.docs_drive(
        writer=writer, reviewer=reviewer, statistics=[written(_ROUND_3_STATISTICS)]
    )
    _assert_done(run, drive)
    return drive


# --- no section is added ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("left", "put_back"),
    [
        pytest.param({}, [], id="nothing-left"),
        pytest.param({"docs/setup.md": "# Set"}, ["docs/setup.md"], id="a-document-left"),
    ],
)
def test_a_survey_that_fails_on_every_attempt_adds_no_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, left: dict[str, str], put_back: list[str]
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[_TASK])
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")

    drive = run.docs_drive(writer=[leaving(_SURVEYS_OUTSIDE, left)] * 3)

    assert drive.agents() == [*[_WRITER] * 3, _STATISTICS_WRITER]
    failed = (
        f"{_PREFIX}D: the docs survey failed: the target path 'src/guide.md' is not under 'docs/'"
    )
    assert drive.log.count(failed) == 3
    assert _put_back_lines(drive) == [_put_back_line(path) for path in put_back]
    assert _docs_commits(drive) == [_TICK_COMMIT]
    assert run.read(LIST) == run.committed(LIST) == run.planted_list
    assert run.read("docs/setup.md") == BASE_DOCUMENTS["docs/setup.md"]
    _assert_ended_and_the_next_launch_too(run, drive)


def test_a_refused_commit_of_the_surveyed_list_leaves_the_list_as_head_holds_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, earlier=[_TASK])
    run.land({"src/b.py": "b = 1\n"}, "change src/b.py by hand")

    drive = run.docs_drive(writer=[surveys(GUIDE_TARGET)], refuse={"docs-targets": [1]})

    assert drive.agents() == [_WRITER, _STATISTICS_WRITER]
    assert f"{_PREFIX}D: the docs target list was not committed: {_LIST_REFUSED}" in drive.log
    assert _docs_commits(drive) == [_TICK_COMMIT]
    assert run.read(LIST) == run.committed(LIST) == run.planted_list
    _assert_ended_and_the_next_launch_too(run, drive)


# --- one target is skipped ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("write", "reviewed", "refuse", "cause", "skip_files"),
    [
        pytest.param(_SETUP_BLOCKED, [], {}, _BLOCKED, (LIST,), id="not-written"),
        pytest.param(
            _WRITE_SETUP,
            [reviews("setup")],
            {"docs-document": [1, 2]},
            _DOCUMENT_REFUSED,
            (LIST, review_file("setup")),
            id="commit-refused-twice",
        ),
    ],
)
def test_a_skipped_target_is_committed_with_its_cause_and_not_tried_by_the_next_round(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    write: Mapping[str, object],
    reviewed: list[Mapping[str, object]],
    refuse: Mapping[str, Sequence[int]],
    cause: str,
    skip_files: tuple[str, ...],
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch)

    drive = run.docs_drive(
        writer=[surveys(SETUP_TARGET, GUIDE_TARGET), write, _WRITE_GUIDE],
        reviewer=[*reviewed, reviews("guide")],
        refuse=refuse,
    )

    assert drive.agents() == [
        _WRITER,
        _WRITER,
        *[_REVIEWER] * len(reviewed),
        _WRITER,
        _REVIEWER,
        _STATISTICS_WRITER,
    ]
    assert _skipped_line("setup", cause) in drive.log
    assert _docs_commits(drive) == [
        _LIST_COMMIT,
        (_LISTED, skip_files),
        _GUIDE_COMMIT,
        _TICK_COMMIT,
    ]
    skipped = ("-", f"{SETUP}  - cause: {cause}\n")
    round_2 = survey_section(ROUND_2, _surveyed(run, drive), skipped, ("x", GUIDE))
    assert run.committed(LIST) == section_list(round_2)
    for held in (run.read("docs/setup.md"), run.committed("docs/setup.md")):
        assert held == BASE_DOCUMENTS["docs/setup.md"]
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    _assert_ended_and_the_next_launch_too(run, drive)

    third = _drive_round_3(run)

    assert third.agents() == [_STATISTICS_WRITER]
    assert run.committed(LIST) == section_list(
        round_2,
        f"## Survey — {_ROUND_3}\n- surveyed: {_surveyed(run, third)}\n"
        "- result: none\n- reason: no product-code changes\n",
    )
    assert run.committed("docs/setup.md") == BASE_DOCUMENTS["docs/setup.md"]


# --- no commit carries the closed target --------------------------------------------------------


def test_a_closed_target_whose_mark_never_lands_is_taken_over_by_the_next_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch)

    drive = run.docs_drive(
        writer=[surveys(SETUP_TARGET), _WRITE_SETUP],
        reviewer=[reviews("setup")],
        refuse={"docs-targets": From(2), "docs-document": From(1)},
    )

    assert drive.agents() == [_WRITER, _WRITER, _REVIEWER, _STATISTICS_WRITER]
    assert _skipped_line("setup", _DOCUMENT_REFUSED) in drive.log
    assert _LIST_REFUSED_TWICE in drive.log
    assert _put_back_lines(drive) == [_put_back_line(LIST)]
    assert _docs_commits(drive) == [_LIST_COMMIT, _TICK_COMMIT]
    surveyed = _surveyed(run, drive)
    listed = section_list(survey_section(ROUND_2, surveyed, (" ", SETUP)))
    assert run.read(LIST) == run.committed(LIST) == listed
    assert run.read("docs/setup.md") == BASE_DOCUMENTS["docs/setup.md"]
    _assert_ended_and_the_next_launch_too(run, drive)

    third = _drive_round_3(run, writer=[_WRITE_SETUP], reviewer=[reviews("setup")])

    assert third.agents() == [_WRITER, _REVIEWER, _STATISTICS_WRITER]
    assert _docs_commits(third) == [_LIST_COMMIT, _SETUP_COMMIT, _TICK_COMMIT]
    surveyed_3 = _surveyed(run, third)
    for command in whole_branch_commands(surveyed_3):
        assert command in third.prompts(_WRITER)[0].splitlines()
    assert run.committed(LIST) == section_list(
        survey_section(ROUND_2, surveyed, moved(SETUP, _ROUND_3)),
        survey_section(_ROUND_3, surveyed_3, ("x", SETUP)),
    )
    assert run.committed("docs/setup.md") == _SETUP_TEXT


# --- files changed beside the document ----------------------------------------------------------


def test_a_second_document_and_the_register_left_modified_go_back_to_heads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewDocsRun(tmp_path, monkeypatch, own=PlantedSection(ROUND_2, ((" ", SETUP),)))
    run.land({REGISTER: _HELD_REGISTER}, "plant the register")

    drive = run.docs_drive(
        writer=[leaving(_WRITE_SETUP, {"docs/usage.md": "# Usage\n\nChanged in passing.\n"})],
        reviewer=[leaving(reviews("setup"), {REGISTER: f"{_HELD_REGISTER}- a stray line\n"})],
        refuse={"docs-targets": From(1), "docs-document": From(1)},
    )

    assert drive.agents() == [_WRITER, _REVIEWER, _STATISTICS_WRITER]
    assert _skipped_line("setup", _DOCUMENT_REFUSED) in drive.log
    assert _LIST_REFUSED_TWICE in drive.log
    assert sorted(_put_back_lines(drive)) == [
        _put_back_line("docs/usage.md"),
        _put_back_line(LIST),
        _put_back_line(REGISTER),
    ]
    assert _docs_commits(drive) == [_TICK_COMMIT]
    for path, text in (*BASE_DOCUMENTS.items(), (REGISTER, _HELD_REGISTER)):
        assert run.read(path) == run.committed(path) == text
    assert run.read(LIST) == run.committed(LIST) == run.planted_list
    _assert_ended_and_the_next_launch_too(run, drive)
