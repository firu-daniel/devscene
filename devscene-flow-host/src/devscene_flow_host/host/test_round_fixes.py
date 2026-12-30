"""Row `E.3`, the fixes of one failed round of the interactive tests, for the two flows that have
one: `test_round_fix_row`, a task run's `LoopRow`, `review_test_round_fix_row`, a user-review
round's, and for each row whether a park's unit is one of its fixes.

The rule:
- Both rows are row `E.3` of `plugin/instructions/unit_loop_core.md` → `## Substitution table`
  over test round `number`'s merged list, `records/ui_test_rounds.py` → `merged_index_path`, whose
  `ValueError` for a round below 1 propagates. A finding's file is the one that list points at.
- Neither owns a ledger entry or has a generator: the tests' own graph ticks the entry.
- A task run's row has no findings folder: there these fixes are not reviewed one by one.
- A user-review round's row has one, because there each fix is reviewed before it is committed. It
  is `item_<N>/`, `<N>` being the finding's place in the list, in `records/ui_test_rounds.py` →
  `test_fix_reviews_folder`.
- `park_label` carries the test round, because every round has a Finding 1 and one folder of
  questions serves them all: without it an old answer would reach another round's finding. A
  user-review round's label carries that round's number too, so that its findings are told from a
  task run's and from another user-review round's.
- `names_test_round_fix(number)` holds for a task run's `park_label` of round `number` with any
  `{k}` of `[A-Za-z0-9.]+`, and for nothing else.
- `names_review_test_round_fix(review_round, number)` holds in the same way for a user-review
  round's `park_label` of those two numbers alone; a recorded unit is judged by it.
  `names_a_review_test_round_fix` holds for that label with any two numbers; an answered question
  is judged by it, so that one about a landed finding of an older test round is seen to be finished.
- It imports `host/entry_loop.py` and `records/` only, so that `host/phases.py` can import it.

Deliberately not covered:
- Which round is at work: `records/ui_test_rounds.py` → `read_test_round` and
  `read_review_test_round`.
- When a row runs: its callers'.
"""

import re
from collections.abc import Callable
from dataclasses import replace
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.records.ui_test_rounds import merged_index_path, test_fix_reviews_folder

TEST_ROUND_FIXES_FLOW: Final = "task_interactive_test_fixes"
REVIEW_TEST_ROUND_FIXES_FLOW: Final = "user_review_interactive_test_fixes"

_PARK_LABEL: Final = "Finding {k} of round {number} of the interactive tests"
_REVIEW_PARK_LABEL: Final = _PARK_LABEL + " of user-review round {review_round}"
_FINDING_ID: Final = "[A-Za-z0-9.]+"
_ANY_REVIEW_FIX: Final = re.compile(
    _REVIEW_PARK_LABEL.format(k=_FINDING_ID, number="[0-9]+", review_round="[0-9]+")
)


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


def review_test_round_fix_row(review_round: int, number: int) -> LoopRow:
    return replace(
        test_round_fix_row(number),
        row="QA",
        findings_folder=test_fix_reviews_folder("{state_dir}", "{branch}", number) + "item_{n}/",
        park_label=_REVIEW_PARK_LABEL.format(k="{k}", number=number, review_round=review_round),
    )


def names_test_round_fix(number: int) -> Callable[[str], bool]:
    name = re.compile(_PARK_LABEL.format(k=_FINDING_ID, number=re.escape(str(number))))
    return lambda unit: name.fullmatch(unit) is not None


def names_review_test_round_fix(review_round: int, number: int) -> Callable[[str], bool]:
    name = re.compile(
        _REVIEW_PARK_LABEL.format(
            k=_FINDING_ID,
            number=re.escape(str(number)),
            review_round=re.escape(str(review_round)),
        )
    )
    return lambda unit: name.fullmatch(unit) is not None


def names_a_review_test_round_fix(unit: str) -> bool:
    return _ANY_REVIEW_FIX.fullmatch(unit) is not None
