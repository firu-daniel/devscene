"""The rule this file exists to enforce: `bind_review_round` fills `{review_round}` and
`{round_suffix}` in every path and findings folder of the fix-planning graph, leaves the other
placeholders and the graph it was given as they were, and refuses a round below 1; and every name
`host/fix_plan_graph.py` owns is one the shipped graph declares.

The graph is the real `cli/templates/scripts/flows/user_review_fix_planning.graph.json`, read only.
Every expected value is a literal written from the task plan, never taken from the code under test.
"""

from pathlib import Path
from typing import Final

import pytest
from graphscene import DispatchNode, FlowGraph, load_graph_file

from devscene_flow_host.host import fix_plan_graph
from devscene_flow_host.host.fix_plan_graph import bind_review_round

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_fix_planning.graph.json"
)


def _folders(graph: FlowGraph) -> dict[str, str]:
    return {
        node.id: node.findings_folder
        for node in graph.nodes.values()
        if isinstance(node, DispatchNode) and node.findings_folder is not None
    }


@pytest.mark.parametrize(("number", "suffix"), [(1, ""), (2, "_2")])
def test_a_bound_graph_names_the_rounds_files(number: int, suffix: str) -> None:
    bound = bind_review_round(load_graph_file(_GRAPH), number)
    revisions = "{state_dir}/plan_revisions/{branch}"
    assert dict(bound.paths) == {
        "user_review": f"{{state_dir}}/user_reviews/{{branch}}_review{suffix}.md",
        "fix_plan_index": f"{{state_dir}}/user_reviews/{{branch}}_fix_plan{suffix}.md",
        "fix_plan_files": f"{{state_dir}}/user_reviews/{{branch}}_fix_plan{suffix}/",
        "revision_note": f"{revisions}/fix_plan_{number}_revision_{{round}}.md",
        "answers_record": f"{revisions}/fix_plan_{number}_answers.md",
    }
    folder = f"{{branch}}/user_review_{number}/"
    assert _folders(bound) == {
        "business_parity_review": f"{{state_dir}}/business_parity_user_review_reviews/{folder}",
        "architecture_review": f"{{state_dir}}/architecture_user_review_reviews/{folder}",
    }


def test_binding_leaves_the_given_graph_unchanged() -> None:
    graph = load_graph_file(_GRAPH)
    bind_review_round(graph, 2)
    assert graph == load_graph_file(_GRAPH)


def test_a_round_below_one_is_refused() -> None:
    with pytest.raises(ValueError):
        bind_review_round(load_graph_file(_GRAPH), 0)


def test_every_owned_name_is_the_shipped_graphs() -> None:
    graph = load_graph_file(_GRAPH)
    names = vars(fix_plan_graph)
    assert graph.flow == fix_plan_graph.FIX_PLANNING_FLOW
    assert {v for k, v in names.items() if k.endswith("_NODE")} == set(graph.nodes)
    assert {v for k, v in names.items() if k.endswith("_PATH")} == set(graph.paths)
    assert {v for k, v in names.items() if k.endswith("_BINDING")} == {
        "<ask>",
        "<questions_ask>",
        "<escalate>",
        "<fix_plan_done>",
    }
    assert {v for k, v in names.items() if k.endswith("_REASON")} == {
        "cap",
        "error",
        "blocker",
        "branch_gone",
    }
