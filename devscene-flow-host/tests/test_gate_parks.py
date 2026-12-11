"""The rule this file exists to enforce: each G.2 park carries its origin and round in its raiser,
and names the test fix plan index only under the `Park answer:` clause or on `unfixable`, never
through quoted text.

Every expected raiser, title and body is a literal written from
`plugin/instructions/plan_orchestration_instructions_core.md` →
`### G.2 Write and review the test fix plan` and the `host/gate_templates/` park templates' text,
never taken from the output of the code under test. The lookup case plants its question files
under `tmp_path`.

Deliberately not covered:
- When a park is written, and the file write itself: `tests/test_run_gates_run.py`.
- `branch_gone`'s park: `tests/test_run_exits.py`.
- Archiving an answered park.
"""

from collections.abc import Mapping
from pathlib import Path

import pytest
from graphscene import Stop

from devscene_flow_host.host.gate_parks import GatePark, gate_park, is_gate_park_raiser
from devscene_flow_host.host.gate_rounds import GateRound
from devscene_flow_host.records.clarifications import pairs_naming

_INDEX = "state/test_fix_plans/b_task_round_1.md"
_CLAUSE = GateRound(1, "answer")
_NO_CLAUSE = GateRound(1, "run")
_WRITER_RAISER = "Phase G test-fix-plan-writer (Run gates, round 1)"
_GATE_RAISER = "Phase G architecture-reviewer gate (Run gates, round 1)"
_QUESTIONS = {
    "questions": [
        "Should the flaky test be skipped?\n\n  \nIt fails only on the runner.\nLocally it passes.",
        "Which suite owns the fixture?\nBoth import it.",
    ]
}
_QUESTIONS_LEAD = (
    "`test-fix-plan-writer` returned questions on the test fix plan of Run gates round 1; "
    "each item is quoted verbatim.\n\n"
)
_QUESTION_SECTIONS = (
    "## Q1 — Should the flaky test be skipped?\n\n"
    "It fails only on the runner.\nLocally it passes.\n\n"
    "## Q2 — Which suite owns the fixture?\n\n"
    "Both import it.\n"
)
_INDEX_LINE = "Test fix plan: state/test_fix_plans/b_task_round_1.md\n\n"
_CONTINUE = (
    "\n\n## Q1 — How should Run gates round 1 continue?\n\n"
    "The run driver ended the round's test fix plan at the escalation above and routes nowhere "
    "past it.\n"
)
_WRITER_BLOCKER_OPENING = (
    "`test-fix-plan-writer` stopped the test fix plan of Run gates round 1 at `{node}`, "
    "reason `blocker`.\n\n"
)
_WRITER_BLOCKER_QUOTE = (
    "`test-fix-plan-writer` returned `blocker`:\n\n~~~~text\nThe suite cannot start.\n~~~~"
)
_GATE_ERROR_OPENING = (
    "`architecture-reviewer` stopped the test fix plan of Run gates round 1 at `gate`, "
    "reason `error`.\n\n"
)
_CAP_OPENING = (
    "`architecture-reviewer` stopped the test fix plan of Run gates round 1 at `gate`, "
    "reason `cap`.\n\n"
)
_FINDINGS = "state/test_fix_plan_reviews/b_task_round_1/review_4.md"
_CAP_SUMMARY = "the test fix plan did not pass its architecture gate in 5 iterations"
_CAP_QUOTE = (
    "The latest architecture findings file is "
    "`state/test_fix_plan_reviews/b_task_round_1/review_4.md`; the findings the writer rejected "
    "are in the index's `## Rejected findings` section. The walk's summary:\n\n"
    "~~~~text\nthe test fix plan did not pass its architecture gate in 5 iterations\n~~~~"
)
_UNFIXABLE_BODY = (
    "Nothing on the test fix plan of Run gates round 1 is the branch's to fix: "
    "`test-fix-plan-writer` returned `fixable` `0`, and the index is committed.\n\n"
    "Test fix plan: state/test_fix_plans/b_task_round_1.md\n\n"
    "Its `## Not fixable on this branch` section names what the branch cannot fix.\n\n"
    "## Q1 — How should Run gates round 1 continue?\n\n"
    "The answer reaches `test-fix-plan-writer` alone, in answer mode on this index.\n"
)


def _stop(node: str, reason: str, summary: str | None = None) -> Stop:
    agent = {"gate": "architecture-reviewer", "route": None}.get(node, "test-fix-plan-writer")
    return Stop("<escalate>", node, agent, reason, summary, None, (), (), (), ())


def _park(
    stop: Stop,
    gate_round: GateRound,
    document: Mapping[str, object] | None = None,
    reason_text: str | None = None,
) -> GatePark:
    return gate_park(
        stop, gate_round=gate_round, index=_INDEX, document=document, reason_text=reason_text
    )


def test_questions_without_the_clause_render_each_item_and_omit_the_index() -> None:
    park = _park(_stop("write", "questions"), _NO_CLAUSE, _QUESTIONS)
    assert park == GatePark(
        _WRITER_RAISER, "Phase G test-fix-plan-writer", _QUESTIONS_LEAD + _QUESTION_SECTIONS
    )
    assert _INDEX not in park.body


def test_questions_under_the_clause_name_the_index() -> None:
    park = _park(_stop("answer", "questions"), _CLAUSE, _QUESTIONS)
    assert park == GatePark(
        _WRITER_RAISER,
        "Phase G test-fix-plan-writer",
        _QUESTIONS_LEAD + _INDEX_LINE + _QUESTION_SECTIONS,
    )
    assert _INDEX in park.body


def test_a_writer_blocker_without_the_clause_quotes_it_and_omits_the_index() -> None:
    park = _park(_stop("write", "blocker"), _NO_CLAUSE, {"blocker": "The suite cannot start."})
    expected = _WRITER_BLOCKER_OPENING.format(node="write") + _WRITER_BLOCKER_QUOTE + _CONTINUE
    assert park == GatePark(_WRITER_RAISER, "Phase G test-fix-plan-writer", expected)
    assert _INDEX not in park.body


def test_a_writer_blocker_under_the_clause_names_the_index() -> None:
    park = _park(_stop("revise", "blocker"), _CLAUSE, {"blocker": "The suite cannot start."})
    expected = (
        _WRITER_BLOCKER_OPENING.format(node="revise")
        + _INDEX_LINE
        + _WRITER_BLOCKER_QUOTE
        + _CONTINUE
    )
    assert park == GatePark(_WRITER_RAISER, "Phase G test-fix-plan-writer", expected)
    assert _INDEX in park.body


def test_an_error_without_the_clause_never_carries_the_index_through_its_quote() -> None:
    reason = (
        "test-fix-plan-writer returned names other.md, not state/test_fix_plans/b_task_round_1.md"
    )
    park = _park(_stop("write", "error"), _NO_CLAUSE, reason_text=reason)
    expected = (
        "`test-fix-plan-writer` stopped the test fix plan of Run gates round 1 at `write`, "
        "reason `error`.\n\n"
        "The check that failed:\n\n~~~~text\n"
        "test-fix-plan-writer returned names other.md, not the test fix plan index\n~~~~"
        + _CONTINUE
    )
    assert park == GatePark(_WRITER_RAISER, "Phase G test-fix-plan-writer", expected)
    assert _INDEX not in park.body


def test_a_gate_error_under_the_clause_names_the_index() -> None:
    park = _park(_stop("gate", "error"), _CLAUSE, reason_text="no outcome field")
    expected = (
        _GATE_ERROR_OPENING
        + _INDEX_LINE
        + "The check that failed:\n\n~~~~text\nno outcome field\n~~~~"
        + _CONTINUE
    )
    assert park == GatePark(_GATE_RAISER, "Phase G architecture-reviewer gate", expected)
    assert _INDEX in park.body


def test_an_error_with_no_reason_quotes_not_captured() -> None:
    park = _park(_stop("gate", "error"), _NO_CLAUSE)
    expected = _GATE_ERROR_OPENING + "The check that failed:\n\n~~~~text\nnot captured\n~~~~"
    assert park.body == expected + _CONTINUE


def test_the_cap_without_the_clause_names_findings_and_section_but_not_the_index() -> None:
    park = _park(_stop("gate", "cap", _CAP_SUMMARY), _NO_CLAUSE, reason_text=_FINDINGS)
    assert park == GatePark(
        _GATE_RAISER, "Phase G architecture-reviewer gate", _CAP_OPENING + _CAP_QUOTE + _CONTINUE
    )
    assert _INDEX not in park.body


def test_the_cap_under_the_clause_names_the_index() -> None:
    park = _park(_stop("gate", "cap", _CAP_SUMMARY), _CLAUSE, reason_text=_FINDINGS)
    assert park == GatePark(
        _GATE_RAISER,
        "Phase G architecture-reviewer gate",
        _CAP_OPENING + _INDEX_LINE + _CAP_QUOTE + _CONTINUE,
    )
    assert _INDEX in park.body


@pytest.mark.parametrize("gate_round", [_NO_CLAUSE, _CLAUSE])
def test_unfixable_always_names_the_index_with_the_writer_origin(gate_round: GateRound) -> None:
    park = _park(_stop("route", "unfixable"), gate_round)
    assert park == GatePark(_WRITER_RAISER, "Phase G test-fix-plan-writer", _UNFIXABLE_BODY)
    assert _INDEX in park.body


@pytest.mark.parametrize(
    ("node", "reason"),
    [("gate", "questions"), ("write", "cap"), ("write", "unfixable"), ("plan_push", "branch_gone")],
)
def test_any_other_reason_or_node_is_a_value_error(node: str, reason: str) -> None:
    with pytest.raises(ValueError, match=f"no G.2 park for reason '{reason}' at '{node}'"):
        _park(_stop(node, reason), _NO_CLAUSE)


def test_the_raiser_check_holds_for_both_origins_only() -> None:
    assert is_gate_park_raiser(_WRITER_RAISER)
    assert is_gate_park_raiser(
        "Phase G architecture-reviewer gate (Run gates, round 3) (script-driven planning)"
    )
    assert not is_gate_park_raiser("task_run_gates gates")


def test_the_lookup_finds_a_clause_park_and_never_a_no_clause_one(tmp_path: Path) -> None:
    directory = tmp_path / "state" / "clarifications" / "b"
    directory.mkdir(parents=True)
    bodies = (
        _park(_stop("write", "questions"), _NO_CLAUSE, _QUESTIONS).body,
        _park(_stop("answer", "questions"), _CLAUSE, _QUESTIONS).body,
    )
    for n, body in enumerate(bodies, start=1):
        (directory / f"question_{n}.md").write_text(body, encoding="utf-8")
        (directory / f"answer_{n}.md").write_text("Skip it.\n", encoding="utf-8")
    assert pairs_naming(tmp_path, "state", "b", _INDEX) == ("state/clarifications/b/question_2.md",)
