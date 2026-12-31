"""The rule this file exists to enforce: an interrupted task's files go back to `HEAD` only after
each was copied, and a tick no commit holds is taken back only when it is all that changed.
- `set_aside` copies and puts back a modified, a deleted, a new, an executable and a symbolic-link
  file, type and mode included, and changes no path it was not given.
- A path below a linked folder is left alone, a filtered path refuses the whole call with the tree
  unchanged, a copy that fails changes no path, and two calls never share a folder.
- `reopen_index_ticks` writes `HEAD`'s index back for ticks alone.

Every repository is planted under `tmp_path`. Every expected value is a literal written from the
task plan, never taken from the code under test.

Deliberately not covered:
- Which paths are a task's: `test_task_files.py`'s.
"""

import os
import stat
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.set_aside import reopen_index_ticks, set_aside
from round_fixtures import commit, git, init_repo

_BRANCH: Final = "feat/x.y"
_COPIES: Final = "state/scratch/set-aside-feat_x_y"
_INDEX: Final = "state/story_plans/feat_x_story_plan.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    planted = [
        _write(root, ".gitignore", "state/scratch/\n"),
        _write(root, "src/app.py", "old\n"),
        _write(root, "src/other.py", "other\n"),
        _write(root, "run.sh", "echo old\n"),
        _link(root, "link", "src/app.py"),
    ]
    (root / "run.sh").chmod(0o755)
    commit(root, planted, "one")
    return root


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _link(root: Path, rel: str, target: str) -> Path:
    path = root / rel
    path.symlink_to(target)
    return path


def _read(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def _mode(path: Path) -> int:
    return stat.S_IMODE(path.lstat().st_mode)


def _set_aside(root: Path, *rels: str) -> str:
    folder = set_aside(root, "state", _BRANCH, rels)
    assert folder is not None
    parent, _, token = folder.rpartition("/")
    assert parent == _COPIES
    assert token
    return folder


def _status(root: Path) -> str:
    return git(root, "status", "--porcelain", "--untracked-files=all")


# --- set_aside ---------------------------------------------------------------------------------


def test_a_modified_file_is_copied_and_put_back_and_no_other_is_touched(root: Path) -> None:
    _write(root, "src/app.py", "half\n")
    _write(root, "src/other.py", "mine\n")
    _write(root, "src/note.txt", "mine\n")
    folder = _set_aside(root, "src/app.py")
    assert _read(root, f"{folder}/src/app.py") == "half\n"
    assert _read(root, "src/app.py") == "old\n"
    assert _read(root, "src/other.py") == "mine\n"
    assert _read(root, "src/note.txt") == "mine\n"
    copies = [path for path in (root / folder).rglob("*") if path.is_file()]
    assert copies == [root / folder / "src" / "app.py"]


def test_a_deleted_file_comes_back_with_its_folder_and_nothing_is_copied(root: Path) -> None:
    (root / "src/app.py").unlink()
    (root / "src/other.py").unlink()
    (root / "src").rmdir()
    assert set_aside(root, "state", _BRANCH, ["src/app.py", "src/other.py"]) is None
    assert _read(root, "src/app.py") == "old\n"
    assert _read(root, "src/other.py") == "other\n"
    assert not (root / "state").exists()


def test_no_path_given_changes_nothing(root: Path) -> None:
    assert set_aside(root, "state", _BRANCH, []) is None
    assert _status(root) == ""


def test_a_new_file_is_copied_and_removed_and_its_folder_stays(root: Path) -> None:
    _write(root, "new/deep/a.txt", "new\n")
    folder = _set_aside(root, "new/deep/a.txt")
    assert _read(root, f"{folder}/new/deep/a.txt") == "new\n"
    assert (root / "new/deep").is_dir()
    assert list((root / "new/deep").iterdir()) == []


def test_modes_are_copied_and_put_back(root: Path) -> None:
    (root / "run.sh").chmod(0o644)
    _write(root, "src/app.py", "half\n").chmod(0o755)
    folder = _set_aside(root, "run.sh", "src/app.py")
    assert _mode(root / folder / "run.sh") == 0o644
    assert _mode(root / folder / "src/app.py") == 0o755
    assert _mode(root / "run.sh") == 0o755
    assert _read(root, "run.sh") == "echo old\n"
    assert _mode(root / "src/app.py") == 0o644
    assert _status(root) == ""


def test_links_are_copied_and_put_back_as_links(root: Path) -> None:
    (root / "link").unlink()
    _link(root, "link", "src/other.py")
    _link(root, "new_link", "nowhere")
    folder = _set_aside(root, "link", "new_link")
    assert os.readlink(root / folder / "link") == "src/other.py"
    assert os.readlink(root / folder / "new_link") == "nowhere"
    assert os.readlink(root / "link") == "src/app.py"
    assert not (root / "new_link").is_symlink()
    assert _read(root, "src/other.py") == "other\n"
    assert _status(root) == ""


def test_a_file_and_a_link_that_took_each_others_type_are_put_back(root: Path) -> None:
    (root / "link").unlink()
    _write(root, "link", "a file\n")
    (root / "src/app.py").unlink()
    _link(root, "src/app.py", "other.py")
    folder = _set_aside(root, "link", "src/app.py")
    assert _read(root, f"{folder}/link") == "a file\n"
    assert os.readlink(root / folder / "src/app.py") == "other.py"
    assert os.readlink(root / "link") == "src/app.py"
    assert not (root / "src/app.py").is_symlink()
    assert _read(root, "src/app.py") == "old\n"
    assert _read(root, "src/other.py") == "other\n"
    assert _status(root) == ""


def test_a_folder_and_a_file_that_took_each_others_place_are_put_back(root: Path) -> None:
    (root / "src/app.py").unlink()
    (root / "src/other.py").unlink()
    (root / "src").rmdir()
    _write(root, "src", "a file\n")
    (root / "run.sh").unlink()
    _write(root, "run.sh/deep/a.txt", "a\n")
    folder = _set_aside(root, "run.sh", "run.sh/deep/a.txt", "src", "src/app.py", "src/other.py")
    assert _read(root, f"{folder}/src") == "a file\n"
    assert _read(root, f"{folder}/run.sh/deep/a.txt") == "a\n"
    assert _read(root, "src/app.py") == "old\n"
    assert _read(root, "run.sh") == "echo old\n"
    assert _status(root) == ""


def test_a_folder_in_a_files_place_keeps_a_file_that_was_not_given(root: Path) -> None:
    (root / "run.sh").unlink()
    _write(root, "run.sh/mine.txt", "mine\n")
    with pytest.raises(OSError):
        set_aside(root, "state", _BRANCH, ["run.sh"])
    assert _read(root, "run.sh/mine.txt") == "mine\n"


def test_a_file_reached_through_a_linked_folder_is_left_alone(root: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    _write(outside, "app.py", "outside\n")
    _write(outside, "new.py", "outside\n")
    (root / "src").rename(root / "moved")
    _link(root, "src", str(outside))
    assert set_aside(root, "state", _BRANCH, ["src/app.py", "src/new.py"]) is None
    assert os.readlink(root / "src") == str(outside)
    assert _read(outside, "app.py") == "outside\n"
    assert _read(outside, "new.py") == "outside\n"


def test_a_folder_the_task_replaced_by_a_link_is_put_back(root: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    _write(outside, "app.py", "outside\n")
    (root / "src").rename(root / "moved")
    _link(root, "src", str(outside))
    folder = _set_aside(root, "src", "src/app.py", "src/other.py")
    assert os.readlink(root / folder / "src") == str(outside)
    assert _read(outside, "app.py") == "outside\n"
    assert not (outside / "other.py").exists()
    assert not (root / "src").is_symlink()
    assert _read(root, "src/app.py") == "old\n"
    assert _read(root, "src/other.py") == "other\n"


def test_a_filtered_path_refuses_the_whole_call_and_changes_nothing(root: Path) -> None:
    commit(root, [_write(root, ".gitattributes", "*.bin filter=lfs\n")], "two")
    _write(root, "src/app.py", "half\n")
    _write(root, "data.bin", "new\n")
    with pytest.raises(ValueError, match=r"data\.bin"):
        set_aside(root, "state", _BRANCH, ["src/app.py", "data.bin"])
    assert _read(root, "src/app.py") == "half\n"
    assert _read(root, "data.bin") == "new\n"
    assert not (root / "state").exists()


def test_a_copy_that_fails_leaves_every_path_as_it_was(root: Path) -> None:
    _write(root, "src/app.py", "half\n")
    _write(root, "new.txt", "new\n")
    # A file where the copies' folder belongs.
    _write(root, "state/scratch", "in the way\n")
    with pytest.raises(OSError):
        set_aside(root, "state", _BRANCH, ["src/app.py", "new.txt"])
    assert _read(root, "src/app.py") == "half\n"
    assert _read(root, "new.txt") == "new\n"


def test_two_calls_never_share_a_folder(root: Path) -> None:
    _write(root, "src/app.py", "first\n")
    first = _set_aside(root, "src/app.py")
    _write(root, "src/app.py", "second\n")
    second = _set_aside(root, "src/app.py")
    assert first != second
    assert _read(root, f"{first}/src/app.py") == "first\n"
    assert _read(root, f"{second}/src/app.py") == "second\n"


# --- reopen_index_ticks ------------------------------------------------------------------------


def _index(marks: str, *, context: str = "- [ ] a box", title: str = "t [ ]") -> str:
    """`marks` is one character per task, from Task 1 on: a space is open, `x` ticked."""
    return f"# Plan\n\n{context}\n\n## Phase 2 Readiness — Ordered Fix List\n\n" + "".join(
        f"{k}. [{mark}] **Task {k}** — {title} _(layer: general)_\n"
        for k, mark in enumerate(marks, 1)
    )


@pytest.mark.parametrize("on_disk", ["xx ", "xxx"])
def test_one_tick_and_two_ticks_are_taken_back(root: Path, on_disk: str) -> None:
    commit(root, [_write(root, _INDEX, _index("x  "))], "two")
    _write(root, _INDEX, _index(on_disk))
    assert reopen_index_ticks(root, _INDEX) is True
    assert _read(root, _INDEX) == _index("x  ")
    assert reopen_index_ticks(root, _INDEX) is False
    assert _read(root, _INDEX) == _index("x  ")


@pytest.mark.parametrize(
    "on_disk",
    [
        _index("xx", context="- [ ] another box"),
        _index("xx", context="- [x] a box"),
        _index("xx", title="t [x]"),
        _index("x ", title="t [x]"),
        _index("xx") + "more\n",
        _index("  "),
        _index(" x"),
        "",
    ],
    ids=[
        "a tick and an edit",
        "a tick and a box outside the section",
        "a tick and a box in its title",
        "a box in a title",
        "a tick and a new line",
        "an opened entry",
        "a tick and an opened entry",
        "an emptied index",
    ],
)
def test_any_other_difference_changes_nothing(root: Path, on_disk: str) -> None:
    commit(root, [_write(root, _INDEX, _index("x "))], "two")
    _write(root, _INDEX, on_disk)
    assert reopen_index_ticks(root, _INDEX) is False
    assert _read(root, _INDEX) == on_disk


def test_a_box_in_a_file_with_no_readiness_section_is_no_tick(root: Path) -> None:
    commit(root, [_write(root, _INDEX, "1. [ ] **Task 1** — t\n")], "two")
    _write(root, _INDEX, "1. [x] **Task 1** — t\n")
    assert reopen_index_ticks(root, _INDEX) is False
    assert _read(root, _INDEX) == "1. [x] **Task 1** — t\n"


def test_an_index_head_or_the_disk_lacks_is_left_alone(root: Path) -> None:
    _write(root, _INDEX, _index("x"))
    assert reopen_index_ticks(root, _INDEX) is False
    assert _read(root, _INDEX) == _index("x")
    commit(root, [root / _INDEX], "two")
    (root / _INDEX).unlink()
    assert reopen_index_ticks(root, _INDEX) is False
    assert not (root / _INDEX).exists()
