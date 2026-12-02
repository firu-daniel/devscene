"""The planning graph's function nodes as one GraphScene `FunctionHost`, `PlanningFunctions`, with
`FUNCTIONS`, the table of their step-mode outcomes, and `commit_round`, a round's commit.

The rule:
- `commit_plan_round` is Override 6 of
  `plugin/instructions/task_plan_writing_instructions_autonomous.md`, as `pd_act` →
  `prl_round_commit` makes it (`cli/templates/scripts/lib/planning-driver-lib.sh`): the last
  `RoundPassage` in `Call.passed` gives the number, and `commit_round` makes the round's
  `plan-round` commit, then clears the kept revision findings. `last_round` is that number. A call
  carrying no `RoundPassage` is `Failed("agent", …)`.
- `flip_ledger` is Override 5's flips, as `pd_act` → `prl_ledger_flip` makes them, and the `P3`
  flip is `flip_ledger` with `P3`: `Call.args[ENTRY_ARG]` must be in `PLANNING_ENTRIES`, else the
  call is `Failed("agent", …)`; the entry is flipped, then committed as `ledger-flip` even when the
  flip changed nothing.
- `commit_ui_test_plan` and `commit_task_plan` are Overrides 3 and 4, as `pd_handoff` →
  `prl_convergence_commits` makes them: a `ui-test-plan` commit only when the ledger's `P2` is `x`
  and the rendered `UI_TEST_INDEX_PATH` exists under the worktree; a `task-plan` commit always.
- Every function is repeatable: a commit with nothing new to commit is the wrapper's exit 3, and a
  resolved entry's flip leaves the ledger untouched. A function that completed, committed or not,
  is `Completed(DONE_OUTCOME)`. A `CommitPointError` or a `RecordError` is `Failed("agent", <its
  message>)`, so the node routes to `<ask>` resuming at itself, and answering the park re-runs the
  call (`host/call_failures.py`); any other exception, `OSError`
  included, propagates, and an unknown function raises `LookupError`. Cancellation re-raises after
  `commit_artifact` kills its child.
- `FUNCTIONS` maps every function to `DONE_OUTCOME`, the outcome step mode records for it.
- Every commit goes through `commit_artifact` with the wrapper the caller passes, the main
  checkout's `commit_wrapper_path`; this module resolves no script or path from the run copy's
  configuration.

Deliberately not covered:
- Passing the host to a run, `CallRun` rows, and when the escalate act calls `commit_round`: the
  planning driver's.
- A pause's `plan-round-partial` commit and the `<ask>` / `<escalate>` parks: `host/run_exits.py`'s.
- `P0` and the ledger's creation: the fork's Setup acts.
"""

import asyncio
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, FlowGraph, NodeResult, RoundPassage

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact,
    flip_ledger_entry,
)
from devscene_flow_host.host.paths import render_path
from devscene_flow_host.host.planning_executor import clear_revision_findings
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import DONE_VALUE, PLANNING_ENTRIES, read_planning_marks

DONE_OUTCOME: Final = "done"
COMMIT_PLAN_ROUND: Final = "commit_plan_round"
FLIP_LEDGER: Final = "flip_ledger"
COMMIT_UI_TEST_PLAN: Final = "commit_ui_test_plan"
COMMIT_TASK_PLAN: Final = "commit_task_plan"
ENTRY_ARG: Final = "entry"
FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_PLAN_ROUND: DONE_OUTCOME,
        FLIP_LEDGER: DONE_OUTCOME,
        COMMIT_UI_TEST_PLAN: DONE_OUTCOME,
        COMMIT_TASK_PLAN: DONE_OUTCOME,
    }
)

UI_TEST_INDEX_PATH: Final = "ui_test_index"


async def commit_round(
    wrapper: Path, repo_root: Path, state_dir: str, branch: str, round_number: int
) -> None:
    await commit_artifact(wrapper, repo_root, "plan-round", round_number=round_number)
    await asyncio.to_thread(clear_revision_findings, repo_root, state_dir, branch)


class PlanningFunctions:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        commit_wrapper: Path,
    ) -> None:
        self._graph = graph
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._wrapper = commit_wrapper
        self.last_round: int | None = None

    def provides(self, function: str) -> bool:
        return function in FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in FUNCTIONS:
            raise LookupError(f"PlanningFunctions provides no function '{call.function}'")
        try:
            failure = await self._run(call)
        except (CommitPointError, RecordError) as error:
            return Failed("agent", str(error))
        if failure is not None:
            return Failed("agent", failure)
        return Completed(DONE_OUTCOME)

    async def _run(self, call: Call) -> str | None:
        if call.function == COMMIT_PLAN_ROUND:
            return await self._commit_plan_round(call)
        if call.function == FLIP_LEDGER:
            return await self._flip_ledger(call)
        if call.function == COMMIT_UI_TEST_PLAN:
            if await self._ui_test_plan_written():
                await commit_artifact(self._wrapper, self._repo_root, "ui-test-plan")
            return None
        await commit_artifact(self._wrapper, self._repo_root, "task-plan")
        return None

    async def _commit_plan_round(self, call: Call) -> str | None:
        rounds = [passage for passage in call.passed if isinstance(passage, RoundPassage)]
        if not rounds:
            return f"{COMMIT_PLAN_ROUND} at '{call.node}' carries no closed round"
        number = rounds[-1].number
        await commit_round(self._wrapper, self._repo_root, self._state_dir, self._branch, number)
        self.last_round = number
        return None

    async def _flip_ledger(self, call: Call) -> str | None:
        entry = call.args.get(ENTRY_ARG)
        if entry is None or entry not in PLANNING_ENTRIES:
            return f"{FLIP_LEDGER} at '{call.node}' names no planning entry"
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, entry
        )
        await commit_artifact(self._wrapper, self._repo_root, "ledger-flip", entry=entry)
        return None

    async def _ui_test_plan_written(self) -> bool:
        marks = await asyncio.to_thread(
            read_planning_marks, self._repo_root, self._state_dir, self._branch
        )
        if marks.p2 != DONE_VALUE:
            return False
        index = render_path(self._graph.paths[UI_TEST_INDEX_PATH], self._state_dir, self._branch)
        return (self._repo_root / index).exists()
