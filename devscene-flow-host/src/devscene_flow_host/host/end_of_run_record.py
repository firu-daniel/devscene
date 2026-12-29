"""What was uncommitted before the end-of-run step's first fix: the host's own per-branch file;
`unfinished_end_of_run` and `unfinished_docs_end_of_run`, whether a finished user-review round or a
finished docs catalog run still owes that step a commit; and `left_by_an_older_run`, whether the
file is not the round's that `HEAD`'s ledger names.

Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/end_of_run_checks/<quote(b, safe="")>.json`. It holds
a `RecordedTree`: the commit `HEAD` named when it was written, and `records/git_tracked.py` →
`uncommitted_changes`'s mapping, path to fingerprint, as given.

The rule:
- No file reads as `None`: no fix was started. An empty mapping is a record too: the tree was clean.
- A file that cannot be decoded, one whose `head` is not a string included, reads as no commit and
  an empty mapping, so every uncommitted change counts as the fix's and none is left uncommitted. An
  `OSError` other than a missing file propagates.
- A path that is not UTF-8 keeps its bytes: JSON's ASCII escapes carry `os.fsdecode`'s surrogates.
- Every write and clear happens while the caller holds `RefusalStore`'s lock; this module takes no
  lock of its own. `read` takes none, because `write` replaces the file whole.
- `unfinished_end_of_run` is true while the ledger `HEAD` holds, never the one on disk, has
  `ROUND_COMPLETE_ENTRY` resolved and the branch's record exists, an undecodable one included: the
  record exists only while a fix, or an answer to one, is owed a commit. While `R5` is open, or
  `HEAD` has no ledger, a record is a task run's or an older round's and does not count.
- `unfinished_docs_end_of_run` is true while the checklist `HEAD` holds, never the one on disk, has
  an entry and no open one, and the branch's record exists, an undecodable one included. The ledger
  is never read. No checklist at `HEAD` is false; one that is not UTF-8 is a `RecordError`.
- `left_by_an_older_run` is asked at the end of a round. It compares the ledger the record's commit
  holds with `HEAD`'s, and is true when that commit holds none, when the two headers differ, or when
  `ROUND_COMPLETE_ENTRY` is not resolved there: a round's own record is always written after its
  `R5` is committed. It is false with no record. A `RecordError` of git or of a ledger propagates.

**What cannot be told apart:**
- While the record exists, any other uncommitted edit cannot be told from the step's own, so it does
  not park the launch either; that cost is accepted.
- Nothing shows whose a record is when it cannot be decoded, or when the repository no longer holds
  its commit. `left_by_an_older_run` is false for both, so such a record is kept.

Deliberately not covered:
- When the record is written or cleared, and which changes are a fix's: the end-of-run step's.
- Removing a finished branch's file.
- The working-tree check that parks on other edits: `host/engine_run.py` and the setup row's.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_CHECKLIST
from devscene_flow_host.records.docs_checklist import checklist_entries
from devscene_flow_host.records.git_tracked import committed_text, holds_commit
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    ROUND_COMPLETE_ENTRY,
    read_committed_ledger_entries,
    read_ledger_at_commit,
)

END_OF_RUN_DIRECTORY: Final = "end_of_run_checks"
_VERSION: Final = 1


def end_of_run_record_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / END_OF_RUN_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


@dataclass(frozen=True)
class RecordedTree:
    """`head` is `None` only for a file that could not be decoded. `parked` is true when the step
    wrote it after its question, with nothing of a fix left to commit."""

    head: str | None
    changes: Mapping[str, str]
    parked: bool = False


class EndOfRunRecord:
    """Branch `branch`'s record of the tree before the first fix."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = end_of_run_record_path(repo_root, state_dir, branch)

    def read(self) -> RecordedTree | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        return _decode(raw)

    def write(self, tree: RecordedTree) -> None:
        document = {
            "version": _VERSION,
            "head": tree.head,
            "changes": dict(tree.changes),
            "parked": tree.parked,
        }
        replace_file(self._path, json.dumps(document).encode("ascii"))

    def clear(self) -> None:
        self._path.unlink(missing_ok=True)


def unfinished_end_of_run(repo_root: Path, state_dir: str, branch: str) -> bool:
    marks = {e.id: e.mark for e in read_committed_ledger_entries(repo_root, state_dir, branch)}
    return (
        marks.get(ROUND_COMPLETE_ENTRY) in RESOLVED_VALUES
        and EndOfRunRecord(repo_root, state_dir, branch).read() is not None
    )


def unfinished_docs_end_of_run(repo_root: Path, state_dir: str, branch: str) -> bool:
    text = committed_text(repo_root, DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch))
    entries = checklist_entries(text or "")
    return (
        bool(entries)
        and all(entry.ticked for entry in entries)
        and EndOfRunRecord(repo_root, state_dir, branch).read() is not None
    )


def left_by_an_older_run(repo_root: Path, state_dir: str, branch: str) -> bool:
    record = EndOfRunRecord(repo_root, state_dir, branch).read()
    if record is None or record.head is None or not holds_commit(repo_root, record.head):
        return False
    then = read_ledger_at_commit(repo_root, state_dir, branch, record.head)
    now = read_ledger_at_commit(repo_root, state_dir, branch, "HEAD")
    if then is None or now is None or then.header != now.header:
        return True
    marks = {entry.id: entry.mark for entry in then.entries}
    return marks.get(ROUND_COMPLETE_ENTRY) not in RESOLVED_VALUES


def _decode(raw: bytes) -> RecordedTree:
    undecodable = RecordedTree(None, {})
    try:
        document = json.loads(raw.decode("utf-8"))
    except ValueError:
        return undecodable
    if not isinstance(document, dict) or document.get("version") != _VERSION:
        return undecodable
    head, changes = document.get("head"), document.get("changes")
    if not isinstance(head, str) or not isinstance(changes, dict):
        return undecodable
    if not all(isinstance(value, str) for value in changes.values()):
        return undecodable
    return RecordedTree(head, changes, parked=document.get("parked") is True)
