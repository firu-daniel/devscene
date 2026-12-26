"""Reads the digest of the engine's graph files.

The rule: `read_graph_hash` has no bash reader to read as — the record is new with this branch,
which is why no `fw_*` or `pd_*` function is named here. It hashes, for each `(flow, path)` pair in
the order given, the bytes `flow`, `\\n`, the graph's canonical JSON and `\\n`, and returns
`sha256:` plus the lowercase hex digest. The canonical JSON is the parsed graph dumped with sorted
keys, no whitespace between tokens and non-ASCII kept, encoded as UTF-8, so a graph that is only
re-indented or re-ordered hashes the same. A missing file, non-UTF-8 text or text that is not JSON
is a `RecordError`; any other `OSError` propagates. It returns the digest and decides nothing about
what a changed one means to the run.

Deliberately not covered:
- Whether a file is a valid flow graph: GraphScene's `load_graph_file`, run by the command.
"""

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

GRAPH_HASH_ALGORITHM: Final = "sha256"


def _canonical(path: Path) -> bytes:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the graph file '{path}' does not exist") from None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as error:
        raise RecordError(f"{path}: not JSON ({error})") from None
    return json.dumps(parsed, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def read_graph_hash(graphs: Sequence[tuple[str, Path]]) -> str:
    digest = hashlib.new(GRAPH_HASH_ALGORITHM)
    for flow, path in graphs:
        digest.update(flow.encode("utf-8") + b"\n" + _canonical(path) + b"\n")
    return f"{GRAPH_HASH_ALGORITHM}:{digest.hexdigest()}"
