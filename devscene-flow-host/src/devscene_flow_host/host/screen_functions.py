"""The setup graph's seven prompt-injection screen functions as one engine-parameterised GraphScene
`FunctionHost`, `ScreenFunctions`, with `SCREEN_FUNCTIONS`, the table of their step-mode outcomes,
and `ScreenState`, what one drive carries between them.

The rule: each function runs one effect, checks before it acts, and is safe to run again.
- An engine with no `SCREEN_ENTRIES` row (`docs`) has no ledger for `plan` to read a pass back
  from, so `plan` lists a passed file as `screen` on every call. `state.passed` holds the
  `(path, sha)` pairs passed in this drive instead; it stays empty for every other engine.
- `screen_plan` runs `run_plan` and ignores each `screen` line whose pair is in `state.passed`. It
  answers `Completed(<summary>)`, or `clear` for a `screen` summary with no line left; it sets
  `state.target` to the first line left's `(path, sha)` when it answers `screen`, else `None`, and
  clears `state.safe`.
- `screen_park` answers `Completed("parked")` and writes nothing when `read_open_questions` returns
  any question: the watcher launches no drive while one is open, so an open one is this launch's.
  Otherwise it runs `run_plan`, and a summary other than `unsafe` answers `clear`; otherwise it runs
  `run_park`: any `parked` path answers `Completed("parked", <the last one>)`, else `discarded`.
- `screen_verdict` answers `absent` with no `state.target` or no file at
  `repo_root / verdict_file_path(...)`; otherwise it runs `run_verdict` for the target's path.
  `safe` sets `state.safe` and clears `state.target`; `parked` carries the question; `discarded`
  is `discarded`.
- `record_screened` answers `absent` with no `state.safe`; otherwise it calls
  `append_screened_line`, whose check-before-write makes a re-run a no-op, answers `recorded`
  whichever it returns, and clears `state.safe`. It commits nothing; an engine with no
  `SCREEN_ENTRIES` row writes no file, adds the pair to `state.passed` and answers `recorded`.
- `commit_screened` reads no `ScreenState`, so a drive resumed with a fresh one still commits what
  is on disk: a `ledger-flip --entry <the engine's SCREEN_ENTRIES id>` commit without `--push`. An
  engine with no row answers `committed` and calls nothing.
- `commit_rescreened` runs `run_plan`, and an `unsafe` summary or a `screen` line whose pair is not
  in `state.passed` answers `changed`; otherwise `modified_tracked_paths` over the paths of the
  `safe` lines and the passed `screen` lines, none answering `clean`; otherwise one
  `rescreened-input` commit with a `--path` per modified path and `--push`, whose held push
  `note_held_push` notes on `latch`, changing no answer.
- `mark_screened` reads no `ScreenState`, so a drive resumed with a fresh one still marks: it calls
  `mark_screened_entry`, whose check-before-write makes a re-run a no-op, and answers `marked`
  whichever it returns. It commits nothing; an engine with no `SCREEN_ENTRIES` row writes nothing.
- A commit answers `landed_wrong` with a non-`None` `landed_wrong_reason`, else `committed`, an
  exit-3 nothing-to-commit included.
- Failures: `CommitRefLockError` (wrapper exit 4) is `Failed("infra", <message>)`, left to
  GraphScene's attempt rules, and is caught first; any other `CommitPointError`, a
  `ScreenCallError` or a `RecordError` is `Failed("agent", <message>)`, which the graph routes to
  `<ask>` resuming at the node. Any other exception propagates; an unknown function raises
  `LookupError`.
- The screen script and the commit wrapper come from the main checkout, never the run copy.

Deliberately not covered:
- `pis_park_write`'s own ordering on a crash between its re-ask write and its answer removal.
- A pass kept across drives for an engine with no `SCREEN_ENTRIES` row: `state.passed` lives for
  one drive, so each launch screens the file again.
- A process crash between `record_screened` and `commit_screened`: the next launch restarts at the
  graph's start, `screen_plan` then reports `clear`, and the line stays uncommitted until the next
  `ledger-flip` commit carries the ledger file.
- Entering the drive, dispatching the reviewer and acting on a `parked` exit: `host/setup_run.py`'s.
"""

import asyncio
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    commit_wrapper_path,
    landed_wrong_reason,
)
from devscene_flow_host.host.entry_ticks import note_held_push
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.screen_calls import (
    ScreenCallError,
    ScreenPlan,
    run_park,
    run_plan,
    run_verdict,
    screen_script_path,
    verdict_file_path,
)
from devscene_flow_host.host.screen_record import (
    SCREEN_ENTRIES,
    append_screened_line,
    mark_screened_entry,
)
from devscene_flow_host.records.clarifications import read_open_questions
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.worktree_status import modified_tracked_paths

SCREEN_PLAN: Final = "screen_plan"
SCREEN_PARK: Final = "screen_park"
SCREEN_VERDICT: Final = "screen_verdict"
RECORD_SCREENED: Final = "record_screened"
COMMIT_SCREENED: Final = "commit_screened"
COMMIT_RESCREENED: Final = "commit_rescreened"
MARK_SCREENED: Final = "mark_screened"
CLEAR_OUTCOME: Final = "clear"
UNSAFE_SUMMARY: Final = "unsafe"
PARKED_OUTCOME: Final = "parked"
DISCARDED_OUTCOME: Final = "discarded"
SAFE_OUTCOME: Final = "safe"
ABSENT_OUTCOME: Final = "absent"
RECORDED_OUTCOME: Final = "recorded"
CLEAN_OUTCOME: Final = "clean"
CHANGED_OUTCOME: Final = "changed"
MARKED_OUTCOME: Final = "marked"
SCREEN_FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        SCREEN_PLAN: CLEAR_OUTCOME,
        SCREEN_PARK: PARKED_OUTCOME,
        SCREEN_VERDICT: SAFE_OUTCOME,
        RECORD_SCREENED: RECORDED_OUTCOME,
        COMMIT_SCREENED: COMMITTED_OUTCOME,
        COMMIT_RESCREENED: CLEAN_OUTCOME,
        MARK_SCREENED: MARKED_OUTCOME,
    }
)
_LEDGER_FLIP: Final = "ledger-flip"
_RESCREENED_INPUT: Final = "rescreened-input"


@dataclass(frozen=True)
class ScreenTarget:
    path: str
    sha: str


class ScreenState:
    def __init__(self) -> None:
        self.target: ScreenTarget | None = None
        self.safe: ScreenTarget | None = None
        self.passed: set[ScreenTarget] = set()


class ScreenFunctions:
    def __init__(
        self,
        *,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        engine: str,
        state: ScreenState,
        latch: HeldPushLatch,
    ) -> None:
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._engine = engine
        self._state = state
        self._latch = latch

    def provides(self, function: str) -> bool:
        return function in SCREEN_FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in SCREEN_FUNCTIONS:
            raise LookupError(f"ScreenFunctions provides no function '{call.function}'")
        try:
            return await self._run(call.function)
        except CommitRefLockError as error:
            return Failed("infra", str(error))
        except (CommitPointError, ScreenCallError, RecordError) as error:
            return Failed("agent", str(error))

    async def _run(self, function: str) -> NodeResult:
        if function == SCREEN_PLAN:
            return await self._screen_plan()
        if function == SCREEN_PARK:
            return await self._screen_park()
        if function == SCREEN_VERDICT:
            return await self._screen_verdict()
        if function == RECORD_SCREENED:
            return await self._record_screened()
        if function == COMMIT_SCREENED:
            return await self._commit_screened()
        if function == MARK_SCREENED:
            return await self._mark_screened()
        return await self._commit_rescreened()

    def _script(self) -> Path:
        return screen_script_path(self._main_repo)

    async def _screen_plan(self) -> NodeResult:
        plan = await run_plan(self._script(), self._repo_root, self._branch, self._engine)
        self._state.target = None
        self._state.safe = None
        if plan.summary == UNSAFE_SUMMARY:
            return Completed(plan.summary)
        left = self._left_to_screen(plan)
        if not left:
            return Completed(CLEAR_OUTCOME)
        self._state.target = left[0]
        return Completed(plan.summary)

    def _left_to_screen(self, plan: ScreenPlan) -> list[ScreenTarget]:
        listed = [ScreenTarget(line.path, line.sha) for line in plan.lines if line.kind == "screen"]
        return [target for target in listed if target not in self._state.passed]

    async def _screen_park(self) -> NodeResult:
        open_questions = await asyncio.to_thread(
            read_open_questions, self._repo_root, self._state_dir, self._branch
        )
        if open_questions:
            return Completed(PARKED_OUTCOME)
        script = self._script()
        plan = await run_plan(script, self._repo_root, self._branch, self._engine)
        if plan.summary != UNSAFE_SUMMARY:
            return Completed(CLEAR_OUTCOME)
        parked = await run_park(script, self._repo_root, self._branch, self._engine)
        if parked.parked:
            return Completed(PARKED_OUTCOME, parked.parked[-1])
        return Completed(DISCARDED_OUTCOME)

    async def _screen_verdict(self) -> NodeResult:
        target = self._state.target
        verdict_file = verdict_file_path(self._state_dir, self._branch)
        if target is None or not (self._repo_root / verdict_file).is_file():
            return Completed(ABSENT_OUTCOME)
        verdict = await run_verdict(
            self._script(),
            self._repo_root,
            self._branch,
            self._engine,
            path=target.path,
            verdict_file=verdict_file,
        )
        if verdict.kind == "parked":
            return Completed(PARKED_OUTCOME, verdict.question)
        if verdict.kind == "discarded":
            return Completed(DISCARDED_OUTCOME)
        if verdict.sha is None:
            raise ScreenCallError(f"a SAFE verdict for '{target.path}' carried no sha")
        self._state.safe = ScreenTarget(target.path, verdict.sha)
        self._state.target = None
        return Completed(SAFE_OUTCOME)

    async def _record_screened(self) -> NodeResult:
        safe = self._state.safe
        if safe is None:
            return Completed(ABSENT_OUTCOME)
        await asyncio.to_thread(
            lambda: append_screened_line(
                self._repo_root,
                self._state_dir,
                self._branch,
                self._engine,
                path=safe.path,
                sha=safe.sha,
            )
        )
        if self._engine not in SCREEN_ENTRIES:
            self._state.passed.add(safe)
        self._state.safe = None
        return Completed(RECORDED_OUTCOME)

    async def _commit_screened(self) -> NodeResult:
        row = SCREEN_ENTRIES.get(self._engine)
        if row is None:
            return Completed(COMMITTED_OUTCOME)
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _LEDGER_FLIP,
            entry=row[0],
            push=False,
        )
        return _commit_outcome(result)

    async def _commit_rescreened(self) -> NodeResult:
        plan = await run_plan(self._script(), self._repo_root, self._branch, self._engine)
        if plan.summary == UNSAFE_SUMMARY or self._left_to_screen(plan):
            return Completed(CHANGED_OUTCOME)
        # No `unsafe` line and no unpassed `screen` line is left, so every line's path has passed.
        passed_paths = [line.path for line in plan.lines]
        modified = await asyncio.to_thread(modified_tracked_paths, self._repo_root, passed_paths)
        if not modified:
            return Completed(CLEAN_OUTCOME)
        result = await commit_artifact(
            commit_wrapper_path(self._main_repo),
            self._repo_root,
            _RESCREENED_INPUT,
            paths=modified,
            push=True,
        )
        note_held_push(result, self._latch)
        return _commit_outcome(result)

    async def _mark_screened(self) -> NodeResult:
        await asyncio.to_thread(
            mark_screened_entry, self._repo_root, self._state_dir, self._branch, self._engine
        )
        return Completed(MARKED_OUTCOME)


def _commit_outcome(result: CommitResult) -> NodeResult:
    reason = landed_wrong_reason(result, flip=None)
    if reason is not None:
        return Completed(LANDED_WRONG_OUTCOME, reason)
    return Completed(COMMITTED_OUTCOME)
