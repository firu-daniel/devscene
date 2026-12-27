"""The units of the gate rounds of a task run or of a user-review round, by which
`host/task_files.py` → `TaskFiles` judges whose an uncommitted file is: `GateScope`, whose gates are
meant, `TASK_GATES` or `round_gates(number)`; `gate_units`, the `open_unit` for a Run gates flow;
`plan_unit`, a plan's name, and `plan_round`, which reads the gate round back out of it; and
`plan_paths`, the only places a plan's agents write.

The rule:
- A scope is a gate key, the fix loop's row per gate round, and the number of the user-review round,
  `None` for the task run. Every function here takes one, the task run's by default. Its `names`
  holds for its own plans and fixes, of any gate round, and for no unit of another scope or of
  another flow.
- A gate round is the one `resolve_gate_round` gives under the scope's key. Its units are its test
  fix plan, from its writer's hand-out to the plan's commit, and each of the plan's fixes. A fix is
  named by `park_unit` over the scope's `row(j)`, `Finding <K> of gate round <j>`, since the row's
  `unit_label` repeats in every round. In a user-review round both names end in
  ` of user-review round <number>`.
- `gate_units` opens, at the node of a saved walk:
  - `write`, `revise`, `arch`, `commit_plan`: the round's plan, unless `HEAD` holds it complete. A
    plan `HEAD` holds is complete unless it is pending an answer, the `answer` arm.
  - `implement`, `advance`, `commit`: the first entry open in `HEAD`'s copy of the round's index;
  - any other: none.
- In a user-review round, whose fixes are reviewed, it opens at four more:
  - `limit`, `review`: as at `implement`;
  - `pick`: that same entry, when `host/task_files.py` → `was_started` holds for it;
  - `resolve`: the recorded unit, while it is still the round's plan, as at the plan's nodes, or the
    first open entry. A call was killed right after it started the walk again.
- At `commit_plan` the plan is on disk, since its writer returned. Where the round has none there,
  the plan before it is meant: a committed plan with no entry left open moves the round on before
  the walk leaves the node.
- `plan_paths(…, j)` is round `j`'s index, findings folder and review folder.

Deliberately not covered:
- A tick of the round's index that no commit holds. It can move the round on, so the caller takes it
  back before it builds `TaskFiles`.
- A `RecordError` of the round, of the committed index or of git: it propagates.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import Final

from devscene_flow_host.host.entry_loop import (
    LIMIT_NODE,
    PICK_NODE,
    REVIEW_NODE,
    LoopRow,
    first_open_unit,
    park_unit,
)
from devscene_flow_host.host.fix_loop import (
    ADVANCE_NODE,
    COMMIT_NODE,
    IMPLEMENT_NODE,
    gate_fix_row,
    review_gate_fix_row,
)
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, resolve_gate_round
from devscene_flow_host.host.gates_dispatch import ANSWER_ARM, ARCH_NODE, REVISE_NODE, WRITE_NODE
from devscene_flow_host.host.task_files import OpenUnit, was_started
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.readiness import read_committed_readiness
from devscene_flow_host.records.test_fix_plans import (
    review_gate_key,
    test_fix_findings_dir,
    test_fix_plan_path,
    test_fix_review_folder,
)

COMMIT_PLAN_NODE: Final = "commit_plan"
RESOLVE_NODE: Final = "resolve"
PLAN_UNIT: Final = "the test fix plan of gate round {j}"
ROUND_PLAN_UNIT: Final = PLAN_UNIT + " of user-review round {number}"
_FIX_GATE_ROUND: Final = re.compile(r" of gate round ([0-9]+)")
_PLAN_NODES: Final = frozenset({WRITE_NODE, REVISE_NODE, ARCH_NODE, COMMIT_PLAN_NODE})
_FIX_NODES: Final = frozenset({IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE})
_REVIEWED_FIX_NODES: Final = _FIX_NODES | {LIMIT_NODE, REVIEW_NODE}


@dataclass(frozen=True)
class GateScope:
    """`row` gives the fix loop's row for a gate round. `review_round` is the number of the
    user-review round, `None` for the task run."""

    gate_key: str
    row: Callable[[int], LoopRow]
    review_round: int | None

    def names(self, unit: str) -> bool:
        """Whether `unit` is a plan or a fix of these gates, of any gate round."""
        if plan_round(unit, self) is not None:
            return True
        found = _FIX_GATE_ROUND.search(unit)
        if found is None:
            return False
        before, _, after = self.row(int(found.group(1))).park_label.partition("{k}")
        name = re.escape(before) + "[A-Za-z0-9.]+" + re.escape(after)
        return re.fullmatch(name, unit) is not None


TASK_GATES: Final = GateScope(TASK_GATE_KEY, gate_fix_row, None)


def round_gates(number: int) -> GateScope:
    return GateScope(review_gate_key(number), partial(review_gate_fix_row, number), number)


def plan_unit(j: int, scope: GateScope = TASK_GATES) -> str:
    return _plan_name(str(j), scope)


def plan_round(unit: str, scope: GateScope = TASK_GATES) -> int | None:
    """The gate round whose plan `unit` names, `None` for any other unit, another scope's plan
    among them."""
    match = re.fullmatch(_plan_name("([0-9]+)", scope), unit)
    return None if match is None else int(match.group(1))


def _plan_name(j: str, scope: GateScope) -> str:
    if scope.review_round is None:
        return PLAN_UNIT.format(j=j)
    return ROUND_PLAN_UNIT.format(j=j, number=scope.review_round)


def plan_paths(
    state_dir: str, branch: str, j: int, scope: GateScope = TASK_GATES
) -> tuple[str, str, str]:
    """Repo-relative, the folders with their final `/`."""
    return (
        test_fix_plan_path(state_dir, branch, scope.gate_key, j),
        test_fix_findings_dir(state_dir, branch, scope.gate_key, j),
        test_fix_review_folder(state_dir, branch, scope.gate_key, j),
    )


def gate_units(
    repo_root: Path, state_dir: str, branch: str, scope: GateScope = TASK_GATES
) -> OpenUnit:
    reviewed = scope.review_round is not None
    fix_nodes = _REVIEWED_FIX_NODES if reviewed else _FIX_NODES

    def index(j: int) -> str:
        return test_fix_plan_path(state_dir, branch, scope.gate_key, j)

    def open_plan(node: str) -> str | None:
        gate_round = resolve_gate_round(repo_root, state_dir, branch, scope.gate_key)
        j = gate_round.number
        if node == COMMIT_PLAN_NODE and j > 1 and not (repo_root / index(j)).is_file():
            j -= 1
        if gate_round.arm != ANSWER_ARM and committed_bytes(repo_root, index(j)) is not None:
            return None
        return plan_unit(j, scope)

    def open_fix() -> str | None:
        j = resolve_gate_round(repo_root, state_dir, branch, scope.gate_key).number
        entry = first_open_unit(read_committed_readiness(repo_root, index(j)))
        return None if entry is None else park_unit(scope.row(j), entry)

    def started_fix(recorded: str | None) -> str | None:
        first = open_fix()
        if first is None or not was_started(repo_root, state_dir, branch, first, recorded):
            return None
        return first

    def still_open(recorded: str) -> str | None:
        # A call killed at `commit_plan` can leave a staged plan that already moved the round on.
        units = (open_plan(WRITE_NODE), open_plan(COMMIT_PLAN_NODE), open_fix())
        return recorded if recorded in units else None

    def open_unit(node: str, recorded: str | None) -> str | None:
        if node in _PLAN_NODES:
            return open_plan(node)
        if node in fix_nodes:
            return open_fix()
        if reviewed and node == PICK_NODE:
            return started_fix(recorded)
        if reviewed and node == RESOLVE_NODE and recorded is not None:
            return still_open(recorded)
        return None

    return open_unit
