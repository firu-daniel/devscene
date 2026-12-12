"""Each unit-loop row's parameters, keyed by the flow that runs it.

The rule: a loop row's `LoopRow` is declared once, here, from the cells of
`plugin/instructions/unit_loop_core.md` → `## Substitution table`'s row — `A`, `A1.5.3`,
`A2.3`, `C` and `C2.4` — and `LOOP_ROWS` maps each loop flow to it. A review row's generator
tokens carry `plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup`'s
`<story_path>` and the review's index and findings-folder paths — row `C`'s also
`<task_prompt_path>` and `<per_task_findings_root>`, and its meta-review's the index, the
findings folder, `<story_path>` and `<review_plan_review_folder>`; row `C2.4`'s also
`<task_prompt_path>` and `<code_review_path>`, and its meta-review's the index, the findings
folder, `<story_path>` and `<skeptic_review_meta_folder>`. This module imports
`host/entry_loop.py` and `records/ledger.py` only — never `host/phases.py`, which imports it.

Deliberately not covered:
- A row's place in an engine's phase table: `host/phases.py`.
- Per-unit review: every row runs with its findings folder `None`, the review off.
"""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

from devscene_flow_host.host.entry_loop import LoopRow, MetaReview, ReviewGenerator
from devscene_flow_host.records.ledger import (
    ARCHITECTURE_REVIEW_ENTRIES,
    BRANCH_REVIEW_ENTRIES,
    CODE_REVIEW_ENTRY,
    IMPLEMENTATION_ENTRY,
    PARITY_REVIEW_ENTRIES,
    SKEPTIC_REVIEW_ENTRIES,
)

IMPLEMENTATION_FLOW: Final = "task_implementation"
PARITY_REVIEW_FLOW: Final = "task_parity_review"
ARCHITECTURE_REVIEW_FLOW: Final = "task_architecture_review"
BRANCH_REVIEW_FLOW: Final = "task_branch_review"
SKEPTIC_REVIEW_FLOW: Final = "task_skeptic_review"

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

_CODE_REVIEW_INDEX: Final = "{state_dir}/code_reviews/{branch}_code_review.md"
_CODE_REVIEW_FINDINGS: Final = "{state_dir}/code_reviews/{branch}_code_review/"
_REVIEW_PLAN_REVIEWS: Final = "{state_dir}/review_plan_reviews/{branch}/"

CODE_REVIEW_ROW: Final = LoopRow(
    row="C",
    index=_CODE_REVIEW_INDEX,
    detail_file=_CODE_REVIEW_FINDINGS + "finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Item {n}",
    ledger_entry=CODE_REVIEW_ENTRY,
    generator=ReviewGenerator(
        agent="branch-reviewer",
        step="review-plan",
        label="the code review",
        review_entry=BRANCH_REVIEW_ENTRIES[0],
        tokens=(
            ("story_path", _STORY_PATH),
            ("task_prompt_path", "{state_dir}/task_prompts/{branch}_task_prompt.md"),
            ("per_task_findings_root", "{state_dir}/task_plan_point_reviews/{branch}_task_plan/"),
            ("code_review_path", _CODE_REVIEW_INDEX),
            ("code_review_findings_dir", _CODE_REVIEW_FINDINGS),
        ),
        phase="B",
        meta=MetaReview(
            agent="review-plan-reviewer",
            step="meta-review",
            entry=BRANCH_REVIEW_ENTRIES[1],
            folder=_REVIEW_PLAN_REVIEWS,
            tokens=(
                ("code_review_path", _CODE_REVIEW_INDEX),
                ("code_review_findings_dir", _CODE_REVIEW_FINDINGS),
                ("story_path", _STORY_PATH),
                ("review_plan_review_folder", _REVIEW_PLAN_REVIEWS),
            ),
        ),
        questions_origin="Phase B review questions",
        review_noun="code-review",
    ),
)

_SKEPTIC_INDEX: Final = "{state_dir}/skeptic_reviews/{branch}_skeptic_review.md"
_SKEPTIC_FINDINGS: Final = "{state_dir}/skeptic_reviews/{branch}_skeptic_review/"
_SKEPTIC_META: Final = "{state_dir}/skeptic_review_plan_reviews/{branch}/"

SKEPTIC_REVIEW_ROW: Final = LoopRow(
    row="C2",
    index=_SKEPTIC_INDEX,
    detail_file=_SKEPTIC_FINDINGS + "finding_{k}.md",
    word="Finding",
    heading_in_index=True,
    commit_unit="review_item",
    findings_folder=None,
    review_first_line="Review the in-progress review item.",
    unit_label="Item {n}",
    ledger_entry=SKEPTIC_REVIEW_ENTRIES[2],
    generator=ReviewGenerator(
        agent="skeptic-reviewer",
        step="skeptic-review",
        label="the skeptic review",
        review_entry=SKEPTIC_REVIEW_ENTRIES[0],
        tokens=(
            ("story_path", _STORY_PATH),
            ("task_prompt_path", "{state_dir}/task_prompts/{branch}_task_prompt.md"),
            ("code_review_path", _CODE_REVIEW_INDEX),
            ("skeptic_review_path", _SKEPTIC_INDEX),
            ("skeptic_review_findings_dir", _SKEPTIC_FINDINGS),
        ),
        meta=MetaReview(
            agent="review-plan-reviewer",
            step="meta-review",
            entry=SKEPTIC_REVIEW_ENTRIES[1],
            folder=_SKEPTIC_META,
            tokens=(
                ("skeptic_review_path", _SKEPTIC_INDEX),
                ("skeptic_review_findings_dir", _SKEPTIC_FINDINGS),
                ("story_path", _STORY_PATH),
                ("skeptic_review_meta_folder", _SKEPTIC_META),
            ),
        ),
        questions_origin="Phase C2 review questions",
        review_noun="skeptic-review",
        verdicts=True,
    ),
)

LOOP_ROWS: Final[Mapping[str, LoopRow]] = MappingProxyType(
    {
        IMPLEMENTATION_FLOW: TASK_ROW,
        PARITY_REVIEW_FLOW: PARITY_ROW,
        ARCHITECTURE_REVIEW_FLOW: ARCHITECTURE_ROW,
        BRANCH_REVIEW_FLOW: CODE_REVIEW_ROW,
        SKEPTIC_REVIEW_FLOW: SKEPTIC_REVIEW_ROW,
    }
)
