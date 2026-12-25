"""What `run_entry_loop` needs beside the headless drive's pieces when the task row runs in a run
typed in a terminal: `TerminalLoop`, one call's own state, and `GuardedLoopFunctions`, which keeps
the user's files out of a task's commit and out of what an interrupted task loses.

The rule:
- `TerminalLoop` is built before anything moves the walk, because `TaskFiles` judges by the saved
  one. The row's state between two calls is `{"picked": …, "notes": …, "clauses": …}`: the entry
  picked last, `UnitNotes.state` and `EntryLoopExecutor.state`. One that does not decode is a
  `ValueError` worded `BAD_ROW_STATE`.
- `hold` records the task whose agent goes out, then the drive's hand-out. `end` is every other end
  of the call: it saves `TaskFiles`, since a walk that moved past its record would read as a
  headless run's.
- No prompt is built over a task prompt that was not screened: `PromptEdited`. A return that is owed
  is taken before any prompt is built.
- `TaskFiles.returned` runs before the return file is removed, so a call killed in between still
  finds the return, or a record by which the files are the task's.
- The heartbeat is the line `EntryLoopExecutor` says, given to the agent and not narrated.
- Answered pairs: `UnitAnswers` gets those no function node raised and those `commit` raised, whose
  escalation names the task it is about. An escalation at `push` names the next task, so it reaches
  none. A kept pair is used once its task's commit lands; every other pair a function node of the
  graph raised is used when the walk starts or goes on, so an old answer never opens a later park.
- `GuardedLoopFunctions` makes its checks and repairs, saves `TaskFiles`, then calls the function.
  Whatever its checks refuse or raise is `Failed("agent", …)`, which the graph asks about.
  - At `pick_entry` a tick no commit holds is taken back, and any other change of the story index
    refuses. With a task open, what it left is put back and copied aside, and it is closed. Where
    the pick follows a commit of this call that found no work, nothing is put back and the task
    stays open, as in a headless drive.
  - At `commit_entry` the user's files are left out. Where the user committed a file they were asked
    about, the commit does not demand work: the task's work may be in their commit.
  - A file that holds changes of both refuses once, naming it, and is then taken as it is: at
    `pick_entry` as the user's, at `commit_entry` as the task's. At `pick_entry` so does a file of
    the task's with a git filter, which `set_aside` cannot put back.
  - A commit that landed, right or wrong, closes the task.

Deliberately not covered:
- Whose a file is, and what cannot be told apart: `host/task_files.py`.
- Composing the drive: `host/loop_run.py`. A row with a review generator or fix items.
- Asking the user, printing the agents and archiving the used pairs: the caller's.
"""

import asyncio
from collections.abc import Callable, Collection, Mapping, Sequence
from pathlib import Path
from typing import Final

from graphscene import Call, Completed, Dispatch, Failed, FunctionHost, NodeResult, Walker

from devscene_flow_host.host.call_failures import function_origin
from devscene_flow_host.host.claude_executor import AgentPromptBuilder, SessionUsage, UsageSink
from devscene_flow_host.host.entry_loop import (
    COMMIT_ENTRY,
    NO_WORK_OUTCOME,
    PICK_ENTRY,
    EntryLoopFunctions,
    LoopRow,
    UnitNotes,
    loop_path,
    open_unit,
    unit_label,
)
from devscene_flow_host.host.fix_loop import COMMIT_NODE
from devscene_flow_host.host.loop_answers import UnitAnswers
from devscene_flow_host.host.loop_prompts import EntryLoopExecutor
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME
from devscene_flow_host.host.screened_prompt import require_screened_prompt
from devscene_flow_host.host.set_aside import reopen_index_ticks, set_aside
from devscene_flow_host.host.task_files import TaskFiles
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.git_tracked import (
    filtered_paths,
    stored_as_committed,
    uncommitted_changes,
)
from devscene_flow_host.records.text import encodable_line

INDEX_CHANGED_CAUSE: Final = (
    "the story index {index} has changes that no commit holds. Commit it, then answer."
)
UNDO_SHARED_CAUSE: Final = (
    "{unit} is done again from the start, and its part cannot be taken out of these files, which "
    "hold changes of yours too or go through a git filter: {paths}. Take the task's part out, then "
    "answer. What the files hold when you answer is taken as yours."
)
COMMIT_SHARED_CAUSE: Final = (
    "the commit of {unit} takes these files whole, and they hold changes of yours too: {paths}. "
    "Commit your own part or take it out, then answer. What the files hold when you answer goes "
    "into the task's commit."
)
UNCHECKED_CAUSE: Final = "the files could not be checked for your changes: {cause}"
PUT_BACK_LINE: Final = "{unit} is done again from the start: put back {paths}"
COPIES_CLAUSE: Final = "; what they held is kept in {folder}"
NO_OPEN_TASK: Final = "{index} has no [ ] entry to hand out"

_PICKED_KEY: Final = "picked"
_NOTES_KEY: Final = "notes"
_CLAUSES_KEY: Final = "clauses"


class TerminalLoop:
    """One call. `notes` and `picked` are what the call that handed the agent out remembered, or
    fresh ones."""

    def __init__(
        self,
        drive: TerminalDrive,
        walker: Walker,
        row: LoopRow,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
    ) -> None:
        self.drive = drive
        self.walker = walker
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._flow = walker.graph.flow
        self.resumes = drive.resumes(self._flow)
        self.notes = UnitNotes()
        self.picked: tuple[str, str] | None = None
        self._clauses: object = None
        if self.resumes:
            try:
                self.picked, self.notes, self._clauses = _decoded(drive.row_state())
            except ValueError as error:
                raise self._bad_state(error) from None
        self.files = TaskFiles(repo_root, state_dir, branch, walker, row, resumes=self.resumes)
        self._state: Callable[[], dict[str, object]] = dict
        self._out: str | None = None
        self._heartbeat = ""
        self._answers: UnitAnswers | None = None
        self._function_pairs: tuple[int, ...] = ()
        self._used: tuple[int, ...] = ()

    # --- the agent ------------------------------------------------------------------------------

    def say_heartbeat(self, line: str) -> None:
        """The `narrate` of the row's `EntryLoopExecutor`, whose only lines are heartbeats."""
        self._heartbeat = line

    def heartbeat(self, _dispatch: Dispatch) -> str:
        return self._heartbeat

    def screened(self, inner: AgentPromptBuilder) -> AgentPromptBuilder:
        def build(dispatch: Dispatch) -> str:
            require_screened_prompt(self._repo_root, self._state_dir, self._branch)
            prompt = inner(dispatch)
            entry = open_unit(
                self._row, repo_root=self._repo_root, state_dir=self._state_dir, branch=self._branch
            )
            if entry is None:
                index = loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)
                raise ValueError(NO_OPEN_TASK.format(index=index))
            self._out = unit_label(self._row, entry)
            return prompt

        return build

    def taking(self, inner: UsageSink) -> UsageSink:
        return _TakenReturns(inner, self.files)

    # --- the row's state --------------------------------------------------------------------------

    def restored(self, executor: EntryLoopExecutor) -> EntryLoopExecutor:
        if not self.resumes:
            return executor
        try:
            return executor.restored(self._clauses)
        except ValueError as error:
            raise self._bad_state(error) from None

    def remember(self, functions: EntryLoopFunctions, executor: EntryLoopExecutor) -> None:
        def state() -> dict[str, object]:
            picked = functions.picked
            return {
                _PICKED_KEY: None if picked is None else list(picked),
                _NOTES_KEY: self.notes.state(),
                _CLAUSES_KEY: executor.state(),
            }

        self._state = state

    def _bad_state(self, error: ValueError) -> ValueError:
        return ValueError(BAD_ROW_STATE.format(flow=self._flow, cause=error))

    # --- the answered pairs -----------------------------------------------------------------------

    def answers(self, pairs: Sequence[AnsweredPair]) -> UnitAnswers:
        graph = self.walker.graph
        origins = {pair.index: function_origin(graph, pair) for pair in pairs}
        answers = UnitAnswers(
            [pair for pair in pairs if origins[pair.index] in (None, COMMIT_NODE)],
            graph,
            self._row.row,
            repo_root=self._repo_root,
            function_parks=True,
        )
        kept = answers.kept()
        self._answers = answers
        self._function_pairs = tuple(
            index for index, origin in origins.items() if origin is not None and index not in kept
        )
        return answers

    def walk_moves(self) -> None:
        self._used = self._function_pairs

    def consumed(self) -> tuple[int, ...]:
        committed = () if self._answers is None else self._answers.consumed()
        return (*self._used, *committed)

    # --- the end of the call ----------------------------------------------------------------------

    def hold(self) -> None:
        if self._out is None:
            raise ValueError(f"the walk of '{self._flow}' handed no task out")
        self.files.hand_out(self._out)
        self.files.save()
        self.drive.hold(self._flow, self._state(), checklist=None)

    def end(self) -> None:
        self.files.save()


def _decoded(stored: Mapping[str, object]) -> tuple[tuple[str, str] | None, UnitNotes, object]:
    if set(stored) != {_PICKED_KEY, _NOTES_KEY, _CLAUSES_KEY}:
        raise ValueError("its keys are not the row's")
    notes = UnitNotes.restored(stored[_NOTES_KEY])
    return _picked(stored[_PICKED_KEY]), notes, stored[_CLAUSES_KEY]


def _picked(value: object) -> tuple[str, str] | None:
    if value is None:
        return None
    if isinstance(value, list) and len(value) == 2:
        word, unit_id = value
        if isinstance(word, str) and isinstance(unit_id, str):
            return word, unit_id
    raise ValueError("the picked entry is not a word and an id")


class _TakenReturns:
    def __init__(self, inner: UsageSink, files: TaskFiles) -> None:
        self._inner = inner
        self._files = files

    def record(self, usage: SessionUsage) -> None:
        self._files.returned()
        self._inner.record(usage)


class GuardedLoopFunctions:
    """`index` is the repo-relative story index; `clean` takes this machine's paths out of a
    text."""

    def __init__(
        self,
        inner: FunctionHost,
        files: TaskFiles,
        notes: UnitNotes,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        index: str,
        clean: Callable[[str], str],
        narrate: Callable[[str], None],
    ) -> None:
        self._inner = inner
        self._files = files
        self._notes = notes
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._index = index
        self._clean = clean
        self._narrate = narrate
        self._redoes = False

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        try:
            refusal = await asyncio.to_thread(self._refusal, call.function)
            await asyncio.to_thread(self._files.save)
        except Exception as error:
            cause = self._clean(encodable_line(str(error))).strip()
            return Failed("agent", UNCHECKED_CAUSE.format(cause=cause or type(error).__name__))
        if refusal is not None:
            return Failed("agent", self._clean(refusal))
        result = await self._inner.run(call)
        if call.function == COMMIT_ENTRY and isinstance(result, Completed):
            self._redoes = result.outcome == NO_WORK_OUTCOME
            if result.outcome in (COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME):
                self._files.closed()
        return result

    def _refusal(self, function: str) -> str | None:
        if function == PICK_ENTRY:
            return self._before_pick()
        if function == COMMIT_ENTRY:
            return self._before_commit()
        return None

    def _before_pick(self) -> str | None:
        root, files = self._repo_root, self._files
        redoes, self._redoes = self._redoes, False
        reopen_index_ticks(root, self._index)
        if self._index in uncommitted_changes(root) and not stored_as_committed(
            root, (self._index,)
        ):
            return INDEX_CHANGED_CAUSE.format(index=self._index)
        unit = files.unit
        if unit is None or redoes:
            return None
        undo = files.to_undo()
        kept = {*undo.shared, *filtered_paths(root, undo.runs)}
        if kept:
            files.ask(kept)
            return UNDO_SHARED_CAUSE.format(unit=unit, paths=_listed(kept))
        if undo.runs:
            folder = set_aside(root, self._state_dir, self._branch, undo.runs)
            line = PUT_BACK_LINE.format(unit=unit, paths=_listed(undo.runs))
            self._narrate(line + ("" if folder is None else COPIES_CLAUSE.format(folder=folder)))
        files.closed()
        return None

    def _before_commit(self) -> str | None:
        files = self._files
        found = files.for_commit(self._index)
        if found.shared:
            files.ask(found.shared)
            unit = files.unit or "the task"
            return COMMIT_SHARED_CAUSE.format(unit=unit, paths=_listed(found.shared))
        if found.asked_is_committed:
            self._notes.report_reviewed()
        return None


def _listed(paths: Collection[str]) -> str:
    return ", ".join(encodable_line(rel) for rel in sorted(paths))
