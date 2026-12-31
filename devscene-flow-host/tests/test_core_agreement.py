"""The rule this file exists to enforce: `core_agreement_violations` holds the harness's planning
graph, `cli/templates/scripts/flows/task_plan_writing.graph.json`, its setup graph,
`cli/templates/scripts/flows/task_setup.graph.json`, its user-review setup graph,
`cli/templates/scripts/flows/user_review_setup.graph.json`, its docs catalog setup graph,
`cli/templates/scripts/flows/docs_catalog_setup.graph.json`, its docs catalog documents graph,
`cli/templates/scripts/flows/docs_catalog_documents.graph.json`, its fix-planning graph,
`cli/templates/scripts/flows/user_review_fix_planning.graph.json`, its user-review fixes graph,
`cli/templates/scripts/flows/user_review_fixes.graph.json`, its user-review UI-test plan graph,
`cli/templates/scripts/flows/user_review_ui_test_plan.graph.json`, its unit-loop graph,
`cli/templates/scripts/flows/task_implementation.graph.json`, its two review graphs,
`cli/templates/scripts/flows/task_parity_review.graph.json` and
`cli/templates/scripts/flows/task_architecture_review.graph.json`, its branch review graph,
`cli/templates/scripts/flows/task_branch_review.graph.json`, its skeptic review graph,
`cli/templates/scripts/flows/task_skeptic_review.graph.json`, its interactive-tests graph,
`cli/templates/scripts/flows/task_interactive_tests.graph.json`, its user-review round's
interactive-tests graph, `cli/templates/scripts/flows/user_review_interactive_tests.graph.json`,
its interactive-test fixes graph,
`cli/templates/scripts/flows/task_interactive_test_fixes.graph.json`, its user-review round's
interactive-test fixes graph,
`cli/templates/scripts/flows/user_review_interactive_test_fixes.graph.json`, its Run gates graph,
`cli/templates/scripts/flows/task_run_gates.graph.json`, its docs-survey graph,
`cli/templates/scripts/flows/task_docs_survey.graph.json`, its user-review round's docs-survey
graph, `cli/templates/scripts/flows/user_review_docs_survey.graph.json`, its branch-statistics
graph,
`cli/templates/scripts/flows/task_branch_statistics.graph.json`, its improvement-observations
graph, `cli/templates/scripts/flows/task_improvement_observations.graph.json`, its user-review
round's improvement-observations graph,
`cli/templates/scripts/flows/user_review_improvement_observations.graph.json`, its
clarification-digest graph, `cli/templates/scripts/flows/task_clarification_digest.graph.json`,
its user-review round's clarification-digest graph,
`cli/templates/scripts/flows/user_review_clarification_digest.graph.json`,
its run-complete graph, `cli/templates/scripts/flows/task_run_complete.graph.json`, and its
user-review round's run-complete graph,
`cli/templates/scripts/flows/user_review_run_complete.graph.json`, to
the plugin documents they duplicate —
checks 5 `ledger-id-known`, 6 `findings-folder-in-core`,
7 `cap-matches-core` and 10 `prompt-source-in-core`, checks 6 and 7 only on a graph with
something to compare — and to each flow's own function table — checks 11 `function-bound`,
12 `function-failure-resumes` and 14 `function-park-resumes`, the last requiring a commit node's
`landed_wrong`, a push node's `push_held`, a task-prompt or review-file check's `missing` and a
tree check's `modified` to park at the node itself, and a unit commit's or row close's
`landed_wrong` likewise — for the fix-planning graph, check 6 reading each gate's own dispatch
block and the core's `<revision_note>` path, check 7 reading the core's two `fix_round − cap_base`
phrases, the second for `convergingFrom`, and check 14 requiring `push_question_lessons`' `pushed`,
and no other outcome, to bind `<questions_ask>` resuming at `fix_plan_writer`; for the loop flow,
check 7
reading the core's `### Per-unit review step` and check 16 `loop-dispatch` in check 10's place,
admitting only the implementer and reviewer agents and no `promptSource`, save a review graph's
`generate` node, which dispatches its generator's agent from a `promptSource`, and the branch
review graph's `meta` node, which dispatches its meta-reviewer likewise, beside `answer` and
`revise`, which dispatch the generator's agent with none; for a review graph check 17
`generate-tokens`, holding its row's generator and meta-review tokens to their cut blocks both
ways and to `plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup`; for the
branch review and skeptic review graphs check 7 also reading the meta node's own heading of that
core, `### B.2 Meta-review the review plan` or `### C2.2 Meta-review the skeptic review`, and
check 14 requiring the question commit's and meta flip's `landed_wrong`, and `questions_push`'s
`pushed` to bind `<review_ask>` resuming at `answer`; for the Run gates graph check 7 reading only
the `arch` node's heading, `### G.2.1 Architecture gate over the test fix plan`, check 14 requiring
`commit_plan`'s `landed_wrong`, check 16 in check 10's place on the fix loop's `implement` node
alone, and check 18 `gate-stops` requiring `gates`' `round_cap` to stop with the reason
`round_cap`; for the user-review round's Run gates graph,
`cli/templates/scripts/flows/user_review_run_gates.graph.json`, check 22 `round-hand-off`,
requiring `resolve`'s `fix` to route to `pick`;
for the docs catalog setup graph check 23 `missing-checklist-stops`, requiring `check_checklist`
to run `check_docs_checklist` and its `missing` to stop with the reason `missing`;
for the interactive-tests graph check 14 requiring the `landed_wrong` of both nodes that commit a
passed test, of `commit_findings` and of `tick`, and check 24 `tests-round-cap`, holding the failed
rounds from which the user is asked to its core's `### E.4 Re-test` and requiring `resolve`'s
`round_cap` to stop with the reason `round_cap`;
for the user-review round's interactive-tests graph check 24 also holding that number to
`plugin/instructions/user_review_fixes_instructions_core.md` →
`### QA.1+ Run the QA loop (Phase E, E.0–E.4)`;
the interactive-test fixes graph routes no ledger id and declares no `flip_row_entry`, because the
interactive-tests graph ticks `E`;
for the user-review fixes graph and the user-review round's interactive-test fixes graph check 19
`limit-guards-implement`, requiring every way
into `implement` to leave `limit` and `limit`'s `spent` to stop with the reason `cap`, and check 20
`fix-row-in-core`, holding `fix_item_row(1)` to row `UR-A`, `review_test_round_fix_row(1, 2)` to
row `E.3`, and both to
`plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup`; for the user-review
UI-test plan graph no check 7, check 14 requiring each function's `landed_wrong` and a
`<writer_ask>` park to resume at `ui_tests_writer`, and check 21 `update-tick`, holding the routes
to `tick` and the capped `redo` route back to the writer; for both docs-survey, the
branch-statistics, both improvement-observations, both clarification-digest and both run-complete
graphs check 14
requiring `tick`'s `landed_wrong` and none of `commit`, nor of the docs survey's `land`, `save`,
`close` and `finish`, for both docs-survey graphs also `switched_off`'s `phase_off` and
`landed_wrong`, and for the docs catalog documents graph none of `save` — and refuses to
pass when an owner document, section or phrase yields nothing; and
`phase_table_violations` holds `host/phases.py` → `PHASE_TABLES` and `SETUP_TABLES` to the
ledger template and the graphs — check 15 `phase-table`, one planted case per clause, the `docs`
engine alone needing no template block, its rows owning and routing no ledger id. The two
docs-survey graphs are equal but for `flow` and `description`: both runs share one function table
and one set of prompts, so no other check sees a route changed in one graph alone.

The suite reads the checkout's graphs and the plugin documents read-only. A graph-side case
changes one thing in a graph's JSON and loads it through `load_graph`, so the mutant passes
every library check; a document-side case plants every changed copy under `tmp_path`; a
phase-table case passes a substitute table through the `tables` or `setup_tables` keyword; a
check-17 case passes a substitute row through the `rows` keyword. A case moving
`questions_push`'s `pushed` also routes `generate`'s `questions` to `answer`, so `answer` stays
reachable and the mutant loads; a case moving `resolve`'s `fix` likewise routes `gates`'
`interrupted` to `pick`. The two `redo` `onCap` shapes `load_graph` refuses are planted on
the loaded graph instead. Every
expected path and reason is a literal written from the contract, never taken from the checker's
output.

Deliberately not covered:
- A document-side case for a setup graph's core: no check compares a setup graph with a line of
  it. The task setup graph's document-side cases plant its `PROMPT_SOURCE_DOCUMENTS` entry instead.
"""

import json
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from graphscene import (
    DispatchNode,
    FlowGraph,
    FunctionNode,
    OnCapEdge,
    RouteEdge,
    Violation,
    load_graph,
    load_graph_file,
)

from core_agreement import (
    CORE_FOR_FLOW,
    LEDGER_DOC,
    PROMPT_SOURCE_DOCUMENTS,
    core_agreement_violations,
    phase_table_violations,
)
from devscene_flow_host.host.loop_rows import ARCHITECTURE_ROW, CODE_REVIEW_ROW
from devscene_flow_host.host.phases import PLANNING_PHASE, TASK_SETUP_PHASE, Phase

_REPO_ROOT = Path(__file__).resolve().parents[2]
_FLOWS = _REPO_ROOT / "cli" / "templates" / "scripts" / "flows"
_GRAPH = _FLOWS / "task_plan_writing.graph.json"
_SETUP_GRAPH = _FLOWS / "task_setup.graph.json"
_REVIEW_SETUP_GRAPH = _FLOWS / "user_review_setup.graph.json"
_DOCS_SETUP_GRAPH = _FLOWS / "docs_catalog_setup.graph.json"
_DOCS_DOCUMENTS_GRAPH = _FLOWS / "docs_catalog_documents.graph.json"
_FIX_PLANNING_GRAPH = _FLOWS / "user_review_fix_planning.graph.json"
_FIXES_GRAPH = _FLOWS / "user_review_fixes.graph.json"
_UPDATE_GRAPH = _FLOWS / "user_review_ui_test_plan.graph.json"
_REVIEW_TESTS_GRAPH = _FLOWS / "user_review_interactive_tests.graph.json"
_REVIEW_TEST_FIXES_GRAPH = _FLOWS / "user_review_interactive_test_fixes.graph.json"
_REVIEW_GATES_GRAPH = _FLOWS / "user_review_run_gates.graph.json"
_REVIEW_STATISTICS_GRAPH = _FLOWS / "user_review_branch_statistics.graph.json"
_LOOP_GRAPH = _FLOWS / "task_implementation.graph.json"
_PARITY_GRAPH = _FLOWS / "task_parity_review.graph.json"
_ARCH_GRAPH = _FLOWS / "task_architecture_review.graph.json"
_BRANCH_GRAPH = _FLOWS / "task_branch_review.graph.json"
_SKEPTIC_GRAPH = _FLOWS / "task_skeptic_review.graph.json"
_TESTS_GRAPH = _FLOWS / "task_interactive_tests.graph.json"
_TEST_FIXES_GRAPH = _FLOWS / "task_interactive_test_fixes.graph.json"
_GATES_GRAPH = _FLOWS / "task_run_gates.graph.json"
_DOCS_SURVEY_GRAPH = _FLOWS / "task_docs_survey.graph.json"
_REVIEW_DOCS_GRAPH = _FLOWS / "user_review_docs_survey.graph.json"
_STATISTICS_GRAPH = _FLOWS / "task_branch_statistics.graph.json"
_OBSERVATIONS_GRAPH = _FLOWS / "task_improvement_observations.graph.json"
_REVIEW_OBSERVATIONS_GRAPH = _FLOWS / "user_review_improvement_observations.graph.json"
_DIGEST_GRAPH = _FLOWS / "task_clarification_digest.graph.json"
_REVIEW_DIGEST_GRAPH = _FLOWS / "user_review_clarification_digest.graph.json"
_COMPLETE_GRAPH = _FLOWS / "task_run_complete.graph.json"
_REVIEW_COMPLETE_GRAPH = _FLOWS / "user_review_run_complete.graph.json"
_BRANCH_B1_SOURCE = (
    "instructions/plan_orchestration_instructions_core.md → ## Phase B — End-of-branch general"
    " review → ### B.1 Generate the review plan"
)
_GENERATOR_CORE = "plugin/instructions/plan_orchestration_instructions_core.md"
_LOOP_CORE = CORE_FOR_FLOW["task_implementation"]
_CORE = CORE_FOR_FLOW["task_plan_writing"]
_FIX_PLANNING_CORE = "plugin/instructions/user_review_fix_plan_writing_instructions_core.md"
_FIXES_CORE = "plugin/instructions/user_review_fixes_instructions_core.md"
_SOURCE_PREFIX = "instructions/task_plan_writing_instructions_core.md → "
_SCREEN_DOC = "plugin/instructions/prompt_injection_screen.md"
_SCREEN_SOURCE = (
    "instructions/prompt_injection_screen.md → ## The steps → ### The reviewer's dispatch block"
)
# The planning graph's function nodes in key order: a flow with no function table finds each.
_PLANNING_FUNCTION_NODES = (
    ("commit_round_pass", "commit_plan_round"),
    ("push_round_pass", "push_branch"),
    ("commit_round_fail", "commit_plan_round"),
    ("push_round_fail", "push_branch"),
    ("flip_p2_no_ui", "flip_ledger"),
    ("push_p2_no_ui", "push_branch"),
    ("commit_ui_test_plan", "commit_ui_test_plan"),
    ("push_ui_test_plan", "push_branch"),
    ("commit_task_plan", "commit_task_plan"),
    ("push_task_plan", "push_branch"),
)


def _graph_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _setup_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_SETUP_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_setup_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_SETUP_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _docs_setup_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_DOCS_SETUP_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _fix_planning_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_FIX_PLANNING_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _fixes_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_FIXES_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_test_fixes_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_TEST_FIXES_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _update_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_UPDATE_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _loop_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_LOOP_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _arch_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_ARCH_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _branch_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_BRANCH_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _skeptic_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_SKEPTIC_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _tests_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_TESTS_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _gates_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_GATES_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_gates_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_GATES_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _docs_survey_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_DOCS_SURVEY_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_docs_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_DOCS_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _statistics_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_STATISTICS_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _observations_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_OBSERVATIONS_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_observations_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_OBSERVATIONS_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _digest_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_DIGEST_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_digest_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_DIGEST_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _complete_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_COMPLETE_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _review_complete_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_REVIEW_COMPLETE_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _branch_json_with_pushed(edge: dict[str, str] | None) -> dict[str, Any]:
    """`questions_push`'s `pushed` replaced by `edge`, or removed with `None`; `generate`'s
    `questions` routes to `answer`, a route no agreement check reads, to keep `answer` reachable."""
    graph = _branch_json()
    outcomes = graph["nodes"]["questions_push"]["outcomes"]
    if edge is None:
        del outcomes["pushed"]
    else:
        outcomes["pushed"] = edge
    graph["nodes"]["generate"]["outcomes"]["questions"] = {"to": "answer"}
    return graph


def _real_graph() -> FlowGraph:
    return load_graph_file(_GRAPH)


def _real_setup_graph() -> FlowGraph:
    return load_graph_file(_SETUP_GRAPH)


def _real_graphs() -> dict[str, FlowGraph]:
    return {
        "task_plan_writing": _real_graph(),
        "task_setup": _real_setup_graph(),
        "user_review_setup": load_graph_file(_REVIEW_SETUP_GRAPH),
        "docs_catalog_setup": load_graph_file(_DOCS_SETUP_GRAPH),
        "docs_catalog_documents": load_graph_file(_DOCS_DOCUMENTS_GRAPH),
        "user_review_fix_planning": load_graph_file(_FIX_PLANNING_GRAPH),
        "user_review_fixes": load_graph_file(_FIXES_GRAPH),
        "user_review_ui_test_plan": load_graph_file(_UPDATE_GRAPH),
        "user_review_interactive_tests": load_graph_file(_REVIEW_TESTS_GRAPH),
        "user_review_interactive_test_fixes": load_graph_file(_REVIEW_TEST_FIXES_GRAPH),
        "user_review_run_gates": load_graph_file(_REVIEW_GATES_GRAPH),
        "user_review_branch_statistics": load_graph_file(_REVIEW_STATISTICS_GRAPH),
        "user_review_improvement_observations": load_graph_file(_REVIEW_OBSERVATIONS_GRAPH),
        "user_review_clarification_digest": load_graph_file(_REVIEW_DIGEST_GRAPH),
        "user_review_run_complete": load_graph_file(_REVIEW_COMPLETE_GRAPH),
        "user_review_docs_survey": load_graph_file(_REVIEW_DOCS_GRAPH),
        "task_implementation": _real_loop_graph(),
        "task_parity_review": load_graph_file(_PARITY_GRAPH),
        "task_architecture_review": load_graph_file(_ARCH_GRAPH),
        "task_branch_review": load_graph_file(_BRANCH_GRAPH),
        "task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH),
        "task_interactive_tests": load_graph_file(_TESTS_GRAPH),
        "task_interactive_test_fixes": load_graph_file(_TEST_FIXES_GRAPH),
        "task_run_gates": load_graph_file(_GATES_GRAPH),
        "task_docs_survey": load_graph_file(_DOCS_SURVEY_GRAPH),
        "task_branch_statistics": load_graph_file(_STATISTICS_GRAPH),
        "task_improvement_observations": load_graph_file(_OBSERVATIONS_GRAPH),
        "task_clarification_digest": load_graph_file(_DIGEST_GRAPH),
        "task_run_complete": load_graph_file(_COMPLETE_GRAPH),
    }


def _real_loop_graph() -> FlowGraph:
    return load_graph_file(_LOOP_GRAPH)


def _graph_without_ledgers() -> FlowGraph:
    graph = _graph_json()
    for node in graph["nodes"].values():
        for edge in node.get("outcomes", {}).values():
            edge.pop("milestone", None)
    return load_graph(graph)


def _plant(root: Path, *documents: str) -> None:
    """Copy the two owner documents and `documents`, unchanged, to their repo-relative paths
    under `root`."""
    for relative in (LEDGER_DOC, _CORE, *documents):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text((_REPO_ROOT / relative).read_text(encoding="utf-8"), encoding="utf-8")


def _replace(root: Path, relative: str, old: str, new: str) -> None:
    path = root / relative
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{relative} no longer carries {old!r}; this case needs a new change"
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_the_real_graph_agrees_with_the_real_documents() -> None:
    graph = _real_graph()
    sourced = sorted(
        node_id
        for node_id, node in graph.nodes.items()
        if isinstance(node, DispatchNode) and node.prompt_source is not None
    )
    assert sourced == [
        "architecture_review",
        "business_parity_review",
        "plan_review",
        "plan_writer",
        "ui_review",
        "ui_writer",
    ]

    assert core_agreement_violations(graph, _REPO_ROOT) == []


def test_an_unknown_ledger_id_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_round"]["outcomes"]["PASS"]["milestone"] = "P9"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_round.outcomes.PASS.milestone",
            "ledger-id-known: ledger 'P9' is not a task-engine entry of "
            "plugin/instructions/autonomous_pause_and_ledger.md",
        )
    ]


def test_a_findings_folder_missing_from_the_table_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["findingsFolder"] = "{state_dir}/plan_reviews_elsewhere/{branch}/"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.findingsFolder",
            "findings-folder-in-core: findingsFolder '<state_dir>/plan_reviews_elsewhere/<branch>/'"
            " is not in plugin/instructions/task_plan_writing_instructions_core.md ## Setup step 2"
            " table",
        )
    ]


def test_a_revision_note_missing_from_the_table_and_the_loop_is_found_twice() -> None:
    graph = _graph_json()
    graph["paths"]["revision_note"] = "{state_dir}/revisions_elsewhere/{branch}/note_{round}.md"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_round.revisionNote",
            "findings-folder-in-core: revision note '<state_dir>/revisions_elsewhere/<branch>/' is"
            " not in plugin/instructions/task_plan_writing_instructions_core.md ## Setup step 2"
            " table",
        ),
        Violation(
            "nodes.plan_round.revisionNote",
            "findings-folder-in-core: revision note"
            " '<state_dir>/revisions_elsewhere/<branch>/note_<iteration>.md' is not in"
            " plugin/instructions/task_plan_writing_instructions_core.md ## Loop",
        ),
    ]


def test_a_cap_the_halt_message_does_not_state_is_found() -> None:
    graph = _graph_json()
    graph["counters"]["iteration"]["cap"] = 6

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 6, core states 5 at ## Safety contract step 2"
            " `<N>-revision caps`",
        )
    ]


def test_a_graph_with_no_iteration_counter_is_found() -> None:
    graph = _graph_json()
    graph["counters"] = {"plan_iteration": graph["counters"].pop("iteration")}
    nodes = graph["nodes"]
    nodes["plan_round"]["counter"] = "plan_iteration"
    nodes["plan_round"]["outcomes"]["PASS"]["reset"] = "plan_iteration"
    nodes["plan_round"]["outcomes"]["FAIL"]["increment"] = "plan_iteration"
    nodes["ui_review"]["outcomes"]["FAIL"]["increment"] = "plan_iteration"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation("counters", "cap-matches-core: graph has no counters.iteration")
    ]


def test_a_flow_with_no_core_is_found() -> None:
    graph = _graph_json()
    graph["flow"] = "other_flow"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "flow", "findings-folder-in-core: flow 'other_flow' has no core in CORE_FOR_FLOW"
        ),
        Violation("flow", "cap-matches-core: flow 'other_flow' has no core in CORE_FOR_FLOW"),
        Violation("flow", "prompt-source-in-core: flow 'other_flow' has no core in CORE_FOR_FLOW"),
        *(
            Violation(
                f"nodes.{node_id}.function",
                f"function-bound: node '{node_id}' names function '{function}', which the flow"
                " host's function table does not hold",
            )
            for node_id, function in _PLANNING_FUNCTION_NODES
        ),
    ]


def test_the_real_setup_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_SETUP_GRAPH), _REPO_ROOT) == []


def test_the_setup_flow_lists_the_screen_document() -> None:
    assert PROMPT_SOURCE_DOCUMENTS == {
        "task_setup": (_SCREEN_DOC,),
        "user_review_setup": (_SCREEN_DOC,),
        "docs_catalog_setup": (_SCREEN_DOC,),
        "task_parity_review": (_GENERATOR_CORE,),
        "task_architecture_review": (_GENERATOR_CORE,),
        "task_branch_review": (_GENERATOR_CORE,),
        "task_skeptic_review": (_GENERATOR_CORE,),
    }
    assert _setup_json()["nodes"]["screen_review"]["promptSource"] == _SCREEN_SOURCE


def test_a_setup_prompt_source_in_an_unlisted_document_is_found() -> None:
    graph = _setup_json()
    graph["nodes"]["screen_review"]["promptSource"] = (
        "instructions/mode_contract.md → ## The steps → ### The reviewer's dispatch block"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.screen_review.promptSource",
            "prompt-source-in-core: 'instructions/mode_contract.md' is not"
            " plugin/commands/branch-start-plan-autonomous.md",
        )
    ]


def test_the_listed_document_unchanged_yields_no_finding(tmp_path: Path) -> None:
    _plant(tmp_path, _SCREEN_DOC)

    assert core_agreement_violations(_real_setup_graph(), tmp_path) == []


def test_a_listed_document_heading_with_two_blocks_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _SCREEN_DOC)
    _replace(
        tmp_path,
        _SCREEN_DOC,
        "\n## Edit and resume",
        "```\nsecond block\n```\n\n## Edit and resume",
    )

    assert core_agreement_violations(_real_setup_graph(), tmp_path) == [
        Violation(
            "nodes.screen_review.promptSource",
            "prompt-source-in-core: '### The reviewer's dispatch block' carries 2 fenced"
            " block(s) in plugin/instructions/prompt_injection_screen.md, node 'screen_review'"
            " declares 1 prompt(s)",
        )
    ]


def test_another_flows_listed_document_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["promptSource"] = _SCREEN_SOURCE

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.promptSource",
            "prompt-source-in-core: 'instructions/prompt_injection_screen.md' is not"
            " plugin/instructions/task_plan_writing_instructions_core.md",
        )
    ]


def test_a_setup_function_the_setup_table_does_not_hold_is_found() -> None:
    graph = _setup_json()
    functions = graph["vocabulary"]["functions"]
    functions["check_everything"] = functions.pop("check_task_prompt")
    graph["nodes"]["check_task_prompt"]["function"] = "check_everything"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_task_prompt.function",
            "function-bound: node 'check_task_prompt' names function 'check_everything', which"
            " the flow host's function table does not hold",
        )
    ]


def test_a_task_prompt_check_with_no_missing_edge_is_found() -> None:
    graph = _setup_json()
    del graph["nodes"]["check_task_prompt"]["outcomes"]["missing"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_task_prompt.outcomes",
            "function-park-resumes: function node 'check_task_prompt' declares no 'missing'"
            " outcome",
        )
    ]


def test_a_missing_task_prompt_routed_to_a_node_is_found() -> None:
    graph = _setup_json()
    graph["nodes"]["check_task_prompt"]["outcomes"]["missing"] = {"to": "setup_done"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_task_prompt.outcomes.missing",
            "function-park-resumes: node 'check_task_prompt' routes 'missing' to a node, not to"
            " an interrupt binding",
        )
    ]


def test_a_missing_task_prompt_resuming_at_another_node_is_found() -> None:
    graph = _setup_json()
    graph["nodes"]["check_again"] = {
        "kind": "function",
        "function": "check_task_prompt",
        "heartbeat": "[setup · preflight] → check_again",
        "outcomes": {
            "present": {"to": "setup_done"},
            "missing": {"binding": "<ask>", "resume": "check_again"},
            "error": {"binding": "<ask>", "resume": "check_again"},
        },
    }
    graph["nodes"]["check_task_prompt"]["outcomes"]["missing"] = {
        "binding": "<ask>",
        "resume": "check_again",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_task_prompt.outcomes.missing",
            "function-park-resumes: node 'check_task_prompt' parks 'missing' resuming at"
            " 'check_again', not at itself",
        )
    ]


def test_the_real_user_review_setup_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_SETUP_GRAPH), _REPO_ROOT) == []


@pytest.mark.parametrize(
    ("node", "outcome"), [("check_review_file", "missing"), ("check_tree", "modified")]
)
def test_a_round_check_with_no_park_edge_is_found(node: str, outcome: str) -> None:
    graph = _review_setup_json()
    del graph["nodes"][node]["outcomes"][outcome]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes",
            f"function-park-resumes: function node '{node}' declares no '{outcome}' outcome",
        )
    ]


@pytest.mark.parametrize(
    ("node", "outcome"), [("check_review_file", "missing"), ("check_tree", "modified")]
)
def test_a_round_checks_park_routed_to_a_node_is_found(node: str, outcome: str) -> None:
    graph = _review_setup_json()
    graph["nodes"][node]["outcomes"][outcome] = {"to": "setup_done"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes.{outcome}",
            f"function-park-resumes: node '{node}' routes '{outcome}' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_real_docs_catalog_setup_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_DOCS_SETUP_GRAPH), _REPO_ROOT) == []


def test_a_checklist_check_with_no_missing_edge_is_found() -> None:
    graph = _docs_setup_json()
    del graph["nodes"]["check_checklist"]["outcomes"]["missing"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_checklist.outcomes",
            "missing-checklist-stops: function node 'check_checklist' declares no 'missing'"
            " outcome",
        )
    ]


@pytest.mark.parametrize(
    ("edge", "problem"),
    [
        (
            {"binding": "<ask>", "resume": "check_checklist"},
            "binds 'missing' to '<ask>', which is not a stop binding",
        ),
        ({"to": "setup_done"}, "routes 'missing' to a node, not to a stop binding"),
        (
            {"binding": "<no_checklist>", "reason": "gone"},
            "stops 'missing' with reason 'gone', not 'missing'",
        ),
    ],
)
def test_a_missing_checklist_that_does_not_stop_as_missing_is_found(
    edge: dict[str, str], problem: str
) -> None:
    graph = _docs_setup_json()
    graph["vocabulary"]["bindings"]["<no_checklist>"]["reasons"].append("gone")
    graph["nodes"]["check_checklist"]["outcomes"]["missing"] = edge

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_checklist.outcomes.missing",
            f"missing-checklist-stops: node 'check_checklist' {problem}",
        )
    ]


def test_a_checklist_node_running_another_function_is_found() -> None:
    graph = _docs_setup_json()
    del graph["vocabulary"]["functions"]["check_docs_checklist"]
    graph["nodes"]["check_checklist"]["function"] = "screen_plan"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.check_checklist.function",
            "missing-checklist-stops: node 'check_checklist' runs 'screen_plan', not"
            " 'check_docs_checklist'",
        )
    ]


def test_a_docs_catalog_setup_graph_with_no_checklist_node_is_found() -> None:
    graph = _docs_setup_json()
    node = graph["nodes"].pop("check_checklist")
    node["outcomes"]["error"]["resume"] = "preflight"
    graph["nodes"]["preflight"] = node
    graph["start"] = "preflight"
    graph["entries"] = ["preflight"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes",
            "missing-checklist-stops: flow 'docs_catalog_setup' has no 'check_checklist'"
            " function node",
        )
    ]


def test_the_real_docs_catalog_documents_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_DOCS_DOCUMENTS_GRAPH), _REPO_ROOT) == []


def test_a_catalog_heading_missing_from_the_instructions_is_found(tmp_path: Path) -> None:
    core = CORE_FOR_FLOW["docs_catalog_documents"]
    _plant(tmp_path, core)
    graph = load_graph_file(_DOCS_DOCUMENTS_GRAPH)
    assert core_agreement_violations(graph, tmp_path) == []

    _replace(tmp_path, core, "### The revision dispatch\n", "### The second dispatch\n")
    assert core_agreement_violations(graph, tmp_path) == [
        Violation(
            "nodes.revise.promptSource",
            "prompt-source-in-core: the heading '### The revision dispatch' is not under"
            " '## Per-entry loop (walk `[ ]` entries top-to-bottom)' in"
            f" '{tmp_path / core}'",
        )
    ]


def test_a_dispatch_node_with_no_prompt_source_is_found() -> None:
    graph = _graph_json()
    del graph["nodes"]["plan_review"]["promptSource"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.promptSource",
            "prompt-source-in-core: dispatch node 'plan_review' declares no promptSource",
        )
    ]


def test_a_malformed_prompt_source_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["promptSource"] = (
        "instructions/task_plan_writing_instructions_core.md → ### 4. Spawn `task-plan-reviewer`"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.promptSource",
            "prompt-source-in-core: prompt source"
            " 'instructions/task_plan_writing_instructions_core.md → ### 4. Spawn"
            " `task-plan-reviewer`' is not '<document> → ## <section> → ### <heading>'",
        )
    ]


def test_a_prompt_source_in_another_document_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["promptSource"] = (
        "instructions/mode_contract.md → ## Loop → ### 4. Spawn `task-plan-reviewer`"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.promptSource",
            "prompt-source-in-core: 'instructions/mode_contract.md' is not"
            " plugin/instructions/task_plan_writing_instructions_core.md",
        )
    ]


def test_a_prompt_source_section_missing_from_the_core_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["promptSource"] = (
        _SOURCE_PREFIX + "## Elsewhere → ### 4. Spawn `task-plan-reviewer`"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.promptSource",
            f"prompt-source-in-core: the heading '## Elsewhere' is not in '{_REPO_ROOT / _CORE}'",
        )
    ]


def test_a_prompt_source_heading_missing_from_its_section_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["promptSource"] = (
        _SOURCE_PREFIX + "## UI-test-plan write loop → ### 4. Spawn `task-plan-reviewer`"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.plan_review.promptSource",
            "prompt-source-in-core: the heading '### 4. Spawn `task-plan-reviewer`' is not under"
            " '## UI-test-plan write loop' in"
            f" '{_REPO_ROOT / _CORE}'",
        )
    ]


def test_a_function_the_table_does_not_hold_is_found() -> None:
    graph = _graph_json()
    graph["vocabulary"]["functions"]["commit_everything"] = {}
    graph["nodes"]["push_task_plan"]["function"] = "commit_everything"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_task_plan.function",
            "function-bound: node 'push_task_plan' names function 'commit_everything', which the"
            " flow host's function table does not hold",
        )
    ]


def test_a_declared_function_no_node_binds_is_found() -> None:
    graph = _graph_json()
    graph["vocabulary"]["functions"]["commit_nothing"] = {}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "vocabulary.functions.commit_nothing",
            "function-bound: function 'commit_nothing' is declared and bound by no node",
        )
    ]


def test_a_function_node_with_no_failure_edge_is_found() -> None:
    graph = _graph_json()
    del graph["nodes"]["commit_task_plan"]["outcomes"]["error"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_task_plan.outcomes",
            "function-failure-resumes: function node 'commit_task_plan' declares no 'error'"
            " outcome",
        )
    ]


def test_a_failure_routed_to_a_node_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["commit_task_plan"]["outcomes"]["error"] = {"to": "convergence"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_task_plan.outcomes.error",
            "function-failure-resumes: node 'commit_task_plan' routes 'error' to a node, not to"
            " an interrupt binding",
        )
    ]


def test_a_failure_bound_to_a_stop_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["commit_task_plan"]["outcomes"]["error"] = {
        "binding": "<escalate>",
        "reason": "error",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_task_plan.outcomes.error",
            "function-failure-resumes: node 'commit_task_plan' binds 'error' to '<escalate>',"
            " which is not an interrupt binding",
        )
    ]


def test_a_failure_resuming_at_another_node_is_found_by_check_12_alone() -> None:
    graph = _graph_json()
    graph["nodes"]["push_task_plan"]["outcomes"]["error"] = {
        "binding": "<ask>",
        "resume": "commit_task_plan",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_task_plan.outcomes.error",
            "function-failure-resumes: node 'push_task_plan' resumes 'error' at"
            " 'commit_task_plan', not at itself",
        )
    ]


def test_a_push_park_resuming_at_another_node_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["push_task_plan"]["outcomes"]["push_held"] = {
        "binding": "<ask>",
        "resume": "commit_task_plan",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_task_plan.outcomes.push_held",
            "function-park-resumes: node 'push_task_plan' parks 'push_held' resuming at"
            " 'commit_task_plan', not at itself",
        )
    ]


def test_a_commit_park_resuming_at_another_node_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["commit_round_fail"]["outcomes"]["landed_wrong"] = {
        "binding": "<ask>",
        "resume": "plan_writer",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_round_fail.outcomes.landed_wrong",
            "function-park-resumes: node 'commit_round_fail' parks 'landed_wrong' resuming at"
            " 'plan_writer', not at itself",
        )
    ]


def test_a_push_park_bound_to_a_stop_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["push_task_plan"]["outcomes"]["push_held"] = {
        "binding": "<escalate>",
        "reason": "branch_gone",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_task_plan.outcomes.push_held",
            "function-park-resumes: node 'push_task_plan' binds 'push_held' to '<escalate>',"
            " which is not an interrupt binding",
        )
    ]


def test_a_commit_park_bound_to_a_stop_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["commit_task_plan"]["outcomes"]["landed_wrong"] = {
        "binding": "<escalate>",
        "reason": "error",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_task_plan.outcomes.landed_wrong",
            "function-park-resumes: node 'commit_task_plan' binds 'landed_wrong' to"
            " '<escalate>', which is not an interrupt binding",
        )
    ]


def test_a_commit_park_routed_to_a_node_is_found() -> None:
    graph = _graph_json()
    graph["nodes"]["commit_task_plan"]["outcomes"]["landed_wrong"] = {"to": "convergence"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_task_plan.outcomes.landed_wrong",
            "function-park-resumes: node 'commit_task_plan' routes 'landed_wrong' to a node,"
            " not to an interrupt binding",
        )
    ]


def test_a_push_node_with_no_park_edge_is_found() -> None:
    graph = _graph_json()
    del graph["nodes"]["push_task_plan"]["outcomes"]["push_held"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_task_plan.outcomes",
            "function-park-resumes: function node 'push_task_plan' declares no 'push_held' outcome",
        )
    ]


def test_a_block_count_the_node_does_not_declare_is_found(tmp_path: Path) -> None:
    _plant(tmp_path)
    _replace(
        tmp_path,
        _CORE,
        "\n### 5. Parse the reviewer's return",
        "```\nsecond block\n```\n\n### 5. Parse the reviewer's return",
    )

    assert core_agreement_violations(_real_graph(), tmp_path) == [
        Violation(
            "nodes.plan_review.promptSource",
            "prompt-source-in-core: '### 4. Spawn `task-plan-reviewer`' carries 2 fenced block(s)"
            " in plugin/instructions/task_plan_writing_instructions_core.md, node 'plan_review'"
            " declares 1 prompt(s)",
        )
    ]


def test_a_prompt_source_moved_to_another_core_heading_with_as_many_blocks_is_clean() -> None:
    graph = _graph_json()
    graph["nodes"]["plan_review"]["promptSource"] = (
        _SOURCE_PREFIX + "## Loop → ### 3. Architecture review (plan-review mode)"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == []


def test_unchanged_planted_documents_yield_no_finding(tmp_path: Path) -> None:
    _plant(tmp_path)

    assert core_agreement_violations(_real_graph(), tmp_path) == []


def test_a_removed_task_engine_line_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path)
    _replace(tmp_path, LEDGER_DOC, "**Task engine**", "Task engine")

    assert core_agreement_violations(_real_graph(), tmp_path) == [
        Violation(
            "",
            "ledger-id-known: plugin/instructions/autonomous_pause_and_ledger.md yields no"
            " task-engine ledger ids; refusing to pass without them",
        )
    ]


def test_a_step_2_table_without_backticks_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path)
    path = tmp_path / _CORE
    lines = path.read_text(encoding="utf-8").split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith("2. **Paths.**"))
    stop = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("3. "))
    assert any("`" in line for line in lines[start + 1 : stop])
    lines[start + 1 : stop] = [line.replace("`", "") for line in lines[start + 1 : stop]]
    path.write_text("\n".join(lines), encoding="utf-8")

    assert core_agreement_violations(_real_graph(), tmp_path) == [
        Violation(
            "",
            "findings-folder-in-core: plugin/instructions/task_plan_writing_instructions_core.md"
            " ## Setup step 2 table yields no backticked path; refusing to pass without it",
        )
    ]


def test_a_removed_revision_caps_phrase_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path)
    _replace(tmp_path, _CORE, "5-revision caps", "revision caps")

    assert core_agreement_violations(_real_graph(), tmp_path) == [
        Violation(
            "",
            "cap-matches-core: ## Safety contract step 2 `<N>-revision caps` yields no value in"
            " plugin/instructions/task_plan_writing_instructions_core.md; refusing to pass"
            " without it",
        )
    ]


def test_the_real_loop_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(_real_loop_graph(), _REPO_ROOT) == []


def test_a_loop_cap_the_review_step_does_not_state_is_found() -> None:
    graph = _loop_json()
    graph["counters"]["iteration"]["cap"] = 4

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4, core states 5 at ### Per-unit review step"
            " `iteration >= <N>`",
        )
    ]


def test_a_removed_review_step_phrase_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE)
    _replace(
        tmp_path,
        _LOOP_CORE,
        "**If `iteration >= 5`, `<escalate>`**",
        "**At the cap, `<escalate>`**",
    )

    assert core_agreement_violations(_real_loop_graph(), tmp_path) == [
        Violation(
            "",
            "cap-matches-core: ### Per-unit review step `iteration >= <N>` yields no value in"
            " plugin/instructions/unit_loop_core.md; refusing to pass without it",
        )
    ]


def test_a_loop_dispatch_of_another_agent_is_found() -> None:
    graph = _loop_json()
    graph["nodes"]["implement"]["agent"] = "task-plan-writer"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.implement.agent",
            "loop-dispatch: dispatch node 'implement' dispatches 'task-plan-writer', which is"
            " neither 'layer-implementer' nor 'layer-reviewer'",
        )
    ]


def test_a_loop_dispatch_declaring_a_prompt_source_is_found() -> None:
    graph = _loop_json()
    graph["nodes"]["implement"]["promptSource"] = (
        "instructions/unit_loop_core.md → ## The unit loop → ### Per-unit review step"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.implement.promptSource",
            "loop-dispatch: dispatch node 'implement' declares promptSource"
            " 'instructions/unit_loop_core.md → ## The unit loop → ### Per-unit review step';"
            " a loop flow's prompts are host/loop_templates/'s",
        )
    ]


def test_a_unit_commit_with_no_landed_wrong_edge_is_found() -> None:
    graph = _loop_json()
    del graph["nodes"]["commit"]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit.outcomes",
            "function-park-resumes: function node 'commit' declares no 'landed_wrong' outcome",
        )
    ]


def test_the_real_parity_review_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_PARITY_GRAPH), _REPO_ROOT) == []


def test_the_real_architecture_review_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_ARCH_GRAPH), _REPO_ROOT) == []


def test_a_generate_node_dispatching_another_agent_is_found() -> None:
    graph = _arch_json()
    graph["nodes"]["generate"]["agent"] = "task-plan-writer"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.generate.agent",
            "loop-dispatch: dispatch node 'generate' dispatches 'task-plan-writer', not the"
            " generator's 'architecture-reviewer'",
        )
    ]


def test_a_generate_node_with_no_prompt_source_is_found() -> None:
    graph = _arch_json()
    del graph["nodes"]["generate"]["promptSource"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.generate.promptSource",
            "loop-dispatch: dispatch node 'generate' declares no promptSource; a generator's"
            " prompt is cut from its core",
        )
    ]


def test_a_review_commit_with_no_landed_wrong_edge_is_found() -> None:
    graph = _arch_json()
    del graph["nodes"]["commit_review"]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_review.outcomes",
            "function-park-resumes: function node 'commit_review' declares no 'landed_wrong'"
            " outcome",
        )
    ]


def test_a_generator_token_the_setup_table_does_not_state_is_found() -> None:
    moved = "{state_dir}/arch_reviews/{branch}_arch_review.md"
    generator = ARCHITECTURE_ROW.generator
    assert generator is not None
    tokens = tuple(
        (name, moved if name == "arch_review_path" else template)
        for name, template in generator.tokens
    )
    row = replace(ARCHITECTURE_ROW, index=moved, generator=replace(generator, tokens=tokens))

    assert core_agreement_violations(
        load_graph_file(_ARCH_GRAPH), _REPO_ROOT, rows={"task_architecture_review": row}
    ) == [
        Violation(
            "rows.task_architecture_review.tokens.arch_review_path",
            "generate-tokens: '<arch_review_path>' is '<state_dir>/arch_reviews/<branch>"
            "_arch_review.md', plugin/instructions/plan_orchestration_instructions_core.md"
            " ## Setup step 2 table states"
            " '<state_dir>/architecture_branch_reviews/<branch>_arch_review.md'",
        )
    ]


def test_a_generator_token_absent_from_the_cut_block_is_found() -> None:
    generator = ARCHITECTURE_ROW.generator
    assert generator is not None
    tokens = (
        *generator.tokens,
        ("code_review_path", "{state_dir}/code_reviews/{branch}_code_review.md"),
    )
    row = replace(ARCHITECTURE_ROW, generator=replace(generator, tokens=tokens))

    assert core_agreement_violations(
        load_graph_file(_ARCH_GRAPH), _REPO_ROOT, rows={"task_architecture_review": row}
    ) == [
        Violation(
            "nodes.generate.promptSource",
            "generate-tokens: '<code_review_path>' does not occur in the block"
            " '### A2.1 Generate the architecture review' cuts",
        )
    ]


def test_a_row_index_no_generator_token_carries_is_found() -> None:
    row = replace(ARCHITECTURE_ROW, index="{state_dir}/elsewhere/{branch}_arch_review.md")

    assert core_agreement_violations(
        load_graph_file(_ARCH_GRAPH), _REPO_ROOT, rows={"task_architecture_review": row}
    ) == [
        Violation(
            "rows.task_architecture_review.index",
            "generate-tokens: index '<state_dir>/elsewhere/<branch>_arch_review.md' is none of"
            " the generator's token templates",
        )
    ]


def test_a_setup_table_with_no_row_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _GENERATOR_CORE)
    _replace(tmp_path, _GENERATOR_CORE, "2. **Establish file paths.**", "2. **Paths, elsewhere.**")

    assert core_agreement_violations(load_graph_file(_ARCH_GRAPH), tmp_path) == [
        Violation(
            "",
            "generate-tokens: plugin/instructions/plan_orchestration_instructions_core.md"
            " ## Setup step 2 table yields no row; refusing to pass without it",
        )
    ]


def test_the_real_branch_review_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_BRANCH_GRAPH), _REPO_ROOT) == []


def test_unchanged_planted_documents_yield_no_branch_review_finding(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _GENERATOR_CORE)

    assert core_agreement_violations(load_graph_file(_BRANCH_GRAPH), tmp_path) == []


def test_a_meta_node_with_no_prompt_source_is_found() -> None:
    graph = _branch_json()
    del graph["nodes"]["meta"]["promptSource"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "",
            "cap-matches-core: node 'meta' promptSource `>= <N>` yields no value; refusing to"
            " pass without it",
        ),
        Violation(
            "nodes.meta.promptSource",
            "loop-dispatch: dispatch node 'meta' declares no promptSource; a meta-review's"
            " prompt is cut from its core",
        ),
    ]


def test_a_meta_node_dispatching_another_agent_is_found() -> None:
    graph = _branch_json()
    graph["nodes"]["meta"]["agent"] = "branch-reviewer"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.meta.agent",
            "loop-dispatch: dispatch node 'meta' dispatches 'branch-reviewer', not the"
            " meta-review's 'review-plan-reviewer'",
        )
    ]


def test_an_answer_node_declaring_a_prompt_source_is_found() -> None:
    graph = _branch_json()
    graph["nodes"]["answer"]["promptSource"] = _BRANCH_B1_SOURCE

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.answer.promptSource",
            "loop-dispatch: dispatch node 'answer' declares promptSource"
            f" '{_BRANCH_B1_SOURCE}'; a generator's revision and answer prompts are"
            " host/loop_templates/'s",
        )
    ]


def test_a_revise_node_dispatching_another_agent_is_found() -> None:
    graph = _branch_json()
    graph["nodes"]["revise"]["agent"] = "layer-implementer"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.revise.agent",
            "loop-dispatch: dispatch node 'revise' dispatches 'layer-implementer', not the"
            " generator's 'branch-reviewer'",
        )
    ]


def test_a_meta_block_count_the_node_does_not_declare_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _GENERATOR_CORE)
    _replace(
        tmp_path,
        _GENERATOR_CORE,
        "\n2. Parse the return — read it",
        "\n```\nsecond block\n```\n\n2. Parse the return — read it",
    )

    assert core_agreement_violations(load_graph_file(_BRANCH_GRAPH), tmp_path) == [
        Violation(
            "nodes.meta.promptSource",
            "prompt-source-in-core: '### B.2 Meta-review the review plan' carries 2 fenced"
            " block(s) in plugin/instructions/plan_orchestration_instructions_core.md, node"
            " 'meta' declares 1 prompt(s)",
        )
    ]


def test_a_meta_token_absent_from_the_meta_block_is_found() -> None:
    generator = CODE_REVIEW_ROW.generator
    assert generator is not None and generator.meta is not None
    meta = replace(
        generator.meta,
        tokens=(
            *generator.meta.tokens,
            ("task_prompt_path", "{state_dir}/task_prompts/{branch}_task_prompt.md"),
        ),
    )
    row = replace(CODE_REVIEW_ROW, generator=replace(generator, meta=meta))

    assert core_agreement_violations(
        load_graph_file(_BRANCH_GRAPH), _REPO_ROOT, rows={"task_branch_review": row}
    ) == [
        Violation(
            "nodes.meta.promptSource",
            "generate-tokens: '<task_prompt_path>' does not occur in the block"
            " '### B.2 Meta-review the review plan' cuts",
        )
    ]


def test_a_block_token_the_builder_does_not_render_is_found() -> None:
    generator = CODE_REVIEW_ROW.generator
    assert generator is not None
    tokens = tuple(
        (name, template) for name, template in generator.tokens if name != "per_task_findings_root"
    )
    row = replace(CODE_REVIEW_ROW, generator=replace(generator, tokens=tokens))

    assert core_agreement_violations(
        load_graph_file(_BRANCH_GRAPH), _REPO_ROOT, rows={"task_branch_review": row}
    ) == [
        Violation(
            "nodes.generate.promptSource",
            "generate-tokens: '<per_task_findings_root>' occurs in the block"
            " '### B.1 Generate the review plan' cuts, and the builder renders no such token",
        )
    ]


def test_a_meta_token_the_setup_table_does_not_state_is_found() -> None:
    generator = CODE_REVIEW_ROW.generator
    assert generator is not None and generator.meta is not None
    moved = "{state_dir}/meta_reviews/{branch}/"
    tokens = tuple(
        (name, moved if name == "review_plan_review_folder" else template)
        for name, template in generator.meta.tokens
    )
    meta = replace(generator.meta, tokens=tokens)
    row = replace(CODE_REVIEW_ROW, generator=replace(generator, meta=meta))

    assert core_agreement_violations(
        load_graph_file(_BRANCH_GRAPH), _REPO_ROOT, rows={"task_branch_review": row}
    ) == [
        Violation(
            "rows.task_branch_review.meta.tokens.review_plan_review_folder",
            "generate-tokens: '<review_plan_review_folder>' is '<state_dir>/meta_reviews/"
            "<branch>/', plugin/instructions/plan_orchestration_instructions_core.md"
            " ## Setup step 2 table states '<state_dir>/review_plan_reviews/<branch>/'",
        )
    ]


def test_a_meta_cap_the_core_does_not_state_is_found() -> None:
    graph = _branch_json()
    graph["counters"]["iteration"]["cap"] = 4

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4, core states 5 at ### Per-unit review step"
            " `iteration >= <N>`",
        ),
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4,"
            " plugin/instructions/plan_orchestration_instructions_core.md states 5 at"
            " ### B.2 Meta-review the review plan `>= <N>`",
        ),
    ]


def test_a_removed_meta_cap_phrase_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _GENERATOR_CORE)
    _replace(tmp_path, _GENERATOR_CORE, "If `>= 5`, `<escalate>`", "At the cap, `<escalate>`")

    assert core_agreement_violations(load_graph_file(_BRANCH_GRAPH), tmp_path) == [
        Violation(
            "",
            "cap-matches-core: ### B.2 Meta-review the review plan `>= <N>` yields no value in"
            " plugin/instructions/plan_orchestration_instructions_core.md; refusing to pass"
            " without it",
        )
    ]


def test_a_question_push_routed_to_a_node_is_found() -> None:
    graph = _branch_json_with_pushed({"to": "pick"})

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.questions_push.outcomes.pushed",
            "function-park-resumes: node 'questions_push' routes 'pushed' to a node, not to"
            " '<review_ask>' resuming at 'answer'",
        )
    ]


def test_a_question_push_bound_to_another_interrupt_is_found() -> None:
    graph = _branch_json_with_pushed({"binding": "<ask>", "resume": "questions_push"})

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.questions_push.outcomes.pushed",
            "function-park-resumes: node 'questions_push' binds 'pushed' to '<ask>', not to"
            " '<review_ask>' resuming at 'answer'",
        )
    ]


def test_a_question_push_with_no_pushed_edge_is_found() -> None:
    graph = _branch_json_with_pushed(None)

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.questions_push.outcomes",
            "function-park-resumes: function node 'questions_push' declares no 'pushed' outcome",
        )
    ]


def test_a_review_ask_park_resuming_at_generate_is_found() -> None:
    graph = _branch_json_with_pushed({"binding": "<review_ask>", "resume": "generate"})

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.questions_push.outcomes.pushed",
            "function-park-resumes: node 'questions_push' parks 'pushed' on '<review_ask>'"
            " resuming at 'generate', not at 'answer'",
        )
    ]


def test_a_question_commit_with_no_landed_wrong_edge_is_found() -> None:
    graph = _branch_json()
    del graph["nodes"]["commit_questions"]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_questions.outcomes",
            "function-park-resumes: function node 'commit_questions' declares no 'landed_wrong'"
            " outcome",
        )
    ]


def test_a_meta_flip_with_no_landed_wrong_edge_is_found() -> None:
    graph = _branch_json()
    del graph["nodes"]["meta_flip"]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.meta_flip.outcomes",
            "function-park-resumes: function node 'meta_flip' declares no 'landed_wrong' outcome",
        )
    ]


def test_the_real_skeptic_review_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_SKEPTIC_GRAPH), _REPO_ROOT) == []


def test_unchanged_planted_documents_yield_no_skeptic_review_finding(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _GENERATOR_CORE)

    assert core_agreement_violations(load_graph_file(_SKEPTIC_GRAPH), tmp_path) == []


def test_a_skeptic_question_push_routed_to_a_node_is_found() -> None:
    graph = _skeptic_json()
    graph["nodes"]["questions_push"]["outcomes"]["pushed"] = {"to": "pick"}
    graph["nodes"]["generate"]["outcomes"]["questions"] = {"to": "answer"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.questions_push.outcomes.pushed",
            "function-park-resumes: node 'questions_push' routes 'pushed' to a node, not to"
            " '<review_ask>' resuming at 'answer'",
        )
    ]


def test_a_skeptic_meta_cap_the_core_does_not_state_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _GENERATOR_CORE)
    _replace(
        tmp_path,
        _GENERATOR_CORE,
        "If `>= 5`, `<escalate>`, naming `` `review-plan-reviewer.findings_file` ``. Else spawn"
        " `skeptic-reviewer`",
        "If `>= 4`, `<escalate>`, naming `` `review-plan-reviewer.findings_file` ``. Else spawn"
        " `skeptic-reviewer`",
    )

    assert core_agreement_violations(load_graph_file(_SKEPTIC_GRAPH), tmp_path) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 5,"
            " plugin/instructions/plan_orchestration_instructions_core.md states 4 at"
            " ### C2.2 Meta-review the skeptic review `>= <N>`",
        )
    ]


def test_the_real_interactive_tests_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_TESTS_GRAPH), _REPO_ROOT) == []


@pytest.mark.parametrize("node", ["commit_pass", "commit_open_pass", "commit_findings", "tick"])
def test_an_interactive_tests_commit_with_no_landed_wrong_edge_is_found(node: str) -> None:
    graph = _tests_json()
    del graph["nodes"][node]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes",
            f"function-park-resumes: function node '{node}' declares no 'landed_wrong' outcome",
        )
    ]


def test_a_tests_round_cap_the_core_does_not_state_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _GENERATOR_CORE)
    _replace(tmp_path, _GENERATOR_CORE, "`MAX_QA_ROUNDS = 3`. If QA", "`MAX_QA_ROUNDS = 4`. If QA")

    assert core_agreement_violations(load_graph_file(_TESTS_GRAPH), tmp_path) == [
        Violation(
            "rows.task_interactive_tests.round_cap",
            "tests-round-cap: the user is asked from 3 failed rounds,"
            " plugin/instructions/plan_orchestration_instructions_core.md states 4 at"
            " ### E.4 Re-test `MAX_QA_ROUNDS = <N>`",
        )
    ]


def test_a_retest_step_with_no_round_cap_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _GENERATOR_CORE)
    _replace(tmp_path, _GENERATOR_CORE, "`MAX_QA_ROUNDS = 3`. If QA", "If QA")

    assert core_agreement_violations(load_graph_file(_TESTS_GRAPH), tmp_path) == [
        Violation(
            "",
            "tests-round-cap: ### E.4 Re-test `MAX_QA_ROUNDS = <N>` yields no value in"
            " plugin/instructions/plan_orchestration_instructions_core.md; refusing to pass"
            " without it",
        )
    ]


def test_a_tests_round_cap_that_does_not_stop_is_found() -> None:
    graph = _tests_json()
    graph["nodes"]["resolve"]["outcomes"]["round_cap"] = {"binding": "<ask>", "resume": "resolve"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.resolve.outcomes.round_cap",
            "tests-round-cap: node 'resolve' binds 'round_cap' to '<ask>', which is not a stop"
            " binding",
        )
    ]


def test_an_interactive_tests_graph_with_no_resolve_node_is_found() -> None:
    graph = _tests_json()
    nodes = graph["nodes"]
    nodes["decide"] = nodes.pop("resolve")
    nodes["decide"]["outcomes"]["error"]["resume"] = "decide"
    nodes["server"]["outcomes"]["interrupted"]["to"] = "decide"
    nodes["findings_push"]["outcomes"]["pushed"]["to"] = "decide"
    graph["start"] = "decide"
    graph["entries"] = ["decide"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes",
            "tests-round-cap: flow 'task_interactive_tests' has no 'resolve' function node",
        )
    ]


def test_the_real_round_interactive_tests_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_TESTS_GRAPH), _REPO_ROOT) == []


def test_a_tests_round_cap_the_user_review_core_does_not_state_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _GENERATOR_CORE, _FIXES_CORE)
    _replace(tmp_path, _FIXES_CORE, "`MAX_QA_ROUNDS = 3` counts", "`MAX_QA_ROUNDS = 4` counts")

    assert core_agreement_violations(load_graph_file(_REVIEW_TESTS_GRAPH), tmp_path) == [
        Violation(
            "rows.user_review_interactive_tests.round_cap",
            "tests-round-cap: the user is asked from 3 failed rounds,"
            " plugin/instructions/user_review_fixes_instructions_core.md states 4 at"
            " ### QA.1+ Run the QA loop (Phase E, E.0–E.4) `MAX_QA_ROUNDS = <N>`",
        )
    ]


def test_the_real_interactive_test_fixes_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_TEST_FIXES_GRAPH), _REPO_ROOT) == []


def test_the_interactive_test_fixes_graph_ticks_no_ledger_entry() -> None:
    graph: dict[str, Any] = json.loads(_TEST_FIXES_GRAPH.read_text(encoding="utf-8"))
    ticking = [
        f"nodes.{node_id}.outcomes.{outcome}"
        for node_id, node in graph["nodes"].items()
        for outcome, edge in node.get("outcomes", {}).items()
        if "milestone" in edge
    ]

    assert ticking == []
    assert "flip_row_entry" not in graph["vocabulary"]["functions"]


def test_the_real_run_gates_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_GATES_GRAPH), _REPO_ROOT) == []


def test_a_gate_cap_the_core_does_not_state_is_found() -> None:
    graph = _gates_json()
    graph["counters"]["iteration"]["cap"] = 4

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4,"
            " plugin/instructions/plan_orchestration_instructions_core.md states 5 at"
            " ### G.2.1 Architecture gate over the test fix plan `>= <N>`",
        )
    ]


def test_a_test_fix_plan_commit_with_no_landed_wrong_edge_is_found() -> None:
    graph = _gates_json()
    del graph["nodes"]["commit_plan"]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_plan.outcomes",
            "function-park-resumes: function node 'commit_plan' declares no 'landed_wrong' outcome",
        )
    ]


def test_a_fix_loop_dispatching_another_agent_is_found() -> None:
    graph = _gates_json()
    graph["nodes"]["implement"]["agent"] = "layer-reviewer"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.implement.agent",
            "loop-dispatch: dispatch node 'implement' dispatches 'layer-reviewer', not the fix"
            " loop's 'layer-implementer'",
        )
    ]


def test_a_fix_loop_dispatch_declaring_a_prompt_source_is_found() -> None:
    graph = _gates_json()
    graph["nodes"]["implement"]["promptSource"] = graph["nodes"]["write"]["promptSource"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.implement.promptSource",
            "loop-dispatch: dispatch node 'implement' declares promptSource"
            " 'instructions/plan_orchestration_instructions_core.md → ## Phase G — Run gates →"
            " ### G.2 Write and review the test fix plan'; a loop flow's prompts are"
            " host/loop_templates/'s",
        )
    ]


def test_a_run_gates_graph_with_no_implement_dispatch_is_found() -> None:
    graph = _gates_json()
    nodes = graph["nodes"]
    nodes["fix"] = nodes.pop("implement")
    nodes["fix"]["promptSource"] = nodes["write"]["promptSource"]
    nodes["pick"]["outcomes"]["next"]["to"] = "fix"
    nodes["advance"]["outcomes"]["more_layers"]["to"] = "fix"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes",
            "loop-dispatch: flow 'task_run_gates' has a fix loop and no 'implement' dispatch node",
        )
    ]


def test_a_round_cap_routed_to_the_end_is_found() -> None:
    graph = _gates_json()
    graph["nodes"]["gates"]["outcomes"]["round_cap"] = {"to": "gates_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes.round_cap",
            "gate-stops: node 'gates' routes 'round_cap' to a node, not to a stop binding",
        )
    ]


def test_a_round_cap_bound_to_an_interrupt_is_found() -> None:
    graph = _gates_json()
    graph["nodes"]["gates"]["outcomes"]["round_cap"] = {"binding": "<ask>", "resume": "gates"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes.round_cap",
            "gate-stops: node 'gates' binds 'round_cap' to '<ask>', which is not a stop binding",
        )
    ]


def test_a_round_cap_stopping_with_another_reason_is_found() -> None:
    graph = _gates_json()
    graph["nodes"]["gates"]["outcomes"]["round_cap"]["reason"] = "cap"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes.round_cap",
            "gate-stops: node 'gates' stops 'round_cap' with reason 'cap', not 'round_cap'",
        )
    ]


def test_a_gates_node_with_no_round_cap_edge_is_found() -> None:
    graph = _gates_json()
    del graph["nodes"]["gates"]["outcomes"]["round_cap"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes",
            "gate-stops: function node 'gates' declares no 'round_cap' outcome",
        )
    ]


def test_a_run_gates_graph_with_no_gates_node_is_found() -> None:
    graph = _gates_json()
    nodes = graph["nodes"]
    nodes["run"] = nodes.pop("gates")
    nodes["run"]["outcomes"]["error"]["resume"] = "run"
    nodes["resolve"]["outcomes"]["run"]["to"] = "run"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation("nodes", "gate-stops: flow 'task_run_gates' has no 'gates' function node")
    ]


def test_the_real_review_run_gates_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_GATES_GRAPH), _REPO_ROOT) == []


def test_a_round_fix_arm_sent_to_the_end_is_found() -> None:
    graph = _review_gates_json()
    graph["nodes"]["resolve"]["outcomes"]["fix"] = {"to": "gates_end"}
    graph["nodes"]["gates"]["outcomes"]["interrupted"] = {"to": "pick"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.resolve.outcomes.fix",
            "round-hand-off: node 'resolve' routes 'fix' to 'gates_end', not to 'pick'",
        )
    ]


def test_a_round_fix_review_dispatching_another_agent_is_found() -> None:
    graph = _review_gates_json()
    graph["nodes"]["review"]["agent"] = "layer-implementer"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.review.agent",
            "loop-dispatch: dispatch node 'review' dispatches 'layer-implementer', not the fix"
            " loop's 'layer-reviewer'",
        )
    ]


def test_the_real_docs_survey_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_DOCS_SURVEY_GRAPH), _REPO_ROOT) == []


def test_a_docs_survey_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _docs_survey_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "survey_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


@pytest.mark.parametrize("load", [_docs_survey_json, _review_docs_json], ids=["task", "round"])
@pytest.mark.parametrize(
    ("edge", "at", "problem"),
    [
        (
            None,
            "nodes.switched_off.outcomes",
            "function node 'switched_off' declares no 'phase_off' outcome",
        ),
        (
            {"to": "tick"},
            "nodes.switched_off.outcomes.phase_off",
            "node 'switched_off' routes 'phase_off' to a node, not to an interrupt binding",
        ),
        (
            {"binding": "<ask>", "resume": "check"},
            "nodes.switched_off.outcomes.phase_off",
            "node 'switched_off' parks 'phase_off' resuming at 'check', not at itself",
        ),
    ],
    ids=["missing", "routed", "resumed-elsewhere"],
)
def test_a_docs_phase_off_that_does_not_park_at_its_node_is_found(
    load: Callable[[], dict[str, Any]], edge: dict[str, str] | None, at: str, problem: str
) -> None:
    graph = load()
    outcomes = graph["nodes"]["switched_off"]["outcomes"]
    if edge is None:
        del outcomes["phase_off"]
    else:
        outcomes["phase_off"] = edge

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(at, f"function-park-resumes: {problem}")
    ]


@pytest.mark.parametrize("load", [_docs_survey_json, _review_docs_json], ids=["task", "round"])
def test_a_docs_phase_off_with_no_landed_wrong_edge_is_found(
    load: Callable[[], dict[str, Any]],
) -> None:
    graph = load()
    del graph["nodes"]["switched_off"]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.switched_off.outcomes",
            "function-park-resumes: function node 'switched_off' declares no 'landed_wrong'"
            " outcome",
        )
    ]


@pytest.mark.parametrize("load", [_docs_survey_json, _review_docs_json], ids=["task", "round"])
def test_a_docs_phase_off_that_landed_wrong_routed_to_a_node_is_found(
    load: Callable[[], dict[str, Any]],
) -> None:
    graph = load()
    graph["nodes"]["switched_off"]["outcomes"]["landed_wrong"] = {"to": "survey_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.switched_off.outcomes.landed_wrong",
            "function-park-resumes: node 'switched_off' routes 'landed_wrong' to a node, not to"
            " an interrupt binding",
        )
    ]


def test_a_docs_document_heading_missing_from_the_instructions_is_found(tmp_path: Path) -> None:
    core = CORE_FOR_FLOW["task_docs_survey"]
    _plant(tmp_path, core)
    graph = load_graph_file(_DOCS_SURVEY_GRAPH)
    assert core_agreement_violations(graph, tmp_path) == []

    _replace(tmp_path, core, "### The revision dispatch\n", "### The second dispatch\n")
    assert core_agreement_violations(graph, tmp_path) == [
        Violation(
            "nodes.revise.promptSource",
            "prompt-source-in-core: the heading '### The revision dispatch' is not under"
            f" '## Loop' in '{tmp_path / core}'",
        )
    ]


def test_the_real_round_docs_survey_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_DOCS_GRAPH), _REPO_ROOT) == []


def _assert_docs_graphs_match(task_graph: dict[str, Any], round_graph: dict[str, Any]) -> None:
    own_keys = ("flow", "description")
    task_walk = {key: value for key, value in task_graph.items() if key not in own_keys}
    round_walk = {key: value for key, value in round_graph.items() if key not in own_keys}
    assert task_walk == round_walk, (
        "cli/templates/scripts/flows/task_docs_survey.graph.json and"
        " cli/templates/scripts/flows/user_review_docs_survey.graph.json differ beyond `flow` and"
        " `description`; make the same change in both"
    )


def test_the_two_docs_survey_graphs_differ_only_in_flow_and_description() -> None:
    _assert_docs_graphs_match(_docs_survey_json(), _review_docs_json())


def test_a_route_changed_in_one_docs_survey_graph_alone_is_found() -> None:
    round_graph = _review_docs_json()
    assert round_graph["nodes"]["review"]["outcomes"]["FAIL"] == {"to": "next"}
    round_graph["nodes"]["review"]["outcomes"]["FAIL"] = {"to": "save"}

    with pytest.raises(AssertionError) as raised:
        _assert_docs_graphs_match(_docs_survey_json(), round_graph)

    assert str(raised.value).startswith(
        "cli/templates/scripts/flows/task_docs_survey.graph.json and"
        " cli/templates/scripts/flows/user_review_docs_survey.graph.json differ beyond `flow` and"
        " `description`; make the same change in both"
    )


def test_the_real_branch_statistics_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_STATISTICS_GRAPH), _REPO_ROOT) == []


def test_a_statistics_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _statistics_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "statistics_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_real_improvement_observations_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_OBSERVATIONS_GRAPH), _REPO_ROOT) == []


def test_an_observations_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _observations_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "observations_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_real_round_observations_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_OBSERVATIONS_GRAPH), _REPO_ROOT) == []


def test_a_round_observations_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _review_observations_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "observations_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_real_clarification_digest_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_DIGEST_GRAPH), _REPO_ROOT) == []


def test_a_digest_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _digest_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "digest_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_real_round_clarification_digest_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_DIGEST_GRAPH), _REPO_ROOT) == []


def test_a_round_digest_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _review_digest_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "digest_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_run_complete_graph_agrees_with_its_function_table() -> None:
    assert core_agreement_violations(load_graph_file(_COMPLETE_GRAPH), _REPO_ROOT) == []


def test_a_run_complete_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _complete_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "complete_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_round_run_complete_graph_agrees_with_its_function_table() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_COMPLETE_GRAPH), _REPO_ROOT) == []


def test_a_round_run_complete_tick_that_landed_wrong_routed_to_a_node_is_found() -> None:
    graph = _review_complete_json()
    graph["nodes"]["tick"]["outcomes"]["landed_wrong"] = {"to": "complete_end"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.outcomes.landed_wrong",
            "function-park-resumes: node 'tick' routes 'landed_wrong' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_the_real_fix_planning_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_FIX_PLANNING_GRAPH), _REPO_ROOT) == []


def test_a_fix_planning_folder_its_block_does_not_state_is_found() -> None:
    graph = _fix_planning_json()
    # The other gate's folder, which the core does state: each gate is held to its own block.
    graph["nodes"]["business_parity_review"]["findingsFolder"] = (
        "{state_dir}/architecture_user_review_reviews/{branch}/user_review_{review_round}/"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.business_parity_review.findingsFolder",
            "findings-folder-in-core: findingsFolder is"
            " '<state_dir>/architecture_user_review_reviews/<branch>/user_review_<N>/', the block"
            " '### The business-parity gate's dispatch block' cuts states"
            " '<state_dir>/business_parity_user_review_reviews/<branch>/user_review_<N>/'",
        )
    ]


def test_a_fix_planning_block_with_no_folder_line_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _FIX_PLANNING_CORE)
    graph = load_graph_file(_FIX_PLANNING_GRAPH)
    assert core_agreement_violations(graph, tmp_path) == []

    _replace(
        tmp_path,
        _FIX_PLANNING_CORE,
        "findings_folder: <state_dir>/architecture_user_review_reviews/",
        "folder: <state_dir>/architecture_user_review_reviews/",
    )
    assert core_agreement_violations(graph, tmp_path) == [
        Violation(
            "nodes.architecture_review.findingsFolder",
            "findings-folder-in-core: the block '### The architecture gate's dispatch block' cuts"
            " yields no `findings_folder:` line; refusing to pass without it",
        )
    ]


def test_a_fix_planning_revision_note_the_core_does_not_state_is_found() -> None:
    graph = _fix_planning_json()
    graph["paths"]["revision_note"] = (
        "{state_dir}/plan_revisions/{branch}/fix_plan_{review_round}_note_{round}.md"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.fix_plan_round.revisionNote",
            "findings-folder-in-core: revision note is"
            " '<state_dir>/plan_revisions/<branch>/fix_plan_<N>_note_<fix_round>.md',"
            " plugin/instructions/user_review_fix_plan_writing_instructions_core.md states"
            " '<state_dir>/plan_revisions/<branch>/fix_plan_<N>_revision_<fix_round>.md'",
        )
    ]


def test_a_fix_planning_core_with_no_revision_note_path_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _FIX_PLANNING_CORE)
    _replace(
        tmp_path,
        _FIX_PLANNING_CORE,
        "`<revision_note>` is `<state_dir>",
        "`<revision_note>` names `<state_dir>",
    )

    assert core_agreement_violations(load_graph_file(_FIX_PLANNING_GRAPH), tmp_path) == [
        Violation(
            "",
            "findings-folder-in-core:"
            " plugin/instructions/user_review_fix_plan_writing_instructions_core.md yields no"
            " `<revision_note>` path; refusing to pass without it",
        )
    ]


def test_a_fix_planning_cap_the_core_does_not_state_is_found() -> None:
    graph = _fix_planning_json()
    graph["counters"]["iteration"]["cap"] = 4

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4, core states 5 at `fix_round − cap_base` has reached"
            " <n>",
        )
    ]


def test_a_fix_planning_core_without_the_cap_phrase_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _FIX_PLANNING_CORE)
    _replace(
        tmp_path,
        _FIX_PLANNING_CORE,
        "`fix_round − cap_base` has reached 5",
        "`fix_round − cap_base` is at the cap",
    )

    assert core_agreement_violations(load_graph_file(_FIX_PLANNING_GRAPH), tmp_path) == [
        Violation(
            "",
            "cap-matches-core: `fix_round − cap_base` has reached <n> yields no value in"
            " plugin/instructions/user_review_fix_plan_writing_instructions_core.md; refusing to"
            " pass without it",
        )
    ]


def test_a_fix_planning_converging_from_the_core_does_not_state_is_found() -> None:
    graph = _fix_planning_json()
    graph["nodes"]["fix_plan_round"]["convergingFrom"] = 3

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.fix_plan_round.convergingFrom",
            "cap-matches-core: graph convergingFrom 3, core states 2 at `full` while"
            " `fix_round − cap_base < <n>`",
        )
    ]


def test_a_fix_planning_core_without_the_full_phrase_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _FIX_PLANNING_CORE)
    _replace(
        tmp_path,
        _FIX_PLANNING_CORE,
        "`full` while `fix_round − cap_base < 2`",
        "`full` in the first rounds",
    )

    assert core_agreement_violations(load_graph_file(_FIX_PLANNING_GRAPH), tmp_path) == [
        Violation(
            "",
            "cap-matches-core: `full` while `fix_round − cap_base < <n>` yields no value in"
            " plugin/instructions/user_review_fix_plan_writing_instructions_core.md; refusing to"
            " pass without it",
        )
    ]


def test_a_fix_planning_question_park_resuming_elsewhere_is_found() -> None:
    graph = _fix_planning_json()
    graph["nodes"]["push_question_lessons"]["outcomes"]["pushed"]["resume"] = (
        "push_question_lessons"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_question_lessons.outcomes.pushed",
            "function-park-resumes: node 'push_question_lessons' parks 'pushed' on"
            " '<questions_ask>' resuming at 'push_question_lessons', not at 'fix_plan_writer'",
        )
    ]


def test_a_fix_planning_question_push_bound_to_another_interrupt_is_found() -> None:
    graph = _fix_planning_json()
    graph["nodes"]["push_question_lessons"]["outcomes"]["pushed"]["binding"] = "<ask>"
    graph["nodes"]["push_question_lessons"]["outcomes"]["pushed"]["resume"] = (
        "push_question_lessons"
    )

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_question_lessons.outcomes.pushed",
            "function-park-resumes: node 'push_question_lessons' binds 'pushed' to '<ask>', not to"
            " '<questions_ask>' resuming at 'fix_plan_writer'",
        )
    ]


def test_another_fix_planning_node_binding_the_question_park_is_found() -> None:
    graph = _fix_planning_json()
    graph["nodes"]["push_draft"]["outcomes"]["push_held"] = {
        "binding": "<questions_ask>",
        "resume": "fix_plan_writer",
    }

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.push_draft.outcomes.push_held",
            "function-park-resumes: node 'push_draft' binds 'push_held' to '<questions_ask>',"
            " which only 'push_question_lessons' binds, on 'pushed'",
        )
    ]


@pytest.mark.parametrize(
    "node", ["commit_lessons", "commit_draft", "commit_round_pass", "commit_fix_plan"]
)
def test_a_fix_planning_commit_with_no_landed_wrong_edge_is_found(node: str) -> None:
    graph = _fix_planning_json()
    del graph["nodes"][node]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes",
            f"function-park-resumes: function node '{node}' declares no 'landed_wrong' outcome",
        )
    ]


def test_the_real_user_review_fixes_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_FIXES_GRAPH), _REPO_ROOT) == []


def test_unchanged_planted_documents_yield_no_user_review_fixes_finding(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)

    assert core_agreement_violations(load_graph_file(_FIXES_GRAPH), tmp_path) == []


def test_a_fixes_cap_the_review_step_does_not_state_is_found() -> None:
    graph = _fixes_json()
    graph["counters"]["iteration"]["cap"] = 4

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4, core states 5 at ### Per-unit review step"
            " `iteration >= <N>`",
        )
    ]


def test_a_fixes_graph_with_no_limit_node_is_found() -> None:
    graph = _fixes_json()
    nodes = graph["nodes"]
    nodes["count"] = nodes.pop("limit")
    nodes["count"]["outcomes"]["error"]["resume"] = "count"
    nodes["pick"]["outcomes"]["next"]["to"] = "count"
    nodes["review"]["outcomes"]["FAIL"]["to"] = "count"
    nodes["advance"]["outcomes"]["more_layers"]["to"] = "count"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes",
            "limit-guards-implement: flow 'user_review_fixes' has no 'limit' function node",
        )
    ]


def test_a_limit_node_running_another_function_is_found() -> None:
    graph = _fixes_json()
    graph["nodes"]["limit"]["function"] = "advance_layer"
    del graph["vocabulary"]["functions"]["check_review_limit"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.limit.function",
            "limit-guards-implement: node 'limit' runs 'advance_layer', not 'check_review_limit'",
        )
    ]


def test_a_limit_node_with_no_within_edge_is_found() -> None:
    graph = _fixes_json()
    outcomes = graph["nodes"]["limit"]["outcomes"]
    outcomes["next"] = outcomes.pop("within")

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.limit.outcomes",
            "limit-guards-implement: function node 'limit' declares no 'within' outcome",
        )
    ]


def test_a_limit_node_with_no_spent_edge_is_found() -> None:
    graph = _fixes_json()
    del graph["nodes"]["limit"]["outcomes"]["spent"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.limit.outcomes",
            "limit-guards-implement: function node 'limit' declares no 'spent' outcome",
        )
    ]


@pytest.mark.parametrize(
    ("edge", "problem"),
    [
        ({"to": "implement"}, "routes 'spent' to a node, not to a stop binding"),
        (
            {"binding": "<ask>", "resume": "limit"},
            "binds 'spent' to '<ask>', which is not a stop binding",
        ),
        (
            {"binding": "<escalate>", "reason": "error"},
            "stops 'spent' with reason 'error', not 'cap'",
        ),
    ],
)
def test_a_spent_limit_that_does_not_stop_at_the_cap_is_found(
    edge: dict[str, str], problem: str
) -> None:
    graph = _fixes_json()
    graph["nodes"]["limit"]["outcomes"]["spent"] = edge

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation("nodes.limit.outcomes.spent", f"limit-guards-implement: node 'limit' {problem}")
    ]


def test_a_fixes_graph_with_no_implement_dispatch_is_found() -> None:
    graph = _fixes_json()
    nodes = graph["nodes"]
    nodes["fix"] = nodes.pop("implement")
    nodes["limit"]["outcomes"]["within"]["to"] = "fix"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes",
            "limit-guards-implement: flow 'user_review_fixes' has no 'implement' dispatch node",
        )
    ]


@pytest.mark.parametrize(("node", "outcome"), [("review", "FAIL"), ("advance", "more_layers")])
def test_a_route_to_implement_past_the_limit_is_found(node: str, outcome: str) -> None:
    graph = _fixes_json()
    graph["nodes"][node]["outcomes"][outcome]["to"] = "implement"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes.{outcome}",
            f"limit-guards-implement: node '{node}' leads to 'implement' without 'limit'",
        )
    ]


def test_a_resume_at_implement_past_the_limit_is_found() -> None:
    graph = _fixes_json()
    graph["nodes"]["review"]["outcomes"]["blocker"] = {"binding": "<ask>", "resume": "implement"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.review.outcomes.blocker",
            "limit-guards-implement: node 'review' leads to 'implement' without 'limit'",
        )
    ]


def test_a_skip_to_implement_past_the_limit_is_found() -> None:
    graph = _fixes_json()
    graph["vocabulary"]["predicates"]["entry_open"] = {"records": "ledger", "inRoundCounts": False}
    graph["nodes"]["pick"]["skip"] = [{"when": "entry_open", "to": "implement"}]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.pick.skip[0].to",
            "limit-guards-implement: node 'pick' leads to 'implement' without 'limit'",
        )
    ]


def test_a_fix_findings_folder_the_setup_table_does_not_give_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)
    _replace(
        tmp_path,
        _FIXES_CORE,
        "`<state_dir>/user_review_fix_plan_point_reviews/<branch>_fix_plan/`",
        "`<state_dir>/fix_reviews/<branch>/`",
    )

    assert core_agreement_violations(load_graph_file(_FIXES_GRAPH), tmp_path) == [
        Violation(
            "rows.user_review_fixes.findings_folder",
            "fix-row-in-core: findings folder is"
            " '<state_dir>/user_review_fix_plan_point_reviews/<branch>_fix_plan/item_<K>/',"
            " plugin/instructions/user_review_fixes_instructions_core.md ## Setup step 2 table"
            " gives '<state_dir>/fix_reviews/<branch>/item_<K>/'",
        )
    ]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("2. **Establish file paths.**", "2. **Paths, elsewhere.**"),
        ("| `<per_item_findings_root>` |", "| `<findings_root>` |"),
    ],
)
def test_a_setup_table_with_no_findings_root_refuses_to_pass(
    tmp_path: Path, old: str, new: str
) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)
    _replace(tmp_path, _FIXES_CORE, old, new)

    assert core_agreement_violations(load_graph_file(_FIXES_GRAPH), tmp_path) == [
        Violation(
            "",
            "fix-row-in-core: `<per_item_findings_root>` yields no path in"
            " plugin/instructions/user_review_fixes_instructions_core.md ## Setup step 2 table;"
            " refusing to pass without it",
        )
    ]


def test_a_review_first_line_the_fix_row_does_not_state_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)
    _replace(
        tmp_path,
        _LOOP_CORE,
        "| none | `Review the in-progress task.` |",
        "| none | `Review the in-progress fix.` |",
    )

    assert core_agreement_violations(load_graph_file(_FIXES_GRAPH), tmp_path) == [
        Violation(
            "rows.user_review_fixes.review_first_line",
            "fix-row-in-core: review first line 'Review the in-progress task.' is not in row"
            " `UR-A` of plugin/instructions/unit_loop_core.md ## Substitution table",
        )
    ]


def test_a_substitution_table_with_no_fix_row_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)
    _replace(tmp_path, _LOOP_CORE, "| `UR-A` |", "| `UR-B` |")

    assert core_agreement_violations(load_graph_file(_FIXES_GRAPH), tmp_path) == [
        Violation(
            "",
            "fix-row-in-core: plugin/instructions/unit_loop_core.md ## Substitution table yields"
            " no row `UR-A`; refusing to pass without it",
        )
    ]


def test_the_real_round_interactive_test_fixes_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_REVIEW_TEST_FIXES_GRAPH), _REPO_ROOT) == []


def test_a_round_test_fixes_cap_the_review_step_does_not_state_is_found() -> None:
    graph = _review_test_fixes_json()
    graph["counters"]["iteration"]["cap"] = 4

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "counters.iteration.cap",
            "cap-matches-core: graph cap 4, core states 5 at ### Per-unit review step"
            " `iteration >= <N>`",
        )
    ]


def test_a_round_test_fixes_route_to_implement_past_the_limit_is_found() -> None:
    graph = _review_test_fixes_json()
    graph["nodes"]["review"]["outcomes"]["FAIL"]["to"] = "implement"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.review.outcomes.FAIL",
            "limit-guards-implement: node 'review' leads to 'implement' without 'limit'",
        )
    ]


def test_a_round_test_fixes_folder_the_setup_table_does_not_give_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)
    _replace(
        tmp_path,
        _FIXES_CORE,
        "`<state_dir>/qa_review_point_reviews/<branch>_qa_review_<round>/`",
        "`<state_dir>/qa_fix_reviews/<branch>_<round>/`",
    )

    assert core_agreement_violations(load_graph_file(_REVIEW_TEST_FIXES_GRAPH), tmp_path) == [
        Violation(
            "rows.user_review_interactive_test_fixes.findings_folder",
            "fix-row-in-core: findings folder is"
            " '<state_dir>/qa_review_point_reviews/<branch>_qa_review_<round>/item_<N>/',"
            " plugin/instructions/user_review_fixes_instructions_core.md ## Setup step 2 table"
            " gives '<state_dir>/qa_fix_reviews/<branch>_<round>/item_<N>/'",
        )
    ]


def test_a_round_test_fixes_first_line_row_e3_does_not_state_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _LOOP_CORE, _FIXES_CORE)
    # The text before the first line is row `E.3`'s alone: every other row keeps its own.
    _replace(
        tmp_path,
        _LOOP_CORE,
        "however many citations deep | none | `Review the in-progress review item.` |",
        "however many citations deep | none | `Review the in-progress fix.` |",
    )

    assert core_agreement_violations(load_graph_file(_REVIEW_TEST_FIXES_GRAPH), tmp_path) == [
        Violation(
            "rows.user_review_interactive_test_fixes.review_first_line",
            "fix-row-in-core: review first line 'Review the in-progress review item.' is not in"
            " row `E.3` of plugin/instructions/unit_loop_core.md ## Substitution table",
        )
    ]


def test_the_real_ui_test_plan_graph_agrees_with_the_real_documents() -> None:
    assert core_agreement_violations(load_graph_file(_UPDATE_GRAPH), _REPO_ROOT) == []


def test_a_renamed_ui_test_plan_heading_is_found(tmp_path: Path) -> None:
    _plant(tmp_path, _FIXES_CORE)
    graph = load_graph_file(_UPDATE_GRAPH)
    assert core_agreement_violations(graph, tmp_path) == []

    _replace(
        tmp_path,
        _FIXES_CORE,
        "### QA.0 Update the UI-test plan\n",
        "### QA.0 Augment the UI-test plan\n",
    )
    assert core_agreement_violations(graph, tmp_path) == [
        Violation(
            "nodes.ui_tests_writer.promptSource",
            "prompt-source-in-core: the heading '### QA.0 Update the UI-test plan' is not under"
            f" '## Phase QA — UI-test augment + QA loop' in '{tmp_path / _FIXES_CORE}'",
        )
    ]


def test_an_update_function_the_table_does_not_hold_is_found() -> None:
    graph = _update_json()
    graph["nodes"]["tick"]["function"] = "tick_statistics"
    functions = graph["vocabulary"]["functions"]
    functions["tick_statistics"] = functions.pop("tick_ui_test_update")

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.tick.function",
            "function-bound: node 'tick' names function 'tick_statistics', which the flow host's"
            " function table does not hold",
        )
    ]


@pytest.mark.parametrize("node", ["commit_update", "commit_questions", "tick"])
def test_an_update_function_with_no_landed_wrong_edge_is_found(node: str) -> None:
    graph = _update_json()
    del graph["nodes"][node]["outcomes"]["landed_wrong"]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes",
            f"function-park-resumes: function node '{node}' declares no 'landed_wrong' outcome",
        )
    ]


def test_an_update_question_park_resuming_elsewhere_is_found() -> None:
    graph = _update_json()
    graph["nodes"]["commit_questions"]["outcomes"]["committed"]["resume"] = "tick"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_questions.outcomes.committed",
            "function-park-resumes: node 'commit_questions' parks 'committed' on '<writer_ask>'"
            " resuming at 'tick', not at 'ui_tests_writer'",
        )
    ]


@pytest.mark.parametrize(
    ("node", "outcome"),
    [("ui_tests_writer", "no_ui"), ("commit_update", "nothing"), ("commit_update", "redo")],
)
def test_an_update_route_that_is_missing_is_found(node: str, outcome: str) -> None:
    graph = _update_json()
    del graph["nodes"][node]["outcomes"][outcome]

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes",
            f"update-tick: node '{node}' declares no '{outcome}' outcome",
        )
    ]


@pytest.mark.parametrize(
    ("node", "outcome", "elsewhere", "target"),
    [
        ("ui_tests_writer", "no_ui", "update_end", "tick"),
        ("commit_update", "nothing", "update_end", "tick"),
        ("commit_update", "redo", "tick", "ui_tests_writer"),
    ],
)
def test_an_update_route_to_another_node_is_found(
    node: str, outcome: str, elsewhere: str, target: str
) -> None:
    graph = _update_json()
    graph["nodes"][node]["outcomes"][outcome]["to"] = elsewhere

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes.{outcome}",
            f"update-tick: node '{node}' routes '{outcome}' to '{elsewhere}', not to '{target}'",
        )
    ]


@pytest.mark.parametrize(
    ("node", "outcome", "target"),
    [
        ("ui_tests_writer", "no_ui", "tick"),
        ("commit_update", "nothing", "tick"),
        ("commit_update", "redo", "ui_tests_writer"),
    ],
)
def test_an_update_route_replaced_by_a_stop_is_found(node: str, outcome: str, target: str) -> None:
    graph = _update_json()
    graph["nodes"][node]["outcomes"][outcome] = {"binding": "<escalate>", "reason": "plan_changed"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            f"nodes.{node}.outcomes.{outcome}",
            f"update-tick: node '{node}' binds '{outcome}' to '<escalate>', not to the node"
            f" '{target}'",
        )
    ]


def test_an_update_graph_with_no_commit_update_node_is_found() -> None:
    graph = _update_json()
    nodes = graph["nodes"]
    nodes["commit"] = nodes.pop("commit_update")
    nodes["commit"]["outcomes"]["landed_wrong"]["resume"] = "commit"
    nodes["commit"]["outcomes"]["error"]["resume"] = "commit"
    nodes["ui_tests_writer"]["outcomes"]["returned"]["to"] = "commit"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes",
            "update-tick: flow 'user_review_ui_test_plan' has no 'commit_update' step node",
        )
    ]


def test_an_update_redo_with_no_increment_and_no_cap_edge_is_found_twice() -> None:
    graph = _update_json()
    graph["nodes"]["commit_update"]["outcomes"]["redo"] = {"to": "ui_tests_writer"}

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_update.outcomes.redo.increment",
            "update-tick: the edge increments no counter, not 'redo'",
        ),
        Violation(
            "nodes.commit_update.outcomes.redo.onCap",
            "update-tick: the edge declares no onCap",
        ),
    ]


def test_an_update_redo_incrementing_another_counter_is_found() -> None:
    graph = _update_json()
    graph["counters"]["again"] = {"cap": 2}
    graph["nodes"]["commit_update"]["outcomes"]["redo"]["increment"] = "again"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_update.outcomes.redo.increment",
            "update-tick: the edge increments 'again', not 'redo'",
        )
    ]


def test_an_update_graph_with_no_redo_counter_is_found() -> None:
    graph = _update_json()
    graph["counters"] = {"again": {"cap": 2}}
    graph["nodes"]["commit_update"]["outcomes"]["redo"]["increment"] = "again"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_update.outcomes.redo.increment",
            "update-tick: the edge increments 'again', not 'redo'",
        ),
        Violation("counters", "update-tick: graph has no counters.redo"),
    ]


def test_an_update_redo_cap_other_than_two_is_found() -> None:
    graph = _update_json()
    graph["counters"]["redo"]["cap"] = 3

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation("counters.redo.cap", "update-tick: graph cap 3, not 2")
    ]


def test_an_update_redo_cap_stopping_with_another_reason_is_found() -> None:
    graph = _update_json()
    graph["vocabulary"]["bindings"]["<escalate>"]["reasons"].append("error")
    graph["nodes"]["commit_update"]["outcomes"]["redo"]["onCap"]["reason"] = "error"

    assert core_agreement_violations(load_graph(graph), _REPO_ROOT) == [
        Violation(
            "nodes.commit_update.outcomes.redo.onCap",
            "update-tick: onCap stops with reason 'error', not 'plan_changed'",
        )
    ]


@pytest.mark.parametrize(
    ("on_cap", "problem"),
    [
        (None, "the edge declares no onCap"),
        (
            OnCapEdge("<ask>", "plan_changed", None, None, None),
            "onCap binds '<ask>', which is not a stop binding",
        ),
    ],
)
def test_an_update_redo_cap_that_does_not_stop_is_found(
    on_cap: OnCapEdge | None, problem: str
) -> None:
    graph = load_graph_file(_UPDATE_GRAPH)
    commit = graph.nodes["commit_update"]
    assert isinstance(commit, FunctionNode)
    redo = commit.outcomes["redo"]
    assert isinstance(redo, RouteEdge)
    planted = replace(commit, outcomes={**commit.outcomes, "redo": replace(redo, on_cap=on_cap)})

    assert core_agreement_violations(
        replace(graph, nodes={**graph.nodes, "commit_update": planted}), _REPO_ROOT
    ) == [Violation("nodes.commit_update.outcomes.redo.onCap", f"update-tick: {problem}")]


def test_the_real_phase_table_agrees_with_the_real_template_and_graph() -> None:
    assert phase_table_violations(_REPO_ROOT, _real_graphs()) == []


def test_the_real_phase_table_agrees_with_unchanged_planted_documents(tmp_path: Path) -> None:
    _plant(tmp_path)

    assert phase_table_violations(tmp_path, _real_graphs()) == []


def test_a_row_whose_flow_has_no_core_is_found() -> None:
    row = Phase("other_flow", ("P1", "P2", "P3"), "[other] ")

    assert phase_table_violations(
        _REPO_ROOT,
        {"other_flow": _real_graph(), "task_setup": _real_setup_graph()},
        tables={"task": (row,)},
        setup_tables={"task": (TASK_SETUP_PHASE,)},
    ) == [
        Violation("tables.task[0]", "phase-table: flow 'other_flow' has no core in CORE_FOR_FLOW")
    ]


def test_a_row_entry_not_in_the_template_is_found() -> None:
    row = Phase("task_plan_writing", ("P1", "P2", "P3", "P9"), "[plan-drive] ")

    assert phase_table_violations(
        _REPO_ROOT,
        _real_graphs(),
        tables={"task": (row,)},
        setup_tables={"task": (TASK_SETUP_PHASE,)},
    ) == [
        Violation(
            "tables.task[0].entries[3]",
            "phase-table: ledger id 'P9' is not a 'task' engine entry of"
            " plugin/instructions/autonomous_pause_and_ledger.md",
        )
    ]


def test_an_id_in_two_rows_is_found() -> None:
    first = Phase("task_plan_writing", ("P0", "P1"), "[plan-drive] ")
    second = Phase("task_plan_writing", ("P1", "P2"), "[plan-drive] ")

    assert phase_table_violations(
        _REPO_ROOT,
        {"task_plan_writing": _graph_without_ledgers(), "task_setup": _real_setup_graph()},
        tables={"task": (first, second)},
        setup_tables={"task": (TASK_SETUP_PHASE,)},
    ) == [
        Violation(
            "tables.task[1].entries[0]",
            "phase-table: ledger id 'P1' is already owned by tables.task[0]",
        )
    ]


def test_a_graph_routing_a_ledger_its_row_does_not_own_is_found() -> None:
    row = Phase("task_plan_writing", ("P2", "P3"), "[plan-drive] ")

    assert phase_table_violations(
        _REPO_ROOT,
        _real_graphs(),
        tables={"task": (row,)},
        setup_tables={"task": (TASK_SETUP_PHASE,)},
    ) == [
        Violation(
            "tables.task[0]",
            "phase-table: flow 'task_plan_writing' routes ledger 'P1' at"
            " nodes.plan_round.outcomes.PASS, which its row does not own",
        )
    ]


def test_a_missing_template_block_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path)
    _replace(tmp_path, LEDGER_DOC, "**Task engine**", "Task engine")

    assert phase_table_violations(tmp_path, _real_graphs()) == [
        Violation(
            "tables.task",
            "phase-table: plugin/instructions/autonomous_pause_and_ledger.md yields no 'task'"
            " engine template block; refusing to pass without it",
        )
    ]


def test_a_missing_user_review_block_refuses_to_pass(tmp_path: Path) -> None:
    _plant(tmp_path)
    _replace(tmp_path, LEDGER_DOC, "**User-review engine** (", "User-review engine (")

    assert phase_table_violations(
        tmp_path, _real_graphs(), tables={"user_review": ()}, setup_tables={}
    ) == [
        Violation(
            "tables.user_review",
            "phase-table: plugin/instructions/autonomous_pause_and_ledger.md yields no"
            " 'user_review' engine template block; refusing to pass without it",
        )
    ]


def test_the_user_review_block_ends_at_the_text_after_the_templates(tmp_path: Path) -> None:
    _plant(tmp_path)
    _replace(
        tmp_path,
        LEDGER_DOC,
        "An existing ledger may hold lines",
        "An existing ledger may hold lines\n- [ ] R9. Not a template entry\n",
    )
    row = Phase("task_plan_writing", ("R5", "R9"), "[plan-drive] ")

    assert phase_table_violations(
        tmp_path,
        {"task_plan_writing": _graph_without_ledgers()},
        tables={"user_review": (row,)},
        setup_tables={},
    ) == [
        Violation(
            "tables.user_review[0].entries[1]",
            "phase-table: ledger id 'R9' is not a 'user_review' engine entry of"
            " plugin/instructions/autonomous_pause_and_ledger.md",
        )
    ]


def test_an_engine_with_no_template_block_refuses_to_pass() -> None:
    assert phase_table_violations(
        _REPO_ROOT, _real_graphs(), tables={"other": (PLANNING_PHASE,)}, setup_tables={}
    ) == [
        Violation(
            "tables.other",
            "phase-table: plugin/instructions/autonomous_pause_and_ledger.md yields no 'other'"
            " engine template block; refusing to pass without it",
        )
    ]


def test_a_docs_engine_row_owning_a_ledger_id_is_found() -> None:
    row = Phase("docs_catalog_documents", ("Dd",), "[catalog-drive] ")

    assert phase_table_violations(
        _REPO_ROOT, _real_graphs(), tables={"docs": (row,)}, setup_tables={}
    ) == [
        Violation(
            "tables.docs[0].entries[0]",
            "phase-table: engine 'docs' has no ledger, and its row 'docs_catalog_documents' owns"
            " ledger id 'Dd'",
        )
    ]


def test_a_docs_engine_graph_routing_a_ledger_is_found() -> None:
    graph: dict[str, Any] = json.loads(_DOCS_DOCUMENTS_GRAPH.read_text(encoding="utf-8"))
    graph["nodes"]["next"]["outcomes"]["write"]["milestone"] = "Dd"

    assert phase_table_violations(
        _REPO_ROOT, {**_real_graphs(), "docs_catalog_documents": load_graph(graph)}
    ) == [
        Violation(
            "tables.docs[0]",
            "phase-table: flow 'docs_catalog_documents' routes ledger 'Dd' at"
            " nodes.next.outcomes.write, which its row does not own",
        )
    ]


def test_a_row_with_no_graph_is_found() -> None:
    assert phase_table_violations(_REPO_ROOT, {}) == [
        Violation("tables.task[0]", "phase-table: flow 'task_plan_writing' has no graph to check"),
        Violation(
            "tables.task[1]", "phase-table: flow 'task_implementation' has no graph to check"
        ),
        Violation("tables.task[2]", "phase-table: flow 'task_parity_review' has no graph to check"),
        Violation(
            "tables.task[3]", "phase-table: flow 'task_architecture_review' has no graph to check"
        ),
        Violation("tables.task[4]", "phase-table: flow 'task_branch_review' has no graph to check"),
        Violation(
            "tables.task[5]", "phase-table: flow 'task_skeptic_review' has no graph to check"
        ),
        Violation(
            "tables.task[6]", "phase-table: flow 'task_interactive_tests' has no graph to check"
        ),
        Violation(
            "tables.task[7]",
            "phase-table: flow 'task_interactive_test_fixes' has no graph to check",
        ),
        Violation("tables.task[8]", "phase-table: flow 'task_run_gates' has no graph to check"),
        Violation("tables.task[9]", "phase-table: flow 'task_docs_survey' has no graph to check"),
        Violation(
            "tables.task[10]", "phase-table: flow 'task_branch_statistics' has no graph to check"
        ),
        Violation(
            "tables.task[11]",
            "phase-table: flow 'task_improvement_observations' has no graph to check",
        ),
        Violation(
            "tables.task[12]",
            "phase-table: flow 'task_clarification_digest' has no graph to check",
        ),
        Violation("tables.task[13]", "phase-table: flow 'task_run_complete' has no graph to check"),
        Violation(
            "tables.user_review[0]",
            "phase-table: flow 'user_review_fix_planning' has no graph to check",
        ),
        Violation(
            "tables.user_review[1]", "phase-table: flow 'user_review_fixes' has no graph to check"
        ),
        Violation(
            "tables.user_review[2]",
            "phase-table: flow 'user_review_ui_test_plan' has no graph to check",
        ),
        Violation(
            "tables.user_review[3]",
            "phase-table: flow 'user_review_interactive_tests' has no graph to check",
        ),
        Violation(
            "tables.user_review[4]",
            "phase-table: flow 'user_review_interactive_test_fixes' has no graph to check",
        ),
        Violation(
            "tables.user_review[5]",
            "phase-table: flow 'user_review_run_gates' has no graph to check",
        ),
        Violation(
            "tables.user_review[6]",
            "phase-table: flow 'user_review_docs_survey' has no graph to check",
        ),
        Violation(
            "tables.user_review[7]",
            "phase-table: flow 'user_review_branch_statistics' has no graph to check",
        ),
        Violation(
            "tables.user_review[8]",
            "phase-table: flow 'user_review_improvement_observations' has no graph to check",
        ),
        Violation(
            "tables.user_review[9]",
            "phase-table: flow 'user_review_clarification_digest' has no graph to check",
        ),
        Violation(
            "tables.user_review[10]",
            "phase-table: flow 'user_review_run_complete' has no graph to check",
        ),
        Violation(
            "tables.docs[0]", "phase-table: flow 'docs_catalog_documents' has no graph to check"
        ),
        Violation("setup.task[0]", "phase-table: flow 'task_setup' has no graph to check"),
        Violation(
            "setup.user_review[0]", "phase-table: flow 'user_review_setup' has no graph to check"
        ),
        Violation("setup.docs[0]", "phase-table: flow 'docs_catalog_setup' has no graph to check"),
    ]


def test_a_setup_engine_with_no_phase_table_is_found() -> None:
    assert phase_table_violations(
        _REPO_ROOT, _real_graphs(), setup_tables={"other": (TASK_SETUP_PHASE,)}
    ) == [
        Violation(
            "setup.other", "phase-table: setup engine 'other' has no table in the phase tables"
        )
    ]


def test_a_setup_row_owning_a_ledger_id_is_found() -> None:
    row = Phase("task_setup", ("P0",), "[setup-drive] ")

    assert phase_table_violations(_REPO_ROOT, _real_graphs(), setup_tables={"task": (row,)}) == [
        Violation(
            "setup.task[0].entries[0]", "phase-table: setup row 'task_setup' owns ledger id 'P0'"
        )
    ]


def test_a_setup_row_whose_flow_has_no_core_is_found() -> None:
    row = Phase("other_setup", (), "[setup-drive] ")

    assert phase_table_violations(
        _REPO_ROOT,
        {
            "task_plan_writing": _real_graph(),
            "task_implementation": _real_loop_graph(),
            "task_parity_review": load_graph_file(_PARITY_GRAPH),
            "task_architecture_review": load_graph_file(_ARCH_GRAPH),
            "task_branch_review": load_graph_file(_BRANCH_GRAPH),
            "task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH),
            "task_interactive_tests": load_graph_file(_TESTS_GRAPH),
            "task_interactive_test_fixes": load_graph_file(_TEST_FIXES_GRAPH),
            "task_run_gates": load_graph_file(_GATES_GRAPH),
            "task_docs_survey": load_graph_file(_DOCS_SURVEY_GRAPH),
            "task_branch_statistics": load_graph_file(_STATISTICS_GRAPH),
            "task_improvement_observations": load_graph_file(_OBSERVATIONS_GRAPH),
            "task_clarification_digest": load_graph_file(_DIGEST_GRAPH),
            "task_run_complete": load_graph_file(_COMPLETE_GRAPH),
            "user_review_fix_planning": load_graph_file(_FIX_PLANNING_GRAPH),
            "user_review_fixes": load_graph_file(_FIXES_GRAPH),
            "user_review_ui_test_plan": load_graph_file(_UPDATE_GRAPH),
            "user_review_interactive_tests": load_graph_file(_REVIEW_TESTS_GRAPH),
            "user_review_interactive_test_fixes": load_graph_file(_REVIEW_TEST_FIXES_GRAPH),
            "user_review_run_gates": load_graph_file(_REVIEW_GATES_GRAPH),
            "user_review_docs_survey": load_graph_file(_REVIEW_DOCS_GRAPH),
            "user_review_branch_statistics": load_graph_file(_REVIEW_STATISTICS_GRAPH),
            "user_review_improvement_observations": load_graph_file(_REVIEW_OBSERVATIONS_GRAPH),
            "user_review_clarification_digest": load_graph_file(_REVIEW_DIGEST_GRAPH),
            "user_review_run_complete": load_graph_file(_REVIEW_COMPLETE_GRAPH),
            "docs_catalog_documents": load_graph_file(_DOCS_DOCUMENTS_GRAPH),
            "other_setup": _real_setup_graph(),
        },
        setup_tables={"task": (row,)},
    ) == [
        Violation("setup.task[0]", "phase-table: flow 'other_setup' has no core in CORE_FOR_FLOW")
    ]


def test_a_setup_graph_routing_a_ledger_is_found() -> None:
    graph = _setup_json()
    graph["nodes"]["check_task_prompt"]["outcomes"]["present"]["milestone"] = "P0"

    assert phase_table_violations(
        _REPO_ROOT,
        {
            "task_plan_writing": _real_graph(),
            "task_implementation": _real_loop_graph(),
            "task_parity_review": load_graph_file(_PARITY_GRAPH),
            "task_architecture_review": load_graph_file(_ARCH_GRAPH),
            "task_branch_review": load_graph_file(_BRANCH_GRAPH),
            "task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH),
            "task_interactive_tests": load_graph_file(_TESTS_GRAPH),
            "task_interactive_test_fixes": load_graph_file(_TEST_FIXES_GRAPH),
            "task_run_gates": load_graph_file(_GATES_GRAPH),
            "task_docs_survey": load_graph_file(_DOCS_SURVEY_GRAPH),
            "task_branch_statistics": load_graph_file(_STATISTICS_GRAPH),
            "task_improvement_observations": load_graph_file(_OBSERVATIONS_GRAPH),
            "task_clarification_digest": load_graph_file(_DIGEST_GRAPH),
            "task_run_complete": load_graph_file(_COMPLETE_GRAPH),
            "user_review_fix_planning": load_graph_file(_FIX_PLANNING_GRAPH),
            "user_review_fixes": load_graph_file(_FIXES_GRAPH),
            "user_review_ui_test_plan": load_graph_file(_UPDATE_GRAPH),
            "user_review_interactive_tests": load_graph_file(_REVIEW_TESTS_GRAPH),
            "user_review_interactive_test_fixes": load_graph_file(_REVIEW_TEST_FIXES_GRAPH),
            "user_review_run_gates": load_graph_file(_REVIEW_GATES_GRAPH),
            "user_review_docs_survey": load_graph_file(_REVIEW_DOCS_GRAPH),
            "user_review_branch_statistics": load_graph_file(_REVIEW_STATISTICS_GRAPH),
            "user_review_improvement_observations": load_graph_file(_REVIEW_OBSERVATIONS_GRAPH),
            "user_review_clarification_digest": load_graph_file(_REVIEW_DIGEST_GRAPH),
            "user_review_run_complete": load_graph_file(_REVIEW_COMPLETE_GRAPH),
            "task_setup": load_graph(graph),
            "user_review_setup": load_graph_file(_REVIEW_SETUP_GRAPH),
            "docs_catalog_setup": load_graph_file(_DOCS_SETUP_GRAPH),
            "docs_catalog_documents": load_graph_file(_DOCS_DOCUMENTS_GRAPH),
        },
    ) == [
        Violation(
            "setup.task[0]",
            "phase-table: flow 'task_setup' routes ledger 'P0' at"
            " nodes.check_task_prompt.outcomes.present, which its row does not own",
        )
    ]
