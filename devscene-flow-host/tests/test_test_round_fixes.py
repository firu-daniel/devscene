"""The rule this file exists to enforce: `test_round_fix_row(number)` is row `E.3` over round
`number`'s merged list — the list's folder carries the round's suffix, a finding's file is the one
the list points at, and the park label carries the round's number — and `names_test_round_fix`
holds for a park label of its own round alone.

Every expected value is a literal written from `unit_loop_core.md`'s `E.3` cells and the task plan,
never taken from the code under test.

Deliberately not covered:
- A round number below 1 beyond its `ValueError`, whose text is `tests/test_review_rounds.py`'s.
"""

import pytest

# The module, not its names: pytest would collect an imported `test_round_fix_row` as a test.
from devscene_flow_host.host import test_round_fixes
from devscene_flow_host.host.entry_loop import LoopRow, loop_path, park_unit, unit_label
from devscene_flow_host.records.readiness import ReadinessEntry

# Finding 3 at position 1: a label keyed by the wrong one of the two reads the other number.
_ENTRY = ReadinessEntry(
    word="Finding", id="3", open=True, title="Fix it", layers=("cli",), position=1
)


def test_the_flow_is_the_fix_graphs() -> None:
    assert test_round_fixes.TEST_ROUND_FIXES_FLOW == "task_interactive_test_fixes"


@pytest.mark.parametrize(
    ("number", "index", "park_label"),
    [
        (
            1,
            "{state_dir}/qa_reviews/{branch}_qa_review/qa_review_0.md",
            "Finding {k} of round 1 of the interactive tests",
        ),
        (
            2,
            "{state_dir}/qa_reviews/{branch}_qa_review_2/qa_review_0.md",
            "Finding {k} of round 2 of the interactive tests",
        ),
    ],
)
def test_the_row_of_a_round(number: int, index: str, park_label: str) -> None:
    assert test_round_fixes.test_round_fix_row(number) == LoopRow(
        row="E",
        index=index,
        detail_file="",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=None,
        review_first_line="Review the in-progress review item.",
        unit_label="Finding {n}",
        implementer_extras="",
        ledger_entry=None,
        generator=None,
        park_label=park_label,
        severity_prefix=False,
        park_note="",
        detail_in_index=True,
    )


@pytest.mark.parametrize(
    ("number", "index"),
    [
        (1, "s/qa_reviews/b_qa_review/qa_review_0.md"),
        (2, "s/qa_reviews/b_qa_review_2/qa_review_0.md"),
    ],
)
def test_the_rendered_index_of_a_round(number: int, index: str) -> None:
    row = test_round_fixes.test_round_fix_row(number)
    assert loop_path(row.index, state_dir="s", branch="b") == index


def test_a_fix_is_named_by_its_position_and_in_a_park_by_its_number_and_round() -> None:
    first, second = (test_round_fixes.test_round_fix_row(number) for number in (1, 2))
    assert unit_label(second, _ENTRY) == "Finding 1"
    assert park_unit(first, _ENTRY) == "Finding 3 of round 1 of the interactive tests"
    assert park_unit(second, _ENTRY) == "Finding 3 of round 2 of the interactive tests"


def test_a_round_below_1_is_refused() -> None:
    with pytest.raises(ValueError):
        test_round_fixes.test_round_fix_row(0)


@pytest.mark.parametrize(
    ("number", "unit", "expected"),
    [
        (1, "Finding 3 of round 1 of the interactive tests", True),
        (2, "Finding 12 of round 2 of the interactive tests", True),
        (2, "Finding A1.2 of round 2 of the interactive tests", True),
        (2, "Finding 3 of round 1 of the interactive tests", False),
        (1, "Finding 3 of round 12 of the interactive tests", False),
        (2, "Finding 3 of round 12 of the interactive tests", False),
        (1, "Finding  of round 1 of the interactive tests", False),
        (1, "Finding 3-4 of round 1 of the interactive tests", False),
        (1, "Finding 3 of round 1 of the interactive tests again", False),
        (1, "The Finding 3 of round 1 of the interactive tests", False),
        (1, "Finding 3 of gate round 1", False),
        (1, "Finding 3 of user-review round 1", False),
        (1, "Finding 3", False),
        (1, "no open entry of `s/qa_reviews/b_qa_review/qa_review_0.md`", False),
    ],
)
def test_the_names_of_a_rounds_fixes(number: int, unit: str, expected: bool) -> None:
    assert test_round_fixes.names_test_round_fix(number)(unit) is expected
