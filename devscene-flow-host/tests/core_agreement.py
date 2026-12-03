"""The rule this module exists to enforce: each harness graph with a row in `CORE_FOR_FLOW` — the
planning graph and the setup graph — agrees with the plugin documents it duplicates, and its
flow's function table binds its functions. `core_agreement_violations` returns the findings of
eight checks, in this order:

- 4 `run-mode-id-known`: every skip entry whose `when` matches `RUN_MODE_PREDICATE` names an id
  of `RUN_MODE_DOC`'s closed directive set.
- 5 `ledger-id-known`: every route edge's `ledger` is a task-engine entry of `LEDGER_DOC` →
  `### 1.3 Templates`.
- 6 `findings-folder-in-core`: every dispatch node's `findingsFolder`, and the directory of every
  round node's revision note, is a backticked path in the flow core's `## Setup` step 2 table,
  and the whole revision note appears in the core's `## Loop`. It runs, its refusal included,
  only on a graph with a dispatch node declaring `findingsFolder` or a round node declaring
  `revisionNote`, so a graph with nothing to compare is no finding.
- 7 `cap-matches-core`: `counters.iteration.cap` equals every integer the core's three cap
  phrases state. It runs only on a graph with a round node declaring `writer` (a review loop) or
  a non-empty `counters`.
- 10 `prompt-source-in-core`: every dispatch node's `promptSource` names the flow core or one of
  the flow's `PROMPT_SOURCE_DOCUMENTS`, a section and heading `read_prompt_blocks` finds there,
  and as many fenced blocks as the node's `prompts` (one with no `prompts`).
- 11 `function-bound`: every function node's `function` is a key of the graph's own flow's
  table in `_FUNCTION_TABLES` — `host/planning_functions.py` → `FUNCTIONS` for
  `task_plan_writing`, `host/setup_functions.py` → `SETUP_FUNCTIONS` for `task_setup` — so a
  flow with no table makes every function node a finding; and every `vocabulary.functions` name
  is bound by a function node, so no declared name escapes the first clause. Nodes come first,
  then the declared names in declaration order. GraphScene's own command line loads a graph with
  no host, so it cannot make this check.
- 12 `function-failure-resumes`: every function node's `host/call_failures.py` →
  `FAILURE_OUTCOME` edge is a binding edge to an interrupt binding resuming at the node itself,
  reported at `nodes.<id>.outcomes.<FAILURE_OUTCOME>`, or at `nodes.<id>.outcomes` when the edge
  is missing.
- 14 `function-park-resumes`: a function node whose `function` is one of the four commit
  functions of `host/planning_functions.py` owes a `LANDED_WRONG_OUTCOME` edge, and one whose
  `function` is `PUSH_BRANCH` owes a `PUSH_HELD_OUTCOME` edge, and one whose `function` is
  `host/setup_functions.py` → `CHECK_TASK_PROMPT` owes a `MISSING_OUTCOME` edge; the owed edge
  is a binding edge to an interrupt binding resuming at the node itself, reported as check 12
  reports, at
  `nodes.<id>.outcomes` when it is missing. Every other outcome of a function node that is a
  binding edge to an interrupt binding resumes at the node itself, reported at
  `nodes.<id>.outcomes.<outcome>`. The `FAILURE_OUTCOME` edge is check 12's alone, so a
  misrouted failure is reported once.

`phase_table_violations` returns check 15's findings, first for each engine of `host/phases.py`
→ `PHASE_TABLES` in key order and each row in table order, then for `SETUP_TABLES` the same way:

- 15 `phase-table`: the engine's block exists in `LEDGER_DOC` → `### 1.3 Templates`, reported at
  `tables.<engine>`; the row's `flow` is a key of `CORE_FOR_FLOW` and has a graph in the mapping
  passed in, reported at `tables.<engine>[<i>]`; each row entry is an id of the block and of no
  earlier row, reported at `tables.<engine>[<i>].entries[<j>]`; and every `RouteEdge.ledger` of
  the row's graph is one of the row's entries, reported at `tables.<engine>[<i>]`. Then, for
  each engine of `host/phases.py` → `SETUP_TABLES` in key order and each row in table order: the
  engine is a key of the phase tables, reported at `setup.<engine>`; the row's `flow` is a key of
  `CORE_FOR_FLOW` and has a graph in the mapping passed in, reported at `setup.<engine>[<i>]`;
  the row owns no ledger id, reported at `setup.<engine>[<i>].entries[<j>]`; and its graph
  routes no `RouteEdge.ledger`, reported at `setup.<engine>[<i>]`.

An owner document, section or phrase that yields nothing is a finding, never an empty pass.
Within a check, nodes come in key order, and a node's skip entries and outcomes in declaration
order.

This is the harness's own dev-time check, never shipped: it reads `plugin/instructions/…` by
repo-relative path, and the package an adopter receives under `<scriptsDir>/python/` has no
`plugin/` beside it. So the flow-to-core table is `CORE_FOR_FLOW`, held here and never in the
graph.

Deliberately not covered:
- Checks 1–3, 8, 9 and 13: they are `graphscene.static_violations`, run inside every `load_graph`.
"""

import re
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import (
    BindingEdge,
    DispatchNode,
    FlowGraph,
    FunctionNode,
    InterruptBinding,
    RoundNode,
    RouteEdge,
    Violation,
)

from devscene_flow_host.host.call_failures import FAILURE_OUTCOME
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES, Phase
from devscene_flow_host.host.planning_functions import (
    COMMIT_PLAN_ROUND,
    COMMIT_TASK_PLAN,
    COMMIT_UI_TEST_PLAN,
    FLIP_LEDGER,
    FUNCTIONS,
    LANDED_WRONG_OUTCOME,
    PUSH_BRANCH,
    PUSH_HELD_OUTCOME,
)
from devscene_flow_host.host.predicates import RUN_MODE_PREDICATE
from devscene_flow_host.host.setup_functions import (
    CHECK_TASK_PROMPT,
    MISSING_OUTCOME,
    SETUP_FUNCTIONS,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks

RUN_MODE_DOC: Final = "plugin/instructions/run_mode_instructions.md"
LEDGER_DOC: Final = "plugin/instructions/autonomous_pause_and_ledger.md"
CORE_FOR_FLOW: Final[Mapping[str, str]] = MappingProxyType(
    {
        "task_plan_writing": "plugin/instructions/task_plan_writing_instructions_core.md",
        # The setup graph moves this command's session-start steps 1–4.
        "task_setup": "plugin/commands/branch-start-plan-autonomous.md",
    }
)
# The shared modules a flow's dispatch nodes may cut their prompt from besides the flow core.
PROMPT_SOURCE_DOCUMENTS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {"task_setup": ("plugin/instructions/prompt_injection_screen.md",)}
)
_FUNCTION_TABLES: Final[Mapping[str, Mapping[str, str]]] = MappingProxyType(
    {"task_plan_writing": FUNCTIONS, "task_setup": SETUP_FUNCTIONS}
)

_CLOSED_SET_HEADING: Final = (
    "## The closed directive set — the only four things a run mode may switch off"
)
_RUN_MODE_ROW: Final = re.compile(r"^\| `([^`]+)` \|")
_TEMPLATES_HEADING: Final = "### 1.3 Templates"
_TASK_ENGINE: Final = "**Task engine**"
_USER_REVIEW_ENGINE: Final = "**User-review engine**"
_LEDGER_ENTRY: Final = re.compile(r"^- \[ \] ([A-Za-z0-9.]+)\.\s")
# Each engine's template block: the line opening it and the line opening the next.
_ENGINE_BLOCKS: Final[Mapping[str, tuple[str, str]]] = MappingProxyType(
    {"task": (_TASK_ENGINE, _USER_REVIEW_ENGINE)}
)
_SETUP_HEADING: Final = "## Setup (once per session)"
_PATHS_STEP: Final = "2. **Paths.**"
_NEXT_STEP: Final = "3. "
_LOOP_HEADING: Final = "## Loop"
_SAFETY_HEADING: Final = "## Safety contract — applies before EVERY Agent dispatch"
_STEP4_PHRASE: Final = "MAX_TOTAL_DISPATCHES = "
_HALT_PHRASE: Final = "Halted: exceeded MAX_TOTAL_DISPATCHES"
_BACKTICKED: Final = re.compile(r"`[^`]*`")
_COUNTER: Final = "iteration"
_PLUGIN_DIRECTORY: Final = "plugin"
_OWED_PARK: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_PLAN_ROUND: LANDED_WRONG_OUTCOME,
        FLIP_LEDGER: LANDED_WRONG_OUTCOME,
        COMMIT_UI_TEST_PLAN: LANDED_WRONG_OUTCOME,
        COMMIT_TASK_PLAN: LANDED_WRONG_OUTCOME,
        PUSH_BRANCH: PUSH_HELD_OUTCOME,
        CHECK_TASK_PROMPT: MISSING_OUTCOME,
    }
)

# Taken over verbatim from the retired `scripts/check-flow-graph.sh` here-doc `ANCHORS`:
# label, source text, pattern.
_ANCHORS: Final[tuple[tuple[str, str, re.Pattern[str]], ...]] = (
    ("## Setup step 4 `iteration >= <N>`", "step4", re.compile(r"`iteration >= [0-9]+`")),
    ("## Setup step 4 `caps at <N> revisions`", "step4", re.compile(r"caps at [0-9]+ revisions")),
    ("## Safety contract step 2 `<N>-revision caps`", "halt", re.compile(r"[0-9]+-revision caps")),
)


def _read(repo_root: Path, relative: str) -> list[str]:
    """A missing document reads as empty, so its check refuses rather than passes."""
    try:
        return (repo_root / relative).read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []


def _between(lines: list[str], start: str, stop: str) -> list[str]:
    """The lines after the first line starting with `start`, up to the next starting with `stop`."""
    found: list[str] = []
    on = False
    for line in lines:
        if not on:
            on = line.startswith(start)
            continue
        if line.startswith(stop):
            break
        found.append(line)
    return found


def _written_back(template: str) -> str:
    return (
        template.replace("{state_dir}", "<state_dir>")
        .replace("{branch}", "<branch>")
        .replace("{round}", "<iteration>")
    )


def _run_mode_violations(graph: FlowGraph, repo_root: Path) -> list[Violation]:
    section = _between(_read(repo_root, RUN_MODE_DOC), _CLOSED_SET_HEADING, "## ")
    ids = {m.group(1) for line in section if (m := _RUN_MODE_ROW.match(line))}
    if not ids:
        return [
            Violation(
                "",
                f"run-mode-id-known: {RUN_MODE_DOC} yields no closed-set ids; "
                "refusing to pass without them",
            )
        ]
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, DispatchNode):
            continue
        for index, entry in enumerate(node.skip or ()):
            match = RUN_MODE_PREDICATE.match(entry.when)
            if match and match.group(1) not in ids:
                found.append(
                    Violation(
                        f"nodes.{node_id}.skip[{index}].when",
                        f"run-mode-id-known: run-mode id '{match.group(1)}' is not in the "
                        f"closed set of {RUN_MODE_DOC}",
                    )
                )
    return found


def _template_ids(repo_root: Path, engine: str) -> list[str]:
    """An engine with no `_ENGINE_BLOCKS` row reads as no ids, so its check refuses."""
    block = _ENGINE_BLOCKS.get(engine)
    if block is None:
        return []
    templates = _between(_read(repo_root, LEDGER_DOC), _TEMPLATES_HEADING, "### ")
    section = _between(templates, *block)
    return [m.group(1) for line in section if (m := _LEDGER_ENTRY.match(line))]


def _ledger_violations(graph: FlowGraph, repo_root: Path) -> list[Violation]:
    ids = set(_template_ids(repo_root, "task"))
    if not ids:
        return [
            Violation(
                "",
                f"ledger-id-known: {LEDGER_DOC} yields no task-engine ledger ids; "
                "refusing to pass without them",
            )
        ]
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if isinstance(node, (DispatchNode, RoundNode)):
            for outcome, edge in node.outcomes.items():
                if isinstance(edge, RouteEdge) and edge.ledger is not None:
                    if edge.ledger not in ids:
                        found.append(
                            Violation(
                                f"nodes.{node_id}.outcomes.{outcome}.ledger",
                                f"ledger-id-known: ledger '{edge.ledger}' is not a task-engine "
                                f"entry of {LEDGER_DOC}",
                            )
                        )
    return found


def _findings_folder_violations(
    graph: FlowGraph, core: str, core_lines: list[str]
) -> list[Violation]:
    """With no backticked path in the table, the refusal replaces every table comparison; the
    `## Loop` comparison still runs."""
    setup = _between(core_lines, _SETUP_HEADING, "## ")
    table = "\n".join(_between(setup, _PATHS_STEP, _NEXT_STEP))
    loop = "\n".join(_between(core_lines, _LOOP_HEADING, "## "))
    has_table = _BACKTICKED.search(table) is not None
    found: list[Violation] = []
    if not has_table:
        found.append(
            Violation(
                "",
                f"findings-folder-in-core: {core} ## Setup step 2 table yields no backticked "
                "path; refusing to pass without it",
            )
        )
    else:
        for node_id, node in graph.nodes.items():
            if isinstance(node, DispatchNode) and node.findings_folder is not None:
                folder = _written_back(node.findings_folder)
                if f"`{folder}`" not in table:
                    found.append(
                        Violation(
                            f"nodes.{node_id}.findingsFolder",
                            f"findings-folder-in-core: findingsFolder '{folder}' is not in "
                            f"{core} ## Setup step 2 table",
                        )
                    )
    for node_id, node in graph.nodes.items():
        if not isinstance(node, RoundNode) or node.revision_note is None:
            continue
        template = graph.paths.get(node.revision_note)
        if template is None:
            continue
        note = _written_back(template)
        directory = note.rsplit("/", 1)[0] + "/"
        if has_table and f"`{directory}`" not in table:
            found.append(
                Violation(
                    f"nodes.{node_id}.revisionNote",
                    f"findings-folder-in-core: revision note '{directory}' is not in "
                    f"{core} ## Setup step 2 table",
                )
            )
        if note not in loop:
            found.append(
                Violation(
                    f"nodes.{node_id}.revisionNote",
                    f"findings-folder-in-core: revision note '{note}' is not in {core} ## Loop",
                )
            )
    return found


def _cap_violations(graph: FlowGraph, core: str, core_lines: list[str]) -> list[Violation]:
    counter = graph.counters.get(_COUNTER)
    if counter is None:
        return [Violation("counters", "cap-matches-core: graph has no counters.iteration")]
    setup = _between(core_lines, _SETUP_HEADING, "## ")
    safety = _between(core_lines, _SAFETY_HEADING, "## ")
    sources = {
        "step4": "\n".join(line for line in setup if _STEP4_PHRASE in line),
        "halt": "\n".join(line for line in safety if _HALT_PHRASE in line),
    }
    found: list[Violation] = []
    for label, source, pattern in _ANCHORS:
        values = [re.sub(r"[^0-9]", "", m) for m in pattern.findall(sources[source])]
        if not values:
            found.append(
                Violation(
                    "",
                    f"cap-matches-core: {label} yields no value in {core}; "
                    "refusing to pass without it",
                )
            )
        for value in values:
            if int(value) != counter.cap:
                found.append(
                    Violation(
                        "counters.iteration.cap",
                        f"cap-matches-core: graph cap {counter.cap}, core states {value} "
                        f"at {label}",
                    )
                )
    return found


def _prompt_source_violations(graph: FlowGraph, core: str, repo_root: Path) -> list[Violation]:
    plugin_dir = repo_root / _PLUGIN_DIRECTORY
    accepted = {core, *PROMPT_SOURCE_DOCUMENTS.get(graph.flow, ())}
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, DispatchNode):
            continue
        path = f"nodes.{node_id}.promptSource"
        if node.prompt_source is None:
            found.append(
                Violation(
                    path,
                    f"prompt-source-in-core: dispatch node '{node_id}' declares no promptSource",
                )
            )
            continue
        try:
            source = parse_prompt_source(node.prompt_source)
        except ValueError as error:
            found.append(Violation(path, f"prompt-source-in-core: {error}"))
            continue
        document = f"{_PLUGIN_DIRECTORY}/{source.document}"
        if document not in accepted:
            found.append(
                Violation(path, f"prompt-source-in-core: '{source.document}' is not {core}")
            )
            continue
        try:
            blocks = read_prompt_blocks(plugin_dir, source)
        except RecordError as error:
            found.append(Violation(path, f"prompt-source-in-core: {error}"))
            continue
        declared = len(node.prompts) if node.prompts is not None else 1
        if len(blocks) != declared:
            found.append(
                Violation(
                    path,
                    f"prompt-source-in-core: '{source.heading}' carries {len(blocks)} fenced"
                    f" block(s) in {document}, node '{node_id}' declares {declared} prompt(s)",
                )
            )
    return found


def _function_bound_violations(graph: FlowGraph) -> list[Violation]:
    table = _FUNCTION_TABLES.get(graph.flow, {})
    found: list[Violation] = []
    bound: set[str] = set()
    for node_id, node in graph.nodes.items():
        if not isinstance(node, FunctionNode):
            continue
        bound.add(node.function)
        if node.function not in table:
            found.append(
                Violation(
                    f"nodes.{node_id}.function",
                    f"function-bound: node '{node_id}' names function '{node.function}', which"
                    " the flow host's function table does not hold",
                )
            )
    for name in graph.vocabulary.functions or {}:
        if name not in bound:
            found.append(
                Violation(
                    f"vocabulary.functions.{name}",
                    f"function-bound: function '{name}' is declared and bound by no node",
                )
            )
    return found


def _function_failure_violations(graph: FlowGraph) -> list[Violation]:
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, FunctionNode):
            continue
        edge = node.outcomes.get(FAILURE_OUTCOME)
        if edge is None:
            found.append(
                Violation(
                    f"nodes.{node_id}.outcomes",
                    f"function-failure-resumes: function node '{node_id}' declares no"
                    f" '{FAILURE_OUTCOME}' outcome",
                )
            )
            continue
        at = f"nodes.{node_id}.outcomes.{FAILURE_OUTCOME}"
        if not isinstance(edge, BindingEdge):
            found.append(
                Violation(
                    at,
                    f"function-failure-resumes: node '{node_id}' routes '{FAILURE_OUTCOME}' to a"
                    " node, not to an interrupt binding",
                )
            )
        elif not isinstance(graph.vocabulary.bindings.get(edge.binding), InterruptBinding):
            found.append(
                Violation(
                    at,
                    f"function-failure-resumes: node '{node_id}' binds '{FAILURE_OUTCOME}' to"
                    f" '{edge.binding}', which is not an interrupt binding",
                )
            )
        elif edge.resume != node_id:
            found.append(
                Violation(
                    at,
                    f"function-failure-resumes: node '{node_id}' resumes '{FAILURE_OUTCOME}' at"
                    f" '{edge.resume}', not at itself",
                )
            )
    return found


def _function_park_violations(graph: FlowGraph) -> list[Violation]:
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, FunctionNode):
            continue
        owed = _OWED_PARK.get(node.function)
        if owed is not None and owed not in node.outcomes:
            found.append(
                Violation(
                    f"nodes.{node_id}.outcomes",
                    f"function-park-resumes: function node '{node_id}' declares no '{owed}'"
                    " outcome",
                )
            )
        for outcome, edge in node.outcomes.items():
            if outcome == FAILURE_OUTCOME:
                continue
            at = f"nodes.{node_id}.outcomes.{outcome}"
            if not isinstance(edge, BindingEdge):
                if outcome == owed:
                    found.append(
                        Violation(
                            at,
                            f"function-park-resumes: node '{node_id}' routes '{outcome}' to a"
                            " node, not to an interrupt binding",
                        )
                    )
                continue
            if not isinstance(graph.vocabulary.bindings.get(edge.binding), InterruptBinding):
                if outcome == owed:
                    found.append(
                        Violation(
                            at,
                            f"function-park-resumes: node '{node_id}' binds '{outcome}' to"
                            f" '{edge.binding}', which is not an interrupt binding",
                        )
                    )
                continue
            if edge.resume != node_id:
                found.append(
                    Violation(
                        at,
                        f"function-park-resumes: node '{node_id}' parks '{outcome}' resuming at"
                        f" '{edge.resume}', not at itself",
                    )
                )
    return found


def _has_findings_folder(graph: FlowGraph) -> bool:
    return any(
        (isinstance(node, DispatchNode) and node.findings_folder is not None)
        or (isinstance(node, RoundNode) and node.revision_note is not None)
        for node in graph.nodes.values()
    )


def _has_cap(graph: FlowGraph) -> bool:
    return bool(graph.counters) or any(
        isinstance(node, RoundNode) and node.writer is not None for node in graph.nodes.values()
    )


def core_agreement_violations(graph: FlowGraph, repo_root: Path) -> list[Violation]:
    found = _run_mode_violations(graph, repo_root) + _ledger_violations(graph, repo_root)
    core = CORE_FOR_FLOW.get(graph.flow)
    if core is None:
        if _has_findings_folder(graph):
            found.append(
                Violation(
                    "flow",
                    f"findings-folder-in-core: flow '{graph.flow}' has no core in CORE_FOR_FLOW",
                )
            )
        if _has_cap(graph):
            found.append(
                Violation(
                    "flow", f"cap-matches-core: flow '{graph.flow}' has no core in CORE_FOR_FLOW"
                )
            )
        found.append(
            Violation(
                "flow",
                f"prompt-source-in-core: flow '{graph.flow}' has no core in CORE_FOR_FLOW",
            )
        )
    else:
        core_lines = _read(repo_root, core)
        if _has_findings_folder(graph):
            found.extend(_findings_folder_violations(graph, core, core_lines))
        if _has_cap(graph):
            found.extend(_cap_violations(graph, core, core_lines))
        found.extend(_prompt_source_violations(graph, core, repo_root))
    return (
        found
        + _function_bound_violations(graph)
        + _function_failure_violations(graph)
        + _function_park_violations(graph)
    )


def _row_route_violations(at: str, row: Phase, graph: FlowGraph) -> list[Violation]:
    found: list[Violation] = []
    for node_id, node in graph.nodes.items():
        if not isinstance(node, (DispatchNode, FunctionNode, RoundNode)):
            continue
        for outcome, edge in node.outcomes.items():
            if not isinstance(edge, RouteEdge) or edge.ledger is None:
                continue
            if edge.ledger not in row.entries:
                found.append(
                    Violation(
                        at,
                        f"phase-table: flow '{row.flow}' routes ledger '{edge.ledger}' at"
                        f" nodes.{node_id}.outcomes.{outcome}, which its row does not own",
                    )
                )
    return found


def phase_table_violations(
    repo_root: Path,
    graphs: Mapping[str, FlowGraph],
    *,
    tables: Mapping[str, tuple[Phase, ...]] = PHASE_TABLES,
    setup_tables: Mapping[str, tuple[Phase, ...]] = SETUP_TABLES,
) -> list[Violation]:
    """With no template block, the refusal replaces the engine's entry-in-template comparisons;
    every other clause still runs."""
    found: list[Violation] = []
    for engine, table in tables.items():
        ids = set(_template_ids(repo_root, engine))
        if not ids:
            found.append(
                Violation(
                    f"tables.{engine}",
                    f"phase-table: {LEDGER_DOC} yields no '{engine}' engine template block;"
                    " refusing to pass without it",
                )
            )
        owner: dict[str, int] = {}
        for index, row in enumerate(table):
            at = f"tables.{engine}[{index}]"
            if row.flow not in CORE_FOR_FLOW:
                found.append(
                    Violation(at, f"phase-table: flow '{row.flow}' has no core in CORE_FOR_FLOW")
                )
            for position, entry in enumerate(row.entries):
                entry_at = f"{at}.entries[{position}]"
                if ids and entry not in ids:
                    found.append(
                        Violation(
                            entry_at,
                            f"phase-table: ledger id '{entry}' is not a '{engine}' engine entry"
                            f" of {LEDGER_DOC}",
                        )
                    )
                if entry in owner and owner[entry] != index:
                    found.append(
                        Violation(
                            entry_at,
                            f"phase-table: ledger id '{entry}' is already owned by"
                            f" tables.{engine}[{owner[entry]}]",
                        )
                    )
                else:
                    owner.setdefault(entry, index)
            graph = graphs.get(row.flow)
            if graph is None:
                found.append(Violation(at, f"phase-table: flow '{row.flow}' has no graph to check"))
            else:
                found.extend(_row_route_violations(at, row, graph))
    for engine, setup_rows in setup_tables.items():
        if engine not in tables:
            found.append(
                Violation(
                    f"setup.{engine}",
                    f"phase-table: setup engine '{engine}' has no table in the phase tables",
                )
            )
        for index, row in enumerate(setup_rows):
            at = f"setup.{engine}[{index}]"
            if row.flow not in CORE_FOR_FLOW:
                found.append(
                    Violation(at, f"phase-table: flow '{row.flow}' has no core in CORE_FOR_FLOW")
                )
            for position, entry in enumerate(row.entries):
                found.append(
                    Violation(
                        f"{at}.entries[{position}]",
                        f"phase-table: setup row '{row.flow}' owns ledger id '{entry}'",
                    )
                )
            graph = graphs.get(row.flow)
            if graph is None:
                found.append(Violation(at, f"phase-table: flow '{row.flow}' has no graph to check"))
            else:
                found.extend(_row_route_violations(at, row, graph))
    return found
