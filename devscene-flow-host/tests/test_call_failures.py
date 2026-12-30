"""The rule this file exists to enforce: `host/call_failures.py` parks a failed function call
raised by the node itself, its title and body naming the node and its function and quoting the
call's failed reason — `Failed.reason`, else `Completed.detail`, else `not captured` — and ending
with one question to re-run the node; a `push_held` and a `landed_wrong` result park with their
own text, quoting the held paths and the `commit_sha:` reason, and stay answerable; an
`incomplete` result parks with the completion check's own text, quoting its detail verbatim, else
`not captured`, and ending with the question to re-run the check; that text names `D` as the entry
left open, or the `entry` given, and for a user-review round's `R5` alone it also has the operator
commit each correction before answering; a
`phase_off` result parks with its own text, quoting its detail, else `not captured`, giving the way
on with the documents and the way on without them, and ending with one question; an answered pair's
origin is a function node only when the
text of its `Raised by:` origin before the first space is a `FunctionNode` id of the graph, so a
dispatch agent, a round and `Phase G` are not; a `<flow> <node>` origin is read as its node
only when the flow is the graph's own and the node one of its nodes, else as its first word; a
pair's setup origin is the `(flow, node)` of a
`raised_by` that, with or without the ` (script-driven planning)` suffix, is exactly two words
whose first is a setup flow, and `None` otherwise; and a saved `Interrupt` at a function node is
answered only when it resumes at that node and an answered pair names it.

The graphs are the real `cli/templates/scripts/flows/task_plan_writing.graph.json`,
`task_implementation.graph.json`, `task_docs_survey.graph.json` and
`task_run_complete.graph.json`, read only, and every pair and interrupt is built by hand. Every
expected value is a literal written from the rule, never taken from the code under test.

Deliberately not covered:
- Writing the park file and the entry decision: `tests/test_run_exits.py` and
  `tests/test_planning_entry.py`.
"""

from pathlib import Path
from typing import Final

from graphscene import (
    Completed,
    Failed,
    FlowGraph,
    FunctionNode,
    Interrupt,
    load_graph_file,
)

from devscene_flow_host.host.call_failures import (
    FAILURE_OUTCOME,
    FunctionPark,
    answered_function_interrupt,
    function_failure_park,
    function_origin,
    origin_node,
    setup_origin,
)
from devscene_flow_host.records.clarifications import AnsweredPair

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli" / "templates" / "scripts" / "flows"
_GRAPH: Final = _FLOWS / "task_plan_writing.graph.json"
_LOOP_GRAPH: Final = _FLOWS / "task_implementation.graph.json"
_RUN_COMPLETE_GRAPH: Final = _FLOWS / "task_run_complete.graph.json"
_DOCS_GRAPH: Final = _FLOWS / "task_docs_survey.graph.json"
_INCOMPLETE_QUESTION: Final = (
    "## Q1 — Re-run the completion check?\n"
    "\n"
    "Answering re-runs `check` once the ledger or the configuration is put right; with nothing"
    " changed it parks again. `D` stays open, and no run summary is written, until it passes."
)


def _graph() -> FlowGraph:
    return load_graph_file(_GRAPH)


def _loop_graph() -> FlowGraph:
    return load_graph_file(_LOOP_GRAPH)


def _function(graph: FlowGraph, node_id: str) -> FunctionNode:
    node = graph.nodes[node_id]
    assert isinstance(node, FunctionNode), node
    return node


def _pair(n: int, raised_by: str | None) -> AnsweredPair:
    return AnsweredPair(
        index=n,
        question=f"state/clarifications/feat_x/question_{n}.md",
        answer=f"state/clarifications/feat_x/answer_{n}.md",
        raised_by=raised_by,
    )


def _interrupt(node: str, resume: str) -> Interrupt:
    return Interrupt("<ask>", node, None, resume, "answered", ())


def test_the_failure_outcome_is_error() -> None:
    assert FAILURE_OUTCOME == "error"


def test_a_failed_call_parks_raised_by_its_node_with_its_reason() -> None:
    node = _function(_graph(), "commit_task_plan")
    reason = "commit-on-branch.sh --artifact task-plan exited 1: no remote"
    assert function_failure_park(node, Failed("agent", reason)) == FunctionPark(
        raised_by="commit_task_plan",
        title="A call failed at commit_task_plan (commit_task_plan)",
        body=(
            "The function `commit_task_plan` at `commit_task_plan` failed:\n"
            "\n"
            "```text\n"
            "commit-on-branch.sh --artifact task-plan exited 1: no remote\n"
            "```\n"
            "\n"
            "## Q1 — Re-run `commit_task_plan`?\n"
            "\n"
            "Answering re-runs `commit_task_plan` once its cause is fixed; the function checks"
            " before it acts.\n"
        ),
    )


def test_a_completed_result_parks_its_detail() -> None:
    node = _function(_graph(), "flip_p2_no_ui")
    park = function_failure_park(node, Completed("error", "the ledger is locked"))
    assert park.title == "A call failed at flip_p2_no_ui (flip_ledger)"
    assert park.body.startswith(
        "The function `flip_ledger` at `flip_p2_no_ui` failed:\n\n"
        "```text\nthe ledger is locked\n```\n"
    )


def test_no_result_parks_not_captured() -> None:
    node = _function(_graph(), "commit_round_fail")
    park = function_failure_park(node, None)
    assert park.raised_by == "commit_round_fail"
    assert park.body.startswith(
        "The function `commit_plan_round` at `commit_round_fail` failed:\n\n"
        "```text\nnot captured\n```\n"
    )


def test_an_empty_failed_reason_parks_not_captured() -> None:
    node = _function(_graph(), "push_task_plan")
    park = function_failure_park(node, Failed("agent", ""))
    assert "```text\nnot captured\n```\n" in park.body


def test_a_held_push_parks_the_held_paths_with_its_own_text() -> None:
    node = _function(_graph(), "push_task_plan")
    result = Completed("push_held", ".github/workflows/ci.yml\n.github/workflows/release.yml")
    assert function_failure_park(node, result) == FunctionPark(
        raised_by="push_task_plan",
        title="A push was held at push_task_plan (push_branch)",
        body=(
            "The push at `push_task_plan` was held: the commits to send change these workflow"
            " files:\n"
            "\n"
            "```text\n"
            ".github/workflows/ci.yml\n"
            ".github/workflows/release.yml\n"
            "```\n"
            "\n"
            "Nothing was pushed. Push the commits by hand in a supervised session, then answer.\n"
            "\n"
            "## Q1 — Have the held commits been pushed by hand?\n"
            "\n"
            "Answering re-runs `push_task_plan`, which then finds nothing to send.\n"
        ),
    )


def test_a_landed_wrong_commit_parks_its_reason_with_its_own_text() -> None:
    node = _function(_graph(), "commit_task_plan")
    reason = "commit_sha: 0123abcd — ledger_flipped: none, not P3"
    assert function_failure_park(node, Completed("landed_wrong", reason)) == FunctionPark(
        raised_by="commit_task_plan",
        title="A commit landed wrong at commit_task_plan (commit_task_plan)",
        body=(
            "The commit `commit_task_plan` made at `commit_task_plan` landed, but not as asked:\n"
            "\n"
            "```text\n"
            "commit_sha: 0123abcd — ledger_flipped: none, not P3\n"
            "```\n"
            "\n"
            "A landed commit is never repaired by the run; inspect it on the branch.\n"
            "\n"
            "## Q1 — Continue past `commit_task_plan`?\n"
            "\n"
            "Answering re-runs `commit_task_plan`, which finds the commit landed and continues.\n"
        ),
    )


def test_a_held_and_a_landed_wrong_park_stay_answerable() -> None:
    graph = _graph()
    held = function_failure_park(_function(graph, "push_task_plan"), Completed("push_held", "x"))
    wrong = function_failure_park(
        _function(graph, "commit_task_plan"), Completed("landed_wrong", "y")
    )
    pairs = (
        _pair(1, f"{held.raised_by} (script-driven planning)"),
        _pair(2, f"{wrong.raised_by} (script-driven planning)"),
    )
    assert answered_function_interrupt(
        graph, _interrupt("push_task_plan", "push_task_plan"), pairs[:1]
    )
    assert answered_function_interrupt(
        graph, _interrupt("commit_task_plan", "commit_task_plan"), pairs[1:]
    )


def test_a_failed_completion_check_parks_its_detail_with_its_own_text() -> None:
    node = _function(load_graph_file(_RUN_COMPLETE_GRAPH), "check")
    park = function_failure_park(node, Completed("incomplete", "- Ds — Branch statistics resolved"))
    assert park.raised_by == "check"
    assert park.title == "The completion check found the run not complete at check"
    assert park.body.startswith(
        "The completion check at `check` found the run not complete. Every entry but `D` must be"
        " `[x]` or `[-]`, and the ledger's recorded `phases:` line must match the live"
        " `devscene.config.json`:\n"
        "\n"
        "- Ds — Branch statistics resolved\n"
    )
    assert "the run never edits a marker to clear this check" in park.body
    assert park.body.endswith(_INCOMPLETE_QUESTION)


def test_a_failed_completion_check_with_no_detail_parks_not_captured() -> None:
    node = _function(load_graph_file(_RUN_COMPLETE_GRAPH), "check")
    park = function_failure_park(node, Completed("incomplete"))
    assert "`devscene.config.json`:\n\nnot captured\n" in park.body
    assert park.body.endswith(_INCOMPLETE_QUESTION)


def _last_disposition_to_question(body: str) -> str:
    start = body.index("- The entry is stale, for a reason you name.")
    heading = "## Q1 — Re-run the completion check?"
    return body[start : body.index(heading) + len(heading)]


def test_a_rounds_failed_completion_check_names_r5_and_the_commit_step() -> None:
    node = _function(load_graph_file(_RUN_COMPLETE_GRAPH), "check")
    body = function_failure_park(node, Completed("incomplete", "- R5s — open"), entry="R5").body
    assert body.startswith(
        "The completion check at `check` found the run not complete. Every entry but `R5` must be"
    )
    assert "`R5` stays open" in body
    assert "`D`" not in body
    assert _last_disposition_to_question(body) == (
        "- The entry is stale, for a reason you name.\n"
        "\n"
        "Before you answer, commit each correction to the branch: in the run's working copy for a"
        " local run, or pushed to the branch for a GitHub job. While `devscene.config.json` is"
        " modified in the run's working copy and not committed, a headless launch parks on the"
        " modified file and does not run the check. A round typed in a terminal takes back a"
        " ledger mark that is not committed.\n"
        "\n"
        "## Q1 — Re-run the completion check?"
    )


def test_a_task_runs_failed_completion_check_has_no_commit_step() -> None:
    node = _function(load_graph_file(_RUN_COMPLETE_GRAPH), "check")
    body = function_failure_park(node, Completed("incomplete", "- Ds — open")).body
    assert _last_disposition_to_question(body) == (
        "- The entry is stale, for a reason you name.\n\n## Q1 — Re-run the completion check?"
    )


def test_a_docs_phase_found_off_parks_its_detail_with_the_two_ways_on() -> None:
    node = _function(load_graph_file(_DOCS_GRAPH), "switched_off")
    detail = "Dd: the run recorded <node> as true; devscene.config.json now has false"
    park = function_failure_park(node, Completed("phase_off", detail))
    assert (park.raised_by, park.title) == (
        "switched_off",
        "The docs phase was found off at switched_off",
    )
    assert park.body == (
        "The docs phase was found off at `switched_off`, and the run's docs entry is still open:\n"
        "\n"
        "```text\n"
        "Dd: the run recorded <node> as true; devscene.config.json now has false\n"
        "```\n"
        "\n"
        "The run goes on by the value of `phases.docs` in the run copy's `devscene.config.json`,"
        " never by the words of your answer. Pick one:\n"
        "\n"
        "- **With the documents:** set `phases.docs` to `true` in that file, commit the change to"
        " the branch, then answer.\n"
        "- **Without them:** leave `phases.docs` at `false`, then answer. The run records the phase"
        " as off, marks the docs entry as skipped and finishes without documents.\n"
        "\n"
        "A value that is neither `true` nor `false` must be set to one of the two, and the change"
        " committed, before you answer; otherwise the run asks again. Commit in the run's working"
        " copy for a local run, or push the commit to the branch for a GitHub job.\n"
        "\n"
        "## Q1 — Is `phases.docs` set to what this run should do?\n"
        "\n"
        "Answering re-runs `switched_off`, which reads the value again: `true` writes the"
        " documents, `false` finishes the run without them."
    )


def test_a_docs_phase_found_off_with_no_detail_parks_not_captured() -> None:
    node = _function(load_graph_file(_DOCS_GRAPH), "switched_off")
    body = function_failure_park(node, Completed("phase_off")).body
    assert "```text\nnot captured\n```\n" in body


def test_a_pair_raised_by_a_function_node_names_it() -> None:
    pair = _pair(1, "commit_task_plan (script-driven planning)")
    assert function_origin(_graph(), pair) == "commit_task_plan"


def test_a_pair_from_a_dispatch_node_a_round_or_phase_g_is_not_a_function_origin() -> None:
    graph = _graph()
    for raised_by in (
        "task-plan-writer",
        "plan_writer",
        "plan_round (script-driven planning)",
        "Phase G (implementation review)",
        None,
    ):
        assert function_origin(graph, _pair(1, raised_by)) is None, raised_by


def test_an_origin_qualified_by_the_graphs_own_flow_names_its_node() -> None:
    graph = _loop_graph()
    assert origin_node(graph, "task_implementation commit (script-driven planning)") == "commit"


def test_an_origin_qualified_by_another_flow_reads_as_its_first_word() -> None:
    graph = _loop_graph()
    assert (
        origin_node(graph, "task_parity_review commit (script-driven planning)")
        == "task_parity_review"
    )
    assert "task_parity_review" not in graph.nodes


def test_a_bare_node_origin_reads_as_its_node() -> None:
    assert origin_node(_loop_graph(), "commit (script-driven planning)") == "commit"


def test_a_pair_raised_by_a_qualified_loop_node_names_it() -> None:
    pair = _pair(1, "task_implementation close")
    assert function_origin(_loop_graph(), pair) == "close"


def test_a_setup_park_read_back_with_its_suffix_names_its_flow_and_node() -> None:
    pair = _pair(1, "task_setup check_task_prompt (script-driven planning)")
    assert setup_origin(pair) == ("task_setup", "check_task_prompt")


def test_a_setup_origin_without_the_suffix_names_the_same() -> None:
    assert setup_origin(_pair(1, "task_setup check_task_prompt")) == (
        "task_setup",
        "check_task_prompt",
    )


def test_a_planning_or_unknown_flow_origin_is_not_a_setup_origin() -> None:
    for raised_by in (
        "commit_round_pass (script-driven planning)",
        "task_plan_writing plan_writer (script-driven planning)",
        None,
    ):
        assert setup_origin(_pair(1, raised_by)) is None, raised_by


def test_an_interrupt_at_a_function_node_with_its_pair_is_answered() -> None:
    graph = _graph()
    pairs = (_pair(1, "task-plan-writer"), _pair(2, "commit_task_plan (script-driven planning)"))
    assert answered_function_interrupt(
        graph, _interrupt("commit_task_plan", "commit_task_plan"), pairs
    )


def test_an_interrupt_with_no_pair_from_its_node_is_not_answered() -> None:
    graph = _graph()
    pairs = (_pair(1, "commit_task_plan (script-driven planning)"),)
    assert not answered_function_interrupt(
        graph, _interrupt("commit_round_pass", "commit_round_pass"), pairs
    )


def test_an_interrupt_resuming_elsewhere_is_not_answered() -> None:
    graph = _graph()
    pairs = (_pair(1, "commit_task_plan (script-driven planning)"),)
    assert not answered_function_interrupt(
        graph, _interrupt("commit_task_plan", "push_task_plan"), pairs
    )


def test_an_interrupt_at_a_dispatch_node_is_not_a_function_interrupt() -> None:
    graph = _graph()
    pairs = (_pair(1, "plan_writer (script-driven planning)"),)
    assert not answered_function_interrupt(graph, _interrupt("plan_writer", "plan_writer"), pairs)
