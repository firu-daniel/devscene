"""The rule this file exists to enforce: the Run gates graph,
`cli/templates/scripts/flows/task_run_gates.graph.json`, passes `core_agreement_violations`, and
the run driver's copies of the core's literals stay equal to
`plugin/instructions/plan_orchestration_instructions_core.md`:
1. `### G.1 Run the gates` step 1's printed line, `<gate_round>` written `{gate_round}`, is
   `host/gate_round.py` → `GATES_HEARTBEAT`.
2. Step 4's printed line, `<the verdict line>` also written `{verdict}`, is `GATES_VERDICT`.
3. `## Setup` step 2 table's `<gate_key>` value cell is `host/gate_rounds.py` → `TASK_GATE_KEY`.
4. That table's `<test_fix_plan_path>` path cell, its placeholders substituted, is
   `records/test_fix_plans.py` → `test_fix_plan_path` for the same values.
5. `host/gate_templates/write.md` is `### G.2 Write and review the test fix plan`'s fenced block
   opening `Write the test fix plan.`, and `gate.md` its block opening
   `story_path: <test_fix_plan_path>`, each plus one trailing newline; `revise.md` is the backticked
   sentence after *"dispatch `test-fix-plan-writer` with "*, plus one trailing newline.
6. `host/fix_plan_prompts.py` → `PARK_CLAUSE` ends both writer templates.
7. Each dispatch node's graph `heartbeat`, `{iteration}` written `<iteration>`, plus
   `  (#<total_dispatches>)`, is G.2's first fenced block for `test-fix-plan-writer`'s nodes and
   the first after **The architecture gate.** for `gate`.
8. `host/gate_rounds.py` → `MAX_GATE_ROUNDS` is the integer in `### G.5`'s
   `` `MAX_GATE_ROUNDS = <N>` ``.
9. The `## Setup` step 2 table's `<test_fix_findings_dir>` and `<test_fix_review_folder>` path
   cells, their placeholders substituted, are `records/test_fix_plans.py` →
   `test_fix_findings_dir` and `test_fix_review_folder` for the same values.
10. `host/gate_parks.py` → `WRITER_ORIGIN` and `GATE_ORIGIN` each occur backticked in G.2.

The graph's four dispatch nodes declare no `findingsFolder`, so check 6 finds nothing by its own
run condition; its `counters.iteration` makes check 7 hold the cap to G.2's `>= <N>`; check 10
does not run for `RUN_GATES_FLOW`, whose prompts items 5-7 hold instead. A graph-side case plants
one changed copy of the graph under `tmp_path`. The literal checks are a source guard, the last
resort `.claude/context/conventions.md` → `## The testing bar` permits: no behavioural test starts
a session that reads the core. The core is read through one helper taking its path; two planted
cases copy it under `tmp_path`, one with the step-1 line and one with the write block changed by
one character, so neither check can pass vacuously. A mismatch is fixed in the copy that drifted,
never here.

Deliberately not covered:
- The graph's row in `host/phases.py` → `PHASE_TABLES` and check 15: the row joins in a later
  change, with its `tests/test_core_agreement.py` expectations.
- Whether a live engine session prints the core's lines as written.
"""

import json
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Any

from graphscene import Violation, load_graph_file

from core_agreement import core_agreement_violations
from devscene_flow_host.host.fix_plan_prompts import (
    GATE_TEMPLATE,
    GATE_TEMPLATE_DIRECTORY,
    PARK_CLAUSE,
    REVISE_TEMPLATE,
    WRITE_TEMPLATE,
)
from devscene_flow_host.host.gate_parks import GATE_ORIGIN, WRITER_ORIGIN
from devscene_flow_host.host.gate_round import GATES_HEARTBEAT, GATES_VERDICT
from devscene_flow_host.host.gate_rounds import MAX_GATE_ROUNDS, TASK_GATE_KEY
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_dir as findings_dir,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_plan_path as fix_plan_path,
)
from devscene_flow_host.records.test_fix_plans import (
    test_fix_review_folder as review_folder,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_GRAPH = _REPO_ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_CORE_RELATIVE = "plugin/instructions/plan_orchestration_instructions_core.md"
_CORE = _REPO_ROOT / _CORE_RELATIVE

_G1_HEADING = "### G.1 Run the gates"
_SETUP_HEADING = "## Setup (once per session)"
_PATHS_STEP = "2. **Establish file paths.**"
_STEP_1 = "1. Print `"
_STEP_4 = "4. Print `"
_GATE_KEY_ROW = "| `<gate_key>` | "
_FIX_PLAN_ROW = "| `<test_fix_plan_path>` | "
_FINDINGS_DIR_ROW = "| `<test_fix_findings_dir>` | "
_REVIEW_FOLDER_ROW = "| `<test_fix_review_folder>` | "
_G2_HEADING = "### G.2 Write and review the test fix plan"
_G5_HEADING = "### G.5 Re-run, and the round cap"
_FENCE = "```"
_WRITE_LEAD = "Write the test fix plan."
_GATE_LEAD = "story_path: <test_fix_plan_path>"
_REVISE_LEAD = "dispatch `test-fix-plan-writer` with `"
_ARCH_GATE_LEAD = "**The architecture gate.**"
_CAP_LEAD = "`MAX_GATE_ROUNDS = "
_HEARTBEAT_SUFFIX = "  (#<total_dispatches>)"
_WRITER_NODES = ("write", "answer", "revise")
_GATE_NODE = "gate"


@dataclass(frozen=True)
class _CoreLiterals:
    """Each field is `None` when the core yields no such line, which the checks report."""

    heartbeat: str | None
    verdict: str | None
    gate_key: str | None
    fix_plan_path: str | None
    findings_dir: str | None
    review_folder: str | None
    write_block: str | None
    gate_block: str | None
    revise_sentence: str | None
    writer_heartbeat: str | None
    gate_heartbeat: str | None
    max_gate_rounds: str | None
    g2_text: str


def _section(lines: list[str], heading: str, stop: str) -> list[str]:
    found: list[str] = []
    on = False
    for line in lines:
        if not on:
            on = line == heading
            continue
        if line.startswith(stop):
            break
        found.append(line)
    return found


def _first_backticked(lines: list[str], lead: str) -> str | None:
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(lead):
            return stripped[len(lead) :].split("`", 1)[0]
    return None


def _cell(lines: list[str], lead: str) -> str | None:
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(lead):
            return stripped[len(lead) :].split(" | ", 1)[0]
    return None


def _fenced_blocks(lines: list[str]) -> list[tuple[int, str]]:
    """Each fenced block as the index of its opening fence and its lines joined by newlines."""
    blocks: list[tuple[int, str]] = []
    opened: int | None = None
    body: list[str] = []
    for index, line in enumerate(lines):
        if line.strip() != _FENCE:
            if opened is not None:
                body.append(line)
            continue
        if opened is None:
            opened, body = index, []
        else:
            blocks.append((opened, "\n".join(body)))
            opened = None
    return blocks


def _block_opening(blocks: list[tuple[int, str]], lead: str) -> str | None:
    return next((block for _, block in blocks if block.startswith(lead)), None)


def _first_block_after(blocks: list[tuple[int, str]], index: int | None) -> str | None:
    if index is None:
        return None
    return next((block for opened, block in blocks if opened > index), None)


def _line_index(lines: list[str], lead: str) -> int | None:
    return next((index for index, line in enumerate(lines) if line.startswith(lead)), None)


def _backticked_after(lines: list[str], lead: str) -> str | None:
    for line in lines:
        at = line.find(lead)
        if at >= 0:
            return line[at + len(lead) :].split("`", 1)[0]
    return None


def _core_literals(core: Path) -> _CoreLiterals:
    lines = core.read_text(encoding="utf-8").splitlines()
    g1 = _section(lines, _G1_HEADING, "### ")
    g2 = _section(lines, _G2_HEADING, "### ")
    g5 = _section(lines, _G5_HEADING, "### ")
    setup = _section(lines, _SETUP_HEADING, "## ")
    blocks = _fenced_blocks(g2)
    heartbeat = _first_backticked(g1, _STEP_1)
    verdict = _first_backticked(g1, _STEP_4)
    return _CoreLiterals(
        findings_dir=_cell(setup, _FINDINGS_DIR_ROW),
        review_folder=_cell(setup, _REVIEW_FOLDER_ROW),
        write_block=_block_opening(blocks, _WRITE_LEAD),
        gate_block=_block_opening(blocks, _GATE_LEAD),
        revise_sentence=_backticked_after(g2, _REVISE_LEAD),
        writer_heartbeat=_first_block_after(blocks, -1),
        gate_heartbeat=_first_block_after(blocks, _line_index(g2, _ARCH_GATE_LEAD)),
        max_gate_rounds=_backticked_after(g5, _CAP_LEAD),
        g2_text="\n".join(g2),
        heartbeat=None if heartbeat is None else heartbeat.replace("<gate_round>", "{gate_round}"),
        verdict=None
        if verdict is None
        else verdict.replace("<gate_round>", "{gate_round}").replace(
            "<the verdict line>", "{verdict}"
        ),
        gate_key=_cell(setup, _GATE_KEY_ROW),
        fix_plan_path=_cell(setup, _FIX_PLAN_ROW),
    )


def _heartbeat_mismatch(core: Path) -> str | None:
    stated = _core_literals(core).heartbeat
    if stated == GATES_HEARTBEAT:
        return None
    return (
        f"{_CORE_RELATIVE} {_G1_HEADING} step 1 states {stated!r}; host/gate_round.py →"
        f" GATES_HEARTBEAT is {GATES_HEARTBEAT!r}"
    )


def _verdict_mismatch(core: Path) -> str | None:
    stated = _core_literals(core).verdict
    if stated == GATES_VERDICT:
        return None
    return (
        f"{_CORE_RELATIVE} {_G1_HEADING} step 4 states {stated!r}; host/gate_round.py →"
        f" GATES_VERDICT is {GATES_VERDICT!r}"
    )


def _template_text(name: str) -> str:
    resource = files("devscene_flow_host.host") / GATE_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8")


def _template_mismatches(core: Path) -> list[str]:
    literals = _core_literals(core)
    stated = {
        WRITE_TEMPLATE: ("fenced block opening 'Write the test fix plan.'", literals.write_block),
        GATE_TEMPLATE: (
            "fenced block opening 'story_path: <test_fix_plan_path>'",
            literals.gate_block,
        ),
        REVISE_TEMPLATE: (
            "sentence after 'dispatch `test-fix-plan-writer` with '",
            literals.revise_sentence,
        ),
    }
    found: list[str] = []
    for name, (where, text) in stated.items():
        template = _template_text(name)
        if text is None or template != text + "\n":
            found.append(
                f"{_CORE_RELATIVE} {_G2_HEADING} {where} states {text!r};"
                f" host/{GATE_TEMPLATE_DIRECTORY}/{name} is {template!r}"
            )
    return found


def _graph_json() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(_GRAPH.read_text(encoding="utf-8"))
    return loaded


def _planted_graph(root: Path, graph: dict[str, Any]) -> Path:
    path = root / "task_run_gates.graph.json"
    path.write_text(json.dumps(graph), encoding="utf-8")
    return path


def test_the_shipped_graph_agrees_with_the_core_and_its_function_table() -> None:
    assert core_agreement_violations(load_graph_file(_GRAPH), _REPO_ROOT) == []


def test_a_failure_routed_back_to_resolve_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    graph["nodes"]["gates"]["outcomes"]["error"] = {"to": "resolve"}

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.gates.outcomes.error",
            "function-failure-resumes: node 'gates' routes 'error' to a node, not to an"
            " interrupt binding",
        )
    ]


def test_an_unbound_flip_function_is_found(tmp_path: Path) -> None:
    graph = _graph_json()
    functions = graph["vocabulary"]["functions"]
    del functions["flip_run_gates"]
    functions["flip_elsewhere"] = {}
    graph["nodes"]["flip"]["function"] = "flip_elsewhere"

    planted = load_graph_file(_planted_graph(tmp_path, graph))

    assert core_agreement_violations(planted, _REPO_ROOT) == [
        Violation(
            "nodes.flip.function",
            "function-bound: node 'flip' names function 'flip_elsewhere', which the flow host's"
            " function table does not hold",
        )
    ]


def test_the_g1_heartbeat_line_is_gates_heartbeat() -> None:
    mismatch = _heartbeat_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_the_g1_verdict_line_is_gates_verdict() -> None:
    mismatch = _verdict_mismatch(_CORE)
    assert mismatch is None, mismatch


def test_the_setup_gate_key_is_task_gate_key() -> None:
    stated = _core_literals(_CORE).gate_key
    assert stated == "`task`", (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<gate_key>` row states {stated!r}, not '`task`'"
    )
    assert stated == f"`{TASK_GATE_KEY}`", (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<gate_key>` row states {stated!r};"
        f" host/gate_rounds.py → TASK_GATE_KEY is {TASK_GATE_KEY!r}"
    )


def test_the_setup_test_fix_plan_path_is_test_fix_plan_path() -> None:
    stated = _core_literals(_CORE).fix_plan_path
    assert stated is not None, (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 yields no `<test_fix_plan_path>` row"
    )
    substituted = (
        stated.strip("`")
        .replace("<state_dir>", "harness-runs")
        .replace("<branch>", "feat_x")
        .replace("<gate_key>", "task")
        .replace("<gate_round>", "3")
    )
    assert substituted == fix_plan_path("harness-runs", "feat_x", "task", 3), (
        f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `<test_fix_plan_path>` row states {stated!r};"
        " records/test_fix_plans.py → test_fix_plan_path disagrees"
    )


def test_the_gate_templates_are_the_g2_blocks() -> None:
    mismatches = _template_mismatches(_CORE)
    assert mismatches == [], "\n".join(mismatches)


def test_the_park_clause_ends_both_writer_templates() -> None:
    assert PARK_CLAUSE == " Park answer: <question_file> + <answer_file>."
    for name in (WRITE_TEMPLATE, REVISE_TEMPLATE):
        template = _template_text(name).removesuffix("\n")
        assert template.endswith(PARK_CLAUSE), (
            f"host/{GATE_TEMPLATE_DIRECTORY}/{name} does not end with PARK_CLAUSE {PARK_CLAUSE!r}"
        )


def test_each_dispatch_heartbeat_is_its_g2_block() -> None:
    literals = _core_literals(_CORE)
    expected: dict[str, str | None] = dict.fromkeys(_WRITER_NODES, literals.writer_heartbeat)
    expected[_GATE_NODE] = literals.gate_heartbeat
    nodes = _graph_json()["nodes"]
    dispatches = sorted(node_id for node_id, node in nodes.items() if node["kind"] == "dispatch")
    assert dispatches == sorted(expected), (
        f"{_GRAPH.name} dispatch nodes are {dispatches}, not {sorted(expected)}"
    )
    for node_id, stated in expected.items():
        graph_line = nodes[node_id]["heartbeat"].replace("{iteration}", "<iteration>")
        assert graph_line + _HEARTBEAT_SUFFIX == stated, (
            f"{_CORE_RELATIVE} {_G2_HEADING} heartbeat block for '{node_id}' states {stated!r};"
            f" {_GRAPH.name} → nodes.{node_id}.heartbeat is {nodes[node_id]['heartbeat']!r}"
        )


def test_the_g5_cap_is_max_gate_rounds() -> None:
    stated = _core_literals(_CORE).max_gate_rounds
    assert stated is not None and stated == "5", (
        f"{_CORE_RELATIVE} {_G5_HEADING} states MAX_GATE_ROUNDS = {stated!r}, not '5'"
    )
    assert int(stated) == MAX_GATE_ROUNDS, (
        f"{_CORE_RELATIVE} {_G5_HEADING} states MAX_GATE_ROUNDS = {stated};"
        f" host/gate_rounds.py → MAX_GATE_ROUNDS is {MAX_GATE_ROUNDS}"
    )


def test_the_setup_findings_dir_and_review_folder_are_their_path_functions() -> None:
    literals = _core_literals(_CORE)
    for row, stated, function, name in (
        ("<test_fix_findings_dir>", literals.findings_dir, findings_dir, "test_fix_findings_dir"),
        (
            "<test_fix_review_folder>",
            literals.review_folder,
            review_folder,
            "test_fix_review_folder",
        ),
    ):
        assert stated is not None, f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 yields no `{row}` row"
        substituted = (
            stated.strip("`")
            .replace("<state_dir>", "harness-runs")
            .replace("<branch>", "feat_x")
            .replace("<gate_key>", "task")
            .replace("<gate_round>", "3")
        )
        assert substituted == function("harness-runs", "feat_x", "task", 3), (
            f"{_CORE_RELATIVE} {_SETUP_HEADING} step 2 `{row}` row states {stated!r};"
            f" records/test_fix_plans.py → {name} disagrees"
        )


def test_the_park_origins_are_backticked_in_g2() -> None:
    assert (WRITER_ORIGIN, GATE_ORIGIN) == (
        "Phase G test-fix-plan-writer",
        "Phase G architecture-reviewer gate",
    )
    g2_text = _core_literals(_CORE).g2_text
    for name, origin in (("WRITER_ORIGIN", WRITER_ORIGIN), ("GATE_ORIGIN", GATE_ORIGIN)):
        assert f"`{origin}`" in g2_text, (
            f"{_CORE_RELATIVE} {_G2_HEADING} names no backticked origin {origin!r};"
            f" host/gate_parks.py → {name} is {origin!r}"
        )


def test_a_write_block_one_character_off_is_reported(tmp_path: Path) -> None:
    text = _CORE.read_text(encoding="utf-8")
    line = (
        "Write the test fix plan. Branch: <branch>. Test log: <log>. Earlier logs: <paths or"
        " none>. Output: <test_fix_plan_path>. Park answer: <question_file> + <answer_file>."
    )
    assert text.count(line) == 1, (
        f"{_CORE_RELATIVE} no longer carries {line!r} once; this case needs a new change"
    )
    planted = tmp_path / "core.md"
    planted.write_text(
        text.replace(line, line.replace("Test log:", "Test logs:")), encoding="utf-8"
    )

    assert _template_mismatches(planted) == [
        "plugin/instructions/plan_orchestration_instructions_core.md ### G.2 Write and review the"
        " test fix plan fenced block opening 'Write the test fix plan.' states 'Write the test fix"
        " plan. Branch: <branch>. Test logs: <log>. Earlier logs: <paths or none>. Output:"
        " <test_fix_plan_path>. Park answer: <question_file> + <answer_file>.';"
        " host/gate_templates/write.md is 'Write the test fix plan. Branch: <branch>. Test log:"
        " <log>. Earlier logs: <paths or none>. Output: <test_fix_plan_path>. Park answer:"
        " <question_file> + <answer_file>.\\n'"
    ]


def test_a_heartbeat_line_one_character_off_is_reported(tmp_path: Path) -> None:
    text = _CORE.read_text(encoding="utf-8")
    line = "1. Print `[G · gates · round <gate_round>] → run-test-suite.sh`."
    assert line in text, (
        f"{_CORE_RELATIVE} no longer carries {line!r}; this case needs a new change"
    )
    planted = tmp_path / "core.md"
    planted.write_text(
        text.replace(line, "1. Print `[G · gates · round <gate_round>] → run-test-suites.sh`."),
        encoding="utf-8",
    )

    assert _heartbeat_mismatch(planted) == (
        "plugin/instructions/plan_orchestration_instructions_core.md ### G.1 Run the gates step 1"
        " states '[G · gates · round {gate_round}] → run-test-suites.sh'; host/gate_round.py →"
        " GATES_HEARTBEAT is '[G · gates · round {gate_round}] → run-test-suite.sh'"
    )
