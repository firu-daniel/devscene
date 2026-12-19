"""The rule this file exists to enforce: after the gates pass, one drive of `host/engine_run.py` →
`run_engine` surveys the branch for documentation, commits the target list once, writes what it
lists, ticks `Dd` and goes on to the branch statistics; with nothing to write it ticks `Dd` with the
list. A branch that changed only listed paths is never surveyed. A survey that is refused on every
attempt and a refused list commit each leave their cause in the log and `Dd` ticked in a commit of
its own, with no question asked. A drive that ended before the list was committed is resumed to one
committed section: with no second survey while the list is on disk, with one when it is gone. A
list that holds another run's section alone, or before this run's, is handed off at `Dd` untouched.
A docs phase that is off starts no survey and never ticks an open `Dd`.

The planted run, its commit wrapper and its agents are `docs_drive_run.py`'s. Every expected value
is a literal written from the task plan's rules, never taken from the output of the code under test;
the surveyed commit id alone is read from git.

Deliberately not covered:
- A real launcher round, a real model session and the real commit wrapper: each has its own suite or
  is recorded by hand from a run.
- Each document's review, revision, commit and resume: `tests/test_docs_documents_drive.py`.
- Each answer the check, the dispatch and the commit can give: `tests/test_docs_survey_step.py` and
  `tests/test_docs_survey_dispatch.py`.
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest

from docs_drive_run import (
    ALL_RESOLVED,
    DD_SUBJECT,
    DD_TICKED,
    G_SUBJECT,
    GATES_LINES,
    GATES_RESOLVED,
    GUIDE,
    GUIDE_TARGET,
    HANDS_OFF_DD,
    HEARTBEAT,
    LEDGER,
    LIST,
    LIST_CALL,
    LIST_COMMITTED,
    LIST_FLIP_CALL,
    LIST_SUBJECT,
    PLANTED,
    PRODUCT,
    SETUP,
    SETUP_TARGET,
    STATISTICS,
    STATISTICS_CALL,
    STATISTICS_LINES,
    STATISTICS_SUBJECT,
    SURVEY_WALK,
    TICK_CALL,
    DocsDriveRun,
    document_call,
    document_lines,
    ledger,
    reviews,
    surveys,
    target,
    target_list,
    totals_line,
    writes,
)

_LISTED: Final = ("docs/old.md", "scripts/run.sh", "src/a.test.ts", "uv.lock")
_SURVEYS: Final = surveys(GUIDE_TARGET, SETUP_TARGET)
_SURVEYS_AND_STOPS: Final = surveys(GUIDE_TARGET, SETUP_TARGET, stop=True)
_SURVEYS_OUTSIDE: Final = surveys(target("guide", "new", "src/guide.md", "a new command", ""))
_SURVEYS_NONE: Final[Mapping[str, object]] = {
    "return": {"outcome": "targets_none", "reason": "only names changed"}
}

# The two listed documents, each written once and passing its first review.
_WRITES: Final = (
    writes("docs/guide.md", "# Guide\n"),
    writes("docs/setup.md", "# Setup\n\nThe new flag.\n"),
)
_REVIEWS: Final = (reviews("guide"), reviews("setup"))
_DOCUMENT_SESSIONS: Final = ["docs-writer", "docs-reviewer", "docs-writer", "docs-reviewer"]
_DOCUMENT_CALLS: Final = [
    document_call("guide", "docs/guide.md"),
    document_call("setup", "docs/setup.md"),
]
_DOCUMENT_SUBJECTS: Final = ["docs: update Setup", "docs: new Guide"]
_DOCUMENT_LINES: Final = [
    *document_lines("guide", "docs/guide.md", "docs: new Guide"),
    *document_lines("setup", "docs/setup.md", "docs: update Setup"),
    totals_line(2),
    DD_TICKED,
]
_CALLS: Final = [LIST_CALL, *_DOCUMENT_CALLS, TICK_CALL, STATISTICS_CALL]
_SUBJECTS: Final = [
    STATISTICS_SUBJECT,
    DD_SUBJECT,
    *_DOCUMENT_SUBJECTS,
    LIST_SUBJECT,
    G_SUBJECT,
    *PLANTED,
]


def _nothing_list(surveyed: str, reason: str) -> str:
    return (
        "# Documentation targets — feat_x\n\n"
        "## Survey — task\n"
        f"- surveyed: {surveyed}\n"
        "- result: none\n"
        f"- reason: {reason}\n"
    )


def _assert_one_survey_committed(run: DocsDriveRun, surveyed: str) -> None:
    """The list's commit holds it open, and the drive's last one holds it written."""
    landed = run.commit_of(LIST_SUBJECT)
    assert run.files_of(landed) == [LIST]
    assert run.committed(LIST, landed) == target_list(surveyed, (" ", GUIDE), (" ", SETUP))
    assert run.committed(LIST) == target_list(surveyed, ("x", GUIDE), ("x", SETUP))


# --- the drives that end well -------------------------------------------------------------------


@pytest.mark.parametrize(
    "changed",
    [
        pytest.param(PRODUCT, id="a-product-change"),
        pytest.param((*_LISTED, "README.md"), id="one-path-not-on-the-list"),
    ],
)
def test_targets_are_committed_once_then_written_and_the_statistics_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, changed: tuple[str, ...]
) -> None:
    run = DocsDriveRun(
        tmp_path, monkeypatch, writer=[_SURVEYS, *_WRITES], reviewer=_REVIEWS, changed=changed
    )
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["docs-writer", *_DOCUMENT_SESSIONS, "statistics-plan-writer"]
    assert run.calls() == _CALLS
    assert run.subjects() == _SUBJECTS
    _assert_one_survey_committed(run, run.commit_of(G_SUBJECT))
    assert run.committed(LEDGER, run.commit_of(LIST_SUBJECT)) == ledger(dd=" ", ds=" ")
    assert run.committed(LEDGER, "HEAD~1") == ledger(dd="x", ds=" ")
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.questions() == []
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        HEARTBEAT,
        LIST_COMMITTED,
        *_DOCUMENT_LINES,
        *STATISTICS_LINES,
    ]


@pytest.mark.parametrize(
    ("changed", "surveyed", "reason", "sessions", "survey_lines"),
    [
        pytest.param(
            PRODUCT,
            [_SURVEYS_NONE],
            "only names changed",
            ["docs-writer"],
            [
                HEARTBEAT,
                "[docs-drive] D: the docs survey found nothing to write: only names changed",
            ],
            id="the-survey-finds-nothing",
        ),
        pytest.param(
            _LISTED,
            [],
            "no product-code changes",
            [],
            ["[docs-drive] docs phase: no product-code changes — skipped"],
            id="only-listed-paths-changed",
        ),
    ],
)
def test_nothing_to_document_ticks_dd_with_the_list_and_goes_on_to_the_statistics(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    changed: tuple[str, ...],
    surveyed: list[Mapping[str, object]],
    reason: str,
    sessions: list[str],
    survey_lines: list[str],
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=surveyed, changed=changed)
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == [*sessions, "statistics-plan-writer"]
    assert run.calls() == [LIST_FLIP_CALL, STATISTICS_CALL]
    assert run.subjects() == [STATISTICS_SUBJECT, LIST_SUBJECT, G_SUBJECT, *PLANTED]
    assert run.files_of("HEAD~1") == [LIST, LEDGER]
    assert run.committed(LIST, "HEAD~1") == _nothing_list(run.commit_id("HEAD~2"), reason)
    assert run.committed(LEDGER, "HEAD~1") == ledger(dd="x", ds=" ")
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.questions() == []
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        *survey_lines,
        LIST_COMMITTED,
        *STATISTICS_LINES,
    ]


# --- the failures -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("surveyed", "refused", "row_lines", "row_calls"),
    [
        pytest.param(
            [_SURVEYS_OUTSIDE] * 3,
            False,
            [
                HEARTBEAT,
                "[docs-drive] D: the docs survey failed: the target path 'src/guide.md' is not "
                "under 'docs/'",
            ]
            * 3,
            [TICK_CALL],
            id="every-return-refused",
        ),
        pytest.param(
            [_SURVEYS],
            True,
            [
                HEARTBEAT,
                "[docs-drive] D: the docs target list was not committed: "
                "commit-on-branch.sh --artifact docs-targets exited 1: the branch moved",
            ],
            [LIST_CALL, TICK_CALL],
            id="list-commit-refused",
        ),
    ],
)
def test_a_failure_is_logged_dd_is_ticked_alone_and_the_statistics_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    surveyed: list[Mapping[str, object]],
    refused: bool,
    row_lines: list[str],
    row_calls: list[str],
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=surveyed)
    if refused:
        run.on_commit("docs-targets", 1, "refuse")
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["docs-writer"] * len(surveyed) + ["statistics-plan-writer"]
    assert run.calls() == [*row_calls, STATISTICS_CALL]
    assert run.subjects() == [STATISTICS_SUBJECT, DD_SUBJECT, G_SUBJECT, *PLANTED]
    assert run.files_of("HEAD~1") == [LEDGER]
    assert run.committed(LEDGER, "HEAD~1") == ledger(dd="x", ds=" ")
    assert LIST not in run.every_committed_file()
    assert not run.list_on_disk()
    assert LIST not in run.status()
    assert run.questions() == []
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        *row_lines,
        DD_TICKED,
        *STATISTICS_LINES,
    ]


# --- the resumes --------------------------------------------------------------------------------


def test_a_drive_after_the_list_was_committed_surveys_nothing_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_SURVEYS, *_WRITES], reviewer=_REVIEWS)
    run.on_commit("docs-targets", 1, "stop")
    assert run.drive() == ("stop", None)
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [LIST_CALL]
    run.clear_stop()

    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["docs-writer", *_DOCUMENT_SESSIONS, "statistics-plan-writer"]
    assert run.calls() == _CALLS
    assert run.subjects() == _SUBJECTS
    _assert_one_survey_committed(run, run.commit_of(G_SUBJECT))
    assert run.lines == [GATES_RESOLVED, *_DOCUMENT_LINES, *STATISTICS_LINES]

    landed = run.commit_id("HEAD")
    assert run.drive() == ("handed_off", "Do")
    assert run.commit_id("HEAD") == landed
    assert run.calls() == _CALLS
    assert run.lines == ALL_RESOLVED


def _stopped_before_the_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *after: Mapping[str, object]
) -> DocsDriveRun:
    """`after` is the docs-writer's script from the next drive on."""
    run = DocsDriveRun(
        tmp_path, monkeypatch, writer=[_SURVEYS_AND_STOPS, *after], reviewer=_REVIEWS
    )
    assert run.drive() == ("stop", None)
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == []
    assert run.list_on_disk()
    assert (run.worktree / SURVEY_WALK).is_file()
    run.clear_stop()
    return run


@pytest.mark.parametrize("walk_saved", [True, False])
def test_a_list_left_uncommitted_is_committed_with_no_second_survey(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, walk_saved: bool
) -> None:
    run = _stopped_before_the_commit(tmp_path, monkeypatch, *_WRITES)
    if not walk_saved:
        (run.worktree / SURVEY_WALK).unlink()

    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["docs-writer", *_DOCUMENT_SESSIONS, "statistics-plan-writer"]
    assert run.calls() == _CALLS
    assert run.subjects() == _SUBJECTS
    _assert_one_survey_committed(run, run.commit_of(G_SUBJECT))
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.lines == [GATES_RESOLVED, LIST_COMMITTED, *_DOCUMENT_LINES, *STATISTICS_LINES]


def test_a_list_lost_before_its_commit_is_surveyed_again_and_committed_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _stopped_before_the_commit(tmp_path, monkeypatch, _SURVEYS, *_WRITES)
    (run.worktree / LIST).unlink()

    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == [
        "docs-writer",
        "docs-writer",
        *_DOCUMENT_SESSIONS,
        "statistics-plan-writer",
    ]
    assert run.calls() == _CALLS
    assert run.subjects() == _SUBJECTS
    _assert_one_survey_committed(run, run.commit_of(G_SUBJECT))
    assert run.lines == [
        GATES_RESOLVED,
        HEARTBEAT,
        LIST_COMMITTED,
        *_DOCUMENT_LINES,
        *STATISTICS_LINES,
    ]


# --- another run's section ----------------------------------------------------------------------

_OTHER_SECTION: Final = (
    "## Survey — user_review round 1\n"
    "- surveyed: 1111111111111111111111111111111111111111\n"
    "- result: targets\n"
    f"- [x] {SETUP}"
)
_OTHER_LIST: Final = f"# Documentation targets — feat_x\n\n{_OTHER_SECTION}"


@pytest.mark.parametrize(
    ("text", "line"),
    [
        pytest.param(
            _OTHER_LIST,
            "[docs-drive] D: no docs survey: the target list holds another run's section only; "
            "the engine session surveys what changed since",
            id="another-runs-section-only",
        ),
        pytest.param(
            f"{_OTHER_LIST}\n"
            "## Survey — task\n"
            "- surveyed: 2222222222222222222222222222222222222222\n"
            "- result: targets\n"
            f"- [ ] {GUIDE}",
            "[docs-drive] D: no documents written: the target list holds another run's section "
            "before this run's; the engine session continues the list",
            id="another-runs-section-first",
        ),
    ],
)
def test_a_list_the_engine_session_continues_is_handed_off_at_dd_untouched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str, line: str
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_SURVEYS, *_WRITES], reviewer=_REVIEWS)
    run.land({LIST: text}, "plant the list")
    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == []
    assert run.calls() == []
    assert run.subjects() == [G_SUBJECT, "plant the list", *PLANTED]
    assert run.committed(LIST) == text
    assert run.uncommitted_docs() == []
    assert run.committed(LEDGER) == ledger(dd=" ", ds=" ")
    assert not (run.worktree / STATISTICS).exists()
    assert run.questions() == []
    assert run.lines == [*GATES_LINES, GATES_RESOLVED, line, HANDS_OFF_DD]


# --- the docs phase off -------------------------------------------------------------------------


def test_with_docs_off_and_dd_skipped_the_drive_goes_on_to_the_statistics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_SURVEYS], docs=False, dd="-")
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.calls() == [STATISTICS_CALL]
    assert run.subjects() == [STATISTICS_SUBJECT, G_SUBJECT, *PLANTED]
    assert not run.list_on_disk()
    assert run.committed(LEDGER) == ledger(dd="-", ds="x")
    assert run.lines == [*GATES_LINES, *STATISTICS_LINES]


def test_with_docs_off_an_open_dd_stays_open_until_docs_is_on_and_the_next_drive_surveys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path, monkeypatch, writer=[_SURVEYS, *_WRITES], reviewer=_REVIEWS, docs=False
    )
    assert run.drive() == ("handed_off", "Dd")
    assert run.sessions() == []
    assert run.calls() == []
    assert run.subjects() == [G_SUBJECT, *PLANTED]
    assert not run.list_on_disk()
    assert run.committed(LEDGER) == ledger(dd=" ", ds=" ")
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        "[docs-drive] D: no docs survey: phases.docs is off; the docs entry stays open",
        HANDS_OFF_DD,
    ]

    run.turn_docs_on()
    assert run.drive() == ("handed_off", "Do")
    assert run.sessions() == ["docs-writer", *_DOCUMENT_SESSIONS, "statistics-plan-writer"]
    assert run.calls() == _CALLS
    _assert_one_survey_committed(run, run.commit_of("turn docs on"))
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.lines == [
        GATES_RESOLVED,
        HEARTBEAT,
        LIST_COMMITTED,
        *_DOCUMENT_LINES,
        *STATISTICS_LINES,
    ]
