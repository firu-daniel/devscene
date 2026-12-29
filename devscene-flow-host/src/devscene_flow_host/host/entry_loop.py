"""The per-entry loop's host side, built once for every unit-loop row: `LoopRow`, the row's
parameters; `EntryLoopFunctions`, the `FunctionHost` for the loop's function nodes, with
`FUNCTIONS`, the table of their step-mode outcomes; `UnitBoundary`, the loop's `BoundaryRule`; and
`UnitNotes`, the clauses a unit's progress line carries.

The rule:
- The unit is the readiness index's first `[ ]` entry, chosen by `first_open_unit` alone and
  re-read from the index on every call; nothing about it is kept in the walk. An index
  `read_readiness` cannot read, or a `devscene.config.json` `read_config` cannot read, is
  `Failed("agent", <the RecordError's message>)`, as is a `RecordError` the `review_limit`
  callable raises; so is `advance_layer`, `check_review_limit` or `commit_entry` with no open
  entry.
- `open_unit` is every read of the index here: `first_open_unit(read_readiness(<index>))` for
  every row, whatever the ledger says. An absent index is the readiness `RecordError`, and an
  index with no entry, a clean review's, has no open unit.
- `LoopRow`'s fields are `plugin/instructions/unit_loop_core.md` → `## Substitution table`'s
  columns. `loop_path` renders a row template over `{state_dir}`, `{branch}`, `{k}` (the entry's
  `id`) and `{n}` (its `position`); the rendered index and findings folder are repo-relative.
- A unit has two names. `unit_label(row, entry)` is the one heartbeats, progress lines and error
  texts carry. `park_unit(row, entry)` is the one a park names it by and its answer is delivered
  and consumed under: `LoopRow.park_label` over `{k}` and `{n}`, or `unit_label`'s text when that
  is `""`. A row whose `unit_label` repeats across the indexes one drive walks sets `park_label`
  to a name that does not.
- `pick_entry` answers `DONE_OUTCOME` when no entry is open. Otherwise, when a `commit_entry`
  call reached a commit or exit 3 since `pick_entry` last answered `NEXT_OUTCOME` and the first
  open entry is still that entry, it is `Failed("agent", "<unit label> is still [ ] after its
  commit: the entry never ticked")`. An entry with no layer tag, or naming a layer
  `HarnessConfig.layers` lacks, is `Failed("agent", …)` naming it. Otherwise it remembers the
  entry, calls `UnitNotes.begin_unit`, then the `on_picked` callback with the unit's `park_unit`,
  a no-op by default, and answers `NEXT_OUTCOME`. No other answer calls it. The memory is the
  instance's, one drive long; `picked` reads the remembered entry's word and id, and the
  constructor's `picked` puts back what an earlier call remembered, so the check also holds when
  the pick and the commit fell into two calls.
- `advance_layer` answers `MORE_LAYERS_OUTCOME` when `counters[LAYER_COUNTER] + 1` is below the
  entry's layer count, else `LAST_LAYER_OUTCOME`.
- `check_review_limit` asks the `review_limit` callable about the open entry and
  `counters[LAYER_COUNTER]`: `None`, room left, is `Completed(WITHIN_OUTCOME)`, and a one-line
  detail, the layer's limit spent, is `Completed(SPENT_OUTCOME, <detail>)`. With no callable it is
  `Failed("agent", "check_review_limit at '<node>': row <row> has no review limit")`.
- `commit_entry` runs `commit_unit` with the row's unit kind, the rendered index, the entry's
  `id`, the rendered findings folder when the row has one, and `require_work` from
  `UnitNotes.require_work`.
  On a row whose `severity_prefix` is `True` it first reads the entry's
  severity with `read_fix_severity`, and for `should` alone passes `prefix`: the detail file's
  `read_commit_type`, or `chore` when the file states none. Any other severity, or none, passes no
  `prefix`, which the wrapper would refuse there. A `CommitNoWorkError` (exit 5: nothing ticked) is
  `Completed(NO_WORK_OUTCOME, <its message>)`: it does not mark the guard's commit, discards the
  drained notes and narrates `<unit label> not committed: no work file in the tree — redoing the
  unit from pick`. Any call that reached a commit or exit 3 marks the guard's commit. Its result
  is mapped by `planning_functions.commit_failure` and `commit_outcome` over
  `unit_landed_wrong_reason`. A `committed` outcome narrates
  `unit_loop_core.md` → `## The unit loop` step 6's line, `<unit label> committed: <sha>
  <subject>`, `<sha>` `not reported` when the call printed none, with each of an
  `already-[x]` `plan_flipped:` report, a `staged:` line, an `index_sync:` line and every
  `UnitNotes.drain()` clause appended verbatim after `; `, in that order, then `commit type not
  stated: chore` when the prefix was that default. A `committed` outcome first calls the
  `on_committed` callback with the unit's `park_unit`, a no-op by default.
- `commit_entry`, `commit_review` and `commit_questions` each ask the `leave_out` callable once,
  right before the wrapper call, and pass its answer on: the commit's leave-out list, or `None`,
  the default, for none. No other function asks it, and neither does a call that fails before the
  wrapper runs.
- `flip_row_entry` is checked before the index's first `[ ]` entry is taken: a row whose
  `ledger_entry` is `None` is `Failed("agent", "flip_row_entry at '<node>': row <row> owns no
  ledger entry")`, and an index keeping a `[ ]` entry `Failed("agent", "flip_row_entry at
  '<node>': <index> keeps a [ ] entry")`. Otherwise it runs `commit_points.flip_ledger_entry` on
  the row's entry, then always the `ledger-flip` `commit_artifact` call with `--entry <entry>` and
  no push — even when the flip changed nothing, so a tick a crashed call left uncommitted still
  lands — mapped by `commit_outcome` over `landed_wrong_reason` with no flip. A `committed`
  outcome narrates `<row>: ledger entry <entry> ticked: <sha> <subject>`, `<sha>` `not reported`
  when the call printed none.
- `commit_review` is the one way `generator.review_entry` is ticked, on a review with or without a
  finding. It is `Failed("agent", "commit_review at '<node>': row <row> has no review
  generator")` on a row without one, and `Failed("agent", "commit_review at '<node>': the review
  wrote no <index>")` when the index is not a file — the executor fails the reviewer's dispatch
  first, so this is defensive. Otherwise it runs `commit_review_file` with the index and
  `generator.review_entry`, mapped by `commit_outcome` over `landed_wrong_reason` with that flip.
  On a generator with a `meta` it also passes `extra=` the rendered `meta.folder`, the
  meta-review's folder the wrapper cannot derive from `--plan`. A `committed` outcome first calls
  `on_committed` with `generator.label`, then narrates `<row>: <label> committed with
  <review_entry> ticked: <sha> <subject>`, `<sha>` `not reported` when the call printed none.
- `commit_questions` commits the index before a question park, on a review with or without a
  finding, with no tick, so `generator.review_entry` stays `[ ]`. It is
  `Failed("agent", "commit_questions at '<node>': row
  <row> has no question park")` unless the generator has a `questions_origin`, and
  `Failed("agent", "commit_questions at '<node>': no <index> to commit")` when the index is not a
  file. Otherwise it runs `commit_review_file` with the index, `extra=` the rendered
  `meta.folder` or `None`, and no flip, mapped by `commit_outcome` over `landed_wrong_reason`
  with no flip; exit 3 is `committed`, no stop. A `committed` outcome first calls `on_committed`
  with `generator.label`, then narrates `<row>: <label> committed before its questions park:
  <sha> <subject>`, `<sha>` `not reported` when the call printed none.
- `flip_meta_entry` is `Failed("agent", "flip_meta_entry at '<node>': row <row> has no
  meta-review")` on a generator with no `meta`, and `Failed("agent", "flip_meta_entry at
  '<node>': <review_entry> is still [ ]")` unless the ledger marks `generator.review_entry`
  resolved — an open mark or no line — since the meta entry never ticks ahead of the generating
  one. Otherwise it ticks `meta.entry` as `flip_row_entry` ticks the row's entry, with the same
  commit, mapping and narrated line and no `on_committed` call.
- `review_findings_dir` is the rendered index less its `.md`, plus `/`: the folder the wrapper
  derives from `--plan`.
- `push_branch` runs `push_points.push_branch` mapped by `planning_functions.push_outcome`; a
  refused push's `PushPointError` propagates, as `PlanningFunctions`' does.
- `UnitNotes.require_work` is true on a fresh instance — a drive entered past `pick` — and after
  `report_implemented`, and false after `begin_unit` and after `report_reviewed`. So a unit
  commits without it only when each of its layers, in this drive, closed `prohibited`,
  `already_passing` or `park_point_landed`, or was implemented and its review then passed, as
  `report_reviewed` reports.
  `begin_unit` also clears the clauses and advances `generation`.
- `UnitNotes.state` is the clauses and whether the unit may commit without work, as JSON values,
  and `UnitNotes.restored` the notes such a state was read from, in a new process. A value
  `state` does not write is a `ValueError` naming the wrong part. `generation` is not in it: it
  counts within one instance alone.
- `UnitBoundary.seconds` is `None` unless the pending set is exactly one `Call` at `PICK_NODE`, so
  PAUSE and the time check wait for the unit's commit. At `pick` it is the first open entry's
  layer count times `DISPATCH_SECONDS`, doubled when the row has a findings folder, plus
  `CALL_SECONDS`; with no open entry, or an index that cannot be read, `CALL_SECONDS`. A pending
  set of exactly one `Dispatch` at `GENERATE_NODE` or `ANSWER_NODE` is also a stopping point,
  needing `DISPATCH_SECONDS * 2 + CALL_SECONDS` on a generator with a `meta` — the writer, then
  the meta-review — and `DISPATCH_SECONDS + CALL_SECONDS` otherwise.

Deliberately not covered:
- The dispatch prompts, the executor, and the clauses they add to `UnitNotes`.
- Which node a walk starts or resumes at, and the loop's exits: the drive's entry and the row
  runner.
- The graph's nodes and edges: the canonical graph binds these names and outcomes.
- Counting a layer's failed reviews: the `review_limit` callable's.
- Which ledger entry a row owns: the row table sets `LoopRow.ledger_entry`.
- The reviewer's prompt, and what `ReviewGenerator.tokens` and `MetaReview.tokens` render to in
  it: the prompt builder. Reading the reviewers' returns, and writing the question park.
"""

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal

from graphscene import Call, Completed, Dispatch, Failed, NodeResult

from devscene_flow_host.host.commit_points import (
    ALREADY_FLIPPED_PREFIX,
    INDEX_SYNC_KEY,
    PLAN_FLIPPED_KEY,
    STAGED_KEY,
    CommitNoWorkError,
    CommitPointError,
    commit_artifact,
    commit_review_file,
    commit_unit,
    flip_ledger_entry,
    landed_wrong_reason,
    unit_landed_wrong_reason,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import (
    COMMITTED_OUTCOME,
    PUSH_BRANCH,
    PUSHED_OUTCOME,
    commit_failure,
    commit_outcome,
    push_outcome,
)
from devscene_flow_host.host.push_points import PushPointError, push_branch
from devscene_flow_host.host.time_budget import CALL_SECONDS, DISPATCH_SECONDS
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.fix_severity import read_commit_type, read_fix_severity
from devscene_flow_host.records.ledger import RESOLVED_VALUES, read_ledger_entries
from devscene_flow_host.records.readiness import ReadinessEntry, read_readiness

PICK_NODE: Final = "pick"
LIMIT_NODE: Final = "limit"
REVIEW_NODE: Final = "review"
GENERATE_NODE: Final = "generate"
ANSWER_NODE: Final = "answer"
REVISE_NODE: Final = "revise"
META_NODE: Final = "meta"
META_FLIP_NODE: Final = "meta_flip"
REVIEW_ASK_BINDING: Final = "<review_ask>"
LAYER_COUNTER: Final = "layer"
ITERATION_COUNTER: Final = "iteration"
PICK_ENTRY: Final = "pick_entry"
ADVANCE_LAYER: Final = "advance_layer"
COMMIT_ENTRY: Final = "commit_entry"
FLIP_ROW_ENTRY: Final = "flip_row_entry"
CHECK_REVIEW_LIMIT: Final = "check_review_limit"
COMMIT_REVIEW: Final = "commit_review"
COMMIT_QUESTIONS: Final = "commit_questions"
QUESTIONS_PUSH_NODE: Final = "questions_push"
FLIP_META_ENTRY: Final = "flip_meta_entry"
GENERATOR_NODES: Final = frozenset({GENERATE_NODE, ANSWER_NODE, REVISE_NODE, META_NODE})
REVIEW_COMMITS: Final = frozenset({COMMIT_REVIEW, COMMIT_QUESTIONS})
NEXT_OUTCOME: Final = "next"
DONE_OUTCOME: Final = "done"
MORE_LAYERS_OUTCOME: Final = "more_layers"
LAST_LAYER_OUTCOME: Final = "last_layer"
WITHIN_OUTCOME: Final = "within"
SPENT_OUTCOME: Final = "spent"
NO_WORK_OUTCOME: Final = "no_work"
RETURNED_OUTCOME: Final = "returned"
QUESTIONS_OUTCOME: Final = "questions"
REDO_COUNTER: Final = "redo"
FUNCTIONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        PICK_ENTRY: NEXT_OUTCOME,
        ADVANCE_LAYER: LAST_LAYER_OUTCOME,
        COMMIT_ENTRY: COMMITTED_OUTCOME,
        FLIP_ROW_ENTRY: COMMITTED_OUTCOME,
        CHECK_REVIEW_LIMIT: WITHIN_OUTCOME,
        COMMIT_REVIEW: COMMITTED_OUTCOME,
        COMMIT_QUESTIONS: COMMITTED_OUTCOME,
        FLIP_META_ENTRY: COMMITTED_OUTCOME,
        PUSH_BRANCH: PUSHED_OUTCOME,
    }
)
_CLAUSES_KEY: Final = "clauses"
_WITHOUT_WORK_KEY: Final = "without_work"
_CLAUSE_SEPARATOR: Final = "; "
_NOT_REPORTED: Final = "not reported"
_DEFAULT_COMMIT_TYPE: Final = "chore"
_COMMIT_TYPE_NOT_STATED: Final = f"commit type not stated: {_DEFAULT_COMMIT_TYPE}"
_NO_WORK_LINE: Final = (
    "{label} not committed: no work file in the tree — redoing the unit from pick"
)


@dataclass(frozen=True)
class MetaReview:
    """The reviewer of a generator's index. `entry` is its ledger entry, `folder` the `loop_path`
    template of the folder its findings files go in, and `tokens` as `ReviewGenerator.tokens`."""

    agent: str
    step: str
    entry: str
    folder: str
    tokens: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class ReviewGenerator:
    """The reviewer that writes a row's readiness index. `step` is the heartbeat's step, `label`
    how a park names the review, `review_entry` the generating ledger entry, and `tokens` pairs
    each `## Setup` path placeholder the reviewer's dispatch names, without its angle brackets,
    with its `loop_path` template. `phase` is the heartbeat's phase, `""` meaning `LoopRow.row`;
    `meta` the index's meta-review, `None` when it has none; `questions_origin` the origin a
    question park opens with, `None` when the reviewer's questions never park; `review_noun` the
    noun the revision and answer prompts name the index by; `verdicts` `True` when, with a `meta`,
    the reviewer returns `PASS` / `FAIL` rather than `returned`."""

    agent: str
    step: str
    label: str
    review_entry: str
    tokens: tuple[tuple[str, str], ...]
    phase: str = ""
    meta: MetaReview | None = None
    questions_origin: str | None = None
    review_noun: str = ""
    verdicts: bool = False


@dataclass(frozen=True)
class LoopRow:
    """`index`, `detail_file` and `findings_folder` are `loop_path` templates; `findings_folder`
    is `None` when per-unit review is off. `heading_in_index` `False` reads the detail file's
    first `### ` line, `True` the index's `### <k>. ` line. `detail_in_index` is `True` when the
    unit's detail file is the one its index points at, as `records/finding_files.py` reads it;
    `detail_file` is then `""`, and `severity_prefix`, which reads that template, is `False`.
    `ledger_entry` is the flow-progress
    ledger entry the row owns, `None` when it owns none. `generator` is the reviewer writing the
    index, `None` when the index exists before the loop. `park_label` is the template, over `{k}`
    and `{n}`, of the unit's name in a park and in its answer's delivery, `""` meaning
    `unit_label`. `severity_prefix` is `True` when the index groups its findings by severity and a
    Should Fix is committed under its own commit type. `park_note` names the `loop_templates/`
    file whose text every escalation park of the row carries, `""` meaning none."""

    row: str
    index: str
    detail_file: str
    word: Literal["Task", "Finding", "Test"]
    heading_in_index: bool
    commit_unit: Literal["task", "review_item"]
    findings_folder: str | None
    review_first_line: str
    unit_label: str
    implementer_extras: str = ""
    ledger_entry: str | None = None
    generator: ReviewGenerator | None = None
    park_label: str = ""
    severity_prefix: bool = False
    park_note: str = ""
    detail_in_index: bool = False


def loop_path(template: str, *, state_dir: str, branch: str, k: str = "", n: str = "") -> str:
    return template.format(state_dir=state_dir, branch=branch, k=k, n=n)


def review_findings_dir(index: str) -> str:
    return index.removesuffix(".md") + "/"


def meta_folder(generator: ReviewGenerator, *, state_dir: str, branch: str) -> str | None:
    if generator.meta is None:
        return None
    return loop_path(generator.meta.folder, state_dir=state_dir, branch=branch)


def first_open_unit(entries: tuple[ReadinessEntry, ...]) -> ReadinessEntry | None:
    for entry in entries:
        if entry.open:
            return entry
    return None


def open_unit(
    row: LoopRow, *, repo_root: Path, state_dir: str, branch: str
) -> ReadinessEntry | None:
    index = repo_root / loop_path(row.index, state_dir=state_dir, branch=branch)
    return first_open_unit(read_readiness(index))


def unit_label(row: LoopRow, entry: ReadinessEntry) -> str:
    return row.unit_label.format(k=entry.id, n=entry.position)


def park_unit(row: LoopRow, entry: ReadinessEntry) -> str:
    if not row.park_label:
        return unit_label(row, entry)
    return row.park_label.format(k=entry.id, n=entry.position)


class UnitNotes:
    def __init__(self) -> None:
        self._clauses: list[str] = []
        self._generation = 0
        self._without_work = False

    @classmethod
    def restored(cls, state: object) -> "UnitNotes":
        if not isinstance(state, dict) or set(state) != {_CLAUSES_KEY, _WITHOUT_WORK_KEY}:
            raise ValueError("the unit notes' keys are not clauses and without_work")
        clauses, without_work = state[_CLAUSES_KEY], state[_WITHOUT_WORK_KEY]
        if not isinstance(clauses, list) or not all(isinstance(item, str) for item in clauses):
            raise ValueError("the unit notes' clauses is not a list of strings")
        if not isinstance(without_work, bool):
            raise ValueError("the unit notes' without_work is not a boolean")
        notes = cls()
        notes._clauses = list(clauses)
        notes._without_work = without_work
        return notes

    def state(self) -> dict[str, object]:
        return {_CLAUSES_KEY: list(self._clauses), _WITHOUT_WORK_KEY: self._without_work}

    @property
    def generation(self) -> int:
        return self._generation

    @property
    def require_work(self) -> bool:
        return not self._without_work

    def begin_unit(self) -> None:
        self._clauses.clear()
        self._generation += 1
        self._without_work = True

    def report_implemented(self) -> None:
        self._without_work = False

    def report_reviewed(self) -> None:
        self._without_work = True

    def add(self, clause: str) -> None:
        self._clauses.append(clause)

    def drain(self) -> tuple[str, ...]:
        drained = tuple(self._clauses)
        self._clauses.clear()
        return drained


class EntryLoopFunctions:
    def __init__(
        self,
        row: LoopRow,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        commit_wrapper: Path,
        push_script: Path,
        observations: Observations,
        narrate: Callable[[str], None],
        notes: UnitNotes,
        on_committed: Callable[[str], None] = lambda _label: None,
        on_picked: Callable[[str], None] = lambda _label: None,
        review_limit: Callable[[ReadinessEntry, int], str | None] | None = None,
        leave_out: Callable[[], str | None] = lambda: None,
        picked: tuple[str, str] | None = None,
    ) -> None:
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._wrapper = commit_wrapper
        self._push_script = push_script
        self._observations = observations
        self._narrate = narrate
        self._notes = notes
        self._on_committed = on_committed
        self._on_picked = on_picked
        self._review_limit = review_limit
        self._leave_out = leave_out
        self._picked = picked
        self._committed_since_pick = False

    @property
    def picked(self) -> tuple[str, str] | None:
        """The word and id of the entry `pick_entry` last answered `next` for."""
        return self._picked

    def provides(self, function: str) -> bool:
        return function in FUNCTIONS

    async def run(self, call: Call) -> NodeResult:
        if call.function not in FUNCTIONS:
            raise LookupError(f"EntryLoopFunctions provides no function '{call.function}'")
        try:
            return await self._run(call)
        except PushPointError:
            raise
        except (CommitPointError, RecordError) as error:
            return commit_failure(error)

    async def _run(self, call: Call) -> NodeResult:
        if call.function == PUSH_BRANCH:
            pushed = await push_branch(self._push_script, self._repo_root)
            return push_outcome(pushed, self._observations)
        if call.function == FLIP_ROW_ENTRY:
            return await self._flip_row_entry(call)
        if call.function == COMMIT_REVIEW:
            return await self._commit_review(call)
        if call.function == COMMIT_QUESTIONS:
            return await self._commit_questions(call)
        if call.function == FLIP_META_ENTRY:
            return await self._flip_meta_entry(call)
        entry = self._open_unit()
        if call.function == PICK_ENTRY:
            return self._pick(entry)
        if entry is None:
            return Failed(
                "agent", f"{call.function} at '{call.node}': {self._index()} has no [ ] entry"
            )
        if call.function == ADVANCE_LAYER:
            if call.counters.get(LAYER_COUNTER, 0) + 1 < len(entry.layers):
                return Completed(MORE_LAYERS_OUTCOME)
            return Completed(LAST_LAYER_OUTCOME)
        if call.function == CHECK_REVIEW_LIMIT:
            return self._check_review_limit(call, entry)
        return await self._commit(entry)

    def _pick(self, entry: ReadinessEntry | None) -> NodeResult:
        if entry is None:
            return Completed(DONE_OUTCOME)
        label = unit_label(self._row, entry)
        if self._committed_since_pick and self._picked == (entry.word, entry.id):
            return Failed("agent", f"{label} is still [ ] after its commit: the entry never ticked")
        if not entry.layers:
            return Failed("agent", f"{label} in {self._index()} carries no layer tag")
        known = {layer.name for layer in read_config(self._repo_root).layers}
        unknown = [layer for layer in entry.layers if layer not in known]
        if unknown:
            return Failed(
                "agent",
                f"{label} in {self._index()} names layer '{unknown[0]}', which "
                "devscene.config.json's layers lack",
            )
        self._picked = (entry.word, entry.id)
        self._committed_since_pick = False
        self._notes.begin_unit()
        self._on_picked(park_unit(self._row, entry))
        return Completed(NEXT_OUTCOME)

    def _check_review_limit(self, call: Call, entry: ReadinessEntry) -> NodeResult:
        if self._review_limit is None:
            return Failed(
                "agent",
                f"{CHECK_REVIEW_LIMIT} at '{call.node}': row {self._row.row} has no review limit",
            )
        spent = self._review_limit(entry, call.counters.get(LAYER_COUNTER, 0))
        if spent is None:
            return Completed(WITHIN_OUTCOME)
        return Completed(SPENT_OUTCOME, spent)

    async def _commit(self, entry: ReadinessEntry) -> NodeResult:
        row = self._row
        findings = (
            None
            if row.findings_folder is None
            else loop_path(
                row.findings_folder,
                state_dir=self._state_dir,
                branch=self._branch,
                k=entry.id,
                n=str(entry.position),
            )
        )
        prefix, type_stated = self._commit_prefix(entry)
        try:
            result = await commit_unit(
                self._wrapper,
                self._repo_root,
                row.commit_unit,
                plan=self._index(),
                unit_id=entry.id,
                findings=findings,
                prefix=prefix,
                require_work=self._notes.require_work,
                leave_out=self._leave_out(),
            )
        except CommitNoWorkError as error:
            self._notes.drain()
            self._narrate(_NO_WORK_LINE.format(label=unit_label(row, entry)))
            return Completed(NO_WORK_OUTCOME, str(error))
        self._committed_since_pick = True
        outcome = commit_outcome(
            unit_landed_wrong_reason(result, word=entry.word, unit_id=entry.id)
        )
        if outcome.outcome == COMMITTED_OUTCOME:
            self._on_committed(park_unit(row, entry))
            clauses: list[str] = []
            if result.plan_flipped is not None and result.plan_flipped.startswith(
                ALREADY_FLIPPED_PREFIX
            ):
                clauses.append(f"{PLAN_FLIPPED_KEY}: {result.plan_flipped}")
            if result.staged is not None:
                clauses.append(f"{STAGED_KEY}: {result.staged}")
            if result.index_sync is not None:
                clauses.append(f"{INDEX_SYNC_KEY}: {result.index_sync}")
            clauses.extend(self._notes.drain())
            if not type_stated:
                clauses.append(_COMMIT_TYPE_NOT_STATED)
            sha = result.commit_sha or _NOT_REPORTED
            line = f"{unit_label(row, entry)} committed: {sha} {result.subject or ''}".rstrip()
            self._narrate(_CLAUSE_SEPARATOR.join([line, *clauses]))
        return outcome

    def _commit_prefix(self, entry: ReadinessEntry) -> tuple[str | None, bool]:
        """The second value is `False` only when the prefix is the default for an unstated type."""
        row = self._row
        if not row.severity_prefix:
            return None, True
        if read_fix_severity(self._repo_root / self._index(), entry.id) != "should":
            return None, True
        detail = loop_path(
            row.detail_file,
            state_dir=self._state_dir,
            branch=self._branch,
            k=entry.id,
            n=str(entry.position),
        )
        stated = read_commit_type(self._repo_root / detail)
        if stated is None:
            return _DEFAULT_COMMIT_TYPE, False
        return stated, True

    async def _flip_row_entry(self, call: Call) -> NodeResult:
        row = self._row
        prefix = f"{FLIP_ROW_ENTRY} at '{call.node}'"
        ledger_entry = row.ledger_entry
        if ledger_entry is None:
            return Failed("agent", f"{prefix}: row {row.row} owns no ledger entry")
        if self._open_unit() is not None:
            return Failed("agent", f"{prefix}: {self._index()} keeps a [ ] entry")
        return await self._flip(ledger_entry)

    async def _flip(self, ledger_entry: str) -> NodeResult:
        await asyncio.to_thread(
            flip_ledger_entry, self._repo_root, self._state_dir, self._branch, ledger_entry
        )
        result = await commit_artifact(
            self._wrapper, self._repo_root, "ledger-flip", entry=ledger_entry, push=False
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            sha = result.commit_sha or _NOT_REPORTED
            line = (
                f"{self._row.row}: ledger entry {ledger_entry} ticked: {sha} {result.subject or ''}"
            )
            self._narrate(line.rstrip())
        return outcome

    async def _commit_review(self, call: Call) -> NodeResult:
        row = self._row
        prefix = f"{COMMIT_REVIEW} at '{call.node}'"
        generator = row.generator
        if generator is None:
            return Failed("agent", f"{prefix}: row {row.row} has no review generator")
        index = self._index()
        if not (self._repo_root / index).is_file():
            return Failed("agent", f"{prefix}: the review wrote no {index}")
        result = await commit_review_file(
            self._wrapper,
            self._repo_root,
            plan=index,
            flip=generator.review_entry,
            extra=meta_folder(generator, state_dir=self._state_dir, branch=self._branch),
            leave_out=self._leave_out(),
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=generator.review_entry))
        if outcome.outcome == COMMITTED_OUTCOME:
            self._on_committed(generator.label)
            sha = result.commit_sha or _NOT_REPORTED
            line = (
                f"{row.row}: {generator.label} committed with {generator.review_entry} ticked: "
                f"{sha} {result.subject or ''}"
            )
            self._narrate(line.rstrip())
        return outcome

    async def _commit_questions(self, call: Call) -> NodeResult:
        row = self._row
        prefix = f"{COMMIT_QUESTIONS} at '{call.node}'"
        generator = row.generator
        if generator is None or generator.questions_origin is None:
            return Failed("agent", f"{prefix}: row {row.row} has no question park")
        index = self._index()
        if not (self._repo_root / index).is_file():
            return Failed("agent", f"{prefix}: no {index} to commit")
        result = await commit_review_file(
            self._wrapper,
            self._repo_root,
            plan=index,
            flip=None,
            extra=meta_folder(generator, state_dir=self._state_dir, branch=self._branch),
            leave_out=self._leave_out(),
        )
        outcome = commit_outcome(landed_wrong_reason(result, flip=None))
        if outcome.outcome == COMMITTED_OUTCOME:
            self._on_committed(generator.label)
            sha = result.commit_sha or _NOT_REPORTED
            line = (
                f"{row.row}: {generator.label} committed before its questions park: "
                f"{sha} {result.subject or ''}"
            )
            self._narrate(line.rstrip())
        return outcome

    async def _flip_meta_entry(self, call: Call) -> NodeResult:
        row = self._row
        prefix = f"{FLIP_META_ENTRY} at '{call.node}'"
        generator = row.generator
        if generator is None or generator.meta is None:
            return Failed("agent", f"{prefix}: row {row.row} has no meta-review")
        marks = {
            entry.id: entry.mark
            for entry in read_ledger_entries(self._repo_root, self._state_dir, self._branch)
        }
        if marks.get(generator.review_entry) not in RESOLVED_VALUES:
            return Failed("agent", f"{prefix}: {generator.review_entry} is still [ ]")
        return await self._flip(generator.meta.entry)

    def _open_unit(self) -> ReadinessEntry | None:
        return open_unit(
            self._row, repo_root=self._repo_root, state_dir=self._state_dir, branch=self._branch
        )

    def _index(self) -> str:
        return loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)


class UnitBoundary:
    def __init__(self, row: LoopRow, *, repo_root: Path, state_dir: str, branch: str) -> None:
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch

    def seconds(self, pending: Sequence[Dispatch | Call]) -> float | None:
        if len(pending) != 1:
            return None
        member = pending[0]
        if isinstance(member, Dispatch) and member.node in (GENERATE_NODE, ANSWER_NODE):
            generator = self._row.generator
            if generator is not None and generator.meta is not None:
                return DISPATCH_SECONDS * 2 + CALL_SECONDS
            return DISPATCH_SECONDS + CALL_SECONDS
        if not isinstance(member, Call) or member.node != PICK_NODE:
            return None
        try:
            entry = open_unit(
                self._row, repo_root=self._repo_root, state_dir=self._state_dir, branch=self._branch
            )
        except RecordError:
            return CALL_SECONDS
        if entry is None:
            return CALL_SECONDS
        review = 2 if self._row.findings_folder is not None else 1
        return len(entry.layers) * DISPATCH_SECONDS * review + CALL_SECONDS
