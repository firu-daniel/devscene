"""Each unit-loop row's parameters, keyed by the flow that runs it.

The rule: a loop row's `LoopRow` is declared once, here, from the cells of
`plugin/instructions/unit_loop_core.md` → `## Substitution table`'s row — `A`, `A1.5.3` and
`A2.3` — and `LOOP_ROWS` maps each loop flow to it. A review row's generator tokens carry
`plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup`'s `<story_path>` and
the review's index and findings-folder paths. This module imports `host/entry_loop.py` and
`records/ledger.py` only — never `host/phases.py`, which imports it.

Deliberately not covered:
- A row's place in an engine's phase table: `host/phases.py`.
- Per-unit review: every row runs with its findings folder `None`, the review off.
"""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow, ReviewGenerator
from devscene_flow_host.records.ledger import (
    ARCHITECTURE_REVIEW_ENTRIES,
    IMPLEMENTATION_ENTRY,
    PARITY_REVIEW_ENTRIES,
)

IMPLEMENTATION_FLOW: Final = "task_implementation"
PARITY_REVIEW_FLOW: Final = "task_parity_review"
ARCHITECTURE_REVIEW_FLOW: Final = "task_architecture_review"

_STORY_PATH: Final = "{state_dir}/story_plans/{branch}_story_plan.md"

TASK_ROW: Final = LoopRow(
    row="A",
    index=_STORY_PATH,
    detail_file="{state_dir}/task_plans/{branch}/task_{k}_plan.md",
    word="Task",
    heading_in_index=False,
    commit_unit="task",
    findings_folder=None,
    review_first_line="Review the in-progress task.",
    unit_label="Task {k}",
    implementer_extras=f"Story index: {_STORY_PATH}",
    ledger_entry=IMPLEMENTATION_ENTRY,
)

_PARITY_INDEX: Final = "{state_dir}/business_parity_branch_reviews/{branch}_parity_review.md"
_PARITY_FINDINGS: Final = "{state_dir}/business_parity_branch_reviews/{branch}_parity_review/"

PARITY_ROW: Final = LoopRow(
    row="A1.5",
    index=_PARITY_INDEX,
    detail_file=_PARITY_FINDINGS + "finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Item {n}",
    ledger_entry=PARITY_REVIEW_ENTRIES[1],
    generator=ReviewGenerator(
        agent="business-parity-reviewer",
        step="parity-review",
        label="the parity review",
        review_entry=PARITY_REVIEW_ENTRIES[0],
        tokens=(
            ("story_path", _STORY_PATH),
            ("parity_review_path", _PARITY_INDEX),
            ("parity_review_findings_dir", _PARITY_FINDINGS),
        ),
    ),
)

_ARCH_INDEX: Final = "{state_dir}/architecture_branch_reviews/{branch}_arch_review.md"
_ARCH_FINDINGS: Final = "{state_dir}/architecture_branch_reviews/{branch}_arch_review/"

ARCHITECTURE_ROW: Final = LoopRow(
    row="A2",
    index=_ARCH_INDEX,
    detail_file=_ARCH_FINDINGS + "finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Item {n}",
    ledger_entry=ARCHITECTURE_REVIEW_ENTRIES[1],
    generator=ReviewGenerator(
        agent="architecture-reviewer",
        step="arch-review",
        label="the architecture review",
        review_entry=ARCHITECTURE_REVIEW_ENTRIES[0],
        tokens=(
            ("story_path", _STORY_PATH),
            ("arch_review_path", _ARCH_INDEX),
            ("arch_review_findings_dir", _ARCH_FINDINGS),
        ),
    ),
)

LOOP_ROWS: Final[Mapping[str, LoopRow]] = MappingProxyType(
    {
        IMPLEMENTATION_FLOW: TASK_ROW,
        PARITY_REVIEW_FLOW: PARITY_ROW,
        ARCHITECTURE_REVIEW_FLOW: ARCHITECTURE_ROW,
    }
)
