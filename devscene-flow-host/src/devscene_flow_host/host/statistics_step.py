"""The `task_branch_statistics` graph's function nodes as one GraphScene `FunctionHost`,
`StatisticsFunctions`, with `STATISTICS_FUNCTIONS`, the table of their step-mode outcomes; and
`StatisticsExecutor`, a `graphscene.Executor` over an inner one that logs why the writer produced
nothing.

The rule: the step is best-effort, so a writer that fails and a commit that is refused are logged
and walked past, never parked; only a ledger entry nobody could tick parks, since an open entry
would repeat the step.
- `StatisticsExecutor.run` narrates the node's `heartbeat` with `{iteration}` from
  `dispatch.counters` (0 when absent), then returns the inner result unchanged. Before returning, it
  logs the cause at once, so a drive stopped right after still has it in the log:
  - `not_written` is `NOT_WRITTEN_LINE` over the return document's `cause`, `not reported` when the
    document carries none, plus one `silent-failure` observation;
  - a `Failed` other than `undelivered` is `WRITER_FAILED_LINE`, once per attempt, and no
    observation, which `NodeSessions` records.
  A node that is not a `DispatchNode` is a `ValueError`.
- `commit_statistics` answers only `Completed`. With no `statistics_path` file it is
  `Completed(NOT_COMMITTED_OUTCOME)` before any effect. Otherwise one `statistics` commit carries
  the file, the `STATISTICS_ENTRY` tick and the push. A `CommitRefLockError` alone is retried, up to
  `MAX_ATTEMPTS` attempts with `backoff_seconds()` between them, as `host/graph_change.py` →
  `_record` does. A commit as asked, or the wrapper's nothing-to-commit, is `COMMITTED_OUTCOME`; a
  last ref lock, another `CommitPointError`, a `RecordError` or a `landed_wrong_reason` is
  `NOT_COMMITTED_OUTCOME` with one `silent-failure` observation.
- `tick_statistics` flips `STATISTICS_ENTRY` with `flip_ledger_entry` and always makes the pushed
  `ledger-flip` commit, so an entry already `[x]` but uncommitted still lands. Its result is
  `commit_outcome`'s or `commit_failure`'s, a ref lock left to GraphScene's attempt rules.
- After either commit, a `pushed:` value that is present and not `yes` is `PUSH_LINE` and changes no
  outcome; `failed` adds one `silent-failure` observation.
- Every quoted cause is flattened to one line. The commit wrapper comes from the main checkout. An
  unknown function raises `LookupError`.

Deliberately not covered:
- The walk, its signals, its exits and its park: the row runner's.
- The writer's prompt: `host/agent_prompts.py` → `CorePromptBuilder`'s.
- An `OSError` launching the wrapper: it propagates, as from every commit function.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import (
    Call,
    Completed,
    Dispatch,
    DispatchNode,
    Executor,
    Failed,
    FlowGraph,
    NodeResult,
)

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    commit_wrapper_path,
    flip_ledger_entry,
    landed_wrong_reason,
)
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    commit_failure,
    commit_outcome,
)
from devscene_flow_host.host.run_control import MAX_ATTEMPTS, backoff_seconds
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import STATISTICS_ENTRY

COMMIT_STATISTICS: Final = "commit_statistics"
TICK_STATISTICS: Final = "tick_statistics"
STATISTICS_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {COMMIT_STATISTICS: COMMITTED_OUTCOME, TICK_STATISTICS: COMMITTED_OUTCOME}
)
NOT_WRITTEN_OUTCOME: Final = "not_written"
NOT_COMMITTED_OUTCOME: Final = "not_committed"
CAUSE_FIELD: Final = "cause"
STATISTICS_DIRECTORY: Final = "branch_statistics"
STATISTICS_FILENAME: Final = "statistics.md"
STATISTICS_ARTIFACT: Final = "statistics"
NOT_WRITTEN_LINE: Final = "D: no branch statistics: {cause}"
WRITER_FAILED_LINE: Final = "D: the statistics writer failed: {reason}"
NOT_COMMITTED_LINE: Final = "D: the branch statistics were not committed: {cause}"
NO_FILE_CAUSE: Final = "the writer returned written and wrote no {path}"
STATISTICS_COMMITTED_LINE: Final = "D: branch statistics committed: {sha} {subject}"
TICKED_LINE: Final = "D: ledger entry {entry} ticked: {sha} {subject}"
PUSH_LINE: Final = "D: the push did not land: {value}"
_LEDGER_FLIP_ARTIFACT: Final = "ledger-flip"
_PUSH_LANDED: Final = "yes"
_PUSH_FAILED: Final = "failed"
_NOT_REPORTED: Final = "not reported"


def statistics_path(state_dir: str, branch: str) -> str:
    return f"{state_dir}/{STATISTICS_DIRECTORY}/{branch}/{STATISTICS_FILENAME}"


def _one_line(text: str) -> str:
    return " ".join(text.splitlines())


class StatisticsExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        graph: FlowGraph,
        documents: Callable[[str], Mapping[str, object] | None],
        narrate: Callable[[str], None],
        observations: Observations,
    ) -> None:
        self._inner = inner
        self._graph = graph
        self._documents = documents
        self._narrate = narrate
        self._observations = observations

    async def run(self, dispatch: Dispatch) -> NodeResult:
        node = self._graph.nodes.get(dispatch.node)
        if not isinstance(node, DispatchNode):
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        self._narrate(node.heartbeat.replace("{iteration}", str(iteration)))
        result = await self._inner.run(dispatch)
        if isinstance(result, Failed):
            if result.failure != "undelivered":
                self._narrate(WRITER_FAILED_LINE.format(reason=_one_line(result.reason)))
        elif result.outcome == NOT_WRITTEN_OUTCOME:
            self._not_written(dispatch.node)
        return result

    def _not_written(self, node: str) -> None:
        reported = (self._documents(node) or {}).get(CAUSE_FIELD)
        cause = _one_line(reported) if isinstance(reported, str) else _NOT_REPORTED
        self._narrate(NOT_WRITTEN_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            "The statistics writer wrote no branch statistics",
            cause,
            "the run closes without branch statistics",
        )


class StatisticsFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        narrate: Callable[[str], None],
        observations: Observations,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._narrate = narrate
        self._observations = observations

    def provides(self, function: str) -> bool:
        return function in STATISTICS_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == COMMIT_STATISTICS:
            return await self._commit()
        if call.function == TICK_STATISTICS:
            try:
                return await self._tick()
            except (CommitPointError, RecordError) as error:
                return commit_failure(error)
        raise LookupError(f"StatisticsFunctions provides no function '{call.function}'")

    async def _commit(self) -> Completed:
        path = statistics_path(self._state_dir, self._branch)
        if not (self._repo_root / path).is_file():
            self._narrate(NOT_COMMITTED_LINE.format(cause=NO_FILE_CAUSE.format(path=path)))
            return Completed(NOT_COMMITTED_OUTCOME)
        try:
            result = await self._commit_file()
        except (CommitPointError, RecordError) as error:
            return self._not_committed(str(error))
        wrong = landed_wrong_reason(result, flip=STATISTICS_ENTRY)
        if wrong is not None:
            outcome = self._not_committed(wrong)
        else:
            self._landed(STATISTICS_COMMITTED_LINE, result)
            outcome = Completed(COMMITTED_OUTCOME)
        self._report_push(result)
        return outcome

    async def _commit_file(self) -> CommitResult:
        wrapper = commit_wrapper_path(self._main_repo)
        attempt = 1
        while True:
            try:
                return await commit_artifact(
                    wrapper,
                    self._repo_root,
                    STATISTICS_ARTIFACT,
                    flip=STATISTICS_ENTRY,
                    push=True,
                )
            except CommitRefLockError:
                if attempt >= MAX_ATTEMPTS:
                    raise
                attempt += 1
                await asyncio.sleep(backoff_seconds())

    def _not_committed(self, cause: str) -> Completed:
        cause = _one_line(cause)
        self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            "The branch statistics were written but not committed",
            cause,
            "the branch statistics are missing from the branch",
        )
        return Completed(NOT_COMMITTED_OUTCOME)

    async def _tick(self) -> NodeResult:
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, STATISTICS_ENTRY
        )
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_FLIP_ARTIFACT,
            entry=STATISTICS_ENTRY,
            push=True,
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            self._landed(TICKED_LINE, result)
        self._report_push(result)
        return outcome

    def _landed(self, template: str, result: CommitResult) -> None:
        line = template.format(
            entry=STATISTICS_ENTRY,
            sha=result.commit_sha or _NOT_REPORTED,
            subject=result.subject or "",
        )
        self._narrate(line.rstrip())

    def _report_push(self, result: CommitResult) -> None:
        value = result.pushed
        if value is None or value == _PUSH_LANDED:
            return
        self._narrate(PUSH_LINE.format(value=value))
        if value == _PUSH_FAILED:
            self._observations.add(
                "silent-failure",
                "A branch-statistics commit could not be pushed",
                f"pushed: {value}",
                "the landed commit stays unpushed until the next push",
            )
