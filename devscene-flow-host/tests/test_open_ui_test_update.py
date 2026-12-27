"""The rule this file exists to enforce: branch `b`'s started UI-test plan update is kept in its own
file, `<stateDir>/.flow_walker_state/open_ui_test_update/<quote(b, safe="")>.json`, as
`{"version": 1, "round": …, "written": …}`.
- An absent file reads as `None`; a document not in that shape is refused with a `ValueError` naming
  the file; nothing the store writes lands outside its directory; and the discard of a saved walk
  keeps the record.
- `plan_changes` is every new, changed and deleted file of the branch's plan, and no other file.
- `unfinished_update_paths` is the plan's paths only while `RU` is open in `HEAD` and the record
  names the round or cannot be decoded.
- `users_plan_changes` is every changed file of the plan with no record of the round, those that are
  not as `written` has them once the writer returned, and none while the run cannot tell.

Every file and repository is planted under `tmp_path`; every expected value is a literal written
from the rules.

Deliberately not covered:
- What `uncommitted_changes` counts as a change: `test_git_tracked.py`'s.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.graph_change import discard_walk
from devscene_flow_host.host.open_ui_test_update import (
    UiTestUpdate,
    UiTestUpdateStore,
    open_ui_test_update_path,
    plan_changes,
    plan_paths,
    unfinished_update_paths,
    users_plan_changes,
)
from devscene_flow_host.host.store import walk_state_path
from round_fixtures import commit, git, init_repo

_DIRECTORY: Final = ("state", ".flow_walker_state", "open_ui_test_update")
_FILE: Final = "feat%2Fx.json"
_BRANCH: Final = "feat_x"
_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
_FOLDER: Final = "state/ui_test_plans/feat_x/"
_TEST_1: Final = "state/ui_test_plans/feat_x/test_1.md"
_TEST_2: Final = "state/ui_test_plans/feat_x/test_2.md"
_TEST_3: Final = "state/ui_test_plans/feat_x/test_3.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
# `git hash-object` of "new\n".
_NEW: Final = "100644 3e757656cf36eca53338e520d134963a44f793f8"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _store(tmp_path: Path) -> UiTestUpdateStore:
    return UiTestUpdateStore(tmp_path, "state", "feat/x")


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _ledger(mark: str) -> str:
    return (
        "# Flow progress — feat_x   (engine: user_review, round 2)\n\n"
        f"## Fixes\n- [x] R3. Fixes\n- [{mark}] RU. UI tests\n"
    )


def _repo(tmp_path: Path, *, mark: str = " ", plan: bool = True) -> Path:
    root = tmp_path / "repo"
    init_repo(root)
    files = {_LEDGER: _ledger(mark), "src/app.py": "old\n"}
    if plan:
        files |= {_INDEX: "index\n", _TEST_1: "one\n", _TEST_2: "two\n"}
    commit(root, [_write(root, rel, text) for rel, text in files.items()], "one")
    return root


def _unfinished(root: Path, number: int = 2) -> tuple[str, ...]:
    return unfinished_update_paths(root, "state", _BRANCH, number)


# --- The store ---------------------------------------------------------------------------------


def test_the_file_is_under_the_open_ui_test_update_directory(tmp_path: Path) -> None:
    path = open_ui_test_update_path(tmp_path, "state", "feat/x")
    assert path == tmp_path.joinpath(*_DIRECTORY, _FILE)


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        open_ui_test_update_path(tmp_path, "state", "")
    assert str(raised.value) == "a walk's branch is empty"


def test_a_write_reads_back_and_the_next_replaces_it(tmp_path: Path) -> None:
    store = _store(tmp_path)
    assert store.read() is None
    store.write(2, None)
    assert store.read() == UiTestUpdate(round=2, written=None)
    file = tmp_path.joinpath(*_DIRECTORY, _FILE)
    assert file.read_text(encoding="utf-8") == '{"version": 1, "round": 2, "written": null}'
    store.write(2, {"a.md": "absent"})
    assert store.read() == UiTestUpdate(round=2, written={"a.md": "absent"})
    assert file.read_text(encoding="utf-8") == (
        '{"version": 1, "round": 2, "written": {"a.md": "absent"}}'
    )
    assert [path for path in tmp_path.rglob("*") if path.is_file()] == [file]


def test_an_update_that_changed_nothing_is_not_one_still_running(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(1, {})
    assert store.read() == UiTestUpdate(round=1, written={})


def test_a_path_that_is_not_utf8_reads_back(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(1, {"a\udcff.md": "absent"})
    assert store.read() == UiTestUpdate(round=1, written={"a\udcff.md": "absent"})


def test_clear_removes_the_record_and_a_second_clear_is_harmless(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(1, None)
    store.clear()
    assert store.read() is None
    store.clear()


def test_discarding_the_walk_keeps_the_record(tmp_path: Path) -> None:
    store = _store(tmp_path)
    store.write(1, None)
    walk = walk_state_path(tmp_path, "state", "feat/x", "user_review_ui_test_plan")
    walk.parent.mkdir(parents=True)
    walk.write_text("{}", encoding="utf-8")
    discard_walk(tmp_path, "state", "feat/x", ["user_review_ui_test_plan"])
    assert not walk.exists()
    assert store.read() == UiTestUpdate(round=1, written=None)


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b"", "not valid JSON"),
        (b"\xff", "not valid JSON"),
        (b"[]", "the document is not an object"),
        (b'{"round": 1, "written": null}', "the document has no version"),
        (b'{"version": 1, "written": null}', "the document has no round"),
        (b'{"version": 1, "round": 1}', "the document has no written"),
        (
            b'{"version": 1, "round": 1, "written": null, "b": 0}',
            'the document has an unexpected key "b"',
        ),
        (b'{"version": 2, "round": 1, "written": null}', "version 2 is not 1"),
        (b'{"version": true, "round": 1, "written": null}', "version true is not 1"),
        (b'{"version": 1, "round": "1", "written": null}', 'round "1" is not a positive integer'),
        (b'{"version": 1, "round": true, "written": null}', "round true is not a positive integer"),
        (b'{"version": 1, "round": 0, "written": null}', "round 0 is not a positive integer"),
        (b'{"version": 1, "round": 1, "written": []}', "written is neither null nor an object"),
        (
            b'{"version": 1, "round": 1, "written": {"a.md": null}}',
            'written\'s state of "a.md" is not a string',
        ),
    ],
)
def test_a_malformed_record_is_refused_naming_the_file(
    tmp_path: Path, data: bytes, reason: str
) -> None:
    path = tmp_path.joinpath(*_DIRECTORY, _FILE)
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    with pytest.raises(ValueError) as raised:
        _store(tmp_path).read()
    assert str(raised.value) == f"{path}: {reason}"


# --- The plan's files --------------------------------------------------------------------------


def test_the_plan_is_its_index_and_its_folder() -> None:
    assert plan_paths("state", _BRANCH) == (_INDEX, _FOLDER)


def test_a_new_a_changed_and_a_deleted_plan_file_are_changes(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    assert plan_changes(root, "state", _BRANCH) == {}
    _write(root, _INDEX, "new\n")
    (root / _TEST_1).unlink()
    _write(root, _TEST_3, "new\n")
    assert plan_changes(root, "state", _BRANCH) == {
        _TEST_1: "absent",
        _TEST_3: _NEW,
        _INDEX: _NEW,
    }


def test_a_plan_git_does_not_track_is_all_changes(tmp_path: Path) -> None:
    root = _repo(tmp_path, plan=False)
    _write(root, _INDEX, "new\n")
    _write(root, _TEST_1, "new\n")
    assert plan_changes(root, "state", _BRANCH) == {_TEST_1: _NEW, _INDEX: _NEW}


def test_a_file_outside_the_plan_is_no_change_of_it(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, "src/app.py", "new\n")
    _write(root, "state/ui_test_plans/feat_x2/test_1.md", "new\n")
    _write(root, "state/ui_test_plans/feat_x2_ui_test_plan.md", "new\n")
    assert plan_changes(root, "state", _BRANCH) == {}


# --- unfinished_update_paths -------------------------------------------------------------------


def test_a_started_update_is_unfinished_before_and_after_its_writer_returned(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    store = UiTestUpdateStore(root, "state", _BRANCH)
    store.write(2, None)
    assert _unfinished(root) == (_INDEX, _FOLDER)
    store.write(2, {_TEST_1: "absent"})
    assert _unfinished(root) == (_INDEX, _FOLDER)


def test_a_record_that_cannot_be_decoded_counts_as_a_started_update(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, "state/.flow_walker_state/open_ui_test_update/feat_x.json", "{")
    assert _unfinished(root) == (_INDEX, _FOLDER)


def test_a_record_of_another_round_is_no_started_update(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    UiTestUpdateStore(root, "state", _BRANCH).write(1, None)
    assert _unfinished(root) == ()


def test_a_persons_edit_with_no_record_is_no_started_update(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _write(root, _INDEX, "mine\n")
    assert _unfinished(root) == ()


@pytest.mark.parametrize("mark", ["x", "-"])
def test_an_update_resolved_in_head_is_finished_with_its_record_still_there(
    tmp_path: Path, mark: str
) -> None:
    root = _repo(tmp_path, mark=mark)
    UiTestUpdateStore(root, "state", _BRANCH).write(2, {})
    _write(root, _LEDGER, _ledger(" "))
    assert _unfinished(root) == ()


def test_a_tick_on_disk_alone_leaves_the_update_unfinished(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    UiTestUpdateStore(root, "state", _BRANCH).write(2, {})
    _write(root, _LEDGER, _ledger("x"))
    assert _unfinished(root) == (_INDEX, _FOLDER)


def test_nothing_is_unfinished_when_head_holds_no_ledger(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    UiTestUpdateStore(root, "state", _BRANCH).write(2, None)
    git(root, "rm", "-q", "--cached", "--", _LEDGER)
    git(root, "commit", "-q", "-m", "two")
    assert _unfinished(root) == ()


# --- users_plan_changes ------------------------------------------------------------------------


def _edited(tmp_path: Path) -> Path:
    """A planted repository with a changed, a new and a deleted plan file."""
    root = _repo(tmp_path)
    _write(root, _INDEX, "new\n")
    _write(root, _TEST_3, "new\n")
    (root / _TEST_1).unlink()
    _write(root, "src/app.py", "new\n")
    return root


def _users(root: Path) -> tuple[str, ...]:
    return users_plan_changes(root, "state", _BRANCH, 2)


def test_with_no_record_every_changed_plan_file_is_the_users(tmp_path: Path) -> None:
    assert _users(_repo(tmp_path / "clean")) == ()
    assert _users(_edited(tmp_path)) == (
        "state/ui_test_plans/feat_x/test_1.md",
        "state/ui_test_plans/feat_x/test_3.md",
        "state/ui_test_plans/feat_x_ui_test_plan.md",
    )


@pytest.mark.parametrize("written", [None, {_TEST_1: "absent", _TEST_3: _NEW, _INDEX: _NEW}])
def test_with_a_record_of_another_round_every_changed_plan_file_is_the_users(
    tmp_path: Path, written: dict[str, str] | None
) -> None:
    root = _edited(tmp_path)
    UiTestUpdateStore(root, "state", _BRANCH).write(1, written)
    assert _users(root) == (
        "state/ui_test_plans/feat_x/test_1.md",
        "state/ui_test_plans/feat_x/test_3.md",
        "state/ui_test_plans/feat_x_ui_test_plan.md",
    )


@pytest.mark.parametrize(
    ("written", "users"),
    [
        ({_TEST_1: "absent", _TEST_3: _NEW, _INDEX: _NEW}, ()),
        # The writer left another text, no file, and a file.
        (
            {_TEST_1: "absent", _TEST_3: _NEW, _INDEX: "100644 " + "0" * 40},
            ("state/ui_test_plans/feat_x_ui_test_plan.md",),
        ),
        (
            {_TEST_1: "absent", _TEST_3: "absent", _INDEX: _NEW},
            ("state/ui_test_plans/feat_x/test_3.md",),
        ),
        (
            {_TEST_1: _NEW, _TEST_3: _NEW, _INDEX: _NEW},
            ("state/ui_test_plans/feat_x/test_1.md",),
        ),
        # No entry, and an entry of a file that is back at `HEAD`.
        (
            {_TEST_2: _NEW, _INDEX: _NEW},
            ("state/ui_test_plans/feat_x/test_1.md", "state/ui_test_plans/feat_x/test_3.md"),
        ),
    ],
)
def test_after_the_return_a_file_not_as_the_writer_left_it_is_the_users(
    tmp_path: Path, written: dict[str, str], users: tuple[str, ...]
) -> None:
    root = _edited(tmp_path)
    UiTestUpdateStore(root, "state", _BRANCH).write(2, written)
    assert _users(root) == users


def test_while_the_writer_has_not_returned_no_change_is_the_users(tmp_path: Path) -> None:
    root = _edited(tmp_path)
    UiTestUpdateStore(root, "state", _BRANCH).write(2, None)
    assert _users(root) == ()


def test_with_a_record_that_cannot_be_decoded_no_change_is_the_users(tmp_path: Path) -> None:
    root = _edited(tmp_path)
    _write(root, "state/.flow_walker_state/open_ui_test_update/feat_x.json", "{")
    assert _users(root) == ()


def test_a_file_equal_to_head_in_the_form_git_stores_is_not_the_users(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    git(root, "config", "core.autocrlf", "input")
    (root / _TEST_1).write_bytes(b"one\r\n")
    (root / _TEST_2).write_bytes(b"mine\r\n")
    assert set(plan_changes(root, "state", _BRANCH)) == {_TEST_1, _TEST_2}
    assert _users(root) == ("state/ui_test_plans/feat_x/test_2.md",)
