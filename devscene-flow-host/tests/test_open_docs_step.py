"""The rule this file exists to enforce: `host/open_docs_step.py` → `unfinished_docs_paths` names
branch `feat_x`'s docs files only while the ledger `HEAD` holds has `RG` resolved, done or skipped,
and `R5d` open; a mark on disk decides nothing. The documents are the docs root's folder, nothing
with no docs root, and `INDEX.md` with each listed target where the docs root is the repository.
`put_back_docs_step` returns each modified tracked file of those paths to `HEAD`'s bytes, unstaged,
only unstages a staged new one, touches no other file, and goes on after a path that failed. With
`only`, it touches no path outside that collection.

Every repository is planted under `tmp_path`; every expected value is a literal written from the
rules.

Deliberately not covered:
- How one file is put back: `tests/test_docs_files.py`.
- Which changes `modified_tracked_files` lists: `tests/test_git_tracked.py`.
"""

import json
import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.open_docs_step import (
    DocsPutBack,
    put_back_docs_step,
    unfinished_docs_paths,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import modified_tracked_files
from round_fixtures import commit, git, init_repo

_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_REVIEW: Final = "state/docs_catalog/reviews/guide/review_0.md"
_RECORDS: Final = (_LIST, _REGISTER, "state/docs_catalog/reviews/")
_NOTHING: Final = DocsPutBack(paths=(), failures=())

_TASK_SECTION: Final = (
    "## Survey — task\n\n- surveyed: abc\n- result: targets\n\n"
    "- [x] `guide` · new · guide.md\n"
    "- [-] `gone` · update · none\n  - cause: no such document\n"
)
_ROUND_SECTION: Final = (
    "\n## Survey — user_review round 2\n\n- surveyed: def\n- result: targets\n\n"
    "- [ ] `setup` · update · ./notes/setup.md\n"
    "- [-] `api` · new · api.md\n  - cause: timed out\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _ledger(gates: str, docs: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"
        f"- [{gates}] RG. Run gates\n- [{docs}] R5d. Docs phase\n"
    )


def _config(docs_root: str | None) -> str:
    document: dict[str, object] = {"defaultBranch": "main", "stateDir": "state"}
    if docs_root is not None:
        document["docs"] = {"root": docs_root}
    return json.dumps(document)


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def _repo(
    tmp_path: Path,
    held: dict[str, str] | None = None,
    *,
    ledger: str | None = None,
    docs_root: str | None = "docs",
) -> Path:
    """A repository whose one commit holds the configuration, the ledger and `held`."""
    root = tmp_path / "repo"
    init_repo(root)
    texts = {
        "devscene.config.json": _config(docs_root),
        _LEDGER: _ledger("x", " ") if ledger is None else ledger,
        **(held or {}),
    }
    commit(root, [_write(root, rel, text) for rel, text in texts.items()], "one")
    return root


def _status(root: Path) -> str:
    return git(root, "status", "--porcelain", "--untracked-files=all")


# --- the window ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("gates", "docs", "unfinished"),
    [
        ("x", " ", True),
        ("-", " ", True),
        (" ", " ", False),
        ("x", "x", False),
        ("x", "-", False),
    ],
    ids=["rg-done", "rg-skipped", "rg-open", "r5d-done", "r5d-skipped"],
)
def test_the_step_is_unfinished_only_between_the_gates_and_the_docs_entry(
    tmp_path: Path, gates: str, docs: str, unfinished: bool
) -> None:
    root = _repo(tmp_path, {"docs/a.md": "a\n"}, ledger=_ledger(gates, docs))
    path = _write(root, "docs/a.md", "changed\n")
    assert unfinished_docs_paths(root, "state", "feat_x") == (
        (*_RECORDS, "docs/") if unfinished else ()
    )
    assert put_back_docs_step(root, "state", "feat_x") == (
        DocsPutBack(paths=("docs/a.md",), failures=()) if unfinished else _NOTHING
    )
    assert path.read_bytes() == (b"a\n" if unfinished else b"changed\n")


def test_a_docs_tick_on_disk_alone_leaves_the_step_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _LEDGER, _ledger("x", "x"))
    assert unfinished_docs_paths(root, "state", "feat_x") == (*_RECORDS, "docs/")


def test_nothing_is_unfinished_when_head_holds_no_ledger(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    init_repo(root)
    commit(root, [_write(root, "docs/a.md", "a\n")], "one")
    _write(root, _LEDGER, _ledger("x", " "))
    path = _write(root, "docs/a.md", "changed\n")
    assert unfinished_docs_paths(root, "state", "feat_x") == ()
    assert put_back_docs_step(root, "state", "feat_x") == _NOTHING
    assert path.read_bytes() == b"changed\n"


# --- the documents ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("docs_root", "documents"),
    [
        ("docs", ("docs/",)),
        ("./docs/guides/", ("docs/guides/",)),
        (None, ()),
        (".", ("INDEX.md",)),
        ("./", ("INDEX.md",)),
        ("docs/..", ("INDEX.md",)),
    ],
)
def test_the_documents_are_the_docs_root_and_never_the_whole_repository(
    tmp_path: Path, docs_root: str | None, documents: tuple[str, ...]
) -> None:
    root = _repo(tmp_path, docs_root=docs_root)
    assert unfinished_docs_paths(root, "state", "feat_x") == (*_RECORDS, *documents)


def test_at_the_repository_root_both_lists_name_the_documents(tmp_path: Path) -> None:
    root = _repo(tmp_path, {_LIST: _TASK_SECTION + _ROUND_SECTION}, docs_root=".")
    _write(root, _LIST, _TASK_SECTION.replace("guide.md", "disk.md"))
    assert unfinished_docs_paths(root, "state", "feat_x") == (
        *_RECORDS,
        "INDEX.md",
        "disk.md",
        "guide.md",
        "notes/setup.md",
        "api.md",
    )


def test_a_target_spelled_as_a_folder_covers_no_file_under_it(tmp_path: Path) -> None:
    section = _TASK_SECTION.replace("guide.md", "src/")
    root = _repo(tmp_path, {_LIST: section, "src/app.py": "a = 1\n"}, docs_root=".")
    path = _write(root, "src/app.py", "a = 2\n")
    assert put_back_docs_step(root, "state", "feat_x") == _NOTHING
    assert path.read_bytes() == b"a = 2\n"


@pytest.mark.parametrize(
    "broken", [b"## Survey \xe2\x80\x94 task\n", b"\xff\n"], ids=["no-result", "not-utf-8"]
)
def test_a_list_that_does_not_parse_adds_nothing(tmp_path: Path, broken: bytes) -> None:
    root = _repo(tmp_path, {_LIST: _TASK_SECTION}, docs_root=".")
    path = root / _LIST
    path.write_bytes(broken)
    assert unfinished_docs_paths(root, "state", "feat_x") == (*_RECORDS, "INDEX.md", "guide.md")
    commit(root, [path], "two")
    _write(root, _LIST, _TASK_SECTION)
    assert unfinished_docs_paths(root, "state", "feat_x") == (*_RECORDS, "INDEX.md", "guide.md")
    path.unlink()
    assert unfinished_docs_paths(root, "state", "feat_x") == (*_RECORDS, "INDEX.md")


def test_an_unreadable_configuration_is_raised(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "devscene.config.json").unlink()
    with pytest.raises(RecordError) as raised:
        unfinished_docs_paths(root, "state", "feat_x")
    assert str(raised.value) == f"no devscene.config.json at {root}"


# --- putting the step back ----------------------------------------------------------------------


@pytest.mark.parametrize("staged", [False, True])
def test_each_file_of_the_step_is_back_at_head_and_unstaged(tmp_path: Path, staged: bool) -> None:
    held = {
        "docs/a.md": "a\n",
        "docs/deep/b.md": "b\r\n",
        _LIST: _TASK_SECTION,
        _REGISTER: "- one\n",
        _REVIEW: "review\n",
    }
    root = _repo(tmp_path, held)
    for rel in ("docs/a.md", _LIST, _REGISTER, _REVIEW):
        _write(root, rel, "changed\n")
    (root / "docs/deep/b.md").unlink()
    if staged:
        git(root, "add", "--all")
    assert put_back_docs_step(root, "state", "feat_x") == DocsPutBack(
        paths=("docs/a.md", "docs/deep/b.md", _LIST, _REGISTER, _REVIEW), failures=()
    )
    assert {rel: (root / rel).read_bytes().decode("utf-8") for rel in held} == held
    assert _status(root) == ""
    assert modified_tracked_files(root) == ()


def test_at_the_repository_root_a_code_edit_stays(tmp_path: Path) -> None:
    held = {_LIST: _TASK_SECTION, "guide.md": "g\n", "INDEX.md": "i\n", "app.py": "a = 1\n"}
    root = _repo(tmp_path, held, docs_root=".")
    for rel in ("guide.md", "INDEX.md", "app.py"):
        _write(root, rel, "changed\n")
    assert put_back_docs_step(root, "state", "feat_x") == DocsPutBack(
        paths=("INDEX.md", "guide.md"), failures=()
    )
    assert _status(root) == " M app.py\n"


def test_a_new_document_stays_on_disk_and_is_only_unstaged(tmp_path: Path) -> None:
    root = _repo(tmp_path, {"docs/a.md": "a\n"})
    staged = _write(root, "docs/staged.md", "staged\n")
    git(root, "add", "--", "docs/staged.md")
    untracked = _write(root, "docs/untracked.md", "untracked\n")
    assert put_back_docs_step(root, "state", "feat_x") == DocsPutBack(
        paths=("docs/staged.md",), failures=()
    )
    assert staged.read_bytes() == b"staged\n"
    assert untracked.read_bytes() == b"untracked\n"
    assert _status(root) == "?? docs/staged.md\n?? docs/untracked.md\n"
    assert modified_tracked_files(root) == ()


def test_a_file_outside_the_paths_is_untouched(tmp_path: Path) -> None:
    other_list = "state/docs_catalog/feat_y_doc_targets.md"
    outside = ("docs-old/a.md", "src/app.py", other_list)
    root = _repo(tmp_path, dict.fromkeys(outside, "held\n"))
    for rel in outside:
        _write(root, rel, "changed\n")
    git(root, "add", "--", "src/app.py")
    assert put_back_docs_step(root, "state", "feat_x") == _NOTHING
    assert _status(root) == f" M docs-old/a.md\nM  src/app.py\n M {other_list}\n"


def test_a_kept_path_is_untouched(tmp_path: Path) -> None:
    root = _repo(tmp_path, {_LIST: _TASK_SECTION, "docs/a.md": "a\n"})
    _write(root, _LIST, "changed\n")
    _write(root, "docs/a.md", "changed\n")
    assert put_back_docs_step(root, "state", "feat_x", keep=[_LIST]) == DocsPutBack(
        paths=("docs/a.md",), failures=()
    )
    assert _status(root) == f" M {_LIST}\n"


def test_with_only_a_path_outside_it_keeps_its_bytes_and_its_index_state(tmp_path: Path) -> None:
    held = ("docs/a.md", "docs/mine.md", _REGISTER, "src/app.py")
    root = _repo(tmp_path, dict.fromkeys(held, "held\n"))
    for rel in (*held, "docs/new.md"):
        _write(root, rel, "changed\n")
    git(root, "add", "--", "docs/new.md", _REGISTER)
    assert put_back_docs_step(root, "state", "feat_x", only=()) == _NOTHING
    # `src/app.py` is none of the step's files, so naming it changes nothing.
    assert put_back_docs_step(
        root, "state", "feat_x", only=("docs/a.md", "src/app.py")
    ) == DocsPutBack(paths=("docs/a.md",), failures=())
    assert (root / "docs/a.md").read_bytes() == b"held\n"
    for rel in ("docs/mine.md", "docs/new.md", _REGISTER, "src/app.py"):
        assert (root / rel).read_bytes() == b"changed\n"
    assert _status(root) == f" M docs/mine.md\nA  docs/new.md\n M src/app.py\nM  {_REGISTER}\n"


def test_a_kept_path_stays_although_only_names_it(tmp_path: Path) -> None:
    root = _repo(tmp_path, {_LIST: _TASK_SECTION})
    _write(root, _LIST, "changed\n")
    assert put_back_docs_step(root, "state", "feat_x", keep=[_LIST], only=[_LIST]) == _NOTHING
    assert _status(root) == f" M {_LIST}\n"


def test_a_failure_is_reported_and_the_next_path_is_still_returned(tmp_path: Path) -> None:
    root = _repo(tmp_path, {"docs/a.md": "a\n", "docs/b/c.md": "c\n", "docs/d.md": "d\n"})
    outside = _write(tmp_path, "outside.md", "outside\n")
    (root / "docs/a.md").unlink()
    (root / "docs/a.md").symlink_to(outside)
    # A file where a folder was: putting `docs/b/c.md` back is an `OSError`.
    (root / "docs/b/c.md").unlink()
    (root / "docs/b").rmdir()
    _write(root, "docs/b", "a file\n")
    _write(root, "docs/d.md", "changed\n")
    result = put_back_docs_step(root, "state", "feat_x")
    assert result.paths == ("docs/d.md",)
    linked, blocked = result.failures
    assert linked == f"docs/a.md: {root}/docs/a.md: {root}/docs/a.md is a symbolic link"
    assert blocked.startswith("docs/b/c.md: ")
    assert "\n" not in blocked
    assert (root / "docs/d.md").read_bytes() == b"d\n"
    assert outside.read_bytes() == b"outside\n"
