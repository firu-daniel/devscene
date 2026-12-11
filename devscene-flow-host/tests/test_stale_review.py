"""The rule this file exists to enforce: on a row with a generator, `clear_stale_review` unlinks the
rendered review index when it is a file git does not track, and removes the index's findings folder
— the index less `.md`, plus `/` — whole when it is a directory git does not track, where a folder
is tracked when git tracks any file under it. Each removal narrates `<row>: removed <path>, which
git does not track, before <generator.label>'s dispatch`, and the removed repo-relative paths are
returned, index first. A tracked path is never touched; a row with no generator removes nothing.
`clear_untracked`, the rule's body, applies it to any index and folder it is given.

Every repository is a real `git init` under `tmp_path` with the machine's `git` configuration shut
out, and the `LoopRow` is planted here; every expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The meta-review files under `<review_plan_review_folder>`: the rule keeps them, and the function
  never names their folder, so there is no path of theirs for it to reach.
- A `RecordError` from the git read, which propagates unchanged: `tests/test_git_tracked.py` owns
  its message.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.entry_loop import LoopRow, ReviewGenerator
from devscene_flow_host.host.stale_review import clear_stale_review, clear_untracked
from round_fixtures import commit, init_repo

_INDEX: Final = "state/reviews/feat_x_code_review.md"
_FOLDER: Final = "state/reviews/feat_x_code_review/"
_ROW: Final = LoopRow(
    row="B",
    index="{state_dir}/reviews/{branch}_code_review.md",
    detail_file="{state_dir}/reviews/{branch}_code_review/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Finding {k}",
    ledger_entry="Bf",
    generator=ReviewGenerator(
        agent="branch-reviewer",
        step="code-review",
        label="the code review",
        review_entry="Bg",
        tokens=(("review_file", "{state_dir}/reviews/{branch}_code_review.md"),),
    ),
)
_NO_GENERATOR_ROW: Final = LoopRow(
    row="C",
    index="{state_dir}/reviews/{branch}_code_review.md",
    detail_file="{state_dir}/reviews/{branch}_code_review/finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Finding {k}",
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> None:
    init_repo(root)
    (root / "README.md").write_text("repo\n", encoding="utf-8")
    commit(root, [root / "README.md"], "one")


def _plant_review(root: Path) -> None:
    (root / "state/reviews/feat_x_code_review").mkdir(parents=True)
    (root / "state/reviews/feat_x_code_review.md").write_text("index\n", encoding="utf-8")
    (root / "state/reviews/feat_x_code_review/finding_1.md").write_text("one\n", encoding="utf-8")


def _clear(row: LoopRow, root: Path, lines: list[str]) -> tuple[str, ...]:
    return clear_stale_review(
        row, repo_root=root, state_dir="state", branch="feat_x", narrate=lines.append
    )


def test_an_untracked_index_and_folder_are_both_removed(tmp_path: Path) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == (_INDEX, _FOLDER)
    assert not (tmp_path / _INDEX).exists()
    assert not (tmp_path / _FOLDER).exists()
    assert (tmp_path / "state/reviews").is_dir()
    assert lines == [
        "B: removed state/reviews/feat_x_code_review.md, which git does not track, "
        "before the code review's dispatch",
        "B: removed state/reviews/feat_x_code_review/, which git does not track, "
        "before the code review's dispatch",
    ]


def test_a_committed_index_and_folder_are_both_kept(tmp_path: Path) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    commit(
        tmp_path,
        [
            tmp_path / "state/reviews/feat_x_code_review.md",
            tmp_path / "state/reviews/feat_x_code_review/finding_1.md",
        ],
        "review",
    )
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == ()
    assert (tmp_path / _INDEX).read_text(encoding="utf-8") == "index\n"
    assert (tmp_path / "state/reviews/feat_x_code_review/finding_1.md").is_file()
    assert lines == []


def test_a_folder_holding_a_tracked_file_keeps_its_untracked_new_files(tmp_path: Path) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    commit(
        tmp_path,
        [
            tmp_path / "state/reviews/feat_x_code_review.md",
            tmp_path / "state/reviews/feat_x_code_review/finding_1.md",
        ],
        "review",
    )
    (tmp_path / "state/reviews/feat_x_code_review/finding_2.md").write_text(
        "two\n", encoding="utf-8"
    )
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == ()
    assert (tmp_path / "state/reviews/feat_x_code_review/finding_2.md").is_file()
    assert lines == []


def test_no_index_and_no_folder_removes_nothing(tmp_path: Path) -> None:
    _repo(tmp_path)
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == ()
    assert lines == []


def test_a_row_with_no_generator_removes_nothing(tmp_path: Path) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    lines: list[str] = []
    assert _clear(_NO_GENERATOR_ROW, tmp_path, lines) == ()
    assert (tmp_path / _INDEX).is_file()
    assert (tmp_path / "state/reviews/feat_x_code_review/finding_1.md").is_file()
    assert lines == []


def test_clear_untracked_removes_an_index_and_folder_no_loop_row_renders(tmp_path: Path) -> None:
    _repo(tmp_path)
    (tmp_path / "state/test_fix_plans/b_task_round_1").mkdir(parents=True)
    (tmp_path / "state/test_fix_plans/b_task_round_1.md").write_text("index\n", encoding="utf-8")
    (tmp_path / "state/test_fix_plans/b_task_round_1/fix_1.md").write_text(
        "one\n", encoding="utf-8"
    )
    lines: list[str] = []
    removed = clear_untracked(
        tmp_path,
        "state/test_fix_plans/b_task_round_1.md",
        "state/test_fix_plans/b_task_round_1/",
        row="G",
        label="the test fix plan",
        narrate=lines.append,
    )
    assert removed == (
        "state/test_fix_plans/b_task_round_1.md",
        "state/test_fix_plans/b_task_round_1/",
    )
    assert not (tmp_path / "state/test_fix_plans/b_task_round_1.md").exists()
    assert not (tmp_path / "state/test_fix_plans/b_task_round_1").exists()
    assert lines == [
        "G: removed state/test_fix_plans/b_task_round_1.md, which git does not track, "
        "before the test fix plan's dispatch",
        "G: removed state/test_fix_plans/b_task_round_1/, which git does not track, "
        "before the test fix plan's dispatch",
    ]
