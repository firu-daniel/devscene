"""The rule this file exists to enforce: the Run gates fix loop works on the open round's
findings and no other round's.
- `gate_fix_row(j)` renders round `j`'s index and finding files, and the prompt names the finding
  of the round the tree is on.
- A finding's heartbeat name is its position, `Item <N>`; its park name is `Finding <K> of gate
  round <j>`, and an answer reaches only the finding and round it names, whichever node raised it.
- A round's functions are one instance for the drive.
- The boundary stops at `pick` alone among the loop's nodes, and leaves every other node to the
  inner rule.
- With no open finding, `prompt` raises and the executor fails, dispatching nothing.
- `open_fix_units` is `None`, not an error, for an index with no readiness heading.

Every repository is planted under `tmp_path` with `git init`, with the machine's `git` configuration
shut out. The graph is the shipped `task_run_gates.graph.json`, read-only. Every expected value is a
literal written from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The commit, the pick and the advance themselves: `tests/test_entry_loop.py`.
- The round's arm: `tests/test_gate_rounds.py`.
"""

import asyncio
import json
import os
from collections.abc import Sequence
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Dispatch, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.fix_loop import (
    FIX_LOOP_NODES,
    GateFixBoundary,
    GateFixLoop,
    fix_answers,
    gate_fix_row,
    open_fix_units,
)
from devscene_flow_host.host.gate_rounds import GateRound
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.clarifications import read_answered_pairs
from round_fixtures import commit, git

_GRAPH = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_run_gates.graph.json"
)
_INDEX_1 = "state/test_fix_plans/feat_x_task_round_1.md"
_INDEX_2 = "state/test_fix_plans/feat_x_task_round_2.md"
_DETAIL_1 = "state/test_fix_plans/feat_x_task_round_1/"
_DETAIL_2 = "state/test_fix_plans/feat_x_task_round_2/"
_IMPLEMENT = Dispatch(
    "implement",
    "layer-implementer",
    None,
    MappingProxyType({"layer": 0, "iteration": 0}),
    None,
    None,
    (),
    (),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(root: Path) -> Path:
    git(root, "init", "-q", "-b", "feat_x")
    (root / "devscene.config.json").write_text(
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "layers": [
                    {"name": "cli", "path": "cli", "conventions": "c.md"},
                    {"name": "general", "path": ".", "conventions": "g.md"},
                ],
            }
        ),
        encoding="utf-8",
    )
    return root


def _index(root: Path, rel: str, entries: str) -> None:
    """Each round's index carries findings 1 and 2; `entries` is its readiness list."""
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"{entries}\n\n## Must Fix\n\n### 1. a\n\n### 2. b\n",
        encoding="utf-8",
    )
    commit(root, [path], f"plant {rel}")


def _escalate(root: Path, index: int, node: str, unit: str) -> None:
    directory = root / "state" / "clarifications" / "feat_x"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"question_{index}.md").write_text(
        f"Raised by: task_run_gates {node} (script-driven planning)\n\n"
        f"The G loop escalated at `{node}`, reason `blocker`, on {unit}.\n",
        encoding="utf-8",
    )
    (directory / f"answer_{index}.md").write_text(f"Ruling {index}.\n", encoding="utf-8")


def _loop(root: Path, narrated: list[str] | None = None) -> GateFixLoop:
    lines: list[str] = [] if narrated is None else narrated
    return GateFixLoop(
        repo_root=root,
        main_repo=root,
        state_dir="state",
        branch="feat_x",
        observations=Observations(),
        narrate=lines.append,
        answers=fix_answers(read_answered_pairs(root, "state", "feat_x"), _GRAPH, repo_root=root),
    )


class _Inner:
    def __init__(self) -> None:
        self.dispatched: list[Dispatch] = []

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self.dispatched.append(dispatch)
        return Completed("implemented")


class _InnerRule:
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        return 7.0


def _call(node: str, function: str) -> Call:
    return Call(node, function, MappingProxyType({}), MappingProxyType({}), (), ())


def _boundary(root: Path) -> GateFixBoundary:
    return GateFixBoundary(_InnerRule(), repo_root=root, state_dir="state", branch="feat_x")


# --- The row ------------------------------------------------------------------------------------


def test_the_row_renders_its_rounds_index_and_detail_paths() -> None:
    row = gate_fix_row(2)
    index = row.index.format(state_dir="state", branch="feat_x")
    detail = row.detail_file.format(state_dir="state", branch="feat_x", k="7", n="1")
    assert index == "state/test_fix_plans/feat_x_task_round_2.md"
    assert detail == "state/test_fix_plans/feat_x_task_round_2/finding_7.md"


# --- The prompt and the executor ----------------------------------------------------------------


def test_the_prompt_names_the_open_rounds_finding(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [x] **Finding 2** — b _(layer: cli)_")
    _index(root, _INDEX_2, "1. [ ] **Finding 2** — b _(layer: cli)_")
    assert _loop(root).prompt(_IMPLEMENT) == (
        f"Implement 2. b from {_DETAIL_2}finding_2.md.\n"
        "layer: cli\n"
        "layers[].path: cli\n"
        "layers[].conventions: c.md"
    )


def test_a_findings_heartbeat_and_park_names_differ(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 2** — b _(layer: cli)_")
    narrated: list[str] = []
    inner = _Inner()
    executor = _loop(root, narrated).executor(inner, lambda _node: None)

    assert asyncio.run(executor.run(_IMPLEMENT)) == Completed("implemented")
    assert inner.dispatched == [_IMPLEMENT]
    assert narrated == ["[G · Item 1 · cli · iter 0] → layer-implementer"]
    units = open_fix_units(root, "state", "feat_x", GateRound(1, "fix"))
    assert units == frozenset({"Finding 2 of gate round 1"})


def test_the_executor_follows_the_tree_to_the_next_round(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    narrated: list[str] = []
    executor = _loop(root, narrated).executor(_Inner(), lambda _node: None)
    asyncio.run(executor.run(_IMPLEMENT))
    _index(root, _INDEX_1, "1. [x] **Finding 1** — a _(layer: cli)_")
    _index(
        root,
        _INDEX_2,
        "1. [x] **Finding 1** — a _(layer: cli)_\n2. [ ] **Finding 2** — b _(layer: general)_",
    )
    asyncio.run(executor.run(_IMPLEMENT))
    assert narrated == [
        "[G · Item 1 · cli · iter 0] → layer-implementer",
        "[G · Item 2 · general · iter 0] → layer-implementer",
    ]


def test_prompt_and_executor_refuse_a_run_arm(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [x] **Finding 1** — a _(layer: cli)_")
    loop = _loop(root)
    inner = _Inner()
    with pytest.raises(ValueError, match="^implement: round 2 has no open finding$"):
        loop.prompt(_IMPLEMENT)
    assert asyncio.run(loop.executor(inner, lambda _node: None).run(_IMPLEMENT)) == Failed(
        "agent", "implement: round 2 has no open finding"
    )
    assert inner.dispatched == []


def test_an_unreadable_index_fails_the_dispatch(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    (root / _INDEX_1).write_bytes(b"\xff")
    inner = _Inner()
    result = asyncio.run(_loop(root).executor(inner, lambda _node: None).run(_IMPLEMENT))
    assert result == Failed("agent", f"{root / _INDEX_1}: not UTF-8 text")
    assert inner.dispatched == []


# --- The answers --------------------------------------------------------------------------------


def test_an_answer_reaches_only_its_own_rounds_finding(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _escalate(root, 1, "implement", "Finding 1 of gate round 1")
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    loop = _loop(root)

    first = loop.prompt(_IMPLEMENT)
    assert first.startswith(f"Implement 1. a from {_DETAIL_1}finding_1.md.\n")
    assert "context_notes: answered escalation of Finding 1 of gate round 1 — " in first
    assert "Ruling 1." in first

    _index(root, _INDEX_1, "1. [x] **Finding 1** — a _(layer: cli)_")
    _index(root, _INDEX_2, "1. [ ] **Finding 1** — a _(layer: cli)_")
    assert loop.prompt(_IMPLEMENT) == (
        f"Implement 1. a from {_DETAIL_2}finding_1.md.\n"
        "layer: cli\n"
        "layers[].path: cli\n"
        "layers[].conventions: c.md"
    )


def test_an_answer_to_a_function_nodes_escalation_is_kept(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _escalate(root, 1, "commit", "Finding 1 of gate round 1")
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    assert "Ruling 1." in _loop(root).prompt(_IMPLEMENT)


def test_the_open_units_are_the_open_entries_of_a_fix_round(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(
        root,
        _INDEX_1,
        "1. [x] **Finding 2** — b _(layer: cli)_\n2. [ ] **Finding 1** — a _(layer: cli)_",
    )
    fix = open_fix_units(root, "state", "feat_x", GateRound(1, "fix"))
    assert fix == frozenset({"Finding 1 of gate round 1"})
    assert open_fix_units(root, "state", "feat_x", GateRound(1, "run")) == frozenset()


def test_the_open_units_of_an_index_with_no_readiness_heading_are_none(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = root / _INDEX_1
    path.parent.mkdir(parents=True)
    path.write_text(
        "# Test fix plan\n\n1. [ ] **Finding 1** — a _(layer: cli)_\n\n## Must Fix\n\n### 1. a\n",
        encoding="utf-8",
    )
    commit(root, [path], "plant index")
    assert open_fix_units(root, "state", "feat_x", GateRound(1, "fix")) is None


# --- The functions ------------------------------------------------------------------------------


def test_a_rounds_functions_are_one_instance(tmp_path: Path) -> None:
    loop = _loop(_repo(tmp_path))
    assert loop.functions(1) is loop.functions(1)
    assert loop.functions(1) is not loop.functions(2)


# --- The boundary -------------------------------------------------------------------------------


def test_the_loops_nodes() -> None:
    assert FIX_LOOP_NODES == {"pick", "implement", "advance", "commit", "fix_push"}


def test_the_boundary_stops_at_pick_alone_among_the_loops_nodes(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 2** — b _(layer: cli, general)_")
    boundary = _boundary(root)

    assert boundary.seconds([_IMPLEMENT]) is None
    assert boundary.seconds([_call("advance", "advance_layer")]) is None
    assert boundary.seconds([_call("commit", "commit_entry")]) is None
    assert boundary.seconds([_call("fix_push", "push_branch")]) is None
    # Two layers at 960s each plus the 60s call allowance.
    assert boundary.seconds([_call("pick", "pick_entry")]) == 1980.0
    assert boundary.seconds([_call("resolve", "resolve_round")]) == 7.0
    assert boundary.seconds([_call("gates", "run_gates")]) == 7.0


def test_pick_off_the_fix_arm_needs_one_calls_seconds(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    assert _boundary(root).seconds([_call("pick", "pick_entry")]) == 60.0


def test_pick_over_an_unreadable_round_needs_one_calls_seconds(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    (root / _INDEX_1).write_bytes(b"\xff")
    assert _boundary(root).seconds([_call("pick", "pick_entry")]) == 60.0
