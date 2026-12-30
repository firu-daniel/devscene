"""The rule this file exists to enforce: every text the session left in its notes file reaches the
reader's caller, as notes in file order. A line that is not a field joins the field before it, a
missing field reads `not given`, text before the first `## ` line is a note of its own, an absent
file has no notes, and text that is not UTF-8 is a `RecordError`. A round's notes are read from the
file named for that round, and from no other.

Every file is planted under `tmp_path`; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped.
- What becomes of a note: `tests/test_observations_step.py`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.session_notes import (
    SessionNote,
    read_session_notes,
    session_notes_path,
)

_REL = "state/scratch/session_observations/feat_x.md"
_FULL = (
    "## The port was taken\n"
    "- **category:** tooling-gap\n"
    "- **evidence:** test 2 did not start\n"
    "- **cost this run:** one retry\n"
)
_FULL_NOTE = SessionNote(
    "tooling-gap", "The port was taken", "test 2 did not start", "one retry", None
)


def _read(tmp_path: Path, data: bytes) -> tuple[SessionNote, ...]:
    path = tmp_path / _REL
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    return read_session_notes(tmp_path, "state", "feat_x")


def test_the_task_run_and_each_round_have_a_file_of_their_own(tmp_path: Path) -> None:
    folder = tmp_path / "state/scratch/session_observations"
    task_run = session_notes_path(tmp_path, "state", "feat_x")
    first = session_notes_path(tmp_path, "state", "feat_x", 1)
    assert task_run == folder / "feat_x.md"
    assert first == folder / "feat_x/user_review_1.md"
    assert session_notes_path(tmp_path, "state", "feat_x", 2) == folder / "feat_x/user_review_2.md"
    first.parent.mkdir(parents=True)
    first.write_text("## of round 1\n", encoding="utf-8")
    assert read_session_notes(tmp_path, "state", "feat_x") == ()
    task_run.write_text("## of the task run\n", encoding="utf-8")
    assert read_session_notes(tmp_path, "state", "feat_x", 2) == ()
    assert read_session_notes(tmp_path, "state", "feat_x", 1) == (
        SessionNote("not given", "of round 1", "not given", "not given", None),
    )


def test_an_absent_file_has_no_notes(tmp_path: Path) -> None:
    assert read_session_notes(tmp_path, "state", "feat_x") == ()


@pytest.mark.parametrize("data", [b"", b"\n \n\t\r\n"])
def test_an_empty_file_has_no_notes(tmp_path: Path, data: bytes) -> None:
    assert _read(tmp_path, data) == ()


def test_full_notes_come_in_file_order(tmp_path: Path) -> None:
    second = (
        "\n## A second\n- **category:** convention\n- **evidence:** e\n- **cost this run:** c\n"
    )
    assert _read(tmp_path, (_FULL + second).encode()) == (
        _FULL_NOTE,
        SessionNote("convention", "A second", "e", "c", None),
    )


def test_a_hypothesis_is_read(tmp_path: Path) -> None:
    text = _FULL + "- **hypothesis:** an old server still ran\n"
    assert _read(tmp_path, text.encode()) == (
        SessionNote(
            "tooling-gap",
            "The port was taken",
            "test 2 did not start",
            "one retry",
            "an old server still ran",
        ),
    )


def test_a_missing_or_empty_field_reads_not_given(tmp_path: Path) -> None:
    assert _read(tmp_path, b"## p\n- **evidence:** e\n- **cost this run:**\n") == (
        SessionNote("not given", "p", "e", "not given", None),
    )


@pytest.mark.parametrize("heading", ["## ", "##"])
def test_a_note_with_no_problem_keeps_its_fields(tmp_path: Path, heading: str) -> None:
    text = f"{heading}\n- **category:** convention\n- **evidence:** e\n- **cost this run:** c\n"
    assert _read(tmp_path, text.encode()) == (
        SessionNote("convention", "not given", "e", "c", None),
    )


def test_a_value_over_two_lines_is_one_line(tmp_path: Path) -> None:
    text = (
        "## p\r\n- **category:** convention\r\n- **evidence:** first\r\n"
        "  - second: `x`\r\n\r\n- **cost this run:** c\r\nmore\r\n"
    )
    assert _read(tmp_path, text.encode()) == (
        SessionNote("convention", "p", "first - second: `x`", "c more", None),
    )


def test_a_line_before_the_first_field_and_a_repeated_field_are_kept(tmp_path: Path) -> None:
    text = "## p\nloose\n- **category:** convention\n- **evidence:** one\n- **evidence:** two\n"
    assert _read(tmp_path, text.encode()) == (
        SessionNote("convention", "p", "loose one two", "not given", None),
    )


def test_an_unknown_category_is_returned_as_read(tmp_path: Path) -> None:
    text = "## p\n- **category:** idea\n- **evidence:** e\n- **cost this run:** c\n"
    assert _read(tmp_path, text.encode()) == (SessionNote("idea", "p", "e", "c", None),)


def test_text_before_the_first_heading_is_a_note_of_its_own(tmp_path: Path) -> None:
    text = "# Notes\n\n- **category:** convention\nthe page was slow\n\n" + _FULL
    assert _read(tmp_path, text.encode()) == (
        SessionNote(
            "not given",
            "The session's notes of the interactive tests",
            "# Notes - **category:** convention the page was slow",
            "not given",
            None,
        ),
        _FULL_NOTE,
    )


def test_bytes_that_are_not_utf_8_are_a_record_error(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as raised:
        _read(tmp_path, b"## p\n- **evidence:** \xff\n")
    assert str(raised.value) == f"{tmp_path / _REL}: not UTF-8 text"
