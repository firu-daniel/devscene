"""The rule this file exists to enforce: `ReviewAnswers` consumes a review park's pairs only once a
review commit of its own label lands after their delivery. `review_committed` before `deliver`
consumes nothing; after it, the right label consumes every pair in the order given, once; another
label consumes nothing. `deliver` returns the same tuple on every call, and `kept` is every pair's
index, ascending, whatever the input order.

Every expected value is a literal written from the task plan's rules, never taken from the output
of the code under test.

Deliberately not covered:
- `UnitAnswers` and `escalation_unit`: exercised through `tests/test_loop_prompts.py` and
  `tests/test_loop_exits.py`.
"""

from devscene_flow_host.host.loop_answers import ReviewAnswers
from devscene_flow_host.records.review_park import ReviewParkPair

_LABEL = "parity-review"
_REL = "harness-runs/clarifications/feat_x"


def _pair(index: int) -> ReviewParkPair:
    return ReviewParkPair(
        index=index,
        question=f"{_REL}/question_{index}.md",
        answer=f"{_REL}/answer_{index}.md",
    )


def test_a_commit_before_delivery_consumes_nothing() -> None:
    answers = ReviewAnswers([_pair(3), _pair(5)], _LABEL)
    answers.review_committed(_LABEL)
    assert answers.consumed() == ()


def test_delivery_then_a_commit_of_the_label_consumes_every_pair_in_order() -> None:
    answers = ReviewAnswers([_pair(5), _pair(3)], _LABEL)
    answers.deliver()
    answers.review_committed(_LABEL)
    assert answers.consumed() == (5, 3)


def test_a_commit_of_another_label_consumes_nothing() -> None:
    answers = ReviewAnswers([_pair(3)], _LABEL)
    answers.deliver()
    answers.review_committed("architecture-review")
    assert answers.consumed() == ()


def test_a_second_commit_adds_nothing() -> None:
    answers = ReviewAnswers([_pair(3), _pair(5)], _LABEL)
    answers.deliver()
    answers.review_committed(_LABEL)
    answers.review_committed(_LABEL)
    assert answers.consumed() == (3, 5)


def test_deliver_returns_the_same_tuple_twice() -> None:
    answers = ReviewAnswers([_pair(3), _pair(5)], _LABEL)
    first = answers.deliver()
    assert first == (_pair(3), _pair(5))
    assert answers.deliver() == first


def test_kept_is_ascending_whatever_the_input_order() -> None:
    answers = ReviewAnswers([_pair(7), _pair(2), _pair(5)], _LABEL)
    assert answers.kept() == (2, 5, 7)
