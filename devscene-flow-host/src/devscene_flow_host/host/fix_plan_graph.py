"""The fix-planning graph's names, and the graph bound to one user-review round.

The rule: this module owns the flow, node, path, binding, stop-reason and placeholder names of
`cli/templates/scripts/flows/user_review_fix_planning.graph.json` that `host` modules use; they
import them from here. `bind_review_round(graph, number)` returns the graph with
`REVIEW_ROUND_PLACEHOLDER` replaced by the number and `ROUND_SUFFIX_PLACEHOLDER` by
`records/review_rounds.py` → `round_suffix(number)` in every path and every dispatch node's findings
folder, every other placeholder left as it is, so each reader of a graph's paths works on it
unchanged. The graph given is not changed.

Deliberately not covered:
- Which round is the active one: `records/review_rounds.py` → `active_review_round`.
- The graph-change digest, which is read from the graph's file, so binding never changes it.
- The functions' names: `host/fix_plan_functions.py`'s.
"""

from dataclasses import replace
from types import MappingProxyType
from typing import Final

from graphscene import DispatchNode, FlowGraph

from devscene_flow_host.records.review_rounds import round_suffix

FIX_PLANNING_FLOW: Final = "user_review_fix_planning"

WRITER_NODE: Final = "fix_plan_writer"
LESSONS_NODE: Final = "commit_lessons"
DRAFT_NODE: Final = "commit_draft"
PUSH_DRAFT_NODE: Final = "push_draft"
QUESTION_LESSONS_NODE: Final = "commit_question_lessons"
PUSH_QUESTION_LESSONS_NODE: Final = "push_question_lessons"
PARITY_NODE: Final = "business_parity_review"
ARCHITECTURE_NODE: Final = "architecture_review"
ROUND_NODE: Final = "fix_plan_round"
ROUND_PASS_NODE: Final = "commit_round_pass"
PUSH_ROUND_PASS_NODE: Final = "push_round_pass"
ROUND_FAIL_NODE: Final = "commit_round_fail"
PUSH_ROUND_FAIL_NODE: Final = "push_round_fail"
FIX_PLAN_NODE: Final = "commit_fix_plan"
PUSH_FIX_PLAN_NODE: Final = "push_fix_plan"
DONE_NODE: Final = "fix_plan_done"

USER_REVIEW_PATH: Final = "user_review"
INDEX_PATH: Final = "fix_plan_index"
FILES_PATH: Final = "fix_plan_files"
REVISION_NOTE_PATH: Final = "revision_note"
ANSWERS_RECORD_PATH: Final = "answers_record"

ASK_BINDING: Final = "<ask>"
QUESTIONS_BINDING: Final = "<questions_ask>"
ESCALATE_BINDING: Final = "<escalate>"
DONE_BINDING: Final = "<fix_plan_done>"

CAP_REASON: Final = "cap"
ERROR_REASON: Final = "error"
BLOCKER_REASON: Final = "blocker"
BRANCH_GONE_REASON: Final = "branch_gone"

REVIEW_ROUND_PLACEHOLDER: Final = "{review_round}"
ROUND_SUFFIX_PLACEHOLDER: Final = "{round_suffix}"


def bind_review_round(graph: FlowGraph, number: int) -> FlowGraph:
    suffix = round_suffix(number)

    def bound(template: str) -> str:
        return template.replace(REVIEW_ROUND_PLACEHOLDER, str(number)).replace(
            ROUND_SUFFIX_PLACEHOLDER, suffix
        )

    return replace(
        graph,
        paths=MappingProxyType({key: bound(path) for key, path in graph.paths.items()}),
        nodes=MappingProxyType(
            {
                key: replace(node, findings_folder=bound(node.findings_folder))
                if isinstance(node, DispatchNode) and node.findings_folder is not None
                else node
                for key, node in graph.nodes.items()
            }
        ),
    )
