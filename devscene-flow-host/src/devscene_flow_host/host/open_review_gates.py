"""What an unfinished Run gates step of a user-review round left: the files it may have modified,
and whether it started a test fix that has not landed.

The rule: both answers are read from `HEAD`, never from the disk. A `RecordError` propagates.
- `unfinished_gate_paths` is, while `RG` is open in `HEAD`'s ledger, the files of the gate round `j`
  that `host/gate_rounds.py` → `resolve_gate_round` gives under `review_gate_key(number)`:
  `test_fix_plan_path`, `test_fix_findings_dir` and `test_fix_review_folder` of `j`, in that order,
  the last two ending in `/`. Otherwise it is `()`: with `RG` resolved in `HEAD`, or absent there,
  or no ledger in `HEAD`. A mark on disk decides nothing.
- `unfinished_gate_fix` is `False` unless `RG` is open in `HEAD`'s ledger, and `False` when `HEAD`
  holds no test fix plan index of `review_gate_key(number)`. Otherwise `j` is the highest-numbered
  such index `HEAD` holds, and the answer is `host/fix_item_entry.py` → `unfinished_fix` over
  `host/fix_loop.py` → `review_gate_fix_row(number, j)`. A task run's indices change nothing.

**What cannot be told apart:** while `RG` is open, a person's uncommitted edit of the round's test
fix plan does not park the launch either, and is written over by the next answer-mode writer.

Deliberately not covered:
- Restoring the files, and committing them: the callers'.
- The working-tree check that parks on other edits: the callers'.
- The ledger's own tick: `host/fix_item_entry.py` → `reopen_uncommitted_tick`.
- The gate lane, which is untracked.
"""

from pathlib import Path, PurePosixPath

from devscene_flow_host.host.fix_item_entry import unfinished_fix
from devscene_flow_host.host.fix_loop import review_gate_fix_row
from devscene_flow_host.host.gate_rounds import resolve_gate_round
from devscene_flow_host.records.git_tracked import committed_files
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    USER_REVIEW_RUN_GATES_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.test_fix_plans import (
    list_fix_plan_indices,
    review_gate_key,
    test_fix_findings_dir,
    test_fix_plan_path,
    test_fix_review_folder,
)


def unfinished_gate_paths(
    repo_root: Path, state_dir: str, branch: str, number: int
) -> tuple[str, ...]:
    if not _gates_open(repo_root, state_dir, branch):
        return ()
    gate_key = review_gate_key(number)
    j = resolve_gate_round(repo_root, state_dir, branch, gate_key).number
    return (
        test_fix_plan_path(state_dir, branch, gate_key, j),
        test_fix_findings_dir(state_dir, branch, gate_key, j),
        test_fix_review_folder(state_dir, branch, gate_key, j),
    )


def unfinished_gate_fix(repo_root: Path, state_dir: str, branch: str, number: int) -> bool:
    if not _gates_open(repo_root, state_dir, branch):
        return False
    gate_key = review_gate_key(number)
    directory = PurePosixPath(test_fix_plan_path(state_dir, branch, gate_key, 1)).parent
    held = frozenset(committed_files(repo_root, f"{directory.as_posix()}/"))
    committed = [
        index.number
        for index in list_fix_plan_indices(repo_root, state_dir, branch, gate_key)
        if index.rel in held
    ]
    if not committed:
        return False
    return unfinished_fix(repo_root, state_dir, branch, review_gate_fix_row(number, max(committed)))


def _gates_open(repo_root: Path, state_dir: str, branch: str) -> bool:
    return any(
        entry.id == USER_REVIEW_RUN_GATES_ENTRY and entry.mark == OPEN_VALUE
        for entry in read_committed_ledger_entries(repo_root, state_dir, branch)
    )
