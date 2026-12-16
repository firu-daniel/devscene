"""The `task_improvement_observations` graph's function nodes as one GraphScene `FunctionHost`,
`ObservationsFunctions`, with `OBSERVATIONS_FUNCTIONS`, the table of their step-mode outcomes.

The rule: the step is best-effort, so observations that could not be written or committed are logged
and walked past, never parked; only a ledger entry nobody could tick parks, since an open entry
would repeat the step.
- `write_closing_observations` adds each of `closing_entries`' items with `add_once`, so a second
  run adds nothing, and answers only `Completed(WRITTEN_OUTCOME)`. Any `Exception` is one
  `NOT_WRITTEN_LINE`.
- `commit_observations` answers only `Completed`. One `Observations.commit` carries the file, the
  `OBSERVATIONS_ENTRY` tick and the push. A commit as asked, or the wrapper's nothing-to-commit, is
  `COMMITTED_OUTCOME`. A `CommitPointError`, a `RecordError`, an `OSError` or a
  `landed_wrong_reason` is `NOT_COMMITTED_LINE` and `NOT_COMMITTED_OUTCOME`, with no observation:
  the file that would hold it is what failed. The file then goes back to its bytes at `HEAD`
  through `Observations.put_back`, re-staged after a ref lock, before a later commit of the drive
  is built from the index.
- `tick_observations` is `host/entry_ticks.py` → `tick_entry` over `OBSERVATIONS_ENTRY`, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome.
- Every quoted cause is flattened to one line. An unknown function raises `LookupError`.

Deliberately not covered:
- The walk, its signals, its exits and its park: the row runner's.
- Which observations the closing step derives: `host/closing_observations.py`.
- An observation added after the commit, a failed push's included: `Observations.finish` commits it.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.closing_observations import closing_entries
from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    landed_wrong_reason,
)
from devscene_flow_host.host.entry_ticks import (
    NOT_COMMITTED_OUTCOME,
    log_landed,
    report_push,
    tick_entry,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_failure
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import OBSERVATIONS_ENTRY
from devscene_flow_host.records.text import one_line

WRITE_CLOSING_OBSERVATIONS: Final = "write_closing_observations"
COMMIT_OBSERVATIONS: Final = "commit_observations"
TICK_OBSERVATIONS: Final = "tick_observations"
WRITTEN_OUTCOME: Final = "written"
OBSERVATIONS_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        WRITE_CLOSING_OBSERVATIONS: WRITTEN_OUTCOME,
        COMMIT_OBSERVATIONS: COMMITTED_OUTCOME,
        TICK_OBSERVATIONS: COMMITTED_OUTCOME,
    }
)
NOT_WRITTEN_LINE: Final = "D: closing observations not written: {cause}"
NOT_COMMITTED_LINE: Final = "D: the improvement observations were not committed: {cause}"
OBSERVATIONS_COMMITTED_LINE: Final = "D: improvement observations committed: {sha} {subject}"


class ObservationsFunctions:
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
        return function in OBSERVATIONS_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function == WRITE_CLOSING_OBSERVATIONS:
            return await self._write()
        if call.function == COMMIT_OBSERVATIONS:
            return await self._commit()
        if call.function == TICK_OBSERVATIONS:
            try:
                return await tick_entry(
                    OBSERVATIONS_ENTRY,
                    repo_root=self._repo_root,
                    main_repo=self._main_repo,
                    state_dir=self._state_dir,
                    branch=self._branch,
                    narrate=self._narrate,
                    observations=self._observations,
                )
            except (CommitPointError, RecordError) as error:
                return commit_failure(error)
        raise LookupError(f"ObservationsFunctions provides no function '{call.function}'")

    async def _write(self) -> Completed:
        try:
            entries = await asyncio.to_thread(
                closing_entries, self._repo_root, self._state_dir, self._branch, self._narrate
            )
            for entry in entries:
                self._observations.add_once(
                    entry.category, entry.problem, entry.evidence, entry.cost
                )
        except Exception as error:
            self._narrate(NOT_WRITTEN_LINE.format(cause=one_line(str(error))))
        return Completed(WRITTEN_OUTCOME)

    async def _commit(self) -> Completed:
        try:
            result = await self._observations.commit(flip=OBSERVATIONS_ENTRY)
        except (CommitPointError, RecordError, OSError) as error:
            return await self._not_committed(
                str(error), left_staged=isinstance(error, CommitRefLockError)
            )
        wrong = landed_wrong_reason(result, flip=OBSERVATIONS_ENTRY)
        if wrong is not None:
            outcome = await self._not_committed(wrong)
        else:
            log_landed(OBSERVATIONS_COMMITTED_LINE, OBSERVATIONS_ENTRY, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME)
        report_push(OBSERVATIONS_ENTRY, result, self._narrate, self._observations)
        return outcome

    async def _not_committed(self, cause: str, *, left_staged: bool = False) -> Completed:
        self._narrate(NOT_COMMITTED_LINE.format(cause=one_line(cause)))
        await self._observations.put_back(left_staged=left_staged)
        return Completed(NOT_COMMITTED_OUTCOME)
