"""The rule this file exists to enforce: branch `b`'s walk of flow `f` is saved in its own file,
`<stateDir>/.flow_walker_state/<quote(f, safe="")>/<quote(b, safe="")>.json`, so one branch's or
one flow's walk is never read for another, a walk in the old per-branch layout is never read, and
nothing the store writes lands outside that directory. A flat file in the directory's place makes
the write raise an `OSError` and is left unchanged. `saved_walk_stamp` is the walk file's SHA-256
and its modification time in nanoseconds, joined by `:`, and `None` with no file.

Every file is planted under `tmp_path`; every expected path is a literal.
"""

import os
from pathlib import Path

import pytest
from graphscene import End, FileStateStore, WalkState

from devscene_flow_host.host.store import (
    legacy_walk_state_path,
    saved_walk_stamp,
    walk_state_path,
    walk_store,
)

_STATE = WalkState(
    flow="harness",
    node="done",
    awaiting="done",
    pending=End(binding="done", node="done", reports=(), passed=()),
    counters={},
    round_numbers={},
    open_round=None,
    prompts={},
    reports={},
    skipped={},
)


_FLOW = "task_plan_writing"


def test_a_plain_branch_is_its_own_file_name(tmp_path: Path) -> None:
    assert walk_state_path(tmp_path, "state", "feat_x", _FLOW) == (
        tmp_path / "state" / ".flow_walker_state" / "task_plan_writing" / "feat_x.json"
    )


def test_a_slash_is_encoded_rather_than_a_subdirectory(tmp_path: Path) -> None:
    assert walk_state_path(tmp_path, "state", "feat/x", _FLOW) == (
        tmp_path / "state" / ".flow_walker_state" / "task_plan_writing" / "feat%2Fx.json"
    )


def test_a_percent_is_encoded_so_the_encoding_is_injective(tmp_path: Path) -> None:
    assert walk_state_path(tmp_path, "state", "a%b", _FLOW) == (
        tmp_path / "state" / ".flow_walker_state" / "task_plan_writing" / "a%25b.json"
    )


def test_the_flow_is_encoded_like_the_branch(tmp_path: Path) -> None:
    assert walk_state_path(tmp_path, "state", "feat_x", "a/b%c") == (
        tmp_path / "state" / ".flow_walker_state" / "a%2Fb%25c" / "feat_x.json"
    )


def test_the_old_layout_path_is_the_flat_branch_file(tmp_path: Path) -> None:
    assert legacy_walk_state_path(tmp_path, "state", "feat/x") == (
        tmp_path / "state" / ".flow_walker_state" / "feat%2Fx.json"
    )


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        walk_state_path(tmp_path, "state", "", _FLOW)
    assert str(raised.value) == "a walk's branch is empty"


def test_an_empty_flow_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        walk_state_path(tmp_path, "state", "feat_x", "")
    assert str(raised.value) == "a walk's flow is empty"


def test_two_branches_have_two_walks(tmp_path: Path) -> None:
    walk_store(tmp_path, "state", "feat/a", _FLOW).write(_STATE)
    assert walk_store(tmp_path, "state", "feat/b", _FLOW).read() is None
    assert walk_store(tmp_path, "state", "feat/a", _FLOW).read() == _STATE


def test_two_flows_of_one_branch_have_two_walks(tmp_path: Path) -> None:
    walk_store(tmp_path, "state", "feat/a", _FLOW).write(_STATE)
    assert walk_store(tmp_path, "state", "feat/a", "task_setup").read() is None
    assert walk_store(tmp_path, "state", "feat/a", _FLOW).read() == _STATE


def test_an_old_layout_walk_is_not_read(tmp_path: Path) -> None:
    FileStateStore(legacy_walk_state_path(tmp_path, "state", "feat/a")).write(_STATE)
    assert (tmp_path / "state" / ".flow_walker_state" / "feat%2Fa.json").is_file()
    assert walk_store(tmp_path, "state", "feat/a", _FLOW).read() is None


def test_the_stamp_is_the_files_digest_and_its_modification_time(tmp_path: Path) -> None:
    assert saved_walk_stamp(tmp_path, "state", "feat/a", _FLOW) is None
    path = tmp_path / "state" / ".flow_walker_state" / "task_plan_writing" / "feat%2Fa.json"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"abc")
    # The SHA-256 test vector FIPS 180-2 publishes for `abc`.
    digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    os.utime(path, ns=(1_000, 5_000))
    assert saved_walk_stamp(tmp_path, "state", "feat/a", _FLOW) == f"{digest}:5000"
    os.utime(path, ns=(1_000, 7_000))
    assert saved_walk_stamp(tmp_path, "state", "feat/a", _FLOW) == f"{digest}:7000"


def test_everything_written_stays_inside_the_state_directory(tmp_path: Path) -> None:
    store = walk_store(tmp_path, "state", "feat/a", _FLOW)
    store.write(_STATE)
    with store.lock():
        pass
    directory = tmp_path / "state" / ".flow_walker_state"
    for path in tmp_path.rglob("*"):
        if path in directory.parents or path == directory:
            continue
        assert directory in path.parents, path
    assert {path.name for path in directory.iterdir()} == {"task_plan_writing"}
    assert {path.name for path in (directory / "task_plan_writing").iterdir()} == {
        "feat%2Fa.json",
        "feat%2Fa.json.lock",
    }


def test_a_flat_file_in_the_way_raises_and_is_left_unchanged(tmp_path: Path) -> None:
    flat = tmp_path / "state" / ".flow_walker_state"
    flat.parent.mkdir()
    flat.write_bytes(b"node: build\n")
    with pytest.raises(OSError):
        walk_store(tmp_path, "state", "feat/a", _FLOW).write(_STATE)
    assert flat.read_bytes() == b"node: build\n"
