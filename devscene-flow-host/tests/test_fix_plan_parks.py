"""The rule this file exists to enforce: `read_fix_plan_pairs` returns the answered pairs, and
`read_open_fix_plan_parks` the open questions, whose question file has a line equal to
`Fix plan: <index>` for the given index, and no other; neither decodes an answer file.

Every file is planted under `tmp_path`; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The numeric order, the origin and a question that is not UTF-8: `records/clarifications.py`'s,
  asserted in `tests/test_clarifications.py`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.clarifications import AnsweredPair, OpenQuestion
from devscene_flow_host.records.fix_plan_parks import (
    read_fix_plan_pairs,
    read_open_fix_plan_parks,
)

_REL = "state/clarifications/feat_x"
_ROUND_1 = "state/user_reviews/feat_x_fix_plan.md"
_ROUND_2 = "state/user_reviews/feat_x_fix_plan_2.md"
_ORIGIN = "user_review_fix_planning fix_plan_writer"
# Not UTF-8, so a reader that decoded an answer would raise.
_UNREADABLE_ANSWER = b"\xff\xfe"


def _question(root: Path, n: int, body: str, origin: str = _ORIGIN) -> None:
    folder = root / _REL
    folder.mkdir(parents=True, exist_ok=True)
    text = f"# Question\n\nRaised by: {origin}\n\n{body}\n\n## Q1\n\nWhich one?\n"
    (folder / f"question_{n}.md").write_bytes(text.encode("utf-8"))


def _answer(root: Path, n: int) -> None:
    (root / _REL / f"answer_{n}.md").write_bytes(_UNREADABLE_ANSWER)


def _pair(n: int) -> AnsweredPair:
    return AnsweredPair(
        index=n,
        question=f"state/clarifications/feat_x/question_{n}.md",
        answer=f"state/clarifications/feat_x/answer_{n}.md",
        raised_by="user_review_fix_planning fix_plan_writer",
    )


def _open(n: int) -> OpenQuestion:
    return OpenQuestion(
        index=n,
        question=f"state/clarifications/feat_x/question_{n}.md",
        raised_by="user_review_fix_planning fix_plan_writer",
    )


def test_no_clarifications_directory_has_no_park(tmp_path: Path) -> None:
    assert read_fix_plan_pairs(tmp_path, "state", "feat_x", _ROUND_1) == ()
    assert read_open_fix_plan_parks(tmp_path, "state", "feat_x", _ROUND_1) == ()


@pytest.mark.parametrize("end", ["", "\r"])
def test_a_pair_naming_the_index_is_returned(tmp_path: Path, end: str) -> None:
    _question(tmp_path, 1, f"Fix plan: {_ROUND_1}{end}")
    _answer(tmp_path, 1)
    assert read_fix_plan_pairs(tmp_path, "state", "feat_x", _ROUND_1) == (_pair(1),)


def test_each_rounds_parks_are_its_own(tmp_path: Path) -> None:
    for n, index in ((1, _ROUND_1), (2, _ROUND_2), (3, _ROUND_1), (4, _ROUND_2)):
        _question(tmp_path, n, f"Fix plan: {index}")
    _answer(tmp_path, 1)
    _answer(tmp_path, 2)
    assert read_fix_plan_pairs(tmp_path, "state", "feat_x", _ROUND_1) == (_pair(1),)
    assert read_fix_plan_pairs(tmp_path, "state", "feat_x", _ROUND_2) == (_pair(2),)
    assert read_open_fix_plan_parks(tmp_path, "state", "feat_x", _ROUND_1) == (_open(3),)
    assert read_open_fix_plan_parks(tmp_path, "state", "feat_x", _ROUND_2) == (_open(4),)


@pytest.mark.parametrize(
    ("origin", "body"),
    [
        (_ORIGIN, "The fix plan has a question."),
        (_ORIGIN, f"The plan is at Fix plan: {_ROUND_1}"),
        (_ORIGIN, f"Fix plan: {_ROUND_1} (round 1)"),
        ("Phase A", "Task 3 is blocked."),
        ("Phase G", "The gates failed five times."),
        ("user_review_setup screen_park", "The review file was judged unsafe."),
    ],
)
def test_a_question_with_no_such_line_is_not_returned(
    tmp_path: Path, origin: str, body: str
) -> None:
    _question(tmp_path, 1, body, origin)
    _question(tmp_path, 2, body, origin)
    _answer(tmp_path, 1)
    assert read_fix_plan_pairs(tmp_path, "state", "feat_x", _ROUND_1) == ()
    assert read_open_fix_plan_parks(tmp_path, "state", "feat_x", _ROUND_1) == ()


def test_an_open_question_is_never_a_pair(tmp_path: Path) -> None:
    _question(tmp_path, 1, f"Fix plan: {_ROUND_1}")
    assert read_fix_plan_pairs(tmp_path, "state", "feat_x", _ROUND_1) == ()
    assert read_open_fix_plan_parks(tmp_path, "state", "feat_x", _ROUND_1) == (_open(1),)
