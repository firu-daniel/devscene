"""The fix of a user-review round's interactive tests that a typed drive started and did not land:
whether a headless drive finds one, and the end of its record once it is put back.

The rule: a headless drive makes no such fix. Its setup row marks an open `R4` skipped and commits
that, and its round Run gates row restores the run copy, so the sign of the fix lasts from the
first until the second and ends with it. The sign is `host/open_fix.py` → `OpenFixStore`'s record.
- `unfinished_test_round_fix` is `False` once `RG` is resolved in `HEAD`'s ledger, when
  `read_review_test_round` of round `number` names no list in `fixing`, and when the list or the
  UI-test plan cannot be read. `fixing` does not depend on `R4`'s mark. Otherwise it answers over
  `review_test_round_fix_row` of the last failed test round:
  - with `R4` open in `HEAD`, `host/fix_item_entry.py` → `unfinished_fix`'s answer. When that is
    `True` and the record can be decoded but names no open finding of the list, it first writes the
    first open finding's `park_unit`, so that the sign outlasts the commit of the mark;
  - with `R4` marked in `HEAD`, `True` when the record is the `park_unit` of an open finding of the
    list, or cannot be decoded. An uncommitted review file is no sign then, because a restore
    keeps it.
- `clear_restored_test_round_fix` clears the record when `names_a_review_test_round_fix` holds for
  it or it cannot be decoded, and leaves any other. The caller calls it once the run copy is
  restored.
- Both write and clear while they hold `RefusalStore`'s lock. Any other `RecordError` propagates.

**What cannot be told apart:** a person's uncommitted edit made before the restore is dropped with
the started fix, as in the round's other fixes. One made after it is not.

Deliberately not covered:
- Restoring the run copy: `host/review_gate_fixes.py` → `start_round_fixes`.
- A drive typed in a terminal, whose fixes' row goes on with the fix itself.
"""

from pathlib import Path

from devscene_flow_host.host.entry_loop import park_unit
from devscene_flow_host.host.fix_item_entry import unfinished_fix
from devscene_flow_host.host.open_fix import OpenFixStore
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.test_round_fixes import (
    names_a_review_test_round_fix,
    review_test_round_fix_row,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    REVIEW_QA_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.readiness import read_committed_readiness
from devscene_flow_host.records.ui_test_rounds import read_review_test_round


def unfinished_test_round_fix(repo_root: Path, state_dir: str, branch: str, number: int) -> bool:
    committed = read_committed_ledger_entries(repo_root, state_dir, branch)
    marks = {entry.id: entry.mark for entry in committed}
    if marks.get(USER_REVIEW_RUN_GATES_ENTRY) in RESOLVED_VALUES:
        return False
    try:
        test_round = read_review_test_round(repo_root, state_dir, branch, number)
    except RecordError:
        return False
    if test_round.fixing is None:
        return False
    row = review_test_round_fix_row(number, test_round.last_failed)
    units = [
        park_unit(row, entry)
        for entry in read_committed_readiness(repo_root, test_round.fixing)
        if entry.open
    ]
    store = OpenFixStore(repo_root, state_dir, branch)
    if marks.get(REVIEW_QA_ENTRY) in RESOLVED_VALUES:
        try:
            return store.read() in units
        except ValueError:
            return True
    if not unfinished_fix(repo_root, state_dir, branch, row):
        return False
    with RefusalStore(repo_root, state_dir, branch).lock():
        try:
            recorded = store.read() in units
        except ValueError:
            recorded = True
        if not recorded:
            store.write(units[0])
    return True


def clear_restored_test_round_fix(repo_root: Path, state_dir: str, branch: str) -> None:
    store = OpenFixStore(repo_root, state_dir, branch)
    with RefusalStore(repo_root, state_dir, branch).lock():
        try:
            unit = store.read()
        except ValueError:
            store.clear()
            return
        if unit is not None and names_a_review_test_round_fix(unit):
            store.clear()
