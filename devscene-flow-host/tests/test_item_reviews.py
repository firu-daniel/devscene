"""The rule this file exists to enforce: `uncommitted_reviews` is the numbers of the `review_<n>.md`
files on disk that `HEAD` does not hold, ascending; `failed_layer_reviews` is those with a line
`## Must Fix`, less those whose first line names another of the given layers, so a failed file with
no usable title is every layer's. A missing folder is `()`, and a git failure a `RecordError`.

Every repository is planted under `tmp_path`; every expected value is a literal written from the
task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The wording of a git failure: `test_git_tracked.py`'s.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.item_reviews import failed_layer_reviews, uncommitted_reviews
from round_fixtures import commit, git, init_repo, plant_review

_FOLDER: Final = "state/reviews/item_1"
_LAYERS: Final = ("cli", "general")
_MUST_FIX: Final = "\n## Must Fix\n\n1. **f**\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    git(root, "commit", "-q", "--allow-empty", "-m", "one")
    return root


def _title(layer: str, n: int) -> str:
    return f"# {layer} review — Finding 1 — iteration {n}\n"


def test_uncommitted_reviews_are_ascending_and_leave_out_other_names(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    folder = root / _FOLDER
    for n in (10, 2, 0):
        plant_review(folder, n, "x\n")
    (folder / "notes.md").write_text("x\n", encoding="utf-8")
    (folder / "review_3.md.bak").write_text("x\n", encoding="utf-8")
    (folder / "review_4.md").mkdir()
    assert uncommitted_reviews(root, _FOLDER) == (0, 2, 10)
    assert uncommitted_reviews(root, f"{_FOLDER}/") == (0, 2, 10)


def test_a_staged_review_is_uncommitted_and_a_committed_one_is_not(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    folder = root / _FOLDER
    commit(root, [plant_review(folder, 0, _title("cli", 0) + _MUST_FIX)], "two")
    staged = plant_review(folder, 1, _title("cli", 1) + _MUST_FIX)
    git(root, "add", "--", str(staged))
    assert uncommitted_reviews(root, f"{_FOLDER}/") == (1,)
    assert failed_layer_reviews(root, f"{_FOLDER}/", "cli", _LAYERS) == (
        (1, "state/reviews/item_1/review_1.md"),
    )


def test_a_missing_folder_has_no_reviews(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    assert uncommitted_reviews(root, _FOLDER) == ()
    assert failed_layer_reviews(root, _FOLDER, "cli", _LAYERS) == ()


def test_only_a_must_fix_line_of_its_own_is_a_failure(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    folder = root / _FOLDER
    plant_review(folder, 0, _title("cli", 0) + "\n## Should Fix\n\n1. see ## Must Fix\n")
    plant_review(folder, 1, _title("cli", 1) + _MUST_FIX)
    assert failed_layer_reviews(root, _FOLDER, "cli", _LAYERS) == (
        (1, "state/reviews/item_1/review_1.md"),
    )


def test_two_layers_in_one_folder_are_told_apart_by_the_title(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    folder = root / _FOLDER
    plant_review(folder, 0, _title("cli", 0) + _MUST_FIX)
    plant_review(folder, 1, _title("general", 0) + _MUST_FIX)
    plant_review(folder, 2, _title("cli", 1) + _MUST_FIX)
    assert failed_layer_reviews(root, _FOLDER, "cli", _LAYERS) == (
        (0, "state/reviews/item_1/review_0.md"),
        (2, "state/reviews/item_1/review_2.md"),
    )
    assert failed_layer_reviews(root, _FOLDER, "general", _LAYERS) == (
        (1, "state/reviews/item_1/review_1.md"),
    )


@pytest.mark.parametrize(
    "title",
    [
        b"",
        b"# Review\n",
        b"# plugin review \xe2\x80\x94 Finding 1 \xe2\x80\x94 iteration 0\n",
        b"\n# general review \xe2\x80\x94 Finding 1 \xe2\x80\x94 iteration 0\n",
        b"# \xff\xfe\n",
    ],
)
def test_a_failed_review_with_no_usable_title_is_every_layers(tmp_path: Path, title: bytes) -> None:
    root = _repo(tmp_path)
    plant_review(root / _FOLDER, 0, "").write_bytes(title + b"## Must Fix\n")
    expected = ((0, "state/reviews/item_1/review_0.md"),)
    assert failed_layer_reviews(root, _FOLDER, "cli", _LAYERS) == expected
    assert failed_layer_reviews(root, _FOLDER, "general", _LAYERS) == expected


def test_a_repository_with_no_commit_is_a_record_error(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repo(root)
    plant_review(root / _FOLDER, 0, "x\n")
    with pytest.raises(RecordError):
        uncommitted_reviews(root, _FOLDER)
