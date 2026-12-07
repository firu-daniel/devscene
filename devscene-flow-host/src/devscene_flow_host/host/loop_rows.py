"""Each unit-loop row's parameters, keyed by the flow that runs it.

The rule: a loop row's `LoopRow` is declared once, here, from the cells of
`plugin/instructions/unit_loop_core.md` → `## Substitution table`'s row, and `LOOP_ROWS` maps each
loop flow to it. This module imports `host/entry_loop.py` and `records/ledger.py` only — never
`host/phases.py`, which imports it.

Deliberately not covered:
- A row's place in an engine's phase table: `host/phases.py`.
- Per-unit review: row `A` runs with its findings folder `None`, the review off.
"""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.records.ledger import IMPLEMENTATION_ENTRY

IMPLEMENTATION_FLOW: Final = "task_implementation"

TASK_ROW: Final = LoopRow(
    row="A",
    index="{state_dir}/story_plans/{branch}_story_plan.md",
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder=None,
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
    implementer_extras="Story index: {state_dir}/story_plans/{branch}_story_plan.md",
    ledger_entry=IMPLEMENTATION_ENTRY,
)

LOOP_ROWS: Final[Mapping[str, LoopRow]] = MappingProxyType({IMPLEMENTATION_FLOW: TASK_ROW})
