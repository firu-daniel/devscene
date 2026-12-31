"""The rule this file exists to enforce: `read_round_pairs` returns the answered pairs, top level
and archived together in ascending index, and `read_open_round_parks` the open top-level questions,
whose origin opens with `<flow> ` and whose question file has a line, a trailing CR stripped, equal
to the given round line, and no other; an index in both places is the top-level pair's; neither
decodes an answer file; a question that is not UTF-8 is a `RecordError` naming it.

Every file is planted under `tmp_path`; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- How an origin is read: `records/clarifications.py`'s, asserted in `tests/test_clarifications.py`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.clarifications import AnsweredPair, OpenQuestion
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.round_parks import (
    RUN_GATES_PARK_LINE,
    read_open_round_parks,
    read_round_pairs,
)

_REL = "state/clarifications/feat_x"
_FLOW = "user_review_run_gates"
_ORIGIN = "user_review_run_gates gates (script-driven planning)"
_ROUND_1 = "Run gates: user-review round 1"
# Not UTF-8, so a reader that decoded an answer would raise.
_UNREADABLE_ANSWER = b"\xff\xfe"


def _question(
    root: Path, n: int, body: str = _ROUND_1, *, origin: str = _ORIGIN, folder: str = _REL
) -> None:
    (root / folder).mkdir(parents=True, exist_ok=True)
    text = f"# Question\n\nRaised by: {origin}\n\n{body}\n\n## Q1\n\nWhich one?\n"
    (root / folder / f"question_{n}.md").write_bytes(text.encode("utf-8"))


def _answer(root: Path, n: int, *, folder: str = _REL) -> None:
    (root / folder / f"answer_{n}.md").write_bytes(_UNREADABLE_ANSWER)


def _pair(n: int, folder: str = _REL) -> AnsweredPair:
    return AnsweredPair(
        index=n,
        question=f"{folder}/question_{n}.md",
        answer=f"{folder}/answer_{n}.md",
        raised_by=_ORIGIN,
    )


def _open(n: int) -> OpenQuestion:
    return OpenQuestion(index=n, question=f"{_REL}/question_{n}.md", raised_by=_ORIGIN)


def _pairs(root: Path, number: int = 1) -> tuple[AnsweredPair, ...]:
    return read_round_pairs(
        root, "state", "feat_x", _FLOW, RUN_GATES_PARK_LINE.format(number=number)
    )


def _parks(root: Path, number: int = 1) -> tuple[OpenQuestion, ...]:
    return read_open_round_parks(
        root, "state", "feat_x", _FLOW, RUN_GATES_PARK_LINE.format(number=number)
    )


def test_the_run_gates_line_is_the_plans() -> None:
    assert RUN_GATES_PARK_LINE.format(number=3) == "Run gates: user-review round 3"


def test_no_clarifications_directory_has_no_park(tmp_path: Path) -> None:
    assert _pairs(tmp_path) == ()
    assert _parks(tmp_path) == ()


@pytest.mark.parametrize("end", ["", "\r"])
def test_the_rounds_own_questions_are_returned(tmp_path: Path, end: str) -> None:
    _question(tmp_path, 1, _ROUND_1 + end)
    _answer(tmp_path, 1)
    _question(tmp_path, 2, _ROUND_1 + end)
    assert _pairs(tmp_path) == (_pair(1),)
    assert _parks(tmp_path) == (_open(2),)


def test_each_rounds_questions_are_its_own(tmp_path: Path) -> None:
    for n, number in ((1, 1), (2, 11), (3, 1), (4, 11)):
        _question(tmp_path, n, f"Run gates: user-review round {number}")
    _answer(tmp_path, 1)
    _answer(tmp_path, 2)
    assert _pairs(tmp_path, 1) == (_pair(1),)
    assert _pairs(tmp_path, 11) == (_pair(2),)
    assert _pairs(tmp_path, 2) == ()
    assert _parks(tmp_path, 1) == (_open(3),)
    assert _parks(tmp_path, 11) == (_open(4),)
    assert _parks(tmp_path, 2) == ()


@pytest.mark.parametrize(
    ("origin", "body"),
    [
        ("user_review_fixes implement (script-driven planning)", _ROUND_1),
        ("user_review_run_gates_2 gates (script-driven planning)", _ROUND_1),
        ("user_review_run_gates", _ROUND_1),
        ("task_run_gates 1", _ROUND_1),
        ("implementer (Phase B)", _ROUND_1),
        (_ORIGIN, "UI-test plan update: user-review round 1"),
        (_ORIGIN, "The Run gates have a question."),
        (_ORIGIN, f"See {_ROUND_1}"),
        (_ORIGIN, f"{_ROUND_1} (again)"),
    ],
)
def test_another_question_is_left_out(tmp_path: Path, origin: str, body: str) -> None:
    for n in (1, 2):
        _question(tmp_path, n, body, origin=origin)
    _answer(tmp_path, 1)
    assert _pairs(tmp_path) == ()
    assert _parks(tmp_path) == ()


def test_a_question_with_no_origin_is_left_out(tmp_path: Path) -> None:
    folder = tmp_path / _REL
    folder.mkdir(parents=True)
    for n in (1, 2):
        (folder / f"question_{n}.md").write_text(f"# Question\n\n{_ROUND_1}\n", encoding="utf-8")
    _answer(tmp_path, 1)
    assert _pairs(tmp_path) == ()
    assert _parks(tmp_path) == ()


def test_archived_pairs_are_returned_with_the_top_level_ones_in_numeric_order(
    tmp_path: Path,
) -> None:
    archive = f"{_REL}/answered"
    for n, folder in ((10, archive), (9, _REL), (2, archive)):
        _question(tmp_path, n, folder=folder)
        _answer(tmp_path, n, folder=folder)
    assert _pairs(tmp_path) == (_pair(2, archive), _pair(9), _pair(10, archive))
    assert _parks(tmp_path) == ()


def test_an_index_in_both_places_is_the_top_level_pairs(tmp_path: Path) -> None:
    archive = f"{_REL}/answered"
    for n, top_level_body in ((1, _ROUND_1), (2, "Another question.")):
        _question(tmp_path, n, folder=archive)
        _answer(tmp_path, n, folder=archive)
        _question(tmp_path, n, top_level_body)
        _answer(tmp_path, n)
    assert _pairs(tmp_path) == (_pair(1),)


def test_an_archived_question_with_no_answer_is_not_open(tmp_path: Path) -> None:
    _question(tmp_path, 1, folder=f"{_REL}/answered")
    assert _pairs(tmp_path) == ()
    assert _parks(tmp_path) == ()


def test_a_question_that_is_not_utf8_is_a_record_error(tmp_path: Path) -> None:
    folder = tmp_path / _REL
    folder.mkdir(parents=True)
    (folder / "question_1.md").write_bytes(
        b"# Question\n\nRaised by: user_review_run_gates gates\n\n\xff\xfe\n"
    )
    message = f"{tmp_path}/state/clarifications/feat_x/question_1.md: not UTF-8 text"
    with pytest.raises(RecordError) as raised:
        _parks(tmp_path)
    assert str(raised.value) == message
    _answer(tmp_path, 1)
    with pytest.raises(RecordError) as raised:
        _pairs(tmp_path)
    assert str(raised.value) == message
