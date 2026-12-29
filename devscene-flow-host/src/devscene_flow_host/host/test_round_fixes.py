"""Row `E.3`, the fixes of one failed round of a task run's interactive tests: `test_round_fix_row`,
the round's `LoopRow`, and `names_test_round_fix`, whether a park's unit is one of its fixes.

The rule:
- `test_round_fix_row(number)` is row `E.3` of `plugin/instructions/unit_loop_core.md` →
  `## Substitution table` over round `number`'s merged list, `records/ui_test_rounds.py` →
  `merged_index_path`, whose `ValueError` for a round below 1 propagates. A finding's file is the
  one that list points at.
- It has no findings folder: in a task run these fixes are not reviewed one by one.
- It owns no ledger entry and has no generator: the tests' own graph ticks `E`.
- `park_label` carries the round, because every round has a Finding 1 and one folder of questions
  serves them all: without it an old answer would reach another round's finding.
- `names_test_round_fix(number)` holds for that `park_label` of round `number` with any `{k}` of
  `[A-Za-z0-9.]+`, and for nothing else.
- It imports `host/entry_loop.py` and `records/` only, so that `host/phases.py` can import it.

Deliberately not covered:
- Which round is at work: `records/ui_test_rounds.py` → `read_test_round`.
- When the row runs: its callers'.
"""

import re
from collections.abc import Callable
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.records.ui_test_rounds import merged_index_path

TEST_ROUND_FIXES_FLOW: Final = "task_interactive_test_fixes"

_PARK_LABEL: Final = "Finding {k} of round {number} of the interactive tests"
_FINDING_ID: Final = "[A-Za-z0-9.]+"


def test_round_fix_row(number: int) -> LoopRow:
    return LoopRow(
        row="E",
        # The two literals stay for `loop_path` to fill.
        index=merged_index_path("{state_dir}", "{branch}", number),
        detail_file="",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=None,
        review_first_line="Review the in-progress review item.",
        unit_label="Finding {n}",
        park_label=_PARK_LABEL.format(k="{k}", number=number),
        detail_in_index=True,
    )


def names_test_round_fix(number: int) -> Callable[[str], bool]:
    name = re.compile(_PARK_LABEL.format(k=_FINDING_ID, number=re.escape(str(number))))
    return lambda unit: name.fullmatch(unit) is not None
