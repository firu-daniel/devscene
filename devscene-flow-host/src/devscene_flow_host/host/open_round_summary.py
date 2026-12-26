"""`unfinished_summary_paths`: the run summary file the run driver's completion step, or the session
of a flow typed in a terminal, may leave modified when it dies after writing a user-review round's
section and before the commit that ticks `R5`.

The rule: the answer is read from `HEAD`, never from the disk. It is the repo-relative path of
`records/run_reports.py` → `run_summary_path` while the ledger `HEAD` holds has
`REVIEW_DIGEST_ENTRY` resolved and `ROUND_COMPLETE_ENTRY` open, and `()` otherwise, a `HEAD` with no
ledger included. A `RecordError` propagates.

**What cannot be told apart:** in that window a person's uncommitted edit of the file cannot be told
from the step's or the session's own, so it does not park the launch either; that cost is accepted.

Deliberately not covered:
- Writing the section and committing it: `host/run_complete_step.py`'s, or that session's.
- The working-tree check that parks on other edits, and the use of the path: `host/engine_run.py`
  and the setup row's.
"""

from pathlib import Path

from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    RESOLVED_VALUES,
    REVIEW_DIGEST_ENTRY,
    ROUND_COMPLETE_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.run_reports import run_summary_path


def unfinished_summary_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    marks = {e.id: e.mark for e in read_committed_ledger_entries(repo_root, state_dir, branch)}
    if (
        marks.get(REVIEW_DIGEST_ENTRY) in RESOLVED_VALUES
        and marks.get(ROUND_COMPLETE_ENTRY) == OPEN_VALUE
    ):
        return (run_summary_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix(),)
    return ()
