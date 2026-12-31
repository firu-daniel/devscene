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
- `review_gate_fix_row(number, j)` renders the user-review round's index, finding files and
  per-item findings folder, and names its fixes `Finding <K> of gate round <j> of user-review round
  <number>`; `names_review_gate_fix(number)` accepts that label alone, and `names_gate_fix` a task
  run's alone.
- A loop keyed by a user-review round's gate key spends its review limit at its factory's count,
  names the earlier failed review in an iteration-0 prompt, and its boundary waits at `limit` and
  `review` too.
- A loop restored from another's `state()` through JSON commits a finding with the clause its first
  layer returned before, and refuses an entry picked before and never ticked. A state of another
  round than the tree's is dropped, its notes checked for their shape; a state of another shape is
  a `ValueError` naming the wrong part.
- A restored loop with `reviews` builds the prompts one that was never saved builds, the failed
  review named again, and still counts the reviews on disk.
- `leave_out` reaches the commit, and `heartbeat` takes the executor's line from `narrate`.

The commit wrapper is a fake under the planted repository's `bin/`: it logs its arguments, prints
the lines of a landed commit without ticking the index, and exits as planted.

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
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Dispatch, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.fix_loop import (
    FIX_LOOP_NODES,
    GateFixBoundary,
    GateFixLoop,
    fix_answers,
    gate_fix_row,
    names_gate_fix,
    names_review_gate_fix,
    open_fix_units,
    review_gate_fix_row,
)
from devscene_flow_host.host.gate_rounds import GateRound
from devscene_flow_host.host.layer_reviews import FailedReview, LayerReviews
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.clarifications import read_answered_pairs
from round_fixtures import commit, git, plant_review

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
_REVIEW_INDEX_1 = "state/test_fix_plans/feat_x_review_2_round_1.md"
_REVIEW_DETAIL_1 = "state/test_fix_plans/feat_x_review_2_round_1/"
_REVIEW_FOLDER_1 = "state/test_fix_point_reviews/feat_x_review_2_round_1/item_1"
_FAILED_REVIEW = "# cli review — Finding 1 — iteration {n}\n\n## Must Fix\n\n1. **f**\n"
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


def _loop(
    root: Path,
    narrated: list[str] | None = None,
    leave_out: Callable[[], str | None] = lambda: None,
) -> GateFixLoop:
    lines: list[str] = [] if narrated is None else narrated
    return GateFixLoop(
        repo_root=root,
        main_repo=root,
        state_dir="state",
        branch="feat_x",
        observations=Observations(),
        narrate=lines.append,
        answers=fix_answers(read_answered_pairs(root, "state", "feat_x"), _GRAPH, repo_root=root),
        leave_out=leave_out,
    )


class _Inner:
    def __init__(self, outcome: str = "implemented") -> None:
        self.dispatched: list[Dispatch] = []
        self._outcome = outcome

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self.dispatched.append(dispatch)
        return Completed(self._outcome)


class _InnerRule:
    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        return 7.0


def _call(node: str, function: str, counters: dict[str, int] | None = None) -> Call:
    return Call(node, function, MappingProxyType({}), MappingProxyType(counters or {}), (), ())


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


def _wrapper(root: Path, status: int = 0) -> Path:
    """Answers the log the fake wrapper writes its arguments to."""
    path = root / "bin" / "commit-on-branch.sh"
    path.parent.mkdir()
    path.write_text(
        "#!/usr/bin/env bash\n"
        'printf \'%s\\n\' "$*" >>"$(dirname "$0")/calls.log"\n'
        f"[ {status} = 0 ] || exit {status}\n"
        "echo 'commit_sha: abc123'\n"
        "echo 'subject: fix: Test fix 1 — a'\n"
        "echo 'plan_flipped: 1. [x] **Finding 1** — a _(layer: cli, general)_'\n",
        encoding="utf-8",
    )
    return path.parent / "calls.log"


def test_the_leave_out_list_reaches_the_commit(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli, general)_")
    log = _wrapper(root)
    functions = _loop(root, leave_out=lambda: "state/left").functions(1)
    assert asyncio.run(functions.run(_call("pick", "pick_entry"))) == Completed("next")
    assert asyncio.run(functions.run(_call("commit", "commit_entry"))) == Completed("committed")
    assert log.read_text(encoding="utf-8") == (
        f"--repo {root} --unit review_item --plan {_INDEX_1} --id 1 --leave-out state/left\n"
    )


# --- The memory between two calls ---------------------------------------------------------------


_NOTES: Mapping[str, object] = {"clauses": [], "without_work": False}
_FRESH: Mapping[str, object] = {"round": None, "picked": None, "notes": _NOTES, "clauses": None}


def _through_json(loop: GateFixLoop) -> object:
    return json.loads(json.dumps(loop.state()))


def test_a_fix_of_two_layers_restored_between_them_commits_with_the_first_clause(
    tmp_path: Path,
) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli, general)_")
    log = _wrapper(root)
    first = _loop(root)
    assert asyncio.run(first.functions(1).run(_call("pick", "pick_entry"))) == Completed("next")
    executor = first.executor(_Inner("prohibited"), lambda _node: {"cause": "refused"})
    asyncio.run(executor.run(_IMPLEMENT))
    state = _through_json(first)
    assert state == {
        "round": 1,
        "picked": ["Finding", "1"],
        "notes": {"clauses": ["dispositioned: refused"], "without_work": True},
        "clauses": {
            "kept": {
                "unit": ["Finding", "1"],
                "outcome": "prohibited",
                "clause": "dispositioned: refused",
            },
            "park_point": None,
        },
    }

    narrated: list[str] = []
    second = _loop(root, narrated).restored(state)
    assert second.state() == state
    # Were the clause memory lost, the second layer would add an `already passing` clause.
    executor = second.executor(_Inner("already_passing"), lambda _node: {"cause": "later"})
    assert second.state() == state
    asyncio.run(executor.run(replace(_IMPLEMENT, counters={"layer": 1, "iteration": 0})))
    commit_call = _call("commit", "commit_entry", {"layer": 1})
    assert asyncio.run(second.functions(1).run(commit_call)) == Completed("committed")
    assert narrated == [
        "[G · Item 1 · general · iter 0] → layer-implementer",
        "Item 1 committed: abc123 fix: Test fix 1 — a; dispositioned: refused",
    ]
    assert log.read_text(encoding="utf-8") == (
        f"--repo {root} --unit review_item --plan {_INDEX_1} --id 1\n"
    )


def test_an_entry_picked_before_the_restore_and_never_ticked_is_refused(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    _wrapper(root, status=3)
    first = _loop(root)
    asyncio.run(first.functions(1).run(_call("pick", "pick_entry")))

    functions = _loop(root).restored(_through_json(first)).functions(1)
    assert asyncio.run(functions.run(_call("commit", "commit_entry"))) == Completed("committed")
    assert asyncio.run(functions.run(_call("pick", "pick_entry"))) == Failed(
        "agent", "Item 1 is still [ ] after its commit: the entry never ticked"
    )


def test_a_loop_that_did_nothing_is_restored_afresh(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    state = _through_json(_loop(root))
    assert state == _FRESH
    assert _loop(root).restored(state).state() == _FRESH


def test_a_state_of_another_round_is_dropped_but_for_its_notes_shape(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [x] **Finding 1** — a _(layer: cli)_")
    _index(root, _INDEX_2, "1. [ ] **Finding 1** — a _(layer: cli)_")
    state = {
        "round": 1,
        "picked": ["Finding", "1"],
        "notes": {"clauses": ["a flag"], "without_work": True},
        "clauses": 1,
    }
    loop = _loop(root).restored(state)
    assert loop.state() == _FRESH
    loop.executor(_Inner(), lambda _node: None)
    assert loop.functions(2).picked is None
    with pytest.raises(ValueError) as raised:
        _loop(root).restored({**state, "notes": None})
    assert str(raised.value) == "the unit notes' keys are not clauses and without_work"


_LOOP_STATE: Mapping[str, object] = {
    "round": 1,
    "picked": None,
    "notes": _NOTES,
    "clauses": None,
}
_LOOP_KEYS = "the fix loop's keys are not round, picked, notes and clauses"
_LOOP_ROUND = "the fix loop's round is neither a round number nor null"
_LOOP_PICKED = "the fix loop's picked entry is not a word and an id"


@pytest.mark.parametrize(
    ("state", "message"),
    [
        (None, _LOOP_KEYS),
        ({"round": 1}, _LOOP_KEYS),
        ({**_LOOP_STATE, "more": 1}, _LOOP_KEYS),
        ({**_LOOP_STATE, "round": 0}, _LOOP_ROUND),
        ({**_LOOP_STATE, "round": True}, _LOOP_ROUND),
        ({**_LOOP_STATE, "round": "1"}, _LOOP_ROUND),
        ({**_LOOP_STATE, "picked": "Finding 1"}, _LOOP_PICKED),
        ({**_LOOP_STATE, "picked": ["Finding"]}, _LOOP_PICKED),
        ({**_LOOP_STATE, "picked": ["Finding", 1]}, _LOOP_PICKED),
        (
            {**_LOOP_STATE, "notes": {"clauses": [], "without_work": 1}},
            "the unit notes' without_work is not a boolean",
        ),
    ],
)
def test_a_loop_state_of_another_shape_is_a_value_error(
    tmp_path: Path, state: object, message: str
) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    with pytest.raises(ValueError) as raised:
        _loop(root).restored(state)
    assert str(raised.value) == message


def test_clauses_of_another_shape_are_refused_when_the_executor_is_built(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    loop = _loop(root).restored({**_LOOP_STATE, "clauses": {"kept": None}})
    with pytest.raises(ValueError) as raised:
        loop.executor(_Inner(), lambda _node: None)
    assert str(raised.value) == "the clause memory's keys are not kept and park_point"


def test_a_given_heartbeat_takes_the_line_from_narrate(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    narrated: list[str] = []
    heartbeats: list[str] = []
    executor = _loop(root, narrated).executor(
        _Inner(), lambda _node: None, heartbeat=heartbeats.append
    )
    asyncio.run(executor.run(_IMPLEMENT))
    assert heartbeats == ["[G · Item 1 · cli · iter 0] → layer-implementer"]
    assert narrated == []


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


# --- A user-review round's row ------------------------------------------------------------------


def _review_row(j: int) -> LoopRow:
    return review_gate_fix_row(2, j)


def _review_loop(root: Path) -> GateFixLoop:
    def reviews(row: LoopRow) -> LayerReviews:
        return LayerReviews(
            row,
            repo_root=root,
            state_dir="state",
            branch="feat_x",
            cap=2,
            answered_after=lambda _unit, _layer: -1,
        )

    return GateFixLoop(
        repo_root=root,
        main_repo=root,
        state_dir="state",
        branch="feat_x",
        observations=Observations(),
        narrate=lambda _line: None,
        answers=fix_answers(read_answered_pairs(root, "state", "feat_x"), _GRAPH, repo_root=root),
        gate_key="review_2",
        row=_review_row,
        reviews=reviews,
    )


def test_a_review_rounds_row_renders_its_paths_and_park_label() -> None:
    row = review_gate_fix_row(2, 3)
    assert row.index.format(state_dir="harness-runs", branch="feat_x") == (
        "harness-runs/test_fix_plans/feat_x_review_2_round_3.md"
    )
    assert row.detail_file.format(state_dir="harness-runs", branch="feat_x", k="7", n="1") == (
        "harness-runs/test_fix_plans/feat_x_review_2_round_3/finding_7.md"
    )
    assert row.findings_folder is not None
    assert row.findings_folder.format(state_dir="harness-runs", branch="feat_x", k="7", n="1") == (
        "harness-runs/test_fix_point_reviews/feat_x_review_2_round_3/item_1/"
    )
    assert row.park_label.format(k="7", n="1") == (
        "Finding 7 of gate round 3 of user-review round 2"
    )


def test_names_review_gate_fix_accepts_its_own_rounds_labels_alone() -> None:
    names = names_review_gate_fix(2)
    assert names("Finding 1 of gate round 1 of user-review round 2")
    assert names("Finding 1.2 of gate round 14 of user-review round 2")
    assert not names("Finding 1 of gate round 1")
    assert not names("Finding 1 of user-review round 2")
    assert not names("Finding 1 of gate round 1 of user-review round 3")
    assert not names("Finding 1 of gate round 1 of user-review round 22")


def test_names_gate_fix_accepts_a_task_runs_labels_alone() -> None:
    assert names_gate_fix("Finding 3 of gate round 1")
    assert names_gate_fix("Finding 1.2a of gate round 11")
    assert not names_gate_fix("Finding 3 of gate round 1 of user-review round 2")
    assert not names_gate_fix("the test fix plan of gate round 1")
    assert not names_gate_fix("Finding 3 of gate round 1, and more")


def test_a_review_rounds_limit_is_spent_at_the_factorys_count(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _REVIEW_INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    loop = _review_loop(root)
    limit = _call("limit", "check_review_limit", {"layer": 0})
    plant_review(root / _REVIEW_FOLDER_1, 0, _FAILED_REVIEW.format(n=0))

    assert asyncio.run(loop.functions(1).run(limit)) == Completed("within")
    assert loop.last_failed is None

    plant_review(root / _REVIEW_FOLDER_1, 1, _FAILED_REVIEW.format(n=1))
    assert asyncio.run(loop.functions(1).run(limit)) == Completed(
        "spent",
        "Finding 1 of gate round 1 of user-review round 2: 2 failed reviews of layer cli, "
        f"the latest {_REVIEW_FOLDER_1}/review_1.md",
    )
    assert loop.last_failed == FailedReview(
        "Finding 1 of gate round 1 of user-review round 2", "cli", f"{_REVIEW_FOLDER_1}/review_1.md"
    )


def test_a_review_rounds_first_prompt_names_the_earlier_failed_review(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _REVIEW_INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    plant_review(root / _REVIEW_FOLDER_1, 0, _FAILED_REVIEW.format(n=0))
    assert _review_loop(root).prompt(_IMPLEMENT) == (
        f"Implement 1. a from {_REVIEW_DETAIL_1}finding_1.md.\n"
        "An earlier review of this layer failed, and all of this layer's edits have since been "
        f"undone: {_REVIEW_FOLDER_1}/review_0.md. Implement the whole fix, and resolve that "
        "review's Must Fix items.\n"
        "layer: cli\n"
        "layers[].path: cli\n"
        "layers[].conventions: c.md"
    )


class _FailsReviews:
    """A layer reviewer whose review file is already on disk."""

    def __init__(self, file: str) -> None:
        self._file = file

    async def run(self, _dispatch: Dispatch) -> NodeResult:
        return Completed("FAIL", self._file)


def test_a_restored_review_loop_goes_on_from_its_failed_review(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _REVIEW_INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    review = replace(_IMPLEMENT, node="review", agent="layer-reviewer")
    again = replace(_IMPLEMENT, counters=MappingProxyType({"layer": 0, "iteration": 1}))
    review_again = replace(review, counters=again.counters)
    plant_review(root / _REVIEW_FOLDER_1, 0, _FAILED_REVIEW.format(n=0))
    unsaved = _review_loop(root)
    failed = f"{_REVIEW_FOLDER_1}/review_0.md"
    executor = unsaved.executor(_FailsReviews(failed), lambda _node: None)
    assert asyncio.run(executor.run(review)) == Completed("FAIL", failed)
    fix = unsaved.prompt(again)
    assert fix == (
        f"Fix 1. a per {failed} from {_REVIEW_DETAIL_1}finding_1.md.\n"
        "layer: cli\n"
        "layers[].path: cli\n"
        "layers[].conventions: c.md"
    )

    restored = _review_loop(root).restored(_through_json(unsaved))
    assert restored.prompt(again) == fix
    assert restored.prompt(review_again) == unsaved.prompt(review_again)

    plant_review(root / _REVIEW_FOLDER_1, 1, _FAILED_REVIEW.format(n=1))
    limit = _call("limit", "check_review_limit", {"layer": 0})
    spent = asyncio.run(restored.functions(1).run(limit))
    assert isinstance(spent, Completed), spent
    assert spent.outcome == "spent"


def test_a_review_rounds_boundary_waits_at_limit_and_review(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _index(root, _REVIEW_INDEX_1, "1. [ ] **Finding 1** — a _(layer: cli)_")
    boundary = GateFixBoundary(
        _InnerRule(),
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        gate_key="review_2",
        row=_review_row,
    )
    review = Dispatch(
        "review",
        "layer-reviewer",
        None,
        MappingProxyType({"layer": 0, "iteration": 0}),
        None,
        None,
        (),
        (),
    )

    assert boundary.seconds([_call("limit", "check_review_limit", {"layer": 0})]) is None
    assert boundary.seconds([review]) is None
    # One layer's implement and review at 960s each plus the 60s call allowance.
    assert boundary.seconds([_call("pick", "pick_entry")]) == 1980.0
