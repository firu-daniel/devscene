"""The rule this file exists to enforce: an answered park reaches, and is consumed by, only the unit
or review it rules on.
- `ReviewAnswers` consumes a review park's pairs only once a review commit of its own label lands
  after their delivery. `review_committed` before `deliver` consumes nothing; after it, the right
  label consumes every pair in the order given, once; another label consumes nothing. `deliver`
  returns the same tuple on every call.
- A `ReviewAnswers` restored from another's `state()` through JSON consumes, at the review's
  commit, the pairs that state names and no other; any other state is a `ValueError` naming the
  wrong part.
- `UnitAnswers` keeps an escalation raised at a function node only with `function_parks=True`, and
  a failed call's park never. `kept(units=…)` is only the named units' indexes. Two pairs whose
  units differ only in their gate round each render for, and are consumed by, their own name.
- `park_unit` is the row's `park_label` rendered, or `unit_label`'s text on a row without one.

Every expected value is a literal written from the task plan's rules, never taken from the output
of the code under test.

Deliberately not covered:
- The rest of `UnitAnswers` — escalations raised at `generate`, the end-marker rendering — and
  `escalation_unit`: exercised through `tests/test_loop_prompts.py` and
  `tests/test_loop_exits.py`.
"""

import json
from pathlib import Path

import pytest
from graphscene import Failed, FunctionNode

from devscene_flow_host.host.call_failures import function_failure_park
from devscene_flow_host.host.entry_loop import LoopRow, park_unit
from devscene_flow_host.host.loop_answers import ReviewAnswers, UnitAnswers
from devscene_flow_host.records.clarifications import read_answered_pairs
from devscene_flow_host.records.readiness import ReadinessEntry
from devscene_flow_host.records.review_park import ReviewParkPair
from entry_loop_graph import entry_loop_graph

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


def test_the_answers_state_is_the_delivered_indices_ascending() -> None:
    answers = ReviewAnswers([_pair(5), _pair(3)], _LABEL)
    assert answers.state() == []
    answers.deliver()
    assert answers.state() == [3, 5]


def _delivered_state(*indices: int) -> object:
    answers = ReviewAnswers([_pair(index) for index in indices], _LABEL)
    answers.deliver()
    return json.loads(json.dumps(answers.state()))


def test_a_restored_delivered_pair_is_consumed_at_the_reviews_commit() -> None:
    answers = ReviewAnswers.restored([_pair(3)], _LABEL, _delivered_state(3))
    answers.review_committed("architecture-review")
    assert answers.consumed() == ()
    answers.review_committed(_LABEL)
    assert answers.consumed() == (3,)


def test_a_pair_answered_in_between_is_consumed_only_after_its_own_delivery() -> None:
    answers = ReviewAnswers.restored([_pair(3), _pair(5)], _LABEL, _delivered_state(3))
    assert answers.state() == [3]
    answers.review_committed(_LABEL)
    assert answers.consumed() == (3,)
    assert answers.deliver() == (_pair(3), _pair(5))
    answers.review_committed(_LABEL)
    assert answers.consumed() == (3, 5)


def test_a_delivered_pair_no_longer_pending_is_dropped() -> None:
    answers = ReviewAnswers.restored([_pair(5)], _LABEL, _delivered_state(3, 5))
    assert answers.state() == [5]
    answers.review_committed(_LABEL)
    assert answers.consumed() == (5,)


@pytest.mark.parametrize(
    ("state", "message"),
    [
        (None, "the review answers' delivered pairs are not a list"),
        ({"3": True}, "the review answers' delivered pairs are not a list"),
        (["3"], "the review answers' delivered pairs carry a value that is no index"),
        ([True], "the review answers' delivered pairs carry a value that is no index"),
        ([-1], "the review answers' delivered pairs carry a value that is no index"),
        ([5, 3], "the review answers' delivered pairs are not ascending"),
        ([3, 3], "the review answers' delivered pairs are not ascending"),
    ],
)
def test_an_answers_state_of_another_shape_is_a_value_error(state: object, message: str) -> None:
    with pytest.raises(ValueError) as caught:
        ReviewAnswers.restored([_pair(3)], _LABEL, state)
    assert str(caught.value) == message


# --- UnitAnswers -------------------------------------------------------------------------------

_GRAPH = entry_loop_graph(review=False, already_passing_closes=True)
_ROUND_1 = "Finding 1 of gate round 1"
_ROUND_2 = "Finding 1 of gate round 2"


def _plant(root: Path, index: int, node: str, body: str) -> None:
    directory = root / "state" / "clarifications" / "feat_x"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"question_{index}.md").write_text(
        f"Raised by: entry_loop {node} (script-driven planning)\n\n{body}", encoding="utf-8"
    )
    (directory / f"answer_{index}.md").write_text(f"Ruling {index}.\n", encoding="utf-8")


def _escalation(node: str, unit: str) -> str:
    return f"The G loop escalated at `{node}`, reason `no_work`, on {unit}.\n"


def _answers(root: Path, *, function_parks: bool) -> UnitAnswers:
    pairs = read_answered_pairs(root, "state", "feat_x")
    return UnitAnswers(pairs, _GRAPH, "G", repo_root=root, function_parks=function_parks)


def test_an_escalation_at_a_function_node_is_not_kept_by_default(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "commit", _escalation("commit", _ROUND_1))
    pairs = read_answered_pairs(tmp_path, "state", "feat_x")
    answers = UnitAnswers(pairs, _GRAPH, "G", repo_root=tmp_path)
    assert answers.kept() == ()
    assert answers.notes_for(_ROUND_1) == ""


def test_function_parks_keeps_an_escalation_at_a_function_node(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "commit", _escalation("commit", _ROUND_1))
    _plant(tmp_path, 2, "implement", _escalation("implement", _ROUND_1))
    assert _answers(tmp_path, function_parks=True).kept() == (1, 2)


def test_a_failed_calls_park_is_kept_by_neither_setting(tmp_path: Path) -> None:
    node = _GRAPH.nodes["commit"]
    assert isinstance(node, FunctionNode)
    park = function_failure_park(node, Failed("agent", "the wrapper exited 1"))
    _plant(tmp_path, 1, "commit", park.body)
    assert [pair.index for pair in read_answered_pairs(tmp_path, "state", "feat_x")] == [1]
    assert _answers(tmp_path, function_parks=False).kept() == ()
    assert _answers(tmp_path, function_parks=True).kept() == ()


def test_kept_with_units_returns_only_the_named_units(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "commit", _escalation("commit", _ROUND_1))
    _plant(tmp_path, 2, "commit", _escalation("commit", _ROUND_2))
    _plant(tmp_path, 3, "implement", _escalation("implement", _ROUND_2))
    answers = _answers(tmp_path, function_parks=True)
    assert answers.kept() == (1, 2, 3)
    assert answers.kept(units={_ROUND_2}) == (2, 3)
    assert answers.kept(units=frozenset()) == ()


def test_the_same_finding_of_two_rounds_is_answered_and_consumed_apart(tmp_path: Path) -> None:
    _plant(tmp_path, 1, "commit", _escalation("commit", _ROUND_1))
    _plant(tmp_path, 2, "commit", _escalation("commit", _ROUND_2))
    answers = _answers(tmp_path, function_parks=True)

    first = answers.notes_for(_ROUND_1)
    second = answers.notes_for(_ROUND_2)

    assert first.startswith(
        "context_notes: answered escalation of Finding 1 of gate round 1 — "
        "state/clarifications/feat_x/question_1.md, state/clarifications/feat_x/answer_1.md\n"
    )
    assert "Ruling 1." in first
    assert "Ruling 2." not in first
    assert second.startswith(
        "context_notes: answered escalation of Finding 1 of gate round 2 — "
        "state/clarifications/feat_x/question_2.md, state/clarifications/feat_x/answer_2.md\n"
    )
    assert "Ruling 2." in second
    assert "Ruling 1." not in second

    answers.unit_committed(_ROUND_2)
    assert answers.consumed() == (2,)


# --- park_unit ---------------------------------------------------------------------------------

_ENTRY = ReadinessEntry(
    word="Finding", id="7", open=True, title="Fix it", layers=("cli",), position=2
)


def _row(park_label: str = "") -> LoopRow:
    return LoopRow(
        row="G",
        index="{state_dir}/plan.md",
        detail_file="{state_dir}/plan/finding_{k}.md",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=None,
        review_first_line="Review the in-progress review item.",
        unit_label="Item {n}",
        park_label=park_label,
    )


def test_park_unit_is_the_unit_label_on_a_row_without_a_park_label() -> None:
    assert park_unit(_row(), _ENTRY) == "Item 2"


def test_park_unit_renders_the_park_label() -> None:
    row = _row("Finding {k} of gate round 3, item {n}")
    assert park_unit(row, _ENTRY) == "Finding 7 of gate round 3, item 2"
