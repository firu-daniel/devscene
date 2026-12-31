"""The rule this file exists to enforce: `read_graph_hash` digests each `(flow, path)` pair in the
order given as `flow`, `\\n`, the graph's canonical JSON and `\\n`, so a graph only re-indented or
re-ordered hashes the same, a changed value or a swapped pair order hashes differently, and a
missing, non-UTF-8 or non-JSON graph file is a `RecordError` with one exact message.

Every graph is planted under `tmp_path`; every expected value is written from the rules in the task
plan, never taken from the output of the code under test. The literal digest was computed once by
hand with `hashlib.sha256` over the exact bytes `b'planning\\n{"a":"x","b":1}\\n'`.

Deliberately not covered:
- An `OSError` other than a missing file, which propagates unwrapped: no portable way to plant one
  under `tmp_path`.
"""

from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.graph_hash import read_graph_hash


def _plant(root: Path, name: str, data: bytes) -> Path:
    path = root / name
    path.write_bytes(data)
    return path


def test_a_two_key_graph_hashes_to_its_hand_computed_digest(tmp_path: Path) -> None:
    graph = _plant(tmp_path, "planning.json", b'{\n  "b": 1,\n  "a": "x"\n}\n')
    assert read_graph_hash([("planning", graph)]) == (
        "sha256:9aa3f02b50bee50cc5e447925d7e396f803263930f0d5418feb65293fced30f4"
    )


def test_indentation_and_key_order_do_not_change_the_digest(tmp_path: Path) -> None:
    first = _plant(tmp_path, "first.json", b'{"nodes": {"a": 1, "b": [1, 2]}, "start": "a"}')
    second = _plant(
        tmp_path,
        "second.json",
        b'{\n    "start": "a",\n    "nodes": {\n        "b": [1, 2],\n        "a": 1\n    }\n}\n',
    )
    assert read_graph_hash([("planning", first)]) == read_graph_hash([("planning", second)])


def test_changing_one_value_changes_the_digest(tmp_path: Path) -> None:
    first = _plant(tmp_path, "first.json", b'{"start": "a"}')
    second = _plant(tmp_path, "second.json", b'{"start": "b"}')
    assert read_graph_hash([("planning", first)]) != read_graph_hash([("planning", second)])


def test_swapping_the_pair_order_changes_the_digest(tmp_path: Path) -> None:
    one = _plant(tmp_path, "one.json", b'{"start": "a"}')
    two = _plant(tmp_path, "two.json", b'{"start": "b"}')
    assert read_graph_hash([("one", one), ("two", two)]) != read_graph_hash(
        [("two", two), ("one", one)]
    )


def test_a_missing_graph_file_raises(tmp_path: Path) -> None:
    path = tmp_path / "absent.json"
    with pytest.raises(RecordError) as raised:
        read_graph_hash([("planning", path)])
    assert str(raised.value) == f"the graph file '{path}' does not exist"


def test_a_graph_file_that_is_not_utf8_raises(tmp_path: Path) -> None:
    path = _plant(tmp_path, "planning.json", b'{"start": "\xff"}')
    with pytest.raises(RecordError) as raised:
        read_graph_hash([("planning", path)])
    assert str(raised.value) == f"{path}: not UTF-8 text"


def test_a_graph_file_that_is_not_json_raises(tmp_path: Path) -> None:
    path = _plant(tmp_path, "planning.json", b"not json")
    with pytest.raises(RecordError) as raised:
        read_graph_hash([("planning", path)])
    assert str(raised.value) == f"{path}: not JSON (Expecting value: line 1 column 1 (char 0))"
