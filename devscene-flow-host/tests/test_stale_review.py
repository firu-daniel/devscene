"""The rule this file exists to enforce: on a row with a generator, `clear_stale_review` returns the
rendered review index and its findings folder — the index less `.md`, plus `/` — to what `HEAD`
holds. When `HEAD` holds neither, both are removed whole, each narrating `<row>: removed <path>,
which git does not track, before <generator.label>'s dispatch`. When it holds either, the files it
does not hold are removed and those it holds are rewritten where missing or different, narrating one
`restored` line only when something changed. The changed repo-relative paths are returned, index
first; nothing outside the two is touched, and a row with no generator changes nothing.
`restore_to_head` is that restore over any files and folders, byte for byte, its result in the order
of the paths given.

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
from devscene_flow_host.host.stale_review import clear_stale_review, restore_to_head
from round_fixtures import commit, init_repo

_INDEX: Final = "state/reviews/feat_x_code_review.md"
_FOLDER: Final = "state/reviews/feat_x_code_review/"
_RESTORED: Final = (
    "B: restored state/reviews/feat_x_code_review.md and its findings folder to their committed "
    "state, before the code review's dispatch"
)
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


def test_a_committed_index_with_no_committed_folder_drops_the_folders_files(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    commit(tmp_path, [tmp_path / _INDEX], "review")
    (tmp_path / _INDEX).write_text("index\n- [ ] Finding 1\n", encoding="utf-8")
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == (
        "state/reviews/feat_x_code_review.md",
        "state/reviews/feat_x_code_review/finding_1.md",
    )
    assert (tmp_path / _INDEX).read_text(encoding="utf-8") == "index\n"
    assert not (tmp_path / "state/reviews/feat_x_code_review/finding_1.md").exists()
    assert lines == [_RESTORED]


def test_changed_and_deleted_committed_findings_are_restored_and_a_new_one_removed(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    folder = tmp_path / _FOLDER
    (folder / "finding_2.md").write_text("two\n", encoding="utf-8")
    commit(
        tmp_path,
        [tmp_path / _INDEX, folder / "finding_1.md", folder / "finding_2.md"],
        "review",
    )
    (folder / "finding_1.md").write_text("changed\n", encoding="utf-8")
    (folder / "finding_2.md").unlink()
    (folder / "finding_3.md").write_text("three\n", encoding="utf-8")
    beside = tmp_path / "state/reviews/feat_x_code_review_2.md"
    beside.write_text("beside\n", encoding="utf-8")
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == (
        "state/reviews/feat_x_code_review/finding_1.md",
        "state/reviews/feat_x_code_review/finding_2.md",
        "state/reviews/feat_x_code_review/finding_3.md",
    )
    assert (folder / "finding_1.md").read_text(encoding="utf-8") == "one\n"
    assert (folder / "finding_2.md").read_text(encoding="utf-8") == "two\n"
    assert not (folder / "finding_3.md").exists()
    assert beside.read_text(encoding="utf-8") == "beside\n"
    assert lines == [_RESTORED]


def test_a_link_in_place_of_a_committed_finding_is_replaced_not_written_through(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _plant_review(tmp_path)
    finding = tmp_path / "state/reviews/feat_x_code_review/finding_1.md"
    commit(tmp_path, [tmp_path / _INDEX, finding], "review")
    outside = tmp_path / "outside.md"
    outside.write_text("outside\n", encoding="utf-8")
    finding.unlink()
    finding.symlink_to(outside)
    lines: list[str] = []
    assert _clear(_ROW, tmp_path, lines) == ("state/reviews/feat_x_code_review/finding_1.md",)
    assert not finding.is_symlink()
    assert finding.read_text(encoding="utf-8") == "one\n"
    assert outside.read_text(encoding="utf-8") == "outside\n"
    assert lines == [_RESTORED]


def test_any_files_and_folders_return_to_head_byte_for_byte(tmp_path: Path) -> None:
    _repo(tmp_path)
    (tmp_path / "b/deep").mkdir(parents=True)
    held = [tmp_path / "z.bin", tmp_path / "b/deep/one.bin", tmp_path / "b/same.md"]
    for path in held:
        path.write_bytes(b"\xff\r\nraw")
    commit(tmp_path, held, "held")
    (tmp_path / "z.bin").write_bytes(b"changed")
    (tmp_path / "b/deep/one.bin").unlink()
    (tmp_path / "b/new.md").write_bytes(b"new")
    (tmp_path / "a.md").write_bytes(b"new")
    (tmp_path / "beside.md").write_bytes(b"beside")

    paths = ("z.bin", "b/", "a.md", "absent.md", "absent/")
    assert restore_to_head(tmp_path, paths) == ("z.bin", "b/deep/one.bin", "b/new.md", "a.md")
    assert (tmp_path / "z.bin").read_bytes() == b"\xff\r\nraw"
    assert (tmp_path / "b/deep/one.bin").read_bytes() == b"\xff\r\nraw"
    assert not (tmp_path / "b/new.md").exists()
    assert not (tmp_path / "a.md").exists()
    assert (tmp_path / "beside.md").read_bytes() == b"beside"
    assert restore_to_head(tmp_path, paths) == ()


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
