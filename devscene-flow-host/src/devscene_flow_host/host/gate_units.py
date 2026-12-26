"""The units of a task run's gate rounds, by which `host/task_files.py` → `TaskFiles` judges whose
an uncommitted file is: `gate_units`, its `open_unit` for the Run gates flow; `plan_unit`, a plan's
name, and `plan_round`, which reads the round back out of it; and `plan_paths`, the only places a
plan's agents write.

The rule:
- A round is the one `resolve_gate_round(…, TASK_GATE_KEY)` gives. Its units are its test fix plan,
  from its writer's hand-out to the plan's commit, and each of the plan's fixes. A fix is named by
  `park_unit` over `gate_fix_row(j)`, `Finding <K> of gate round <j>`, since the row's `unit_label`
  repeats in every round.
- `gate_units` opens, at the node of a saved walk:
  - `write`, `revise`, `arch`, `commit_plan`: the round's plan, unless `HEAD` holds it complete. A
    plan `HEAD` holds is complete unless it is pending an answer, the `answer` arm.
  - `implement`, `advance`, `commit`: the first entry open in `HEAD`'s copy of the round's index;
  - any other: none.
- At `commit_plan` the plan is on disk, since its writer returned. Where the round has none there,
  the plan before it is meant: a committed plan with no entry left open moves the round on before
  the walk leaves the node.
- `plan_paths(…, j)` is round `j`'s index, findings folder and review folder.

Deliberately not covered:
- A tick of the round's index that no commit holds. It can move the round on, so the caller takes it
  back before it builds `TaskFiles`.
- A user-review round's gates.
- A `RecordError` of the round, of the committed index or of git: it propagates.
"""

import re
from pathlib import Path
from typing import Final

from devscene_flow_host.host.entry_loop import first_open_unit, park_unit
from devscene_flow_host.host.fix_loop import (
    ADVANCE_NODE,
    COMMIT_NODE,
    IMPLEMENT_NODE,
    gate_fix_row,
)
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, resolve_gate_round
from devscene_flow_host.host.gates_dispatch import ANSWER_ARM, ARCH_NODE, REVISE_NODE, WRITE_NODE
from devscene_flow_host.host.task_files import OpenUnit
from devscene_flow_host.records.git_tracked import committed_bytes
from devscene_flow_host.records.readiness import read_committed_readiness
from devscene_flow_host.records.test_fix_plans import (
    test_fix_findings_dir,
    test_fix_plan_path,
    test_fix_review_folder,
)

COMMIT_PLAN_NODE: Final = "commit_plan"
PLAN_UNIT: Final = "the test fix plan of gate round {j}"
_PLAN_UNIT_NAME: Final = re.compile(PLAN_UNIT.format(j="([0-9]+)"))
_PLAN_NODES: Final = frozenset({WRITE_NODE, REVISE_NODE, ARCH_NODE, COMMIT_PLAN_NODE})
_FIX_NODES: Final = frozenset({IMPLEMENT_NODE, ADVANCE_NODE, COMMIT_NODE})


def plan_unit(j: int) -> str:
    return PLAN_UNIT.format(j=j)


def plan_round(unit: str) -> int | None:
    """The round whose plan `unit` names, `None` for any other unit."""
    match = _PLAN_UNIT_NAME.fullmatch(unit)
    return None if match is None else int(match.group(1))


def plan_paths(state_dir: str, branch: str, j: int) -> tuple[str, str, str]:
    """Repo-relative, the folders with their final `/`."""
    return (
        test_fix_plan_path(state_dir, branch, TASK_GATE_KEY, j),
        test_fix_findings_dir(state_dir, branch, TASK_GATE_KEY, j),
        test_fix_review_folder(state_dir, branch, TASK_GATE_KEY, j),
    )


def gate_units(repo_root: Path, state_dir: str, branch: str) -> OpenUnit:
    def index(j: int) -> str:
        return test_fix_plan_path(state_dir, branch, TASK_GATE_KEY, j)

    def open_plan(node: str) -> str | None:
        gate_round = resolve_gate_round(repo_root, state_dir, branch, TASK_GATE_KEY)
        j = gate_round.number
        if node == COMMIT_PLAN_NODE and j > 1 and not (repo_root / index(j)).is_file():
            j -= 1
        if gate_round.arm != ANSWER_ARM and committed_bytes(repo_root, index(j)) is not None:
            return None
        return plan_unit(j)

    def open_fix() -> str | None:
        j = resolve_gate_round(repo_root, state_dir, branch, TASK_GATE_KEY).number
        entry = first_open_unit(read_committed_readiness(repo_root, index(j)))
        return None if entry is None else park_unit(gate_fix_row(j), entry)

    def open_unit(node: str, _recorded: str | None) -> str | None:
        if node in _PLAN_NODES:
            return open_plan(node)
        if node in _FIX_NODES:
            return open_fix()
        return None

    return open_unit
