"""The `task_improvement_observations` graph's function nodes as one GraphScene `FunctionHost`,
`ObservationsFunctions`, with `OBSERVATIONS_FUNCTIONS`, the table of their step-mode outcomes. The
same table serves a user-review round's observations graph, whose function names are the same.

The rule: the step is best-effort, so observations that could not be written or committed are logged
and walked past, never parked; only a ledger entry nobody could tick parks, since an open entry
would repeat the step.
- `entry` is the ledger entry every commit flips and the tick ticks: `Do` by default, a task run's,
  and `R5o` for a round.
- `write_closing_observations` calls `Observations.release`, adds the derived entries, then takes
  over the session's notes. A second run adds nothing. It answers only
  `Completed(WRITTEN_OUTCOME)`. Any `Exception` is one `NOT_WRITTEN_LINE`, and what was added
  before it stays.
  - With no `review_round`, each of `closing_entries`' items and each note of the task run's file
    is added with `add_once`, then each of `unfixed_finding_entries`' items, so a session's own
    note of the same commit stands. Notes that cannot be read do not keep those items out.
  - With `review_round`, one `asyncio.to_thread` call takes `round_closing_label` and
    `round_closing_entries` for that round. Each entry is added under that label with
    `add_closing`, which adds nothing the label's block already has. Each note of that round's own
    file is added to the drive's section with `add_note`, which keeps it beside an earlier one
    with the same heading. A note headed `host/test_observations.py` → `ROUNDS_PROBLEM`, which a
    session on older instructions writes, is left out while the round has `ROUNDS_THRESHOLD` or
    more failed test rounds and the derived entry that counts them was made.
  - A note's hypothesis joins its evidence, and a category outside `CATEGORIES` is
    `UNKNOWN_CATEGORY`. The notes file is removed only after its last note was added; a removal
    that fails is one `NOTES_KEPT_LINE`.
- `commit_observations` answers only `Completed`. One `Observations.commit` carries the file, the
  `entry` tick and the push. A commit as asked, or the wrapper's nothing-to-commit, is
  `COMMITTED_OUTCOME`. A `CommitPointError`, a `RecordError`, an `OSError` or a
  `landed_wrong_reason` is `NOT_COMMITTED_LINE` and `NOT_COMMITTED_OUTCOME`, with no observation:
  the file that would hold it is what failed. The file then goes back to its bytes at `HEAD`
  through `Observations.put_back`, re-staged after a ref lock, because `refresh-branch.sh` refuses
  a dirty tracked file.
- `tick_observations` is `host/entry_ticks.py` → `tick_entry` over `entry`, an error
  `commit_failure`'s result, a ref lock left to GraphScene's attempt rules.
- After either commit, `host/entry_ticks.py` → `report_push` reports a push that did not land,
  which changes no outcome, and notes a held push on `latch`.
- Every quoted cause is flattened to one line. An unknown function raises `LookupError`.

Deliberately not covered:
- The walk, its signals, its exits, its park, and which round is active: the row runner's.
- Which observations the closing step derives: `host/closing_observations.py` for a task run,
  `host/round_closing_observations.py` for a round, which also derives the round's label.
- An observation added after the commit, a failed push's included: `Observations.finish` commits it.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.closing_observations import (
    ROUNDS_PROBLEM,
    ROUNDS_THRESHOLD,
    ClosingEntry,
    closing_entries,
    unfixed_finding_entries,
)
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
from devscene_flow_host.host.observations import CATEGORIES, Observations
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, commit_failure
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.round_closing_observations import (
    round_closing_entries,
    round_closing_label,
)
from devscene_flow_host.host.test_observations import ROUNDS_PROBLEM as TEST_ROUNDS_PROBLEM
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import OBSERVATIONS_ENTRY
from devscene_flow_host.records.session_notes import read_session_notes, session_notes_path
from devscene_flow_host.records.text import one_line
from devscene_flow_host.records.ui_test_rounds import failed_review_test_rounds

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
NOTES_KEPT_LINE: Final = "D: the session's notes were taken over but not removed: {cause}"
HYPOTHESIS_SUFFIX: Final = "; hypothesis: {text}"
UNKNOWN_CATEGORY: Final = "flow-efficiency"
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
        latch: HeldPushLatch,
        entry: str = OBSERVATIONS_ENTRY,
        review_round: int | None = None,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._entry = entry
        self._review_round = review_round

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
        raise LookupError(f"ObservationsFunctions provides no function '{call.function}'")

    async def _write(self) -> Completed:
        try:
            if self._review_round is None:
                await self._write_task_run()
            else:
                await self._write_round(self._review_round)
        except Exception as error:
            self._narrate(NOT_WRITTEN_LINE.format(cause=one_line(str(error))))
        return Completed(WRITTEN_OUTCOME)

    async def _write_task_run(self) -> None:
        self._observations.release()
        place = (self._repo_root, self._state_dir, self._branch, self._narrate)
        self._add_each_once(await asyncio.to_thread(closing_entries, *place))
        unfixed = await asyncio.to_thread(unfixed_finding_entries, *place)
        try:
            self._take_over_session_notes(self._observations.add_once)
        finally:
            self._add_each_once(unfixed)

    def _add_each_once(self, entries: Sequence[ClosingEntry]) -> None:
        for entry in entries:
            self._observations.add_once(entry.category, entry.problem, entry.evidence, entry.cost)

    def _take_over_session_notes(
        self, add: Callable[[str, str, str, str], bool], *, left_out: str | None = None
    ) -> None:
        """Adds each note but those headed `left_out`, then removes the notes file."""
        place = (self._repo_root, self._state_dir, self._branch, self._review_round)
        # No `await` between the read and the removal: a cancellation there would leave the notes
        # half taken over.
        for note in read_session_notes(*place):
            if note.problem == left_out:
                continue
            category = note.category if note.category in CATEGORIES else UNKNOWN_CATEGORY
            evidence = note.evidence
            if note.hypothesis is not None:
                evidence += HYPOTHESIS_SUFFIX.format(text=note.hypothesis)
            add(category, note.problem, evidence, note.cost)
        try:
            session_notes_path(*place).unlink(missing_ok=True)
        except OSError as error:
            self._narrate(NOTES_KEPT_LINE.format(cause=one_line(str(error))))

    async def _write_round(self, number: int) -> None:
        place = (self._repo_root, self._state_dir, self._branch, number)

        def derive() -> tuple[str, tuple[ClosingEntry, ...], bool]:
            label = round_closing_label(*place)
            entries = round_closing_entries(*place, self._narrate)
            # With the entry not derived, the session's note is the only record of the test rounds.
            tests_counted = (
                any(entry.problem == ROUNDS_PROBLEM for entry in entries)
                and failed_review_test_rounds(*place) >= ROUNDS_THRESHOLD
            )
            return label, entries, tests_counted

        self._observations.release()
        label, entries, tests_counted = await asyncio.to_thread(derive)
        for entry in entries:
            self._observations.add_closing(
                label, entry.category, entry.problem, entry.evidence, entry.cost
            )
        self._take_over_session_notes(
            self._observations.add_note, left_out=TEST_ROUNDS_PROBLEM if tests_counted else None
        )

    async def _commit(self) -> Completed:
        try:
            result = await self._observations.commit(flip=self._entry)
        except (CommitPointError, RecordError, OSError) as error:
            return await self._not_committed(
                str(error), left_staged=isinstance(error, CommitRefLockError)
            )
        wrong = landed_wrong_reason(result, flip=self._entry)
        if wrong is not None:
            outcome = await self._not_committed(wrong)
        else:
            log_landed(OBSERVATIONS_COMMITTED_LINE, self._entry, result, self._narrate)
            outcome = Completed(COMMITTED_OUTCOME)
        report_push(self._entry, result, self._narrate, self._observations, self._latch)
        return outcome

    async def _not_committed(self, cause: str, *, left_staged: bool = False) -> Completed:
        self._narrate(NOT_COMMITTED_LINE.format(cause=one_line(cause)))
        await self._observations.put_back(left_staged=left_staged)
        return Completed(NOT_COMMITTED_OUTCOME)
