"""`FixPlanExecutor`, the `graphscene.Executor` over the Run gates row's inner one that narrates
each G.2 dispatch, clears an untracked draft before `write`, and reads the writer's and the
architecture gate's returns into the graph's outcomes.

The rule:
- Every dispatch derives the round anew: `j` is `resolve_gate_round` under `TASK_GATE_KEY`, and
  `<index>` round `j`'s `test_fix_plan_path`. Each return is read through `documents(<node>)`.
- `WRITER_AGENT` at `WRITE_NODE`, `ANSWER_NODE` or `REVISE_NODE` narrates
  `[G · test-fix-plan · iter <i>] → test-fix-plan-writer`, and `GATE_AGENT` at `GATE_NODE`
  `[G · test-fix-plan · arch · iter <i>] → architecture-reviewer`, `<i>` the `iteration` counter,
  before delegating. Any other node, or a node dispatched to another agent, is a `ValueError`.
- Before a `WRITE_NODE` dispatch alone, `host/stale_review.py` → `clear_untracked` removes
  `<index>` and `test_fix_findings_dir` of round `j` where git does not track them, as row `G`
  with label `the test fix plan`. `answer` and `revise` keep the committed index.
- A writer's `Completed("returned")`: no non-blank string `fix_plan_file` is
  `Failed("infra", "returned carries no fix_plan_file")`; one that, made repo-relative under
  `repo_root`, is not `<index>` is
  `Failed("agent", "test-fix-plan-writer returned names <path>, not <index>")`; `<index>` not a
  file is `Failed("agent", "test-fix-plan-writer returned named <index> but wrote no file")`; no
  integer `fixable` is `Failed("infra", "returned carries no fixable")`; `fixable` `0` is
  `Completed("unfixable")` carrying the return's `detail`; otherwise it passes unchanged.
- The gate's `Completed("FAIL")` with no non-blank string `findings_file` is
  `Failed("infra", "FAIL carries no findings_file")`; otherwise that path, made repo-relative, is
  recorded into `FixPlanMemory` and the result passes unchanged.
- Every other `Completed` — `questions`, `blocker`, `PASS` — and every `Failed` pass unchanged.
  A `RecordError` from the round's git read propagates.

Deliberately not covered:
- Routing: the graph routes the outcomes.
- The parks for `questions`, `blocker`, `error`, `cap` and `unfixable`: `host/gate_parks.py`.
- The prompts: `host/fix_plan_prompts.py` → `FixPlanPromptBuilder`.
- `<test_fix_review_folder>`: never cleared, so its next free index continues past earlier
  reviews.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Final

from graphscene import Completed, Dispatch, Executor, Failed, NodeResult

from devscene_flow_host.host.entry_loop import ITERATION_COUNTER
from devscene_flow_host.host.fix_plan_prompts import (
    ANSWER_NODE,
    GATE_AGENT,
    GATE_NODE,
    REVISE_NODE,
    WRITE_NODE,
    WRITER_AGENT,
    FixPlanMemory,
)
from devscene_flow_host.host.gate_rounds import TASK_GATE_KEY, resolve_gate_round
from devscene_flow_host.host.stale_review import clear_untracked
from devscene_flow_host.records.test_fix_plans import test_fix_findings_dir, test_fix_plan_path

RETURNED_OUTCOME: Final = "returned"
UNFIXABLE_OUTCOME: Final = "unfixable"
FAIL_OUTCOME: Final = "FAIL"
FIX_PLAN_FILE_FIELD: Final = "fix_plan_file"
FIXABLE_FIELD: Final = "fixable"
FINDINGS_FILE_FIELD: Final = "findings_file"
CLEAR_ROW: Final = "G"
CLEAR_LABEL: Final = "the test fix plan"
WRITER_HEARTBEAT: Final = "[G · test-fix-plan · iter {iteration}] → {agent}"
GATE_HEARTBEAT: Final = "[G · test-fix-plan · arch · iter {iteration}] → {agent}"


class FixPlanExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        memory: FixPlanMemory,
        documents: Callable[[str], Mapping[str, object] | None],
        narrate: Callable[[str], None],
    ) -> None:
        self._inner = inner
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._memory = memory
        self._documents = documents
        self._narrate = narrate

    async def run(self, dispatch: Dispatch) -> NodeResult:
        node, agent = dispatch.node, dispatch.agent
        writer = node in (WRITE_NODE, ANSWER_NODE, REVISE_NODE) and agent == WRITER_AGENT
        gate = node == GATE_NODE and agent == GATE_AGENT
        if not writer and not gate:
            raise ValueError(f"FixPlanExecutor runs no dispatch of '{agent}' at '{node}'")
        root, state_dir, branch = self._repo_root, self._state_dir, self._branch
        gate_round = await asyncio.to_thread(
            resolve_gate_round, root, state_dir, branch, TASK_GATE_KEY
        )
        j = gate_round.number
        index = test_fix_plan_path(state_dir, branch, TASK_GATE_KEY, j)
        if node == WRITE_NODE:
            await asyncio.to_thread(
                clear_untracked,
                root,
                index,
                test_fix_findings_dir(state_dir, branch, TASK_GATE_KEY, j),
                row=CLEAR_ROW,
                label=CLEAR_LABEL,
                narrate=self._narrate,
            )
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        heartbeat = WRITER_HEARTBEAT if writer else GATE_HEARTBEAT
        self._narrate(heartbeat.format(iteration=iteration, agent=agent))
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed):
            return result
        if writer and result.outcome == RETURNED_OUTCOME:
            return self._returned(node, index, result)
        if gate and result.outcome == FAIL_OUTCOME:
            document: Mapping[str, object] = self._documents(node) or {}
            findings = document.get(FINDINGS_FILE_FIELD)
            if not isinstance(findings, str) or not findings.strip():
                return Failed("infra", f"{FAIL_OUTCOME} carries no {FINDINGS_FILE_FIELD}")
            self._memory.record(self._repo_relative(findings))
        return result

    def _returned(self, node: str, index: str, result: Completed) -> NodeResult:
        document: Mapping[str, object] = self._documents(node) or {}
        named = document.get(FIX_PLAN_FILE_FIELD)
        if not isinstance(named, str) or not named.strip():
            return Failed("infra", f"{RETURNED_OUTCOME} carries no {FIX_PLAN_FILE_FIELD}")
        path = self._repo_relative(named)
        if path != index:
            return Failed("agent", f"{WRITER_AGENT} {RETURNED_OUTCOME} names {path}, not {index}")
        if not (self._repo_root / index).is_file():
            return Failed(
                "agent", f"{WRITER_AGENT} {RETURNED_OUTCOME} named {index} but wrote no file"
            )
        fixable = document.get(FIXABLE_FIELD)
        if not isinstance(fixable, int) or isinstance(fixable, bool):
            return Failed("infra", f"{RETURNED_OUTCOME} carries no {FIXABLE_FIELD}")
        if fixable == 0:
            return Completed(UNFIXABLE_OUTCOME, result.detail)
        return result

    def _repo_relative(self, detail: str) -> str:
        path = Path(detail)
        if path.is_absolute() and path.is_relative_to(self._repo_root):
            return path.relative_to(self._repo_root).as_posix()
        return detail
