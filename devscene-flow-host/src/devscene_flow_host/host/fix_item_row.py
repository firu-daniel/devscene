"""Row `UR-A`, the fixes of one user-review round: `fix_item_row`, the round's `LoopRow`, and
`names_fix`, whether a park's unit is one of its fixes.

The rule:
- `fix_item_row(number)` is row `UR-A` of `plugin/instructions/unit_loop_core.md` →
  `## Substitution table` over round `number`'s fix plan, its paths built from
  `records/branch_artifacts.py`'s. The index and its folder carry the round's suffix
  (`records/review_rounds.py` → `round_suffix`, whose `ValueError` propagates).
- The findings folder carries no suffix in any round: the later steps of a flow typed in a terminal
  read `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup`'s
  `<per_item_findings_root>`, which has none.
- `park_label` carries the round, because every round has a Finding 1 and one clarification folder
  serves them all.
- `park_note` is `loop_templates/fix_item_note.md`.
- `names_fix(unit)` holds for a `park_label` text of any round and for nothing else, such as the
  text a park carries when no entry is open.

Deliberately not covered:
- Which round is the active one: `records/review_rounds.py` → `active_review_round`.
- Matching an answer to its fix: `host/fix_item_answers.py`.
"""

import re
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.loop_prompts import FIX_ITEM_NOTE_TEMPLATE
from devscene_flow_host.records.branch_artifacts import FIX_ITEM_REVIEWS, REVIEW_FIX_PLAN
from devscene_flow_host.records.ledger import FIX_IMPLEMENTATION_ENTRY
from devscene_flow_host.records.review_rounds import round_suffix

FIX_ITEMS_FLOW: Final = "user_review_fixes"

_PARK_LABEL: Final = "Finding {k} of user-review round "
_FIX_NAME: Final = re.compile(_PARK_LABEL.format(k="[A-Za-z0-9.]+") + "[0-9]+")


def fix_item_row(number: int) -> LoopRow:
    # Not `.format`: `{state_dir}` and `{branch}` stay for `loop_path` to fill.
    plan = REVIEW_FIX_PLAN.replace("{suffix}", round_suffix(number))
    return LoopRow(
        row="A",
        index=f"{plan}.md",
        detail_file=plan + "/finding_{k}.md",
        word="Finding",
        heading_in_index=True,
        commit_unit="review_item",
        findings_folder=FIX_ITEM_REVIEWS + "item_{k}/",
        review_first_line="Review the in-progress task.",
        unit_label="Item {k}",
        ledger_entry=FIX_IMPLEMENTATION_ENTRY,
        park_label=f"{_PARK_LABEL}{number}",
        severity_prefix=True,
        park_note=FIX_ITEM_NOTE_TEMPLATE,
    )


def names_fix(unit: str) -> bool:
    return _FIX_NAME.fullmatch(unit) is not None
