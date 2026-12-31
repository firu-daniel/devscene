"""The rule this file exists to enforce: `fix_item_row(number)` is row `UR-A` over round `number`'s
fix plan — the index and its folder carry the round's suffix, the findings folder never does, and
the park label carries the round's number — and `names_fix` holds for a park label of any round
alone.

Every expected value is a literal written from `unit_loop_core.md`'s `UR-A` cells and the task
plan, never taken from the code under test.

Deliberately not covered:
- A round number below 1 beyond its `ValueError`, whose text is `tests/test_review_rounds.py`'s.
"""

import pytest

from devscene_flow_host.host.entry_loop import LoopRow, loop_path, park_unit, unit_label
from devscene_flow_host.host.fix_item_row import FIX_ITEMS_FLOW, fix_item_row, names_fix
from devscene_flow_host.records.readiness import ReadinessEntry

# Finding 3 at position 1: a label keyed by the position would read 1.
_ENTRY = ReadinessEntry(
    word="Finding", id="3", open=True, title="Fix it", layers=("cli",), position=1
)


def _rendered(template: str | None) -> str:
    assert template is not None
    return loop_path(template, state_dir="state", branch="feat_x", k="3", n="1")


def test_the_flow_is_the_fix_graphs() -> None:
    assert FIX_ITEMS_FLOW == "user_review_fixes"


def test_the_row_of_round_1() -> None:
    assert fix_item_row(1) == LoopRow(
        row="A",
        index="{state_dir}/user_reviews/{branch}_fix_plan.md",
        detail_file="{state_dir}/user_reviews/{branch}_fix_plan/finding_{k}.md",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=(
            "{state_dir}/user_review_fix_plan_point_reviews/{branch}_fix_plan/item_{k}/"
        ),
        review_first_line="Review the in-progress task.",
        unit_label="Item {k}",
        ledger_entry="R3",
        park_label="Finding {k} of user-review round 1",
        severity_prefix=True,
        park_note="fix_item_note.md",
    )


@pytest.mark.parametrize(
    ("number", "index", "detail_file"),
    [
        (
            1,
            "state/user_reviews/feat_x_fix_plan.md",
            "state/user_reviews/feat_x_fix_plan/finding_3.md",
        ),
        (
            2,
            "state/user_reviews/feat_x_fix_plan_2.md",
            "state/user_reviews/feat_x_fix_plan_2/finding_3.md",
        ),
    ],
)
def test_the_rendered_paths_of_a_round(number: int, index: str, detail_file: str) -> None:
    row = fix_item_row(number)
    assert _rendered(row.index) == index
    assert _rendered(row.detail_file) == detail_file
    assert _rendered(row.findings_folder) == (
        "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_3/"
    )


def test_a_fix_is_named_by_its_number_and_in_a_park_by_its_round_too() -> None:
    assert unit_label(fix_item_row(2), _ENTRY) == "Item 3"
    assert park_unit(fix_item_row(1), _ENTRY) == "Finding 3 of user-review round 1"
    assert park_unit(fix_item_row(2), _ENTRY) == "Finding 3 of user-review round 2"


def test_a_round_below_1_is_refused() -> None:
    with pytest.raises(ValueError):
        fix_item_row(0)


@pytest.mark.parametrize(
    ("unit", "expected"),
    [
        ("Finding 3 of user-review round 1", True),
        ("Finding 12 of user-review round 10", True),
        ("Finding 3 of gate round 1", False),
        ("Item 3", False),
        ("no open entry of `state/user_reviews/feat_x_fix_plan.md`", False),
    ],
)
def test_names_fix_holds_for_a_park_label_alone(unit: str, expected: bool) -> None:
    assert names_fix(unit) is expected
