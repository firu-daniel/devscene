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
- `StatisticsFunctions` takes, none defaulted, `entry`, the ledger entry it ticks, `artifact`, the
  commit's artifact kind, and `require_change`. The log lines and observation texts are the same
  for every `entry` and `artifact`.
- `commit_statistics` answers only `Completed`. With no `statistics_path` file it is
  `Completed(NOT_COMMITTED_OUTCOME)` with one `silent-failure` observation, and the wrapper is not
  called. With `require_change` true and `entry` open, or with no line, in the ledger `HEAD` holds,
  a file whose bytes are `HEAD`'s is the same outcome over `UNCHANGED_CAUSE`, before any effect;
  with `entry` resolved in `HEAD` the wrapper is called, so a commit that already landed answers
  nothing-to-commit. Otherwise one `artifact` commit carries the file, the `entry` tick and the
  push, a ref lock retried by
  `host/commit_points.py` → `commit_artifact_retrying`. A commit as asked, or the wrapper's
  nothing-to-commit, is `COMMITTED_OUTCOME`; a last ref lock, another `CommitPointError`, a
  `RecordError` or a `landed_wrong_reason` is `NOT_COMMITTED_OUTCOME` with one `silent-failure`
  observation.
- `tick_statistics` is `host/entry_ticks.py` → `tick_entry` over `entry`, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome, and notes a held push on `latch`.
- Every quoted cause is flattened to one line. The commit wrapper comes from the main checkout. An
  unknown function raises `LookupError`.

Deliberately not covered:
- The walk, its signals, its exits and its park: the row runner's.
- The writer's prompt: `host/agent_prompts.py` → `CorePromptBuilder`'s.
- An `OSError` launching the wrapper: it propagates, as from every commit function.
"""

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
    CommitResult,
    commit_artifact_retrying,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER
from devscene_flow_host.host.entry_ticks import (
    NOT_COMMITTED_OUTCOME,
    log_landed,
    report_push,
    tick_entry,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_failure
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.records.branch_artifacts import (
    STATISTICS_DIRECTORY as STATISTICS_DIRECTORY,
)
from devscene_flow_host.records.branch_artifacts import (
    STATISTICS_FILENAME as STATISTICS_FILENAME,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.ledger import RESOLVED_VALUES, read_committed_ledger_entries
from devscene_flow_host.records.statistics_failures import (
    NO_FILE_PROBLEM,
    NO_STATISTICS_PROBLEM,
    NO_UPDATE_PROBLEM,
    NOT_COMMITTED_PROBLEM,
)
from devscene_flow_host.records.text import one_line

COMMIT_STATISTICS: Final = "commit_statistics"
TICK_STATISTICS: Final = "tick_statistics"
STATISTICS_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {COMMIT_STATISTICS: COMMITTED_OUTCOME, TICK_STATISTICS: COMMITTED_OUTCOME}
)
NOT_WRITTEN_OUTCOME: Final = "not_written"
CAUSE_FIELD: Final = "cause"
STATISTICS_ARTIFACT: Final = "statistics"
STATISTICS_UPDATE_ARTIFACT: Final = "statistics-update"
NOT_WRITTEN_LINE: Final = "D: no branch statistics: {cause}"
WRITER_FAILED_LINE: Final = "D: the statistics writer failed: {reason}"
NOT_COMMITTED_LINE: Final = "D: the branch statistics were not committed: {cause}"
NO_FILE_CAUSE: Final = "the writer returned written and wrote no {path}"
UNCHANGED_CAUSE: Final = "the writer returned written and left {path} as HEAD holds it"
STATISTICS_COMMITTED_LINE: Final = "D: branch statistics committed: {sha} {subject}"
_NOT_REPORTED: Final = "not reported"


def statistics_path(state_dir: str, branch: str) -> str:
    return f"{state_dir}/{STATISTICS_DIRECTORY}/{branch}/{STATISTICS_FILENAME}"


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
                self._narrate(WRITER_FAILED_LINE.format(reason=one_line(result.reason)))
        elif result.outcome == NOT_WRITTEN_OUTCOME:
            self._not_written(dispatch.node)
        return result

    def _not_written(self, node: str) -> None:
        reported = (self._documents(node) or {}).get(CAUSE_FIELD)
        cause = one_line(reported) if isinstance(reported, str) else _NOT_REPORTED
        self._narrate(NOT_WRITTEN_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            NO_STATISTICS_PROBLEM,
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
        latch: HeldPushLatch,
        entry: str,
        artifact: str,
        require_change: bool,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._entry = entry
        self._artifact = artifact
        self._require_change = require_change

    def provides(self, function: str) -> bool:
        return function in STATISTICS_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == COMMIT_STATISTICS:
            return await self._commit()
        if call.function == TICK_STATISTICS:
            try:
                return await tick_entry(
                    self._entry,
                    repo_root=self._repo_root,
                    main_repo=self._main_repo,
                    state_dir=self._state_dir,
                    branch=self._branch,
                    narrate=self._narrate,
                    observations=self._observations,
                    latch=self._latch,
                )
            except (CommitPointError, RecordError) as error:
                return commit_failure(error)
        raise LookupError(f"StatisticsFunctions provides no function '{call.function}'")

    async def _commit(self) -> Completed:
        path = statistics_path(self._state_dir, self._branch)
        if not (self._repo_root / path).is_file():
            cause = NO_FILE_CAUSE.format(path=path)
            self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
            self._observations.add(
                "silent-failure",
                NO_FILE_PROBLEM,
                cause,
                "the run closes without branch statistics",
            )
            return Completed(NOT_COMMITTED_OUTCOME)
        try:
            unchanged = self._require_change and self._unchanged(path)
        except RecordError as error:
            return self._not_committed(str(error))
        if unchanged:
            cause = UNCHANGED_CAUSE.format(path=path)
            self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
            self._observations.add(
                "silent-failure",
                NO_UPDATE_PROBLEM,
                cause,
                "the branch statistics stay as HEAD holds them",
            )
            return Completed(NOT_COMMITTED_OUTCOME)
        try:
            result = await self._commit_file()
        except (CommitPointError, RecordError) as error:
            return self._not_committed(str(error))
        wrong = landed_wrong_reason(result, flip=self._entry)
        if wrong is not None:
            outcome = self._not_committed(wrong)
        else:
            log_landed(STATISTICS_COMMITTED_LINE, self._entry, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME)
        report_push(self._entry, result, self._narrate, self._observations, self._latch)
        return outcome

    def _unchanged(self, path: str) -> bool:
        """Whether `entry` is unresolved in `HEAD`'s ledger and the file's bytes are `HEAD`'s."""
        entries = read_committed_ledger_entries(self._repo_root, self._state_dir, self._branch)
        if any(e.id == self._entry and e.mark in RESOLVED_VALUES for e in entries):
            return False
        committed = committed_text(self._repo_root, path)
        return committed is not None and (self._repo_root / path).read_bytes() == committed.encode(
            "utf-8"
        )

    async def _commit_file(self) -> CommitResult:
        return await commit_artifact_retrying(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            self._artifact,
            flip=self._entry,
            push=True,
        )

    def _not_committed(self, cause: str) -> Completed:
        cause = one_line(cause)
        self._narrate(NOT_COMMITTED_LINE.format(cause=cause))
        self._observations.add(
            "silent-failure",
            NOT_COMMITTED_PROBLEM,
            cause,
            "the branch statistics are missing from the branch",
        )
        return Completed(NOT_COMMITTED_OUTCOME)
