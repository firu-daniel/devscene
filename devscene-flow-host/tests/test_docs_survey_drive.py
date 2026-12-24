"""The rule this file exists to enforce: after the gates pass, one drive of `host/engine_run.py` →
`run_engine` surveys the branch for documentation, commits the target list once, writes what it
lists, ticks `Dd` and goes on to the branch statistics; with nothing to write it ticks `Dd` with the
list. A branch that changed only listed paths is never surveyed. A survey that is refused on every
attempt and a refused list commit each leave their cause in the log and `Dd` ticked in a commit of
its own, with no question asked. A drive that ended before the list was committed is resumed to one
committed section: with no second survey while the list is on disk, with one when it is gone. A
committed list whose earlier section does not parse, alone or before this run's, is left untouched,
its cause logged and observed, and `Dd` ticked.

A docs phase off with `Dd` open, found by the check, by the survey's agent or, once the list is
committed, before the next document, parks with one question, and an unanswered one runs nothing.
Answered with the phase on, the documents are written; answered with it off, `Dd` is `[-]` with no
further docs session; either way the drive goes on to the statistics and, over the whole table, to
`next: done` with the end-of-run check applied. The answered pair is consumed by the drive that acts
on it: not by one PAUSE or STOP halts first, and again by the one after a kill that followed the
commit. No case asks twice.

The planted runs, their commit wrappers and their agents are `docs_drive_run.py`'s. Every expected
value is a literal written from the task plan's rules, never taken from the output of the code under
test; the surveyed commit id alone is read from git.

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
    DD_SKIPPED,
    DD_SUBJECT,
    DD_TICKED,
    G_SUBJECT,
    GATES_LINES,
    GATES_RESOLVED,
    GUIDE,
    GUIDE_TARGET,
    HEARTBEAT,
    LEDGER,
    LIST,
    LIST_CALL,
    LIST_COMMITTED,
    LIST_FLIP_CALL,
    LIST_SUBJECT,
    PARKED_LINE,
    PAUSE,
    PHASE_OFF_LINE,
    PLANTED,
    PRODUCT,
    SETUP,
    SETUP_TARGET,
    STATISTICS_CALL,
    STATISTICS_LINES,
    STATISTICS_SUBJECT,
    STOP,
    SURVEY_WALK,
    TICK_CALL,
    DocsClosingRun,
    DocsDriveRun,
    document_call,
    document_lines,
    ledger,
    phase_off_question,
    reviews,
    surveys,
    target,
    target_list,
    totals_line,
    writes,
)
from observed_run import OBSERVATIONS, Answer, PlantedCheck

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
    assert run.drive() == "handed_off"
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
    assert run.drive() == "handed_off"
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
    assert run.drive() == "handed_off"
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
    assert run.drive() == "stop"
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [LIST_CALL]
    run.clear_stop()

    assert run.drive() == "handed_off"
    assert run.sessions() == ["docs-writer", *_DOCUMENT_SESSIONS, "statistics-plan-writer"]
    assert run.calls() == _CALLS
    assert run.subjects() == _SUBJECTS
    _assert_one_survey_committed(run, run.commit_of(G_SUBJECT))
    assert run.lines == [GATES_RESOLVED, *_DOCUMENT_LINES, *STATISTICS_LINES]

    landed = run.commit_id("HEAD")
    assert run.drive() == "handed_off"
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
    assert run.drive() == "stop"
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

    assert run.drive() == "handed_off"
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

    assert run.drive() == "handed_off"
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


# --- an earlier section that does not parse -----------------------------------------------------

_BROKEN_LIST: Final = (
    "# Documentation targets — feat_x\n\n"
    "## Survey — user_review round 1\n"
    "- surveyed: 1111111111111111111111111111111111111111\n"
)
_BROKEN_CAUSE: Final = "no '- result:' line under '## Survey — user_review round 1'"
_UNREADABLE: Final = "[docs-drive] D: the committed docs target list does not parse: "
_PASSES: Final = PlantedCheck("words", "exit 0\n", "exit 1\n")
_RAN_CHECK: Final = "[checks-drive] words: running the check bin/words-check.sh\n"


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(_BROKEN_LIST, id="alone"),
        pytest.param(
            f"{_BROKEN_LIST}\n"
            "## Survey — task\n"
            "- surveyed: 2222222222222222222222222222222222222222\n"
            "- result: targets\n"
            f"- [ ] {GUIDE}",
            id="before-this-runs",
        ),
    ],
)
def test_a_list_that_cannot_be_read_is_left_untouched_and_the_statistics_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_SURVEYS, *_WRITES], reviewer=_REVIEWS)
    run.land({LIST: text}, "plant the list")
    assert run.drive() == "handed_off"
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.calls() == [TICK_CALL, STATISTICS_CALL]
    assert run.subjects() == [
        STATISTICS_SUBJECT,
        DD_SUBJECT,
        G_SUBJECT,
        "plant the list",
        *PLANTED,
    ]
    assert run.committed(LIST) == text
    assert run.uncommitted_docs() == []
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.questions() == []
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        f"{_UNREADABLE}{run.worktree / LIST}: {_BROKEN_CAUSE}",
        DD_TICKED,
        *STATISTICS_LINES,
    ]


def test_a_list_that_cannot_be_read_is_observed_and_the_run_ends_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsClosingRun(tmp_path, monkeypatch, docs=True, checks=[_PASSES])
    run.land({LIST: _BROKEN_LIST}, "plant the list")
    assert run.drive() == Answer(0, "consumed:\nnext: done\n", ""), run.log()
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.questions() == []
    assert run.committed(LIST) == _BROKEN_LIST
    assert (run.worktree / LIST).read_text(encoding="utf-8") == _BROKEN_LIST
    assert (run.committed_mark("Dd"), run.committed_mark("D")) == ("x", "x")
    assert _UNREADABLE in run.log()
    observed = run.committed(OBSERVATIONS)
    assert "## The committed docs target list cannot be read\n" in observed
    assert _BROKEN_CAUSE in observed
    assert run.log("[checks-drive] ") == _RAN_CHECK


# --- the docs phase off -------------------------------------------------------------------------


def test_with_docs_off_and_dd_skipped_the_drive_goes_on_to_the_statistics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_SURVEYS], docs=False, dd="-")
    assert run.drive() == "handed_off"
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.calls() == [STATISTICS_CALL]
    assert run.subjects() == [STATISTICS_SUBJECT, G_SUBJECT, *PLANTED]
    assert not run.list_on_disk()
    assert run.committed(LEDGER) == ledger(dd="-", ds="x")
    assert run.lines == [*GATES_LINES, *STATISTICS_LINES]


_FLOW: Final = "task_docs_survey"
_FINDS_OFF: Final[Mapping[str, object]] = {
    "return": {"outcome": "phase_disabled", "reason": "phases.docs is false"}
}
_STILL_PARKED: Final = (
    "[docs-drive] PARKED: feat_x — the park at switched_off is still unanswered; no node ran"
)
_answered = pytest.mark.parametrize("on", [True, False], ids=["with-documents", "without"])


def _parked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, by_agent: bool) -> DocsDriveRun:
    """`by_agent` leaves `phases.docs` on, and the survey's agent reports it off."""
    finds = [_FINDS_OFF] if by_agent else []
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[*finds, _SURVEYS, *_WRITES],
        reviewer=_REVIEWS,
        docs=by_agent,
    )
    assert run.drive() == "park"
    assert (run.consumed, run.held) == ((), ())
    assert run.sessions() == ["docs-writer"] * len(finds)
    assert run.calls() == []
    assert run.subjects() == [G_SUBJECT, *PLANTED]
    assert not run.list_on_disk()
    assert run.committed(LEDGER) == ledger(dd=" ", ds=" ")
    assert run.questions() == ["question_1.md"]
    live = "true" if by_agent else "false"
    assert run.question(1) == phase_off_question(_FLOW, "Dd", live=live)
    found = (
        [HEARTBEAT, "[docs-drive] D: no docs survey: phases.docs is false"]
        if by_agent
        else [PHASE_OFF_LINE]
    )
    assert run.lines == [*GATES_LINES, GATES_RESOLVED, *found, PARKED_LINE]
    return run


def _answer(run: DocsDriveRun, *, on: bool, live: bool) -> None:
    """`live` is the value the run copy already has."""
    if on != live:
        run.switch_docs(on)
    run.answer(1)


def _assert_carried_on(run: DocsDriveRun, *, on: bool, before: int = 0) -> None:
    """`before` is how many docs sessions ran before the answer."""
    assert run.consumed == (1,)
    assert run.questions() == ["question_1.md"]
    asked = ["docs-writer"] * before
    if on:
        documents = ["docs-writer", *_DOCUMENT_SESSIONS]
        assert run.sessions() == [*asked, *documents, "statistics-plan-writer"]
        assert run.calls() == _CALLS
        assert run.committed(LEDGER) == ledger(dd="x", ds="x")
        assert run.lines == [
            GATES_RESOLVED,
            HEARTBEAT,
            LIST_COMMITTED,
            *_DOCUMENT_LINES,
            *STATISTICS_LINES,
        ]
        return
    assert run.sessions() == [*asked, "statistics-plan-writer"]
    assert run.calls() == [TICK_CALL, STATISTICS_CALL]
    assert not run.list_on_disk()
    assert run.committed(LEDGER) == ledger(dd="-", ds="x", docs="false")
    assert run.lines == [GATES_RESOLVED, DD_SKIPPED, *STATISTICS_LINES]


@_answered
@pytest.mark.parametrize("by_agent", [False, True], ids=["found-by-the-check", "by-the-agent"])
def test_a_phase_found_off_asks_and_its_answer_goes_on_to_the_statistics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, by_agent: bool, on: bool
) -> None:
    run = _parked(tmp_path, monkeypatch, by_agent=by_agent)
    _answer(run, on=on, live=by_agent)
    surveyed = run.commit_id("HEAD")
    assert run.drive() == "handed_off"
    _assert_carried_on(run, on=on, before=int(by_agent))
    if on:
        _assert_one_survey_committed(run, surveyed)


@_answered
def test_a_phase_turned_off_after_the_list_was_committed_asks_and_its_answer_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_SURVEYS, *_WRITES], reviewer=_REVIEWS)
    run.on_commit("docs-targets", 1, "stop")
    assert run.drive() == "stop"
    run.clear_stop()
    run.switch_docs(False)
    surveyed = run.commit_of(G_SUBJECT)
    open_list = target_list(surveyed, (" ", GUIDE), (" ", SETUP))

    assert run.drive() == "park"
    assert run.sessions() == ["docs-writer"]
    assert run.calls() == [LIST_CALL]
    assert run.committed(LEDGER) == ledger(dd=" ", ds=" ")
    assert run.committed(LIST) == open_list
    assert run.uncommitted_docs() == []
    assert run.questions() == ["question_1.md"]
    assert run.question(1) == phase_off_question(_FLOW, "Dd", live="false")
    assert run.lines == [
        GATES_RESOLVED,
        "[docs-drive] D: the docs phase was found off before its next document",
        PARKED_LINE,
    ]

    _answer(run, on=on, live=False)
    assert run.drive() == "handed_off"
    assert run.consumed == (1,)
    assert run.questions() == ["question_1.md"]
    if on:
        assert run.sessions() == ["docs-writer", *_DOCUMENT_SESSIONS, "statistics-plan-writer"]
        assert run.calls() == _CALLS
        _assert_one_survey_committed(run, surveyed)
        assert run.committed(LEDGER) == ledger(dd="x", ds="x")
        assert run.lines == [GATES_RESOLVED, *_DOCUMENT_LINES, *STATISTICS_LINES]
        return
    assert run.sessions() == ["docs-writer", "statistics-plan-writer"]
    assert run.calls() == [LIST_CALL, TICK_CALL, STATISTICS_CALL]
    assert run.committed(LIST) == open_list
    assert run.committed(LEDGER) == ledger(dd="-", ds="x", docs="false")
    assert run.lines == [GATES_RESOLVED, DD_SKIPPED, *STATISTICS_LINES]


def test_an_unanswered_park_runs_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run = _parked(tmp_path, monkeypatch, by_agent=False)
    landed = run.commit_id("HEAD")
    assert run.drive() == "park"
    assert run.lines == [GATES_RESOLVED, _STILL_PARKED]
    assert (run.consumed, run.sessions(), run.calls()) == ((), [], [])
    assert run.commit_id("HEAD") == landed
    assert run.questions() == ["question_1.md"]


def test_a_drive_killed_once_the_entry_is_skipped_ends_with_no_second_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _parked(tmp_path, monkeypatch, by_agent=False)
    _answer(run, on=False, live=False)
    # The first `ledger-flip` call is the gates' tick.
    run.on_commit("ledger-flip", 2, "kill")
    run.drive_killed()
    assert run.committed(LEDGER) == ledger(dd="-", ds=" ", docs="false")

    assert run.drive() == "handed_off"
    assert run.consumed == (1,)
    assert run.questions() == ["question_1.md"]
    assert run.sessions() == ["statistics-plan-writer"]
    assert run.calls() == [TICK_CALL, TICK_CALL, STATISTICS_CALL]
    assert run.subjects().count(DD_SUBJECT) == 1
    assert run.committed(LEDGER) == ledger(dd="-", ds="x", docs="false")


@_answered
@pytest.mark.parametrize(("signal", "kind"), [(PAUSE, "pause"), (STOP, "stop")])
def test_a_drive_halted_before_the_answer_is_read_leaves_it_to_the_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, signal: str, kind: str, on: bool
) -> None:
    run = _parked(tmp_path, monkeypatch, by_agent=False)
    _answer(run, on=on, live=False)
    assert run.drive(after=[signal]) == kind
    assert run.consumed == ()
    assert (run.sessions(), run.calls()) == ([], [])
    run.clear(signal)

    assert run.drive() == "handed_off"
    _assert_carried_on(run, on=on)


@_answered
def test_an_answered_run_ends_done_with_its_check_applied(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    run = DocsClosingRun(
        tmp_path,
        monkeypatch,
        writer=[surveys(GUIDE_TARGET), _WRITES[0]],
        reviewer=_REVIEWS[:1],
        docs=False,
        checks=[_PASSES],
    )
    assert run.drive() == Answer(3, "stopped: park\n", ""), run.log()
    question = run.question()
    assert question == phase_off_question(_FLOW, "Dd", live="false")
    assert [path for path in run.machine_paths() if path in question] == []
    assert run.log("[checks-drive] ") == ""

    if on:
        run.switch_docs(True)
    run.clarify({"answer_1.md": "Done.\n"})
    assert run.drive() == Answer(0, "consumed: 1\nnext: done\n", ""), run.log()
    assert run.questions() == ["question_1.md"]
    documents = ["docs-writer", "docs-writer", "docs-reviewer"] if on else []
    assert run.sessions() == [*documents, "statistics-plan-writer"]
    assert (run.committed_mark("Dd"), run.committed_mark("D")) == ("x" if on else "-", "x")
    assert run.log("[checks-drive] ") == _RAN_CHECK
    if on:
        assert run.committed("docs/guide.md") == "# Guide\n"
