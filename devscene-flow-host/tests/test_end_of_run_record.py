"""The rule this file exists to enforce: branch `b`'s record of what was uncommitted before the
first end-of-run fix is kept in its own file,
`<stateDir>/.flow_walker_state/end_of_run_checks/<quote(b, safe="")>.json`; no file is `None`, an
empty mapping is a record, a file that cannot be decoded is an empty mapping, and a path that is not
UTF-8 survives the round trip.

Every file is planted under `tmp_path`; every expected value is a literal written from the rules.

Deliberately not covered:
- `RefusalStore`'s lock, which the caller holds.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.host.end_of_run_record import EndOfRunRecord, end_of_run_record_path

_DIRECTORY = ("state", ".flow_walker_state", "end_of_run_checks")


def _record(tmp_path: Path, branch: str = "feat/x") -> EndOfRunRecord:
    return EndOfRunRecord(tmp_path, "state", branch)


def test_a_slash_is_encoded_under_the_records_own_directory(tmp_path: Path) -> None:
    assert end_of_run_record_path(tmp_path, "state", "feat/x") == (
        tmp_path / "state" / ".flow_walker_state" / "end_of_run_checks" / "feat%2Fx.json"
    )


def test_an_empty_branch_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        end_of_run_record_path(tmp_path, "state", "")
    assert str(raised.value) == "a walk's branch is empty"


def test_no_file_is_none(tmp_path: Path) -> None:
    assert _record(tmp_path).read() is None


def test_an_empty_mapping_is_a_record(tmp_path: Path) -> None:
    _record(tmp_path).write({})
    assert _record(tmp_path).read() == {}


def test_a_write_reads_back_and_replaces_the_one_before(tmp_path: Path) -> None:
    record = _record(tmp_path)
    record.write({"old.md": "absent"})
    record.write({"a b.md": "100644 0a1b", "gone.md": "absent"})
    assert _record(tmp_path).read() == {"a b.md": "100644 0a1b", "gone.md": "absent"}
    assert [path.name for path in tmp_path.joinpath(*_DIRECTORY).iterdir()] == ["feat%2Fx.json"]


def test_a_path_that_is_not_utf_8_keeps_its_bytes(tmp_path: Path) -> None:
    _record(tmp_path).write({os.fsdecode(b"caf\xe9/\xc3\xa9.md"): "absent"})
    changes = _record(tmp_path).read()
    assert changes is not None
    assert [os.fsencode(path) for path in changes] == [b"caf\xe9/\xc3\xa9.md"]


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"not json",
        b"\xff\xfe",
        b"[]",
        b'{"version": 1}',
        b'{"version": 2, "changes": {"a.md": "absent"}}',
        b'{"version": 1, "changes": ["a.md"]}',
        b'{"version": 1, "changes": {"a.md": 1}}',
    ],
)
def test_an_undecodable_file_is_an_empty_mapping(tmp_path: Path, raw: bytes) -> None:
    path = tmp_path.joinpath(*_DIRECTORY, "feat%2Fx.json")
    path.parent.mkdir(parents=True)
    path.write_bytes(raw)
    assert _record(tmp_path).read() == {}


def test_clear_removes_the_file_and_a_second_clear_is_harmless(tmp_path: Path) -> None:
    record = _record(tmp_path)
    record.write({"a.md": "absent"})
    record.clear()
    assert record.read() is None
    record.clear()
    assert record.read() is None


def test_branches_that_differ_only_by_a_slash_are_kept_apart(tmp_path: Path) -> None:
    _record(tmp_path, "feat/x").write({"a.md": "absent"})
    _record(tmp_path, "feat_x").write({"b.md": "absent"})
    _record(tmp_path, "feat%2Fx").write({"c.md": "absent"})
    assert _record(tmp_path, "feat/x").read() == {"a.md": "absent"}
    assert _record(tmp_path, "feat_x").read() == {"b.md": "absent"}
    _record(tmp_path, "feat/x").clear()
    assert _record(tmp_path, "feat%2Fx").read() == {"c.md": "absent"}
