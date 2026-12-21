"""The files an unfinished Run gates step of a user-review round may have left modified.

The rule: `unfinished_gate_paths` is, while `RG` is open in `HEAD`'s ledger, the files of the gate
round `j` that `host/gate_rounds.py` → `resolve_gate_round` gives under `review_gate_key(number)`:
`test_fix_plan_path`, `test_fix_findings_dir` and `test_fix_review_folder` of `j`, in that order,
the last two ending in `/`. Otherwise it is `()`: with `RG` resolved in `HEAD`, or absent there, or
no ledger in `HEAD`. A mark on disk decides nothing. A `RecordError` propagates.

**What cannot be told apart:** while `RG` is open, a person's uncommitted edit of the round's test
fix plan does not park the launch either, and is written over by the next answer-mode writer.

Deliberately not covered:
- Restoring the files, and committing them: the callers'.
- The ledger's own tick: `host/fix_item_entry.py` → `reopen_uncommitted_tick`.
- The gate lane, which is untracked.
"""

from pathlib import Path

from devscene_flow_host.host.gate_rounds import resolve_gate_round
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    USER_REVIEW_RUN_GATES_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.test_fix_plans import (
    review_gate_key,
    test_fix_findings_dir,
    test_fix_plan_path,
    test_fix_review_folder,
)


def unfinished_gate_paths(
    repo_root: Path, state_dir: str, branch: str, number: int
) -> tuple[str, ...]:
    committed = read_committed_ledger_entries(repo_root, state_dir, branch)
    if not any(
        entry.id == USER_REVIEW_RUN_GATES_ENTRY and entry.mark == OPEN_VALUE for entry in committed
    ):
        return ()
    gate_key = review_gate_key(number)
    j = resolve_gate_round(repo_root, state_dir, branch, gate_key).number
    return (
        test_fix_plan_path(state_dir, branch, gate_key, j),
        test_fix_findings_dir(state_dir, branch, gate_key, j),
        test_fix_review_folder(state_dir, branch, gate_key, j),
    )
