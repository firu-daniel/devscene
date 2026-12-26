"""The rule this file exists to enforce: `active_review_round` is the highest round a branch's files
under `<state_dir>/user_reviews/` name — `<branch>_review.md` is round 1, `<branch>_review_<n>.md`
with an all-digit `<n>`, read base 10, is round `n` — and `None` when none names one; a fix plan and
another branch's review are never counted; `review_files` is every review file's repo-relative path,
by round, and lists neither of those, and with `through` none of a later round; `has_review_round`
holds for a round one of whose files exists; `is_review_file` holds for the same names, whether or
not such a file exists; `review_path` is round 1's repo-relative path;
`round_review_path` is round `n`'s, a `ValueError` below round 1; and
`round_suffix` is empty for round 1, `_<n>` above it, and a `ValueError` below it.

Every file is planted under `tmp_path`; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- An `OSError` other than a missing directory, which propagates unchanged: no portable way to plant
  one under `tmp_path`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.review_rounds import (
    active_review_round,
    has_review_round,
    is_review_file,
    review_files,
    review_path,
    round_review_path,
    round_suffix,
)


def _plant(root: Path, *names: str) -> None:
    folder = root / "state/user_reviews"
    folder.mkdir(parents=True)
    for name in names:
        (folder / name).write_text("- a finding\n", encoding="utf-8")


def test_the_review_path_is_round_ones_file() -> None:
    assert review_path("state", "feat_x") == "state/user_reviews/feat_x_review.md"


@pytest.mark.parametrize(
    ("number", "expected"),
    [(1, "state/user_reviews/feat_x_review.md"), (3, "state/user_reviews/feat_x_review_3.md")],
)
def test_a_rounds_review_path(number: int, expected: str) -> None:
    assert round_review_path("state", "feat_x", number) == expected


def test_round_zero_has_no_review_path() -> None:
    with pytest.raises(ValueError) as raised:
        round_review_path("state", "feat_x", 0)
    assert str(raised.value) == "a user-review round is 1 or more, not 0"


@pytest.mark.parametrize(("number", "expected"), [(1, ""), (2, "_2"), (10, "_10")])
def test_a_rounds_suffix(number: int, expected: str) -> None:
    assert round_suffix(number) == expected


@pytest.mark.parametrize("number", [0, -1])
def test_a_round_below_one_has_no_suffix(number: int) -> None:
    with pytest.raises(ValueError) as raised:
        round_suffix(number)
    assert str(raised.value) == f"a user-review round is 1 or more, not {number}"


def test_a_missing_directory_has_no_round(tmp_path: Path) -> None:
    assert active_review_round(tmp_path, "state", "feat_x") is None


@pytest.mark.parametrize(
    ("names", "expected"),
    [
        ((), None),
        (("feat_x_review.md",), 1),
        (("feat_x_review_2.md",), 2),
        (("feat_x_review.md", "feat_x_review_2.md", "feat_x_review_10.md"), 10),
        (("feat_x_review.md", "feat_x_review_08.md"), 8),
        (("feat_x_review_0.md",), None),
    ],
)
def test_the_highest_round_is_active(
    tmp_path: Path, names: tuple[str, ...], expected: int | None
) -> None:
    _plant(tmp_path, *names)
    assert active_review_round(tmp_path, "state", "feat_x") == expected


@pytest.mark.parametrize(
    "other",
    [
        "feat_x_fix_plan.md",
        "feat_x_fix_plan_3.md",
        "feat_y_review_3.md",
        "feat_x_y_review_3.md",
        "my_feat_x_review_3.md",
        "feat_x_review_3_review.md",
        "feat_x_review_3a.md",
        "feat_x_review_.md",
        "feat_x_review_3.md.bak",
    ],
)
def test_another_file_is_never_counted(tmp_path: Path, other: str) -> None:
    _plant(tmp_path, other)
    assert active_review_round(tmp_path, "state", "feat_x") is None
    (tmp_path / "state/user_reviews/feat_x_review.md").write_text("- one\n", encoding="utf-8")
    assert active_review_round(tmp_path, "state", "feat_x") == 1
    assert review_files(tmp_path, "state", "feat_x") == ("state/user_reviews/feat_x_review.md",)
    assert not is_review_file("state", "feat_x", f"state/user_reviews/{other}")


@pytest.mark.parametrize(
    ("rel", "expected"),
    [
        ("state/user_reviews/feat_x_review.md", True),
        ("state/user_reviews/feat_x_review_2.md", True),
        ("state/user_reviews/feat_x_review_10.md", True),
        ("user_reviews/feat_x_review.md", False),
        ("other/state/user_reviews/feat_x_review.md", False),
    ],
)
def test_a_review_file_is_known_by_its_path_alone(rel: str, expected: bool) -> None:
    assert is_review_file("state", "feat_x", rel) is expected
    assert is_review_file("./state", "feat_x", rel) is expected


def test_a_missing_directory_has_no_review_file(tmp_path: Path) -> None:
    assert review_files(tmp_path, "state", "feat_x") == ()


@pytest.mark.parametrize(
    ("names", "expected"),
    [
        ((), ()),
        (("feat_x_fix_plan.md", "feat_x_fix_plan_2.md"), ()),
        (("feat_x_review.md",), ("state/user_reviews/feat_x_review.md",)),
        (
            ("feat_x_review_10.md", "feat_x_fix_plan.md", "feat_x_review_2.md", "feat_x_review.md"),
            (
                "state/user_reviews/feat_x_review.md",
                "state/user_reviews/feat_x_review_2.md",
                "state/user_reviews/feat_x_review_10.md",
            ),
        ),
    ],
)
def test_the_review_files_are_listed_by_round(
    tmp_path: Path, names: tuple[str, ...], expected: tuple[str, ...]
) -> None:
    _plant(tmp_path, *names)
    assert review_files(tmp_path, "state", "feat_x") == expected


def test_a_dangling_review_file_is_listed_and_names_no_round(tmp_path: Path) -> None:
    _plant(tmp_path)
    (tmp_path / "state/user_reviews/feat_x_review_2.md").symlink_to(tmp_path / "gone.md")
    assert review_files(tmp_path, "state", "feat_x") == ("state/user_reviews/feat_x_review_2.md",)
    assert active_review_round(tmp_path, "state", "feat_x") is None
    assert has_review_round(tmp_path, "state", "feat_x", 2) is False


def test_the_review_files_through_a_round_leave_out_a_later_one(tmp_path: Path) -> None:
    _plant(tmp_path, "feat_x_review_10.md", "feat_x_review_02.md", "feat_x_review.md")
    first = "state/user_reviews/feat_x_review.md"
    second = "state/user_reviews/feat_x_review_02.md"
    assert review_files(tmp_path, "state", "feat_x", through=1) == (first,)
    assert review_files(tmp_path, "state", "feat_x", through=2) == (first, second)


def test_a_round_is_there_by_any_spelling_of_its_file(tmp_path: Path) -> None:
    _plant(tmp_path, "feat_x_review_02.md", "feat_x_review_4.md")
    found = [n for n in range(1, 6) if has_review_round(tmp_path, "state", "feat_x", n)]
    assert found == [2, 4]
