"""What `run_entry_loop` needs beside the headless drive's pieces when a row runs in a run typed in
a terminal: `TerminalLoop`, one call's own state, and `GuardedLoopFunctions`, which keeps the user's
files out of the run's commits and out of what an interrupted unit loses. A unit is a task, a
finding, a fix of a user-review round or a review, as `host/task_files.py` defines it.

The rule:
- `TerminalLoop` is built before anything moves the walk, because `TaskFiles` judges by the saved
  one. It hands `TaskFiles` its `own_unit`: a recorded unit that `own_unit` does not accept is not
  open, so nothing of it is undone or asked about.
- The row's state between two calls is `{"picked": …, "notes": …, "clauses": …, "review": …}`:
  the entry picked last, `UnitNotes.state`, `EntryLoopExecutor.state`, and on a row with a review
  generator `{"memory": ReviewMemory.state, "answers": ReviewAnswers.state}`, `null` on any other.
  One that does not decode is a `ValueError` worded `BAD_ROW_STATE`.
- `hold` records the unit whose agent goes out, then the drive's hand-out. At a review node the unit
  is the generator's label, at any other the first open entry's. `end` is every other end of the
  call: it saves `TaskFiles`, since a walk that moved past its record would read as a headless
  run's.
- No prompt, a reviewer's included, is built over a task prompt that was not screened or, with
  `fix_round`, over inputs `require_screened_fixes` refuses: `PromptEdited`. A return that is owed
  is taken before any prompt is built.
- `TaskFiles.returned` runs before the return file is removed, so a call killed in between still
  finds the return, or a record by which the files are the unit's.
- `say_heartbeat` is the `heartbeat` of `EntryLoopExecutor`: that line is given to the agent and not
  narrated. A review's other lines are narrated.
- `prepare_review` is called before a walk starts at `generate` or `answer`, in place of
  `host/stale_review.py` → `clear_stale_review`, which would discard the user's edits. It answers a
  one-line refusal, with which no walk may start, or `None`. In order:
  - With a unit open, what it changed is put back and copied aside, but for the meta-review folder,
    whose files stay on disk as the run's. Files that hold changes of both, or that a git filter
    applies to, refuse once and are then the user's. In the meta-review folder, where nothing is
    put back, a file of both is the user's at once.
  - A change of the user's in the review's index or findings folder refuses every time, for as long
    as it stands, since the reviewer writes both again.
  - `TaskFiles` is saved, after a refusal too. What the checks raise is a refusal worded
    `UNCHECKED_CAUSE`.
- Answered pairs: `UnitAnswers` gets those no function node raised and those `commit` raised, whose
  escalation names the unit it is about. An escalation at `push` names the next unit, so it reaches
  none. A kept pair is used once its unit's commit lands. A review question's pair, pending for the
  row's index, is used once a commit of the review lands after its delivery. Every other pair a
  function node of the graph raised, a push failure at `questions_push` among them, is used when
  the walk starts or goes on, so an old answer never opens a later park.
- `fix_answers` takes the place of `answers` on a user-review round's fixes, those of its plan and
  those of its failed rounds of interactive tests: a `FixItemAnswers` with this call's `names` that
  delivers nothing raised at `push` or `close_push`, which come after the commit. A graph may lack
  `close_push`. `consumed` is then empty until `walk_moves`, and after it `FixItemAnswers.consumed`
  of the node of the walk's pending dispatch or call, of none once the walk parked or ended.
- `GuardedLoopFunctions` makes its checks and repairs, saves `TaskFiles`, then calls the function.
  Whatever its checks refuse or raise is `Failed("agent", …)`, which the graph asks about.
  - At `pick_entry` a tick no commit holds is taken back, and any other change of the row's index
    refuses, as does an index the last commit holds and the disk does not. One that neither holds
    is left to the function. With a unit open, what it left is put back and copied aside, and it is
    closed. Where the pick follows a commit of this call that found no work, nothing is put back
    and the unit stays open, as in a headless drive.
  - At `pick_entry` on a row with a `findings_folder`, the open fix's own reviews stay, as
    `undo_unit` leaves them.
  - At `commit_entry` the user's files are left out. Where the user committed a file they were asked
    about, the commit does not demand work: the unit's work may be in their commit.
  - At `commit_review` and `commit_questions` the user's files are left out, and only the index, the
    findings folder and the meta-review folder, which the commit takes, are judged as shared.
  - A file that holds changes of both refuses once, naming it, and is then taken as it is: at
    `pick_entry` as the user's, at a commit as the unit's. At `pick_entry` so does a file of the
    unit's with a git filter, which `set_aside` cannot put back.
  - A commit that landed, right or wrong, closes the unit.
- `undo_unit` puts an interrupted unit back and closes it. On a row with a `findings_folder`, the
  open fix's files under its own findings folder stay on disk, where `LayerReviews` counts them.
  With one left the fix stays open, so that its commit takes them; one that holds changes of both is
  asked about before that commit.

Deliberately not covered:
- Whose a file is, and what cannot be told apart: `host/task_files.py`.
- Composing the drive, calling `prepare_review` and asking what it refuses: `host/loop_run.py`.
- Counting a fix's failed reviews: `host/layer_reviews.py`.
- Asking the user, printing the agents and archiving the used pairs: the caller's.
- The Run gates row's own steps: `host/terminal_gates.py`, which applies `GuardedLoopFunctions` and
  `undo_unit` to its fixes.
"""

import asyncio
from collections.abc import Callable, Collection, Mapping, Sequence
from pathlib import Path, PurePosixPath
from typing import Final

from graphscene import Call, Completed, Dispatch, Failed, FunctionHost, NodeResult, Walker

from devscene_flow_host.host.call_failures import function_origin
from devscene_flow_host.host.claude_executor import AgentPromptBuilder, SessionUsage, UsageSink
from devscene_flow_host.host.entry_loop import (
    COMMIT_ENTRY,
    GENERATOR_NODES,
    NO_WORK_OUTCOME,
    PICK_ENTRY,
    REVIEW_COMMITS,
    EntryLoopFunctions,
    LoopRow,
    ReviewGenerator,
    UnitNotes,
    loop_path,
    meta_folder,
    open_unit,
    park_unit,
    review_findings_dir,
)
from devscene_flow_host.host.fix_item_answers import FixItemAnswers
from devscene_flow_host.host.fix_item_row import names_fix
from devscene_flow_host.host.fix_loop import COMMIT_NODE
from devscene_flow_host.host.loop_answers import ReviewAnswers, UnitAnswers
from devscene_flow_host.host.loop_prompts import EntryLoopExecutor, ReviewMemory, state_unit
from devscene_flow_host.host.planning_functions import COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME
from devscene_flow_host.host.screened_prompt import (
    require_screened_fixes,
    require_screened_prompt,
)
from devscene_flow_host.host.set_aside import reopen_index_ticks, set_aside
from devscene_flow_host.host.task_files import TaskFiles, loop_units
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.terminal_record import BAD_ROW_STATE
from devscene_flow_host.records.clarifications import AnsweredPair
from devscene_flow_host.records.git_tracked import committed_bytes, filtered_paths, is_as_committed
from devscene_flow_host.records.review_park import ReviewParkPair, pending_review_answers
from devscene_flow_host.records.text import encodable_line

INDEX_CHANGED_CAUSE: Final = "{index} has changes that no commit holds. Commit it, then answer."
INDEX_GONE_CAUSE: Final = (
    "{index} is gone from disk. Put it back as the last commit holds it, then answer."
)
UNDO_SHARED_CAUSE: Final = (
    "{unit} is done again from the start, and its part cannot be taken out of these files, which "
    "hold changes of yours too or go through a git filter: {paths}. Take that part out, then "
    "answer. What the files hold when you answer is taken as yours."
)
REVIEW_CHANGED_CAUSE: Final = (
    "{unit} writes its index and its findings again, and these files of it hold changes of yours "
    "that no commit holds: {paths}. Commit them, or move away a file that no commit holds, then "
    "answer."
)
COMMIT_SHARED_CAUSE: Final = (
    "the commit of {unit} takes these files whole, and they hold changes of yours too: {paths}. "
    "Commit your own part or take it out, then answer. What the files hold when you answer goes "
    "into that commit."
)
UNCHECKED_CAUSE: Final = "the files could not be checked for your changes: {cause}"
PUT_BACK_LINE: Final = "{unit} is done again from the start: put back {paths}"
COPIES_CLAUSE: Final = "; what they held is kept in {folder}"
NO_OPEN_TASK: Final = "{index} has no [ ] entry to hand out"

# The nodes after a fix's commit, where the open fix is already the next one.
_AFTER_COMMIT_NODES: Final = ("push", "close_push")
_PICKED_KEY: Final = "picked"
_NOTES_KEY: Final = "notes"
_CLAUSES_KEY: Final = "clauses"
_REVIEW_KEY: Final = "review"
_MEMORY_KEY: Final = "memory"
_ANSWERS_KEY: Final = "answers"


class TerminalLoop:
    """One call. `notes`, `picked`, `review` and `review_answers` are what the call that handed the
    agent out remembered, or fresh ones. The last two are `None` on a row without a review
    generator. `fix_round` is the user-review round whose fixes the row makes, `None` for any other
    row. `names` is `FixItemAnswers`', read by `fix_answers` alone. `own_unit` is `TaskFiles`'."""

    def __init__(
        self,
        drive: TerminalDrive,
        walker: Walker,
        row: LoopRow,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        fix_round: int | None = None,
        names: Callable[[str], bool] = names_fix,
        own_unit: Callable[[str], bool] | None = None,
    ) -> None:
        self.drive = drive
        self.walker = walker
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._fix_round = fix_round
        self._names = names
        self._flow = walker.graph.flow
        self.resumes = drive.resumes(self._flow)
        self.notes = UnitNotes()
        self.picked: tuple[str, str] | None = None
        self._clauses: object = None
        generator = row.generator
        self._review_pairs: tuple[ReviewParkPair, ...] = ()
        if generator is not None and generator.questions_origin is not None:
            self._review_pairs = pending_review_answers(repo_root, state_dir, branch, self._index())
        self.review = None if generator is None else ReviewMemory()
        self.review_answers = (
            None if generator is None else ReviewAnswers(self._review_pairs, generator.label)
        )
        if self.resumes:
            try:
                self._restore(drive.row_state(), generator)
            except ValueError as error:
                raise self._bad_state(error) from None
        self.files = TaskFiles(
            repo_root,
            state_dir,
            branch,
            walker,
            loop_units(repo_root, state_dir, branch, row),
            resumes=self.resumes,
            fix_round=fix_round,
            own_unit=own_unit,
        )
        self._state: Callable[[], dict[str, object]] = dict
        self._out: str | None = None
        self._heartbeat = ""
        self._answers: UnitAnswers | None = None
        self._fix_answers: FixItemAnswers | None = None
        self._walk_moved = False
        self._function_pairs: tuple[int, ...] = ()
        self._used: tuple[int, ...] = ()

    def _index(self) -> str:
        return loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)

    # --- before a review starts -------------------------------------------------------------------

    def prepare_review(
        self, *, clean: Callable[[str], str], narrate: Callable[[str], None]
    ) -> str | None:
        """`clean` takes this machine's paths out of a text."""
        generator = self._row.generator
        if generator is None:
            raise ValueError(f"row {self._row.row} has no review to prepare")
        try:
            refusal = self._review_refusal(generator, narrate)
            self.files.save()
        except Exception as error:
            return unchecked(error, clean)
        return None if refusal is None else clean(refusal)

    def _review_refusal(
        self, generator: ReviewGenerator, narrate: Callable[[str], None]
    ) -> str | None:
        files = self.files
        if files.unit is not None:
            refusal, kept = put_back(
                files,
                files.unit,
                but=meta_folder(generator, state_dir=self._state_dir, branch=self._branch),
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                narrate=narrate,
            )
            if refusal is not None:
                return refusal
            if kept:
                files.restarted(kept)
            else:
                # Nothing of the unit's is left. Kept open, a file the user edits again before the
                # next call would count as changed by both.
                files.closed()
        index = self._index()
        users = files.users_under((index, review_findings_dir(index)))
        if users:
            return REVIEW_CHANGED_CAUSE.format(unit=generator.label, paths=listed(users))
        return None

    # --- the agent ------------------------------------------------------------------------------

    def say_heartbeat(self, line: str) -> None:
        """The `heartbeat` of the row's `EntryLoopExecutor`."""
        self._heartbeat = line

    def heartbeat(self, _dispatch: Dispatch) -> str:
        return self._heartbeat

    def screened(self, inner: AgentPromptBuilder) -> AgentPromptBuilder:
        def build(dispatch: Dispatch) -> str:
            self._require_screened()
            prompt = inner(dispatch)
            self._out = self._unit_at(dispatch.node)
            return prompt

        return build

    def _require_screened(self) -> None:
        root, state_dir, branch = self._repo_root, self._state_dir, self._branch
        if self._fix_round is None:
            require_screened_prompt(root, state_dir, branch)
        else:
            require_screened_fixes(root, state_dir, branch, self._fix_round)

    def _unit_at(self, node: str) -> str:
        generator = self._row.generator
        if generator is not None and node in GENERATOR_NODES:
            return generator.label
        entry = open_unit(
            self._row, repo_root=self._repo_root, state_dir=self._state_dir, branch=self._branch
        )
        if entry is None:
            raise ValueError(NO_OPEN_TASK.format(index=self._index()))
        return park_unit(self._row, entry)

    def taking(self, inner: UsageSink) -> UsageSink:
        return TakenReturns(inner, self.files)

    # --- the row's state --------------------------------------------------------------------------

    def _restore(self, stored: Mapping[str, object], generator: ReviewGenerator | None) -> None:
        if set(stored) != {_PICKED_KEY, _NOTES_KEY, _CLAUSES_KEY, _REVIEW_KEY}:
            raise ValueError("its keys are not the row's")
        picked = stored[_PICKED_KEY]
        self.picked = None if picked is None else state_unit(picked, "the picked entry")
        self.notes = UnitNotes.restored(stored[_NOTES_KEY])
        self._clauses = stored[_CLAUSES_KEY]
        review = stored[_REVIEW_KEY]
        if generator is None:
            if review is not None:
                raise ValueError("it holds a review, and the row has none")
            return
        if not isinstance(review, dict) or set(review) != {_MEMORY_KEY, _ANSWERS_KEY}:
            raise ValueError("the review's keys are not memory and answers")
        self.review = ReviewMemory.restored(review[_MEMORY_KEY])
        self.review_answers = ReviewAnswers.restored(
            self._review_pairs, generator.label, review[_ANSWERS_KEY]
        )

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
                _REVIEW_KEY: self._review_state(),
            }

        self._state = state

    def _review_state(self) -> dict[str, object] | None:
        if self.review is None or self.review_answers is None:
            return None
        return {_MEMORY_KEY: self.review.state(), _ANSWERS_KEY: self.review_answers.state()}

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
        later = {*answers.kept(), *(pair.index for pair in self._review_pairs)}
        self._answers = answers
        self._function_pairs = tuple(
            index for index, origin in origins.items() if origin is not None and index not in later
        )
        return answers

    def fix_answers(self) -> FixItemAnswers:
        self._fix_answers = FixItemAnswers(
            self.walker.graph,
            self._row,
            repo_root=self._repo_root,
            state_dir=self._state_dir,
            branch=self._branch,
            names=self._names,
            undelivered=_AFTER_COMMIT_NODES,
        )
        return self._fix_answers

    def walk_moves(self) -> None:
        self._used = self._function_pairs
        self._walk_moved = True

    def consumed(self) -> tuple[int, ...]:
        if self._fix_answers is not None:
            if not self._walk_moved:
                return ()
            step = self.walker.current()
            pending = (step.node,) if isinstance(step, Dispatch | Call) else ()
            return self._fix_answers.consumed(pending)
        committed = () if self._answers is None else self._answers.consumed()
        reviewed = () if self.review_answers is None else self.review_answers.consumed()
        return (*self._used, *committed, *reviewed)

    # --- the end of the call ----------------------------------------------------------------------

    def hold(self) -> None:
        if self._out is None:
            raise ValueError(f"the walk of '{self._flow}' handed no agent out")
        self.files.hand_out(self._out)
        self.files.save()
        self.drive.hold(self._flow, self._state(), checklist=None)

    def end(self) -> None:
        self.files.save()


class TakenReturns:
    def __init__(self, inner: UsageSink, files: TaskFiles) -> None:
        self._inner = inner
        self._files = files

    def record(self, usage: SessionUsage) -> None:
        self._files.returned()
        self._inner.record(usage)


class GuardedLoopFunctions:
    """`index` is repo-relative. With no `row`, or one without a generator, a review's commit is
    refused; with none, or one without a findings folder, an interrupted unit is put back whole.
    `clean` takes this machine's paths out of a text."""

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
        row: LoopRow | None = None,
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
        self._row = row
        self._redoes = False

    def provides(self, function: str) -> bool:
        return self._inner.provides(function)

    async def run(self, call: Call) -> NodeResult:
        try:
            refusal = await asyncio.to_thread(self._refusal, call.function)
            await asyncio.to_thread(self._files.save)
        except Exception as error:
            return Failed("agent", unchecked(error, self._clean))
        if refusal is not None:
            return Failed("agent", self._clean(refusal))
        result = await self._inner.run(call)
        if isinstance(result, Completed):
            if call.function == COMMIT_ENTRY:
                self._redoes = result.outcome == NO_WORK_OUTCOME
            if (call.function == COMMIT_ENTRY or call.function in REVIEW_COMMITS) and (
                result.outcome in (COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME)
            ):
                self._files.closed()
        return result

    def _refusal(self, function: str) -> str | None:
        if function == PICK_ENTRY:
            return self._before_pick()
        if function == COMMIT_ENTRY:
            return self._before_commit()
        if function in REVIEW_COMMITS:
            return self._before_review_commit(function)
        return None

    def _before_pick(self) -> str | None:
        root, files = self._repo_root, self._files
        redoes, self._redoes = self._redoes, False
        if not (root / self._index).exists() and committed_bytes(root, self._index) is not None:
            return INDEX_GONE_CAUSE.format(index=self._index)
        reopen_index_ticks(root, self._index)
        if not is_as_committed(root, self._index):
            return INDEX_CHANGED_CAUSE.format(index=self._index)
        unit = files.unit
        if unit is None or redoes:
            return None
        return undo_unit(
            files,
            unit,
            self._row,
            repo_root=root,
            state_dir=self._state_dir,
            branch=self._branch,
            narrate=self._narrate,
        )

    def _before_commit(self) -> str | None:
        files = self._files
        found = files.for_commit(self._index)
        if found.shared:
            files.ask(found.shared)
            finds = self._row is not None and self._row.word == "Finding"
            unit = files.unit or ("the finding" if finds else "the task")
            return COMMIT_SHARED_CAUSE.format(unit=unit, paths=listed(found.shared))
        if found.asked_is_committed:
            self._notes.report_reviewed()
        return None

    def _before_review_commit(self, function: str) -> str | None:
        files = self._files
        generator = None if self._row is None else self._row.generator
        if generator is None:
            raise ValueError(f"{function} on a row without a review generator")
        within = [self._index, review_findings_dir(self._index)]
        meta = meta_folder(generator, state_dir=self._state_dir, branch=self._branch)
        if meta is not None:
            within.append(meta)
        shared = files.for_commit(self._index, within).shared
        if not shared:
            return None
        files.ask(shared)
        return COMMIT_SHARED_CAUSE.format(unit=generator.label, paths=listed(shared))


def undo_unit(
    files: TaskFiles,
    unit: str,
    row: LoopRow | None,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
) -> str | None:
    """`row` is the one `unit` is an entry of. With none, or one without a findings folder, the unit
    is put back whole. Answers the refusal, with which nothing is put back and the unit stays
    open."""
    reviews = _reviews_of(unit, row, repo_root=repo_root, state_dir=state_dir, branch=branch)
    refusal, _ = put_back(
        files,
        unit,
        but=reviews,
        repo_root=repo_root,
        state_dir=state_dir,
        branch=branch,
        narrate=narrate,
    )
    if refusal is not None:
        return refusal
    if row is not None and reviews is not None:
        index = loop_path(row.index, state_dir=state_dir, branch=branch)
        left = files.for_commit(index, (reviews,))
        kept = [rel for rel in left.runs if PurePosixPath(rel).is_relative_to(reviews)]
        if kept or left.shared:
            files.restarted(kept, left.shared)
            return None
    files.closed()
    return None


def _reviews_of(
    unit: str, row: LoopRow | None, *, repo_root: Path, state_dir: str, branch: str
) -> str | None:
    """The findings folder of `unit`, `None` when the row has none or `unit` has landed."""
    if row is None or row.findings_folder is None:
        return None
    entry = open_unit(row, repo_root=repo_root, state_dir=state_dir, branch=branch)
    if entry is None or park_unit(row, entry) != unit:
        return None
    return loop_path(
        row.findings_folder, state_dir=state_dir, branch=branch, k=entry.id, n=str(entry.position)
    )


def put_back(
    files: TaskFiles,
    unit: str,
    *,
    but: str | None,
    repo_root: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
    within: Collection[str] | None = None,
) -> tuple[str | None, tuple[str, ...]]:
    """Undoes what the open `unit` alone changed, but for the files under the folder `but`. `within`
    is `TaskFiles.to_undo`'s. Answers the refusal, with which nothing is put back, and the unit's
    files under `but`."""

    def stays(rel: str) -> bool:
        return but is not None and PurePosixPath(rel).is_relative_to(but)

    undo = files.to_undo(within)
    kept = tuple(rel for rel in undo.runs if stays(rel))
    runs = tuple(rel for rel in undo.runs if not stays(rel))
    shared = {rel for rel in undo.shared if not stays(rel)}
    held = {*shared, *filtered_paths(repo_root, runs)}
    if held:
        files.ask(held)
        return UNDO_SHARED_CAUSE.format(unit=unit, paths=listed(held)), kept
    if runs:
        folder = set_aside(repo_root, state_dir, branch, runs)
        line = PUT_BACK_LINE.format(unit=unit, paths=listed(runs))
        narrate(line + ("" if folder is None else COPIES_CLAUSE.format(folder=folder)))
    return None, kept


def unchecked(error: Exception, clean: Callable[[str], str]) -> str:
    cause = clean(encodable_line(str(error))).strip()
    return UNCHECKED_CAUSE.format(cause=cause or type(error).__name__)


def listed(paths: Collection[str]) -> str:
    return ", ".join(encodable_line(rel) for rel in sorted(paths))
