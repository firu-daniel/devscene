"""The rule this file exists to enforce: `LayerReviews.spent` is `None` until a layer of the open
unit has `cap` failed uncommitted reviews numbered above its answered one, then a line naming the
unit, the layer and the latest failed file; `latest` is the layer's latest failed uncommitted
review, answered or not; `last_failed` is what the last spent answer or `record` call named.

Every repository is planted under `tmp_path`; every expected value is a literal written from the
task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Which files are failed reviews of a layer, beyond one case each: `test_item_reviews.py`'s.
"""

import os
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.layer_reviews import FailedReview, LayerReviews
from devscene_flow_host.records.readiness import ReadinessEntry
from round_fixtures import commit, git, init_repo, plant_review

_ROW: Final = LoopRow(
    row="A",
    index="{state_dir}/plans/{branch}.md",
    detail_file="{state_dir}/plans/{branch}/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder="{state_dir}/reviews/{branch}_fix_plan/item_{k}/",
    review_first_line="Review the in-progress task.",
    unit_label="Item {k}",
    park_label="Finding {k} of user-review round 2",
)
_ENTRY: Final = ReadinessEntry(
    word="Finding", id="3", open=True, title="a", layers=("cli", "general"), position=1
)
_UNIT: Final = "Finding 3 of user-review round 2"
_FOLDER: Final = "state/reviews/feat_x_fix_plan/item_3"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    git(root, "commit", "-q", "--allow-empty", "-m", "one")
    return root


def _fail(root: Path, n: int, layer: str = "cli") -> Path:
    body = f"# {layer} review — Finding 3 — iteration {n}\n\n## Must Fix\n\n1. **f**\n"
    return plant_review(root / _FOLDER, n, body)


def _unanswered(_unit: str, _layer: str) -> int:
    return -1


def _reviews(
    root: Path, *, cap: int = 5, answered_after: Callable[[str, str], int] = _unanswered
) -> LayerReviews:
    return LayerReviews(
        _ROW,
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        cap=cap,
        answered_after=answered_after,
    )


def test_four_failures_leave_room_and_the_fifth_spends_the_limit(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    reviews = _reviews(root)
    for n in range(4):
        _fail(root, n)
    assert reviews.spent(_ENTRY, 0) is None
    assert reviews.last_failed is None
    _fail(root, 4)
    assert reviews.spent(_ENTRY, 0) == (
        "Finding 3 of user-review round 2: 5 failed reviews of layer cli, "
        "the latest state/reviews/feat_x_fix_plan/item_3/review_4.md"
    )
    assert reviews.last_failed == FailedReview(_UNIT, "cli", f"{_FOLDER}/review_4.md")


def test_the_cap_is_the_one_given(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _fail(root, 0)
    assert _reviews(root, cap=2).spent(_ENTRY, 0) is None
    assert _reviews(root, cap=1).spent(_ENTRY, 0) is not None


def test_an_earlier_rounds_committed_files_do_not_count(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    commit(root, [_fail(root, n) for n in range(5)], "two")
    reviews = _reviews(root)
    assert reviews.spent(_ENTRY, 0) is None
    assert reviews.latest(_ENTRY, "cli") is None
    _fail(root, 5)
    assert reviews.spent(_ENTRY, 0) is None
    assert reviews.latest(_ENTRY, "cli") == f"{_FOLDER}/review_5.md"


def test_each_layer_has_its_own_count(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _fail(root, 0)
    _fail(root, 1)
    _fail(root, 2, "general")
    reviews = _reviews(root, cap=2)
    assert reviews.spent(_ENTRY, 1) is None
    assert reviews.spent(_ENTRY, 0) == (
        "Finding 3 of user-review round 2: 2 failed reviews of layer cli, "
        "the latest state/reviews/feat_x_fix_plan/item_3/review_1.md"
    )
    assert reviews.latest(_ENTRY, "general") == f"{_FOLDER}/review_2.md"


def test_a_failed_file_with_no_usable_title_counts_for_both_layers(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    plant_review(root / _FOLDER, 0, "## Must Fix\n\n1. **f**\n")
    reviews = _reviews(root, cap=1)
    assert reviews.spent(_ENTRY, 0) is not None
    assert reviews.spent(_ENTRY, 1) is not None


def test_an_answer_starts_its_own_layers_count_again(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    for n in range(2):
        _fail(root, n)
    for n in (2, 3):
        _fail(root, n, "general")
    answered = {(_UNIT, "cli"): 1}
    reviews = _reviews(
        root, cap=2, answered_after=lambda unit, layer: answered.get((unit, layer), -1)
    )
    assert reviews.spent(_ENTRY, 0) is None
    assert reviews.latest(_ENTRY, "cli") == f"{_FOLDER}/review_1.md"
    assert reviews.spent(_ENTRY, 1) is not None
    _fail(root, 4)
    assert reviews.spent(_ENTRY, 0) is None
    _fail(root, 5)
    assert reviews.spent(_ENTRY, 0) == (
        "Finding 3 of user-review round 2: 2 failed reviews of layer cli, "
        "the latest state/reviews/feat_x_fix_plan/item_3/review_5.md"
    )


def test_last_failed_is_what_the_last_record_or_spent_call_named(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _fail(root, 0)
    reviews = _reviews(root, cap=1)
    reviews.record(_ENTRY, "general", "state/elsewhere/review_7.md")
    recorded = FailedReview(_UNIT, "general", "state/elsewhere/review_7.md")
    assert reviews.last_failed == recorded
    assert reviews.spent(_ENTRY, 1) is None
    assert reviews.last_failed == recorded
    assert reviews.spent(_ENTRY, 0) is not None
    assert reviews.last_failed == FailedReview(_UNIT, "cli", f"{_FOLDER}/review_0.md")
    reviews.record(_ENTRY, "general", "state/elsewhere/review_7.md")
    assert reviews.last_failed == recorded


def test_a_row_with_no_findings_folder_is_a_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="^row A has no findings folder$"):
        LayerReviews(
            replace(_ROW, findings_folder=None),
            repo_root=tmp_path,
            state_dir="state",
            branch="feat_x",
            cap=1,
            answered_after=_unanswered,
        )
