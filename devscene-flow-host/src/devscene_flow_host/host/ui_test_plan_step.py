"""The `user_review_ui_test_plan` graph's function nodes as one GraphScene `FunctionHost` for one
round, `UiTestPlanFunctions`, with `UI_TEST_PLAN_FUNCTIONS`, the table of their step-mode outcomes.

The rule: a changed plan and the `RU` tick land in one commit, and an unchanged plan gets no
`ui-test-plan` commit with a tick, since the wrapper would make one for the ledger alone and the
Done summary reads it as an updated plan.
- `commit_ui_test_update` answers by the first that holds:
  1. `RU` is resolved in `HEAD`'s ledger: `COMMITTED_OUTCOME`, with no commit.
  2. The record of the started update (`host/open_ui_test_update.py`) is absent, of another round,
     undecodable or still `written` `null`, or its `written` is not what `plan_changes` gives now:
     `REDO_OUTCOME`, whose `detail` is one line naming the cause and no absolute path.
  3. The writer changed nothing: `NOTHING_OUTCOME`, with no commit.
  4. Otherwise one pushed `ui-test-plan --flip RU` commit, its result `commit_outcome`'s.
- `commit_ui_test_questions` is one pushed `ui-test-plan` commit without a flip; the wrapper's
  nothing-to-commit is `COMMITTED_OUTCOME`.
- `tick_ui_test_update` is `host/entry_ticks.py` → `tick_entry` over `RU`.
- `COMMITTED_OUTCOME` and `NOTHING_OUTCOME` clear the record, under `RefusalStore`'s lock. Every
  other result keeps it, so an answered park makes the same commit again.
- A `CommitPointError` or a `RecordError` is `commit_failure`'s result. An unknown function raises
  `LookupError`. After every commit `report_push` reports a push that did not land, which changes
  no outcome, and notes a held push on `latch`. The commit wrapper comes from the main checkout.

Deliberately not covered:
- How often a `redo` may repeat: the graph's `redo` counter's.
- An edit made while the wrapper runs: the commit takes the files as the wrapper finds them.
- An `OSError`: it propagates, as from every commit function.
"""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    commit_artifact,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.entry_ticks import log_landed, report_push, tick_entry
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.open_ui_test_update import (
    UiTestUpdateStore,
    open_ui_test_update_path,
    plan_changes,
)
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    commit_failure,
    commit_outcome,
)
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.ledger import (
    RESOLVED_VALUES,
    UI_TEST_PLAN_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.text import encodable_line

COMMIT_UI_TEST_UPDATE: Final = "commit_ui_test_update"
COMMIT_UI_TEST_QUESTIONS: Final = "commit_ui_test_questions"
TICK_UI_TEST_UPDATE: Final = "tick_ui_test_update"
UI_TEST_PLAN_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        COMMIT_UI_TEST_UPDATE: COMMITTED_OUTCOME,
        COMMIT_UI_TEST_QUESTIONS: COMMITTED_OUTCOME,
        TICK_UI_TEST_UPDATE: COMMITTED_OUTCOME,
    }
)
NOTHING_OUTCOME: Final = "nothing"
REDO_OUTCOME: Final = "redo"
UI_TEST_PLAN_ARTIFACT: Final = "ui-test-plan"
NARRATION_PHASE: Final = "QA"

UPDATED_LINE: Final = "{phase}: UI-test plan updated: {sha} {subject}"
NOTHING_LINE: Final = f"{NARRATION_PHASE}: the UI-test plan needed no update"

NO_RECORD_CAUSE: Final = "there is no record of what the writer left in round {round}"
UNREADABLE_CAUSE: Final = "the record of what the writer left cannot be read: {cause}"
UNFINISHED_CAUSE: Final = "the writer of round {round} never finished"
CHANGED_CAUSE: Final = "these plan files are not what the writer left: {paths}"


class UiTestPlanFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        review_round: int,
        narrate: Callable[[str], None],
        observations: Observations,
        latch: HeldPushLatch,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._review_round = review_round
        self._narrate = narrate
        self._observations = observations
        self._latch = latch
        self._updates = UiTestUpdateStore(repo_root, state_dir, branch)
        self._refusals = RefusalStore(repo_root, state_dir, branch)

    def provides(self, function: str) -> bool:
        return function in UI_TEST_PLAN_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in UI_TEST_PLAN_FUNCTIONS:
            raise LookupError(f"UiTestPlanFunctions provides no function '{call.function}'")
        try:
            if call.function == COMMIT_UI_TEST_UPDATE:
                result = await self._commit_update()
            elif call.function == COMMIT_UI_TEST_QUESTIONS:
                result = await self._commit_plan(flip=None)
            else:
                result = await self._tick()
        except (CommitPointError, RecordError) as error:
            return commit_failure(error)
        if result.outcome in (COMMITTED_OUTCOME, NOTHING_OUTCOME):
            await asyncio.to_thread(self._clear)
        return result

    async def _commit_update(self) -> Completed:
        settled = await asyncio.to_thread(self._settled)
        if settled is not None:
            if settled.outcome == NOTHING_OUTCOME:
                self._narrate(NOTHING_LINE)
            return settled
        return await self._commit_plan(flip=UI_TEST_PLAN_ENTRY)

    def _settled(self) -> Completed | None:
        """The answer that needs no commit, or `None` when the plan is to be committed."""
        entries = read_committed_ledger_entries(self._repo_root, self._state_dir, self._branch)
        marks = {entry.id: entry.mark for entry in entries}
        if marks.get(UI_TEST_PLAN_ENTRY) in RESOLVED_VALUES:
            return Completed(COMMITTED_OUTCOME)
        try:
            started = self._updates.read()
        except ValueError as error:
            # The message opens with the file's absolute path, and a park quotes this cause.
            path = open_ui_test_update_path(self._repo_root, self._state_dir, self._branch)
            return _redo(UNREADABLE_CAUSE.format(cause=str(error).removeprefix(f"{path}: ")))
        if started is None or started.round != self._review_round:
            return _redo(NO_RECORD_CAUSE.format(round=self._review_round))
        if started.written is None:
            return _redo(UNFINISHED_CAUSE.format(round=self._review_round))
        written = started.written
        found = plan_changes(self._repo_root, self._state_dir, self._branch)
        differing = [
            path
            for path in sorted(written.keys() | found.keys())
            if written.get(path) != found.get(path)
        ]
        if differing:
            return _redo(CHANGED_CAUSE.format(paths=", ".join(differing)))
        return None if found else Completed(NOTHING_OUTCOME)

    async def _commit_plan(self, *, flip: str | None) -> Completed:
        landed = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            UI_TEST_PLAN_ARTIFACT,
            flip=flip,
            push=True,
        )
        outcome = commit_outcome(landed_wrong_reason(landed, flip=flip))
        if flip is not None and outcome.outcome == COMMITTED_OUTCOME:
            log_landed(UPDATED_LINE, flip, landed, self._narrate, phase=NARRATION_PHASE)
        report_push(
            UI_TEST_PLAN_ENTRY,
            landed,
            self._narrate,
            self._observations,
            self._latch,
            phase=NARRATION_PHASE,
        )
        return outcome

    async def _tick(self) -> Completed:
        return await tick_entry(
            UI_TEST_PLAN_ENTRY,
            repo_root=self._repo_root,
            main_repo=self._main_repo,
            state_dir=self._state_dir,
            branch=self._branch,
            narrate=self._narrate,
            observations=self._observations,
            latch=self._latch,
            phase=NARRATION_PHASE,
        )

    def _clear(self) -> None:
        with self._refusals.lock():
            self._updates.clear()


def _redo(cause: str) -> Completed:
    return Completed(REDO_OUTCOME, encodable_line(cause))
