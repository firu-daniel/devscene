"""The rule this file exists to enforce: over a committed target list that holds other runs'
sections, no failure and no interruption of the docs phase loses a target or lists one as open
twice.
- A survey refused on every attempt and a refused list commit leave the list as it was, byte for
  byte. `Dd` is ticked in a commit of its own, no question is asked and the statistics run.
- A drive that ended at any point is resumed to the same end, in the same run copy, after the stall
  watchdog's reset and in a fresh checkout: one commit adds this run's section and marks every
  target it takes over, and each document is committed once. The survey is made again only when its
  answer was not committed and is gone from the disk.
- An engine session's edit of the list cut short on disk, whichever half it had made, ends the same.

The planted run, its commit wrapper and its agents are `docs_drive_run.py`'s. Every expected list
and commit is a literal written from `plugin/instructions/docs_phase_instructions.md`, never taken
from the output of the code under test; commit ids alone are read from git.

Deliberately not covered:
- Uninterrupted drives, and the commands each prompt carries:
  `tests/test_docs_since_survey_drive.py`.
- The same failures and interruptions over a list with no earlier section:
  `tests/test_docs_survey_drive.py`, `tests/test_docs_documents_drive.py` and
  `tests/test_docs_documents_failures_drive.py`.
- Each answer of the check to a list left on disk: `tests/test_docs_survey_step.py`.
- The run's time budget, which ends a drive where a pause does: `tests/test_single_row.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final, Literal, TypeAlias

import pytest

from docs_drive_run import (
    DD_COMMIT,
    G_SUBJECT,
    GUIDE,
    GUIDE_TARGET,
    LEDGER,
    LIST,
    LIST_COMMIT,
    ROUND_1,
    ROUND_2,
    SETUP,
    STATISTICS_COMMIT,
    DocsDriveRun,
    ledger,
    moved,
    no_result,
    overloaded,
    review_file,
    reviews,
    section_list,
    survey_section,
    surveys,
    target,
    writes,
)
from round_fixtures import git

_WRITER: Final = "docs-writer"
_REVIEWER: Final = "docs-reviewer"
_STATISTICS: Final = "statistics-plan-writer"
_PAUSE: Final = "harness-runs/PAUSE"

_LOGIN: Final = ("x", "`login` · new · docs/login.md\n  - reason: a new page\n  - hints:\n")
_FAQ: Final = (
    "-",
    "`faq` · update · docs/faq.md\n"
    "  - reason: a question was answered\n"
    "  - hints:\n"
    "  - cause: nothing to correct\n",
)
_USAGE: Final = "`usage` · update · docs/usage.md\n  - reason: a new option\n  - hints: src/b.py\n"
_PLANTED_OPEN: Final = ["setup", "usage"]

_DOCUMENTS: Final[Mapping[str, tuple[str, str]]] = {
    "guide": ("docs/guide.md", "# Guide\n\nThe new command.\n"),
    "setup": ("docs/setup.md", "# Setup\n\nThe new flag.\n"),
    "usage": ("docs/usage.md", "# Usage\n\nThe new usage.\n"),
}
_HALF_SETUP: Final = {"docs/setup.md": "# Set"}

_SURVEYS: Final = surveys(GUIDE_TARGET)
_SURVEYS_OUTSIDE: Final = surveys(target("guide", "new", "src/guide.md", "a new command", ""))
_WRITES: Final = [writes(*_DOCUMENTS[slug]) for slug in _DOCUMENTS]
_WRITE_GUIDE, _WRITE_SETUP, _WRITE_USAGE = _WRITES
_WRITE_SETUP_AND_PAUSE: Final = {
    **_WRITE_SETUP,
    "writes": {**dict([_DOCUMENTS["setup"]]), _PAUSE: ""},
}

_ONE_DOCUMENT: Final = [_WRITER, _REVIEWER]
_GUIDE_COMMIT: Final = ("docs: new Guide", ["docs/guide.md", LIST, review_file("guide")])
_COMMITS: Final = [
    LIST_COMMIT,
    _GUIDE_COMMIT,
    ("docs: update Setup", ["docs/setup.md", LIST, review_file("setup")]),
    ("docs: update Usage", ["docs/usage.md", LIST, review_file("usage")]),
    DD_COMMIT,
    STATISTICS_COMMIT,
]

_Restart: TypeAlias = Literal["same-copy", "reset", "fresh-checkout"]
_in_every_copy: Final = pytest.mark.parametrize("restart", ["same-copy", "reset", "fresh-checkout"])
_undelivered: Final = pytest.mark.parametrize(
    "undelivered",
    [pytest.param(overloaded, id="overloaded"), pytest.param(no_result, id="no-result")],
)
_Undelivered: TypeAlias = Callable[[Mapping[str, str]], dict[str, object]]


# --- the list -----------------------------------------------------------------------------------

_OWN_HEADING: Final = "\n## Survey — task\n"
_ENTRY: Final = re.compile(r"^- \[(.)\] `([^`]+)`", re.MULTILINE)
# The surveyed commits of the two earlier sections.
_Since: TypeAlias = tuple[str, str]


def _earlier(since: _Since, setup: tuple[str, str], usage: tuple[str, str]) -> tuple[str, str]:
    return (
        survey_section(ROUND_1, since[0], _LOGIN, setup),
        survey_section(ROUND_2, since[1], usage, _FAQ),
    )


def _planted(since: _Since) -> tuple[str, str]:
    return _earlier(since, (" ", SETUP), (" ", _USAGE))


def _taken_over(since: _Since, surveyed: str, mark: str) -> str:
    """The whole list once this run's section landed, each of its targets marked `mark`."""
    own = survey_section("task", surveyed, (mark, GUIDE), (mark, SETUP), (mark, _USAGE))
    return section_list(*_earlier(since, moved(SETUP), moved(_USAGE)), own)


def _versions(run: DocsDriveRun) -> list[str]:
    """The list in every commit that changed it, oldest first."""
    ids = git(run.worktree, "log", "--reverse", "--format=%H", "--", LIST).split()
    return [run.committed(LIST, each) for each in ids]


def _open(text: str) -> list[str]:
    return [slug for mark, slug in _ENTRY.findall(text) if mark == " "]


def open_once(run: DocsDriveRun) -> None:
    """In no committed version of the list is a slug open in two sections."""
    versions = _versions(run)
    assert versions
    for text in versions:
        slugs = [slug for section in text.split("\n## ")[1:] for slug in set(_open(section))]
        assert len(slugs) == len(set(slugs)), text


def landed_once(run: DocsDriveRun) -> None:
    """One commit adds this run's section and marks the targets it takes over, and each of them is
    in that section once from then on."""
    planted, *later = _versions(run)
    assert _open(planted) == _PLANTED_OPEN
    assert _OWN_HEADING not in planted
    assert later
    for text in later:
        assert text.count(_OWN_HEADING) == 1, text
        earlier, _, own = text.partition(_OWN_HEADING)
        assert _open(earlier) == [], text
        held = [slug for _, slug in _ENTRY.findall(own)]
        assert [held.count(slug) for slug in _PLANTED_OPEN] == [1, 1], text


# --- the run ------------------------------------------------------------------------------------


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, writer: Sequence[Mapping[str, object]]
) -> tuple[DocsDriveRun, _Since]:
    """Two earlier rounds, each with one open target, then a change by hand. Each document passes
    its first review."""
    run = DocsDriveRun(
        tmp_path, monkeypatch, writer=writer, reviewer=[reviews(slug) for slug in _DOCUMENTS]
    )
    first = run.commit_id("HEAD")
    run.land({"src/b.py": "by hand\n"}, "change src/b.py by hand")
    since = (first, run.commit_id("HEAD"))
    run.land({LIST: section_list(*_planted(since))}, "plant the list")
    run.land({"src/c.py": "by hand\n"}, "change src/c.py by hand")
    return run, since


def _restart(run: DocsDriveRun, restart: _Restart) -> None:
    if restart == "reset":
        run.reset_copy()
    elif restart == "fresh-checkout":
        run.fresh_checkout()
        assert git(run.worktree, "status", "--porcelain", "--ignored") == ""


def _finish(
    run: DocsDriveRun, since: _Since, sessions: Sequence[str], *, surveyed: str | None = None
) -> None:
    """Drives to the end. `sessions` is every docs session over all drives, and `surveyed` the
    commit of this run's survey, the gates' tick when not given."""
    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [*sessions, _STATISTICS]
    assert run.landed() == _COMMITS
    surveyed = run.commit_of(G_SUBJECT) if surveyed is None else surveyed
    assert _versions(run)[1] == _taken_over(since, surveyed, " ")
    assert run.committed(LIST) == _taken_over(since, surveyed, "x")
    for path, text in _DOCUMENTS.values():
        assert run.committed(path) == text
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.uncommitted_docs() == []
    assert run.questions() == []
    landed_once(run)
    open_once(run)


# --- the failures -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("answers", "refused"),
    [
        pytest.param([_SURVEYS_OUTSIDE] * 3, False, id="every-survey-refused"),
        pytest.param([_SURVEYS], True, id="list-commit-refused"),
    ],
)
def test_a_failure_leaves_the_earlier_sections_as_they_were_and_the_run_goes_on(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answers: list[Mapping[str, object]],
    refused: bool,
) -> None:
    run, since = _run(tmp_path, monkeypatch, answers)
    if refused:
        run.on_commit("docs-targets", 1, "refuse")

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [*[_WRITER] * len(answers), _STATISTICS]
    planted = section_list(*_planted(since))
    assert run.committed(LIST) == planted
    assert (run.worktree / LIST).read_bytes() == planted.encode("utf-8")
    assert run.landed() == [DD_COMMIT, STATISTICS_COMMIT]
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.uncommitted_docs() == []
    assert run.questions() == []
    open_once(run)


# --- the interruptions --------------------------------------------------------------------------


@_in_every_copy
def test_a_stop_in_the_survey_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    # The answer is on disk, uncommitted: both a reset and a fresh checkout take it away.
    kept = restart == "same-copy"
    again = [] if kept else [_SURVEYS]
    run, since = _run(tmp_path, monkeypatch, [surveys(GUIDE_TARGET, stop=True), *again, *_WRITES])
    assert run.drive() == ("stop", None)
    assert run.sessions() == [_WRITER]
    assert run.landed() == []
    on_disk = (run.worktree / LIST).read_text(encoding="utf-8")
    assert on_disk == _taken_over(since, run.commit_of(G_SUBJECT), " ")

    run.clear_stop()
    _restart(run, restart)
    _finish(run, since, [_WRITER, *[_WRITER] * len(again), *_ONE_DOCUMENT * 3])


@_in_every_copy
def test_a_kill_right_after_the_lists_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run, since = _run(tmp_path, monkeypatch, [_SURVEYS, *_WRITES])
    run.on_commit("docs-targets", 1, "kill")
    run.drive_killed()
    assert run.landed() == [LIST_COMMIT]

    _restart(run, restart)
    _finish(run, since, [_WRITER, *_ONE_DOCUMENT * 3])


@_in_every_copy
def test_a_stop_between_two_documents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    run, since = _run(tmp_path, monkeypatch, [_SURVEYS, *_WRITES])
    run.on_commit("docs-document", 1, "stop")
    assert run.drive() == ("stop", None)
    assert run.landed() == [LIST_COMMIT, _GUIDE_COMMIT]

    run.clear_stop()
    _restart(run, restart)
    _finish(run, since, [_WRITER, *_ONE_DOCUMENT * 3])


@_in_every_copy
def test_a_pause_at_the_review_of_a_document_taken_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart
) -> None:
    # The document is an update, so both a reset and a fresh checkout take its new text away.
    again = [] if restart == "same-copy" else [_WRITE_SETUP]
    run, since = _run(
        tmp_path,
        monkeypatch,
        [_SURVEYS, _WRITE_GUIDE, _WRITE_SETUP_AND_PAUSE, *again, _WRITE_USAGE],
    )
    assert run.drive() == ("pause", None)
    before = [_WRITER, *_ONE_DOCUMENT, _WRITER]
    assert run.sessions() == before
    assert run.landed() == [LIST_COMMIT, _GUIDE_COMMIT]

    (run.worktree / _PAUSE).unlink()
    _restart(run, restart)
    _finish(run, since, [*before, *[_WRITER] * len(again), _REVIEWER, *_ONE_DOCUMENT])


@_undelivered
@_in_every_copy
def test_a_survey_undelivered_until_the_drive_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart, undelivered: _Undelivered
) -> None:
    run, since = _run(tmp_path, monkeypatch, [*[undelivered({})] * 3, _SURVEYS, *_WRITES])
    assert run.drive() == ("undelivered", None)
    assert run.sessions() == [_WRITER] * 3
    assert run.landed() == []
    assert run.uncommitted_docs() == []

    _restart(run, restart)
    _finish(run, since, [*[_WRITER] * 4, *_ONE_DOCUMENT * 3])


@_undelivered
@_in_every_copy
def test_a_document_undelivered_until_the_drive_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, restart: _Restart, undelivered: _Undelivered
) -> None:
    run, since = _run(
        tmp_path,
        monkeypatch,
        [
            _SURVEYS,
            _WRITE_GUIDE,
            *[undelivered(_HALF_SETUP)] * 3,
            _WRITE_SETUP,
            _WRITE_USAGE,
        ],
    )
    assert run.drive() == ("undelivered", None)
    before = [_WRITER, *_ONE_DOCUMENT, *[_WRITER] * 3]
    assert run.sessions() == before
    assert run.landed() == [LIST_COMMIT, _GUIDE_COMMIT]

    _restart(run, restart)
    _finish(run, since, [*before, *_ONE_DOCUMENT * 2])


# --- an engine session's edit cut short ---------------------------------------------------------


def test_a_target_added_to_this_runs_section_and_not_yet_marked_in_the_earlier_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, since = _run(tmp_path, monkeypatch, _WRITES)
    surveyed = run.commit_id("HEAD")
    own = survey_section("task", surveyed, (" ", GUIDE), (" ", SETUP))
    run.leave({LIST: section_list(*_planted(since), own)})

    _finish(run, since, _ONE_DOCUMENT * 3, surveyed=surveyed)


def test_a_target_marked_in_the_earlier_section_with_no_section_of_this_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, since = _run(tmp_path, monkeypatch, [_SURVEYS, *_WRITES])
    run.leave({LIST: section_list(*_earlier(since, moved(SETUP), (" ", _USAGE)))})

    _finish(run, since, [_WRITER, *_ONE_DOCUMENT * 3])
