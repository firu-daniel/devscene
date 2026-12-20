"""The rule this file exists to enforce: `parse_applied_answers` returns the last batch line's round
and every question number of every `- round <k>: question_<a>.md, question_<b>.md` line, round `0`
and no numbers for no text, and raises a `RecordError` naming its source for a line opening `- ` of
any other shape.

Every expected value is a literal written from the task plan's rules, never taken from the output of
the code under test.

Deliberately not covered:
- Reading or writing the record's file, which the module does not do.
"""

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.fix_plan_answers import AppliedAnswers, parse_applied_answers

_SOURCE = "state/plan_revisions/feat_x/fix_plan_1_answers.md"
_TITLE = "# Answers applied to the fix plan\n\n"


def test_no_text_is_no_applied_answer() -> None:
    assert parse_applied_answers(None, source=_SOURCE) == AppliedAnswers(0, frozenset())


def test_a_title_alone_is_no_applied_answer() -> None:
    assert parse_applied_answers(_TITLE, source=_SOURCE) == AppliedAnswers(0, frozenset())


@pytest.mark.parametrize("end", ["\n", "\r\n", ""])
def test_one_batch(end: str) -> None:
    text = _TITLE + "- round 3: question_4.md, question_12.md" + end
    assert parse_applied_answers(text, source=_SOURCE) == AppliedAnswers(3, frozenset({4, 12}))


def test_the_later_batchs_round_wins_and_both_batches_numbers_are_kept() -> None:
    text = _TITLE + "- round 1: question_2.md\n- round 6: question_5.md, question_7.md\n"
    assert parse_applied_answers(text, source=_SOURCE) == AppliedAnswers(6, frozenset({2, 5, 7}))


@pytest.mark.parametrize(
    "line",
    [
        "- question_2.md",
        "- round 1:",
        "- round x: question_2.md",
        "- round 1: question_2.md,question_3.md",
        "- round 1: question_2.md, answer_3.md",
        "- round 1: question_2.md ",
    ],
)
def test_a_malformed_batch_line_is_a_record_error(line: str) -> None:
    text = _TITLE + f"- round 1: question_1.md\n{line}\n"
    with pytest.raises(RecordError) as raised:
        parse_applied_answers(text, source=_SOURCE)
    assert str(raised.value) == (
        "state/plan_revisions/feat_x/fix_plan_1_answers.md: the line is not "
        f"'- round <k>: question_<n>.md, …': '{line}'"
    )
