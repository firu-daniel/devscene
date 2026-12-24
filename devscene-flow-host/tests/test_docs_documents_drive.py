"""The rule this file exists to enforce: one drive of `host/engine_run.py` → `run_engine` writes
every document its survey listed, has each one but the index reviewed, and commits each once with
its tick and its review files, then ticks `Dd` and goes on to the branch statistics. A failed review
is revised and reviewed again; a document a review reports as missed is written in the same drive,
before the index. A drive that was stopped or killed between any two of those steps is resumed to
the same end: one commit per document, one survey in all, and a document written again only when its
text is gone from the run copy.

The planted run, its commit wrapper and its agents are `docs_drive_run.py`'s. Every expected list,
subject and log line is a literal written from the task plan's rules, never taken from the output of
the code under test; the surveyed commit id alone is read from git.

Deliberately not covered:
- A document that cannot be written, reviewed or committed.
- The survey itself: `tests/test_docs_survey_drive.py`.
- Each step the progress record can ask for: `tests/test_docs_next_target.py`.
"""

from pathlib import Path
from typing import Final, Literal

import pytest

from docs_drive_run import (
    BASE_DOCUMENTS,
    DD_COMMIT,
    DD_TICKED,
    G_SUBJECT,
    GATES_LINES,
    GATES_RESOLVED,
    GUIDE,
    GUIDE_TARGET,
    HEARTBEAT,
    INDEX,
    LEDGER,
    LIST,
    LIST_CALL,
    LIST_COMMIT,
    LIST_COMMITTED,
    SETUP,
    SETUP_TARGET,
    STATISTICS_CALL,
    STATISTICS_COMMIT,
    STATISTICS_LINES,
    TICK_CALL,
    DocsDriveRun,
    committed_line,
    document_call,
    document_lines,
    ledger,
    review_file,
    reviews,
    session_lines,
    surveys,
    target_list,
    totals_line,
    writes,
)

_GUIDE_TEXT: Final = "# Guide\n\nThe new command.\n"
_SETUP_TEXT: Final = "# Setup\n\nThe new flag.\n"
_USAGE_TEXT: Final = "# Usage\n\nThe new usage.\n"
_INDEX_TEXT: Final = "# Index\n\n- guide\n- setup\n- usage\n"
_REVISED: Final = "# Guide\n\nThe new command, corrected.\n"
_REWRITTEN: Final = "# Setup\n\nThe new flag, written again.\n"

_BOTH: Final = surveys(GUIDE_TARGET, SETUP_TARGET)
_WRITE_GUIDE: Final = writes("docs/guide.md", _GUIDE_TEXT)
_WRITE_SETUP: Final = writes("docs/setup.md", _SETUP_TEXT)
_WRITE_INDEX: Final = writes("docs/INDEX.md", _INDEX_TEXT)

_GUIDE_COMMIT: Final = ("docs: new Guide", ["docs/guide.md", LIST, review_file("guide")])
_SETUP_COMMIT: Final = ("docs: update Setup", ["docs/setup.md", LIST, review_file("setup")])
_INDEX_COMMIT: Final = ("docs: update Index", ["docs/INDEX.md", LIST])
_BOTH_COMMITS: Final = [LIST_COMMIT, _GUIDE_COMMIT, _SETUP_COMMIT, DD_COMMIT, STATISTICS_COMMIT]
_GUIDE_CALL: Final = document_call("guide", "docs/guide.md")
_SETUP_CALL: Final = document_call("setup", "docs/setup.md")

_WRITER: Final = "docs-writer"
_REVIEWER: Final = "docs-reviewer"
_STATISTICS: Final = "statistics-plan-writer"
_BOTH_SESSIONS: Final = [_WRITER, _WRITER, _REVIEWER, _WRITER, _REVIEWER, _STATISTICS]


def _assert_ended_well(run: DocsDriveRun) -> None:
    assert run.committed(LEDGER, "HEAD~1") == ledger(dd="x", ds=" ")
    assert run.committed(LEDGER) == ledger(dd="x", ds="x")
    assert run.uncommitted_docs() == []
    assert run.questions() == []


def _assert_both_written_once(run: DocsDriveRun) -> None:
    assert run.landed() == _BOTH_COMMITS
    surveyed = run.commit_of(G_SUBJECT)
    assert run.committed(LIST) == target_list(surveyed, ("x", GUIDE), ("x", SETUP))
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    assert run.committed("docs/setup.md") == _SETUP_TEXT
    _assert_ended_well(run)


# --- the good endings ---------------------------------------------------------------------------


def test_a_new_and_an_updated_document_and_the_index_are_each_committed_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[_BOTH, _WRITE_GUIDE, _WRITE_SETUP, _WRITE_INDEX],
        reviewer=[reviews("guide"), reviews("setup")],
        index=True,
    )
    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [
        _WRITER,
        _WRITER,
        _REVIEWER,
        _WRITER,
        _REVIEWER,
        _WRITER,
        _STATISTICS,
    ]
    assert run.calls() == [
        LIST_CALL,
        _GUIDE_CALL,
        _SETUP_CALL,
        document_call("index", "docs/INDEX.md"),
        TICK_CALL,
        STATISTICS_CALL,
    ]
    assert run.landed() == [
        LIST_COMMIT,
        _GUIDE_COMMIT,
        _SETUP_COMMIT,
        _INDEX_COMMIT,
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    surveyed = run.commit_of(G_SUBJECT)
    assert run.committed(LIST, run.commit_of("docs: new Guide")) == target_list(
        surveyed, ("x", GUIDE), (" ", SETUP)
    )
    assert run.committed(LIST) == target_list(surveyed, ("x", GUIDE), ("x", SETUP), ("x", INDEX))
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    assert run.committed("docs/setup.md") == _SETUP_TEXT
    assert run.committed("docs/INDEX.md") == _INDEX_TEXT
    assert "\n- guide · new · docs/guide.md\n- setup · update · docs/setup.md\n" in run.prompts()[5]
    _assert_ended_well(run)
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        HEARTBEAT,
        LIST_COMMITTED,
        *document_lines("guide", "docs/guide.md", "docs: new Guide"),
        *document_lines("setup", "docs/setup.md", "docs: update Setup"),
        *session_lines("index", "index", "docs/INDEX.md"),
        committed_line("index", "docs: update Index"),
        totals_line(3),
        DD_TICKED,
        *STATISTICS_LINES,
    ]


def test_a_docs_tree_with_no_index_gets_no_index_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[_BOTH, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )
    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == _BOTH_SESSIONS
    assert run.calls() == [LIST_CALL, _GUIDE_CALL, _SETUP_CALL, TICK_CALL, STATISTICS_CALL]
    _assert_both_written_once(run)
    assert not (run.worktree / "docs/INDEX.md").exists()


def test_a_failed_review_is_revised_and_the_document_committed_with_both_reviews(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[surveys(GUIDE_TARGET), _WRITE_GUIDE, writes("docs/guide.md", _REVISED)],
        reviewer=[
            reviews("guide", 0, outcome="FAIL", summary="one wrong flag"),
            reviews("guide", 1),
        ],
    )
    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _WRITER, _REVIEWER, _WRITER, _REVIEWER, _STATISTICS]
    assert run.prompts()[3].endswith(f"\nfindings_file: {review_file('guide', 0)}")
    assert run.calls() == [LIST_CALL, _GUIDE_CALL, TICK_CALL, STATISTICS_CALL]
    assert run.landed() == [
        LIST_COMMIT,
        (
            "docs: new Guide",
            ["docs/guide.md", LIST, review_file("guide", 0), review_file("guide", 1)],
        ),
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    assert run.committed("docs/guide.md") == _REVISED
    assert run.committed(LIST) == target_list(run.commit_of(G_SUBJECT), ("x", GUIDE))
    _assert_ended_well(run)
    assert run.lines == [
        *GATES_LINES,
        GATES_RESOLVED,
        HEARTBEAT,
        LIST_COMMITTED,
        *session_lines("write", "guide", "docs/guide.md"),
        *session_lines("review", "guide", "docs/guide.md"),
        *session_lines("revise", "guide", "docs/guide.md"),
        *session_lines("review", "guide", "docs/guide.md", iteration=1),
        committed_line("guide", "docs: new Guide"),
        totals_line(1),
        DD_TICKED,
        *STATISTICS_LINES,
    ]


def test_a_missed_document_joins_the_list_and_is_written_before_the_index(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[
            surveys(GUIDE_TARGET),
            _WRITE_GUIDE,
            writes("docs/usage.md", _USAGE_TEXT),
            _WRITE_INDEX,
        ],
        reviewer=[reviews("guide", missed=["usage"]), reviews("usage")],
        index=True,
    )
    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [
        _WRITER,
        _WRITER,
        _REVIEWER,
        _WRITER,
        _REVIEWER,
        _WRITER,
        _STATISTICS,
    ]
    assert run.landed() == [
        LIST_COMMIT,
        _GUIDE_COMMIT,
        ("docs: update Usage", ["docs/usage.md", LIST, review_file("usage")]),
        _INDEX_COMMIT,
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    usage = (
        "`usage` · update · docs/usage.md\n"
        "  - reason: reported as missed by the review of guide\n"
        "  - hints:\n"
    )
    surveyed = run.commit_of(G_SUBJECT)
    assert run.committed(LIST, run.commit_of("docs: new Guide")) == target_list(
        surveyed, ("x", GUIDE), (" ", usage)
    )
    assert run.committed(LIST) == target_list(surveyed, ("x", GUIDE), ("x", usage), ("x", INDEX))
    assert run.committed("docs/usage.md") == _USAGE_TEXT
    _assert_ended_well(run)


# --- the resumes --------------------------------------------------------------------------------


def test_a_drive_stopped_between_two_documents_writes_only_the_second(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[_BOTH, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )
    run.on_commit("docs-document", 1, "stop")
    assert run.drive() == ("stop", None)
    assert run.landed() == [LIST_COMMIT, _GUIDE_COMMIT]
    assert run.sessions() == [_WRITER, _WRITER, _REVIEWER]
    run.clear_stop()

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == _BOTH_SESSIONS
    assert run.calls() == [LIST_CALL, _GUIDE_CALL, _SETUP_CALL, TICK_CALL, STATISTICS_CALL]
    _assert_both_written_once(run)


_STOPS: Final = [
    pytest.param("write", id="before-the-review"),
    pytest.param("review", id="before-the-commit"),
]


@pytest.mark.parametrize("stopped_in", _STOPS)
def test_a_document_written_before_the_stop_is_not_written_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stopped_in: str
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[
            surveys(SETUP_TARGET),
            writes("docs/setup.md", _SETUP_TEXT, stop=stopped_in == "write"),
        ],
        reviewer=[reviews("setup", stop=stopped_in == "review")],
    )
    assert run.drive() == ("stop", None)
    assert run.landed() == [LIST_COMMIT]
    run.clear_stop()

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _WRITER, _REVIEWER, _STATISTICS]
    assert run.landed() == [LIST_COMMIT, _SETUP_COMMIT, DD_COMMIT, STATISTICS_COMMIT]
    assert run.committed("docs/setup.md") == _SETUP_TEXT
    assert run.committed(LIST) == target_list(run.commit_of(G_SUBJECT), ("x", SETUP))
    _assert_ended_well(run)


@pytest.mark.parametrize(
    "first_review",
    [
        pytest.param(None, id="before-the-review"),
        pytest.param("PASS", id="before-the-commit"),
        pytest.param("FAIL", id="before-the-revision"),
    ],
)
def test_a_document_the_reset_took_back_is_written_again_and_committed_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, first_review: Literal["PASS", "FAIL"] | None
) -> None:
    reviewed = first_review is not None
    first = [] if first_review is None else [reviews("setup", outcome=first_review, stop=True)]
    # The reset leaves the first review's untracked file, so the second one takes the next index.
    last = 1 if reviewed else 0
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[
            surveys(SETUP_TARGET),
            writes("docs/setup.md", _SETUP_TEXT, stop=not reviewed),
            writes("docs/setup.md", _REWRITTEN),
        ],
        reviewer=[*first, reviews("setup", last)],
    )
    assert run.drive() == ("stop", None)
    run.clear_stop()
    run.reset_copy()
    on_disk = (run.worktree / "docs/setup.md").read_text(encoding="utf-8")
    assert on_disk == BASE_DOCUMENTS["docs/setup.md"]

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [
        _WRITER,
        _WRITER,
        *([_REVIEWER] if reviewed else []),
        _WRITER,
        _REVIEWER,
        _STATISTICS,
    ]
    assert "findings_file:" not in run.prompts()[3 if reviewed else 2]
    files = [review_file("setup", n) for n in range(last + 1)]
    assert run.landed() == [
        LIST_COMMIT,
        ("docs: update Setup", ["docs/setup.md", LIST, *files]),
        DD_COMMIT,
        STATISTICS_COMMIT,
    ]
    assert run.committed("docs/setup.md") == _REWRITTEN
    assert run.committed(LIST) == target_list(run.commit_of(G_SUBJECT), ("x", SETUP))
    _assert_ended_well(run)


def test_a_new_document_the_reset_left_on_disk_is_not_written_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[surveys(GUIDE_TARGET), writes("docs/guide.md", _GUIDE_TEXT, stop=True)],
        reviewer=[reviews("guide")],
    )
    assert run.drive() == ("stop", None)
    run.clear_stop()
    run.reset_copy()

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _WRITER, _REVIEWER, _STATISTICS]
    assert run.landed() == [LIST_COMMIT, _GUIDE_COMMIT, DD_COMMIT, STATISTICS_COMMIT]
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    _assert_ended_well(run)


def test_a_commit_that_landed_before_the_drive_was_killed_is_not_repeated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = DocsDriveRun(
        tmp_path,
        monkeypatch,
        writer=[_BOTH, _WRITE_GUIDE, _WRITE_SETUP],
        reviewer=[reviews("guide"), reviews("setup")],
    )
    run.on_commit("docs-document", 1, "kill")
    run.drive_killed()
    assert run.landed() == [LIST_COMMIT, _GUIDE_COMMIT]

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == _BOTH_SESSIONS
    # The call is made again and finds nothing to commit.
    assert run.calls() == [
        LIST_CALL,
        _GUIDE_CALL,
        _GUIDE_CALL,
        _SETUP_CALL,
        TICK_CALL,
        STATISTICS_CALL,
    ]
    _assert_both_written_once(run)
    assert run.lines == [
        GATES_RESOLVED,
        "[docs-drive] D: docs target guide committed: not reported",
        *document_lines("setup", "docs/setup.md", "docs: update Setup"),
        totals_line(2),
        DD_TICKED,
        *STATISTICS_LINES,
    ]


# --- a list an engine session began -------------------------------------------------------------


@pytest.mark.parametrize(
    "tick_committed",
    [
        pytest.param(True, id="its-document-committed"),
        pytest.param(False, id="its-tick-left-uncommitted"),
    ],
)
def test_a_list_an_engine_session_began_is_continued_at_its_second_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tick_committed: bool
) -> None:
    run = DocsDriveRun(tmp_path, monkeypatch, writer=[_WRITE_SETUP], reviewer=[reviews("setup")])
    surveyed = run.commit_id("HEAD")
    run.land({LIST: target_list(surveyed, (" ", GUIDE), (" ", SETUP))}, "plant the list")
    written = {
        "docs/guide.md": _GUIDE_TEXT,
        LIST: target_list(surveyed, ("x", GUIDE), (" ", SETUP)),
    }
    if tick_committed:
        run.land(written, "plant the guide")
    else:
        run.leave(written)

    assert run.drive() == ("handed_off", "done")
    assert run.sessions() == [_WRITER, _REVIEWER, _STATISTICS]
    assert run.prompts()[0].startswith(
        "mode: update\nTarget: action: update, doc_slug: setup, output_path: docs/setup.md\n"
    )
    # The session that wrote the guide left no review file.
    guide = [] if tick_committed else [("docs: new Guide", ["docs/guide.md", LIST])]
    assert run.landed() == [*guide, _SETUP_COMMIT, DD_COMMIT, STATISTICS_COMMIT]
    assert run.committed(LIST) == target_list(surveyed, ("x", GUIDE), ("x", SETUP))
    assert run.committed("docs/guide.md") == _GUIDE_TEXT
    assert run.committed("docs/setup.md") == _SETUP_TEXT
    _assert_ended_well(run)
