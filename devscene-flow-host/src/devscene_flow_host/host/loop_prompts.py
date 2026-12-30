"""`LoopPromptBuilder`, the per-entry loop's `AgentPromptBuilder`; `FindingsMemory`, each layer's
last review `FAIL` findings file; and `EntryLoopExecutor`, the `graphscene.Executor` over the
inner one that narrates each dispatch and carries the implementer's return into `UnitNotes`.

The rule:
- Each prompt is built from the readiness index's first open entry and the `layer` and
  `iteration` counters the `Dispatch` carries: the unit's layer is
  `entry.layers[counters[LAYER_COUNTER]]` and its `LayerConfig` the `devscene.config.json` row of
  that name. The text is a `loop_templates/` file beside this module, read through
  `importlib.resources` less its one trailing newline: `layer-reviewer` takes `review.md`;
  `layer-implementer` takes `implement.md` at iteration 0 and `fix.md` above it, with
  `<findings_file>` the `FindingsMemory` entry for that layer, or with none
  `LayerReviews.latest`'s, when `reviews` is given. `act_on_loop_exit`'s three park
  bodies are `escalation_park.md`, with `review_limit.md`, a row's `park_note` file and
  `escalation_question.md` or `workflow_change_question.md` inside it,
  `refused_park.md` and `users_files_park.md`, and `host/loop_answers.py`'s notes are
  `answered_escalation.md`, each rendered the same way. A fix iteration
  with neither findings file, a reviewer dispatch on a row with no findings folder, no open
  entry, a layer counter past the entry's layers, a layer the configuration lacks, and any other
  agent are each a `ValueError`; a `RecordError` propagates.
- `<heading>` is `loop_unit`'s read through `records/unit_heading.py` → `read_unit_heading`: the
  detail file's first `### ` line, or with `heading_in_index` the index's `### <id>. ` line,
  without its `### `. An absent or unreadable heading is a `RecordError`. `<detail_file>` is
  `unit_detail_file`'s: the row's `detail_file` through `loop_path`, or with `detail_in_index` the
  file `records/finding_files.py` → `read_finding_file` finds in the index, whose `RecordError`
  propagates. `<extras>` is `""`, or a
  newline and the row's `implementer_extras` rendered through `loop_path`; with `reviews` given
  and a `latest` review for the layer, a newline and `earlier_review.md` follow, since an
  iteration-0 dispatch over a failed review means its edits were undone. `<context_notes>`, on
  an iteration-0 `layer-implementer` dispatch alone, is `""`, or a newline and what the builder's
  `notes` returns for the unit's `park_unit`; `notes` defaults to always `""`. `<review_index>` is
  `records/round_files.py` → `next_review_index` over the rendered findings folder. The tokens
  are replaced in one pass over the whole text, so a substituted value is never rescanned; every
  other `<…>` stays literal.
- A row with a `generator` takes its reviewer's prompt from the core: at construction the
  `GENERATE_NODE` dispatch node of `graph` names a `promptSource`, read through
  `records/prompt_blocks.py` under `plugin_dir`, whose heading carries exactly one fenced block;
  `graph` or `plugin_dir` `None`, no such node, no `promptSource`, or any other block count is a
  `ValueError`, and a `RecordError` propagates. A generator with a `meta` also cuts `META_NODE`'s
  block, with the same refusals. A `Dispatch` at `GENERATE_NODE` whose agent is the generator's
  is that block with `<default_branch>` the configuration's `default_branch`, `<branch>` the
  branch and each `<name>` of `generator.tokens` its template through `loop_path`, in one pass,
  then — when the builder's `notes` for `generator.label` is non-empty — a newline and those
  notes. No unit is resolved for it.
- On a generator with a `meta`: a `META_NODE` dispatch of `meta.agent` is the meta block with
  each `meta.tokens` name, `<branch>` and `<meta_review_index>` —
  `records/round_files.py` → `next_review_index` over the rendered `meta.folder`, never the loop
  counter. A `REVISE_NODE` dispatch of the generator's agent is `review_revision.md` with
  `<review_noun>`, `<index_path>` the rendered index, `<findings_dir>` its
  `review_findings_dir` and `<findings_file>` `ReviewMemory.findings()`; none recorded is a
  `ValueError`. An `ANSWER_NODE` dispatch of the generator's agent is `review_answers.md` with
  `<park_pairs>` each `answer_pairs()` pair as `<question> + <answer>`, joined by `; `, then the
  `notes` for `generator.label` as `generate` takes them; no pair is a `ValueError`. `revise`
  and `meta` take no notes. `ReviewMemory` holds the last meta `FAIL`'s findings file and the last
  `branch-reviewer` return's questions.
- `ReviewMemory.state` is that findings file, or `None`, as a JSON value, and
  `ReviewMemory.restored` the memory such a state was read from, in a new process. The questions
  are not in it, since the call that records them also parks them. A value `state` does not write
  is a `ValueError` naming the wrong part.
- The heartbeat, the one `[…] → <agent>` line `EntryLoopExecutor` narrates before each dispatch,
  goes to `heartbeat`, or to `narrate` when none is given. Every other line goes to `narrate`.
- `EntryLoopExecutor.run` at `GENERATE_NODE` on a generator with no `meta` resolves no unit: it
  narrates `[<row> · <generator.step> · iter <iteration>] → <agent>` and delegates. A
  `Completed("PASS")` or `Completed("FAIL")` takes the saved-index checks with its `detail`, the
  field `findings_file`, then the entry checks.
- The saved-index checks, with `<index>` the rendered `row.index` and `<named>` the returned path
  made repo-relative: a blank or absent path is `Failed("infra", "<outcome> carries no <field>")`;
  another path is `Failed("agent", "<agent> <outcome> names <named>, not <index>")`; `<index>` not
  a file under `repo_root` is
  `Failed("agent", "<agent> <outcome> named <index> but wrote no file")`. Each is the dispatch's
  own failure, so `commit_review` never runs without its index.
- The entry checks decide from `<index>`'s readiness entries, read through `read_readiness`, whose
  `RecordError` is `Failed("agent", <its message>)`; that the file exists decides nothing. `FAIL`
  over no entry is `Failed("infra", "<agent> FAIL, but <index> lists no finding")`, so the
  reviewer is dispatched again. `PASS` over an entry narrates
  `<phase>: <agent> returned PASS over <index>, which lists a finding; read as FAIL`, `<phase>`
  as the heartbeat spells it, and is `Completed("FAIL", <detail>)`. Any other passes through.
- On a generator with a `meta`, `GENERATE_NODE`, `ANSWER_NODE` and `REVISE_NODE` dispatches of
  the generator's agent, and `META_NODE` of `meta.agent`, resolve no unit. With `<phase>`
  `generator.phase or row.row` and `<i>` the `iteration` counter — the meta-review loop's, per
  the shipped graph — `generate` and `revise` narrate `[<phase> · <generator.step> · iter <i>]`,
  `answer` `[<phase> · <generator.step> · answers · iter <i>]` and `meta`
  `[<phase> · <meta.step> · iter <i>]`, each ending ` → <agent>`, then delegate.
- A writer's return is read against its return document, read through `documents`, with
  `<index>` the rendered `row.index`; `questions` are the document's string `questions` items.
  Without `generator.verdicts`, only `Completed("returned")` is checked: no string `index_path` is
  `Failed("infra", "returned carries no index_path")`; one, made repo-relative, that is not
  `<index>` is `Failed("agent", "<agent> returned names <index_path>, not <index>")`; one naming
  `<index>` when it is not a file is
  `Failed("agent", "<agent> returned named <index> but wrote no file")`. A document carrying
  integer `carried_over`, `skipped_covered` and `skipped_stale` narrates
  `<phase>: Pass 2 reconciliation: carried_over <a>, skipped_covered <b>, skipped_stale <c>`.
  The questions are recorded in `ReviewMemory`, and any make the result
  `Completed("questions", <detail>)`. With `generator.verdicts`, every `Completed` records the
  questions, and `PASS` and `FAIL` alike take the saved-index checks with the document's
  `index_path`; questions then make either `Completed("questions", <detail>)`. With none,
  `generate` and `answer` take the entry checks and `revise` does not: both of its verdicts go to
  `meta`. Any other outcome passes through.
- A meta `Completed("PASS")` or `Completed("FAIL")` with a blank or absent `detail` is
  `Failed("infra", "<outcome> carries no findings_file")`; one whose `detail` names no file is
  `Failed("agent", "<agent> <outcome> named <path> but wrote no file")`, `<path>` repo-relative
  when it sits under `repo_root`. `ReviewMemory` records a `FAIL`'s `<path>` alone, so the
  revision prompt names it as every other dispatch prompt names a path. A `None` memory records
  nothing.
- Elsewhere `EntryLoopExecutor.run` resolves the unit first, and a unit it cannot resolve, one
  whose heading or whose pointer in the index cannot be read included, is
  `Failed("agent", <the cause>)` with nothing dispatched. Otherwise it narrates
  `[<row> · <unit label> · <layer> · iter <iteration>] → <agent>` and delegates. A
  `layer-reviewer` `Completed("FAIL")` records its `detail` for the layer, repo-relative when it
  sits under `repo_root`; one with a blank or absent `detail` becomes
  `Failed("infra", "FAIL carries no findings_file")`, as `host/planning_executor.py` treats it.
- With `reviews` given, a `layer-reviewer` `PASS` or `FAIL` counts only with its review file: a
  blank or absent `detail` is `Failed("infra", "<outcome> carries no findings_file")`, and one that
  is not a file directly in the unit's rendered findings folder is
  `Failed("infra", "<outcome> named <path> but wrote no review file there")`, so the review runs
  again. A `FAIL` that passes is recorded in `FindingsMemory` and `LayerReviews` alike.
- After a `layer-implementer` `Completed`, each string item of the return's `flags` is added to
  `UnitNotes`; a `prohibited` outcome adds `dispositioned: <cause>` and an `already_passing` one
  `already passing: <cause>`. One clause per unit, `plugin/instructions/unit_loop_core.md` →
  `## The unit loop` step 6's *"One clause, one cause"*: the first `dispositioned` clause wins,
  and an `already passing` clause stands only while no layer of the unit was dispositioned — a
  later `dispositioned` clause replaces it. A `park_point_landed` outcome adds
  `park point landed: <cause>` beside any such clause, never entering or replacing it, once per
  unit: the first park-point layer's.
- A `layer-implementer` `Completed("implemented")` calls `UnitNotes.report_implemented`, whether
  or not the return carries a document; no other outcome does, so a unit closed by
  `park_point_landed` commits without `--require-work`. With `reviews` given, a `layer-reviewer`
  `PASS` that counts calls `UnitNotes.report_reviewed`, so a reviewed fix whose change is already
  on the branch commits without it too; a later layer's `implemented` owes work again until that
  layer's own review passes. The one-clause memory is dropped when
  `UnitNotes.generation` moved since it was recorded, so a redo of the same unit starts clean.
- `EntryLoopExecutor.state` is that one-clause memory as JSON values: the kept `dispositioned` or
  `already passing` clause with its unit and outcome, and the unit whose park-point clause was
  added, each `None` when there is none or it was dropped. `restored` is a copy of this executor
  with such a state in place of its own memory, held for the unit its `UnitNotes` has open, so the
  rule spans two calls: restore the notes first. A value `state` does not write is a `ValueError`
  naming the wrong part.

Deliberately not covered:
- Choosing the unit: `host/entry_loop.py` → `first_open_unit`.
- The commit and its progress line: `host/entry_loop.py` → `EntryLoopFunctions`'s
  `commit_entry` function node.
- Which answered escalations reach a unit, and their rendering: `host/loop_answers.py`.
- Which park pairs are pending, and marking them delivered: the `answer_pairs` callable's owner.
- Writing the question park from the recorded questions, and choosing the drive's entry.
"""

import asyncio
import copy
import functools
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from types import MappingProxyType
from typing import Final

from graphscene import Completed, Dispatch, DispatchNode, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.entry_loop import (
    ANSWER_NODE,
    GENERATE_NODE,
    ITERATION_COUNTER,
    LAYER_COUNTER,
    META_NODE,
    QUESTIONS_OUTCOME,
    RETURNED_OUTCOME,
    REVISE_NODE,
    LoopRow,
    MetaReview,
    ReviewGenerator,
    UnitNotes,
    first_open_unit,
    loop_path,
    park_unit,
    review_findings_dir,
    unit_label,
)
from devscene_flow_host.host.layer_reviews import LayerReviews
from devscene_flow_host.records.config import LayerConfig, read_config
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.finding_files import read_finding_file
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks
from devscene_flow_host.records.readiness import ReadinessEntry, read_readiness
from devscene_flow_host.records.review_park import ReviewParkPair
from devscene_flow_host.records.round_files import next_review_index
from devscene_flow_host.records.unit_heading import HEADING_PREFIX, read_unit_heading

LOOP_TEMPLATE_DIRECTORY: Final = "loop_templates"
IMPLEMENT_TEMPLATE: Final = "implement.md"
FIX_TEMPLATE: Final = "fix.md"
EARLIER_REVIEW_TEMPLATE: Final = "earlier_review.md"
REVIEW_TEMPLATE: Final = "review.md"
REVIEW_REVISION_TEMPLATE: Final = "review_revision.md"
REVIEW_ANSWERS_TEMPLATE: Final = "review_answers.md"
ESCALATION_PARK_TEMPLATE: Final = "escalation_park.md"
ESCALATION_QUESTION_TEMPLATE: Final = "escalation_question.md"
WORKFLOW_CHANGE_QUESTION_TEMPLATE: Final = "workflow_change_question.md"
ANSWERED_ESCALATION_TEMPLATE: Final = "answered_escalation.md"
REFUSED_PARK_TEMPLATE: Final = "refused_park.md"
REVIEW_LIMIT_TEMPLATE: Final = "review_limit.md"
USERS_FILES_PARK_TEMPLATE: Final = "users_files_park.md"
FIX_ITEM_NOTE_TEMPLATE: Final = "fix_item_note.md"
IMPLEMENTER_AGENT: Final = "layer-implementer"
REVIEWER_AGENT: Final = "layer-reviewer"
FAIL_OUTCOME: Final = "FAIL"
PASS_OUTCOME: Final = "PASS"
VERDICT_OUTCOMES: Final = (PASS_OUTCOME, FAIL_OUTCOME)
IMPLEMENTED_OUTCOME: Final = "implemented"
PROHIBITED_OUTCOME: Final = "prohibited"
ALREADY_PASSING_OUTCOME: Final = "already_passing"
DISPOSITIONED_PREFIX: Final = "dispositioned: "
ALREADY_PASSING_PREFIX: Final = "already passing: "
PARK_POINT_LANDED_OUTCOME: Final = "park_point_landed"
PARK_POINT_LANDED_PREFIX: Final = "park point landed: "
_CLAUSE_PREFIXES: Final[Mapping[str, str]] = MappingProxyType(
    {
        PROHIBITED_OUTCOME: DISPOSITIONED_PREFIX,
        ALREADY_PASSING_OUTCOME: ALREADY_PASSING_PREFIX,
    }
)
_KEPT_KEY: Final = "kept"
_PARK_POINT_KEY: Final = "park_point"
_UNIT_KEY: Final = "unit"
_OUTCOME_KEY: Final = "outcome"
_CLAUSE_KEY: Final = "clause"
FLAGS_FIELD: Final = "flags"
CAUSE_FIELD: Final = "cause"
DEFAULT_BRANCH_TOKEN: Final = "default_branch"
BRANCH_TOKEN: Final = "branch"
META_REVIEW_INDEX_TOKEN: Final = "meta_review_index"
INDEX_PATH_FIELD: Final = "index_path"
FINDINGS_FILE_FIELD: Final = "findings_file"
QUESTIONS_FIELD: Final = "questions"
PASS_2_FIELDS: Final = ("carried_over", "skipped_covered", "skipped_stale")
PARK_PAIR_JOIN: Final = " + "
PARK_PAIR_SEPARATOR: Final = "; "


@functools.cache
def loop_template(name: str) -> str:
    resource = files("devscene_flow_host.host") / LOOP_TEMPLATE_DIRECTORY / name
    text = resource.read_bytes().decode("utf-8")
    return text.removesuffix("\n")


class FindingsMemory:
    def __init__(self) -> None:
        self._last: dict[str, str] = {}

    def record(self, layer: str, path: str) -> None:
        self._last[layer] = path

    def last(self, layer: str) -> str | None:
        return self._last.get(layer)


class ReviewMemory:
    def __init__(self) -> None:
        self._findings: str | None = None
        self._questions: tuple[str, ...] = ()

    @classmethod
    def restored(cls, state: object) -> "ReviewMemory":
        if state is not None and (not isinstance(state, str) or not state.strip()):
            raise ValueError("the review memory's findings file is neither a path nor null")
        memory = cls()
        memory._findings = state
        return memory

    def state(self) -> str | None:
        return self._findings

    def record_findings(self, path: str) -> None:
        self._findings = path

    def findings(self) -> str | None:
        return self._findings

    def record_questions(self, items: Sequence[str]) -> None:
        self._questions = tuple(items)

    def questions(self) -> tuple[str, ...]:
        return self._questions


@dataclass(frozen=True)
class LoopUnit:
    entry: ReadinessEntry
    layer: LayerConfig
    heading: str
    detail_file: str


def unit_detail_file(
    row: LoopRow, entry: ReadinessEntry, *, repo_root: Path, state_dir: str, branch: str
) -> str:
    if row.detail_in_index:
        index = loop_path(row.index, state_dir=state_dir, branch=branch)
        return read_finding_file(repo_root, index, entry.id)
    k, n = entry.id, str(entry.position)
    return loop_path(row.detail_file, state_dir=state_dir, branch=branch, k=k, n=n)


def loop_unit(
    row: LoopRow, dispatch: Dispatch, *, repo_root: Path, state_dir: str, branch: str
) -> LoopUnit:
    index = loop_path(row.index, state_dir=state_dir, branch=branch)
    entry = first_open_unit(read_readiness(repo_root / index))
    if entry is None:
        raise ValueError(f"{dispatch.agent} at '{dispatch.node}': {index} has no [ ] entry")
    position = dispatch.counters.get(LAYER_COUNTER, 0)
    label = unit_label(row, entry)
    if not 0 <= position < len(entry.layers):
        raise ValueError(f"{label} has no layer at layer counter {position}")
    name = entry.layers[position]
    layer = next((each for each in read_config(repo_root).layers if each.name == name), None)
    if layer is None:
        raise ValueError(f"{label} names layer '{name}', which devscene.config.json's layers lack")
    detail = unit_detail_file(row, entry, repo_root=repo_root, state_dir=state_dir, branch=branch)
    if row.heading_in_index:
        source, prefix = index, f"{HEADING_PREFIX}{entry.id}. "
    else:
        source, prefix = detail, HEADING_PREFIX
    return LoopUnit(entry, layer, read_unit_heading(repo_root / source, prefix), detail)


def render_loop_template(template: str, values: Mapping[str, str]) -> str:
    pattern = re.compile("<(" + "|".join(re.escape(token) for token in values) + ")>")
    return pattern.sub(lambda match: values[match.group(1)], template)


class LoopPromptBuilder:
    def __init__(
        self,
        row: LoopRow,
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        findings: FindingsMemory,
        notes: Callable[[str], str] = lambda _label: "",
        graph: FlowGraph | None = None,
        plugin_dir: Path | None = None,
        review: ReviewMemory | None = None,
        answer_pairs: Callable[[], Sequence[ReviewParkPair]] = lambda: (),
        reviews: LayerReviews | None = None,
    ) -> None:
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._findings = findings
        self._notes = notes
        self._review = review
        self._answer_pairs = answer_pairs
        self._reviews = reviews
        self._generate_block: str | None = None
        self._meta_block: str | None = None
        if row.generator is not None:
            self._generate_block = _node_block(row, graph, plugin_dir, GENERATE_NODE)
            if row.generator.meta is not None:
                self._meta_block = _node_block(row, graph, plugin_dir, META_NODE)

    def __call__(self, dispatch: Dispatch) -> str:
        generator = self._row.generator
        if generator is not None:
            prompt = self._generator_prompt(dispatch, generator)
            if prompt is not None:
                return prompt
        if dispatch.agent not in (IMPLEMENTER_AGENT, REVIEWER_AGENT):
            raise ValueError(f"LoopPromptBuilder builds no prompt for agent '{dispatch.agent}'")
        row = self._row
        unit = loop_unit(
            row, dispatch, repo_root=self._repo_root, state_dir=self._state_dir, branch=self._branch
        )
        entry, layer = unit.entry, unit.layer
        k, n = entry.id, str(entry.position)
        values = {
            "heading": unit.heading,
            "detail_file": unit.detail_file,
            "layer": layer.name,
            "layer_path": layer.path,
            "layer_conventions": layer.conventions,
        }
        if dispatch.agent == REVIEWER_AGENT:
            if row.findings_folder is None:
                raise ValueError(f"row {row.row} has no findings folder for {REVIEWER_AGENT}")
            folder = self._path(row.findings_folder, k, n)
            values["review_first_line"] = row.review_first_line
            values["findings_folder"] = folder
            values["review_index"] = str(next_review_index(self._repo_root / folder))
            return render_loop_template(loop_template(REVIEW_TEMPLATE), values)
        if dispatch.counters.get(ITERATION_COUNTER, 0) == 0:
            extras = row.implementer_extras
            values["extras"] = "\n" + self._path(extras, k, n) if extras else ""
            earlier = self._latest_review(entry, layer.name)
            if earlier is not None:
                values["extras"] += "\n" + render_loop_template(
                    loop_template(EARLIER_REVIEW_TEMPLATE), {"findings_file": earlier}
                )
            notes = self._notes(park_unit(row, entry))
            values["context_notes"] = "\n" + notes if notes else ""
            return render_loop_template(loop_template(IMPLEMENT_TEMPLATE), values)
        findings = self._findings.last(layer.name)
        if findings is None:
            findings = self._latest_review(entry, layer.name)
        if findings is None:
            raise ValueError(
                f"{unit_label(row, entry)} fix iteration on layer '{layer.name}' has no "
                "recorded findings file"
            )
        values["findings_file"] = findings
        return render_loop_template(loop_template(FIX_TEMPLATE), values)

    def _latest_review(self, entry: ReadinessEntry, layer: str) -> str | None:
        return None if self._reviews is None else self._reviews.latest(entry, layer)

    def _generator_prompt(self, dispatch: Dispatch, generator: ReviewGenerator) -> str | None:
        writer = dispatch.agent == generator.agent
        if writer and dispatch.node == GENERATE_NODE and self._generate_block is not None:
            return self._generate_prompt(generator, self._generate_block)
        meta = generator.meta
        if meta is None:
            return None
        if dispatch.node == META_NODE and dispatch.agent == meta.agent:
            if self._meta_block is None:
                return None
            return self._meta_prompt(meta, self._meta_block)
        if writer and dispatch.node == REVISE_NODE:
            return self._revision_prompt(generator)
        if writer and dispatch.node == ANSWER_NODE:
            return self._answers_prompt(generator)
        return None

    def _generate_prompt(self, generator: ReviewGenerator, block: str) -> str:
        values = {
            DEFAULT_BRANCH_TOKEN: read_config(self._repo_root).default_branch,
            BRANCH_TOKEN: self._branch,
        }
        for name, template in generator.tokens:
            values[name] = self._row_path(template)
        return self._with_notes(generator, render_loop_template(block, values))

    def _meta_prompt(self, meta: MetaReview, block: str) -> str:
        values = {name: self._row_path(template) for name, template in meta.tokens}
        values[BRANCH_TOKEN] = self._branch
        folder = self._repo_root / self._row_path(meta.folder)
        values[META_REVIEW_INDEX_TOKEN] = str(next_review_index(folder))
        return render_loop_template(block, values)

    def _revision_prompt(self, generator: ReviewGenerator) -> str:
        findings = None if self._review is None else self._review.findings()
        if findings is None:
            raise ValueError(
                f"row {self._row.row} {REVISE_NODE} dispatch has no recorded meta-review "
                "findings file"
            )
        values = self._index_values(generator)
        values["findings_file"] = findings
        return render_loop_template(loop_template(REVIEW_REVISION_TEMPLATE), values)

    def _answers_prompt(self, generator: ReviewGenerator) -> str:
        pairs = tuple(self._answer_pairs())
        if not pairs:
            raise ValueError(
                f"row {self._row.row} {ANSWER_NODE} dispatch has no pending park answer"
            )
        values = self._index_values(generator)
        values["park_pairs"] = PARK_PAIR_SEPARATOR.join(
            pair.question + PARK_PAIR_JOIN + pair.answer for pair in pairs
        )
        prompt = render_loop_template(loop_template(REVIEW_ANSWERS_TEMPLATE), values)
        return self._with_notes(generator, prompt)

    def _index_values(self, generator: ReviewGenerator) -> dict[str, str]:
        index = self._row_path(self._row.index)
        return {
            "review_noun": generator.review_noun,
            "index_path": index,
            "findings_dir": review_findings_dir(index),
        }

    def _with_notes(self, generator: ReviewGenerator, prompt: str) -> str:
        notes = self._notes(generator.label)
        return prompt + "\n" + notes if notes else prompt

    def _row_path(self, template: str) -> str:
        return loop_path(template, state_dir=self._state_dir, branch=self._branch)

    def _path(self, template: str, k: str, n: str) -> str:
        return loop_path(template, state_dir=self._state_dir, branch=self._branch, k=k, n=n)


def _node_block(
    row: LoopRow, graph: FlowGraph | None, plugin_dir: Path | None, node_name: str
) -> str:
    prefix = f"LoopPromptBuilder: row {row.row} has a review generator"
    if graph is None:
        raise ValueError(f"{prefix} but no graph")
    if plugin_dir is None:
        raise ValueError(f"{prefix} but no plugin directory")
    node = graph.nodes.get(node_name)
    if not isinstance(node, DispatchNode):
        raise ValueError(f"{prefix} but graph '{graph.flow}' has no dispatch node '{node_name}'")
    if node.prompt_source is None:
        raise ValueError(f"{prefix} but dispatch node '{node_name}' declares no promptSource")
    source = parse_prompt_source(node.prompt_source)
    blocks = read_prompt_blocks(plugin_dir, source)
    if len(blocks) != 1:
        raise ValueError(
            f"{prefix} but the heading '{source.heading}' carries {len(blocks)} fenced block(s) "
            f"in '{source.document}', where node '{node_name}' needs 1"
        )
    return blocks[0]


class EntryLoopExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        row: LoopRow,
        repo_root: Path,
        state_dir: str,
        branch: str,
        notes: UnitNotes,
        findings: FindingsMemory,
        documents: Callable[[str], Mapping[str, object] | None],
        narrate: Callable[[str], None],
        review: ReviewMemory | None = None,
        reviews: LayerReviews | None = None,
        heartbeat: Callable[[str], None] | None = None,
    ) -> None:
        self._inner = inner
        self._row = row
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._branch = branch
        self._notes = notes
        self._findings = findings
        self._documents = documents
        self._narrate = narrate
        self._say_heartbeat = narrate if heartbeat is None else heartbeat
        self._review = review
        self._reviews = reviews
        self._clause_unit: tuple[str, str, int] | None = None
        self._clause: tuple[str, str] | None = None
        self._park_clause_unit: tuple[str, str, int] | None = None

    def state(self) -> dict[str, object]:
        generation = self._notes.generation
        kept: dict[str, object] | None = None
        if (
            self._clause_unit is not None
            and self._clause is not None
            and self._clause_unit[2] == generation
        ):
            outcome, clause = self._clause
            kept = {
                _UNIT_KEY: list(self._clause_unit[:2]),
                _OUTCOME_KEY: outcome,
                _CLAUSE_KEY: clause,
            }
        park_point: list[str] | None = None
        if self._park_clause_unit is not None and self._park_clause_unit[2] == generation:
            park_point = list(self._park_clause_unit[:2])
        return {_KEPT_KEY: kept, _PARK_POINT_KEY: park_point}

    def restored(self, state: object) -> "EntryLoopExecutor":
        if not isinstance(state, dict) or set(state) != {_KEPT_KEY, _PARK_POINT_KEY}:
            raise ValueError("the clause memory's keys are not kept and park_point")
        kept, park_point = state[_KEPT_KEY], state[_PARK_POINT_KEY]
        generation = self._notes.generation
        clause_unit: tuple[str, str, int] | None = None
        clause: tuple[str, str] | None = None
        if kept is not None:
            if not isinstance(kept, dict) or set(kept) != {_UNIT_KEY, _OUTCOME_KEY, _CLAUSE_KEY}:
                raise ValueError("the kept clause's keys are not unit, outcome and clause")
            clause_unit = (*state_unit(kept[_UNIT_KEY], "the kept clause's unit"), generation)
            clause = _state_clause(kept[_OUTCOME_KEY], kept[_CLAUSE_KEY])
        park_clause_unit: tuple[str, str, int] | None = None
        if park_point is not None:
            park_clause_unit = (*state_unit(park_point, "the park point's unit"), generation)
        executor = copy.copy(self)
        executor._clause_unit, executor._clause = clause_unit, clause
        executor._park_clause_unit = park_clause_unit
        return executor

    async def run(self, dispatch: Dispatch) -> NodeResult:
        generator = self._row.generator
        if generator is not None:
            meta = generator.meta
            if meta is None:
                if dispatch.node == GENERATE_NODE:
                    return await self._generate(dispatch, generator)
            elif dispatch.node == META_NODE and dispatch.agent == meta.agent:
                return await self._meta(dispatch, generator, meta)
            elif dispatch.agent == generator.agent and dispatch.node in (
                GENERATE_NODE,
                ANSWER_NODE,
                REVISE_NODE,
            ):
                return await self._writer(dispatch, generator)
        try:
            unit = await asyncio.to_thread(
                loop_unit,
                self._row,
                dispatch,
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
            )
        except (RecordError, ValueError) as error:
            return Failed("agent", str(error))
        entry, layer = unit.entry, unit.layer
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        self._say_heartbeat(
            f"[{self._row.row} · {unit_label(self._row, entry)} · {layer.name} · iter "
            f"{iteration}] → {dispatch.agent}"
        )
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed):
            return result
        if (
            self._reviews is not None
            and dispatch.agent == REVIEWER_AGENT
            and result.outcome in VERDICT_OUTCOMES
        ):
            return self._checked_review(self._reviews, entry, layer.name, result)
        if dispatch.agent == REVIEWER_AGENT and result.outcome == FAIL_OUTCOME:
            detail = result.detail
            if detail is None or not detail.strip():
                return Failed("infra", f"{FAIL_OUTCOME} carries no {FINDINGS_FILE_FIELD}")
            self._findings.record(layer.name, self._repo_relative(detail))
        elif dispatch.agent == IMPLEMENTER_AGENT:
            if result.outcome == IMPLEMENTED_OUTCOME:
                self._notes.report_implemented()
            self._note(entry, result.outcome, self._documents(dispatch.node))
        return result

    def _checked_review(
        self, reviews: LayerReviews, entry: ReadinessEntry, layer: str, result: Completed
    ) -> NodeResult:
        outcome, detail = result.outcome, result.detail
        if detail is None or not detail.strip():
            return Failed("infra", f"{outcome} carries no {FINDINGS_FILE_FIELD}")
        folder = loop_path(
            self._row.findings_folder or "",
            state_dir=self._state_dir,
            branch=self._branch,
            k=entry.id,
            n=str(entry.position),
        )
        path = self._repo_root / detail
        # Resolved, so a root reached through a symlink still matches.
        in_folder = path.parent.resolve() == (self._repo_root / folder).resolve()
        if not in_folder or not path.is_file():
            named = self._repo_relative(detail)
            return Failed("infra", f"{outcome} named {named} but wrote no review file there")
        if outcome == FAIL_OUTCOME:
            file = (Path(folder) / path.name).as_posix()
            self._findings.record(layer, file)
            reviews.record(entry, layer, file)
        elif outcome == PASS_OUTCOME:
            self._notes.report_reviewed()
        return result

    async def _generate(self, dispatch: Dispatch, generator: ReviewGenerator) -> NodeResult:
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        self._say_heartbeat(
            f"[{self._row.row} · {generator.step} · iter {iteration}] → {dispatch.agent}"
        )
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed) or result.outcome not in VERDICT_OUTCOMES:
            return result
        index = loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)
        failed = self._saved_index_failure(
            dispatch.agent, result.outcome, FINDINGS_FILE_FIELD, result.detail, index
        )
        if failed is not None:
            return failed
        return await self._against_entries(dispatch.agent, result, index, self._row.row)

    def _saved_index_failure(
        self, agent: str, outcome: str, field: str, path: object, index: str
    ) -> Failed | None:
        if not isinstance(path, str) or not path.strip():
            return Failed("infra", f"{outcome} carries no {field}")
        named = self._repo_relative(path)
        if named != index:
            return Failed("agent", f"{agent} {outcome} names {named}, not {index}")
        if not (self._repo_root / index).is_file():
            return Failed("agent", f"{agent} {outcome} named {index} but wrote no file")
        return None

    async def _against_entries(
        self, agent: str, result: Completed, index: str, phase: str
    ) -> NodeResult:
        try:
            entries = await asyncio.to_thread(read_readiness, self._repo_root / index)
        except RecordError as error:
            return Failed("agent", str(error))
        if result.outcome == FAIL_OUTCOME and not entries:
            return Failed("infra", f"{agent} {FAIL_OUTCOME}, but {index} lists no finding")
        if result.outcome == PASS_OUTCOME and entries:
            self._narrate(
                f"{phase}: {agent} returned {PASS_OUTCOME} over {index}, which lists a finding; "
                f"read as {FAIL_OUTCOME}"
            )
            return Completed(FAIL_OUTCOME, result.detail)
        return result

    def _heartbeat(self, generator: ReviewGenerator, step: str, dispatch: Dispatch) -> None:
        phase = generator.phase or self._row.row
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        answers = " · answers" if dispatch.node == ANSWER_NODE else ""
        self._say_heartbeat(f"[{phase} · {step}{answers} · iter {iteration}] → {dispatch.agent}")

    async def _writer(self, dispatch: Dispatch, generator: ReviewGenerator) -> NodeResult:
        self._heartbeat(generator, generator.step, dispatch)
        result = await self._inner.run(dispatch)
        if generator.verdicts:
            return await self._verdict(dispatch, generator, result)
        if not isinstance(result, Completed) or result.outcome != RETURNED_OUTCOME:
            return result
        agent = dispatch.agent
        index = loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)
        document: Mapping[str, object] = self._documents(dispatch.node) or {}
        index_path = document.get(INDEX_PATH_FIELD)
        if not isinstance(index_path, str) or not index_path.strip():
            return Failed("infra", f"{RETURNED_OUTCOME} carries no {INDEX_PATH_FIELD}")
        named = self._repo_relative(index_path)
        if named != index:
            return Failed("agent", f"{agent} {RETURNED_OUTCOME} names {named}, not {index}")
        if not (self._repo_root / index).is_file():
            return Failed("agent", f"{agent} {RETURNED_OUTCOME} named {index} but wrote no file")
        counts = [document.get(field) for field in PASS_2_FIELDS]
        if all(isinstance(count, int) and not isinstance(count, bool) for count in counts):
            carried, covered, stale = counts
            self._narrate(
                f"{generator.phase or self._row.row}: Pass 2 reconciliation: "
                f"carried_over {carried}, skipped_covered {covered}, skipped_stale {stale}"
            )
        questions = self._questions(document)
        if questions:
            return Completed(QUESTIONS_OUTCOME, result.detail)
        return result

    async def _verdict(
        self, dispatch: Dispatch, generator: ReviewGenerator, result: NodeResult
    ) -> NodeResult:
        if not isinstance(result, Completed):
            return result
        document: Mapping[str, object] = self._documents(dispatch.node) or {}
        questions = self._questions(document)
        if result.outcome not in VERDICT_OUTCOMES:
            return result
        index = loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)
        index_path = document.get(INDEX_PATH_FIELD)
        failed = self._saved_index_failure(
            dispatch.agent, result.outcome, INDEX_PATH_FIELD, index_path, index
        )
        if failed is not None:
            return failed
        if questions:
            return Completed(QUESTIONS_OUTCOME, result.detail)
        if dispatch.node == REVISE_NODE:
            return result
        phase = generator.phase or self._row.row
        return await self._against_entries(dispatch.agent, result, index, phase)

    def _questions(self, document: Mapping[str, object]) -> tuple[str, ...]:
        listed = document.get(QUESTIONS_FIELD)
        questions = (
            tuple(item for item in listed if isinstance(item, str))
            if isinstance(listed, list | tuple)
            else ()
        )
        if self._review is not None:
            self._review.record_questions(questions)
        return questions

    async def _meta(
        self, dispatch: Dispatch, generator: ReviewGenerator, meta: MetaReview
    ) -> NodeResult:
        self._heartbeat(generator, meta.step, dispatch)
        result = await self._inner.run(dispatch)
        if not isinstance(result, Completed) or result.outcome not in VERDICT_OUTCOMES:
            return result
        detail = result.detail
        if detail is None or not detail.strip():
            return Failed("infra", f"{result.outcome} carries no {FINDINGS_FILE_FIELD}")
        named = self._repo_relative(detail)
        if not (self._repo_root / named).is_file():
            return Failed(
                "agent", f"{dispatch.agent} {result.outcome} named {named} but wrote no file"
            )
        if result.outcome == FAIL_OUTCOME and self._review is not None:
            self._review.record_findings(named)
        return result

    def _repo_relative(self, detail: str) -> str:
        path = Path(detail)
        if path.is_absolute() and path.is_relative_to(self._repo_root):
            return path.relative_to(self._repo_root).as_posix()
        return detail

    def _note(
        self, entry: ReadinessEntry, outcome: str, document: Mapping[str, object] | None
    ) -> None:
        if document is None:
            return
        flags = document.get(FLAGS_FIELD)
        if isinstance(flags, list | tuple):
            for item in flags:
                if isinstance(item, str):
                    self._notes.add(item)
        cause = document.get(CAUSE_FIELD)
        if outcome == PARK_POINT_LANDED_OUTCOME and isinstance(cause, str):
            park_unit_key = (entry.word, entry.id, self._notes.generation)
            if self._park_clause_unit != park_unit_key:
                self._park_clause_unit = park_unit_key
                self._notes.add(PARK_POINT_LANDED_PREFIX + cause)
            return
        if outcome not in _CLAUSE_PREFIXES or not isinstance(cause, str):
            return
        unit = (entry.word, entry.id, self._notes.generation)
        if self._clause_unit != unit:
            self._clause_unit, self._clause = unit, None
        clause = _CLAUSE_PREFIXES[outcome] + cause
        if self._clause is None:
            self._notes.add(clause)
            self._clause = (outcome, clause)
            return
        kept_outcome, kept = self._clause
        if kept_outcome == ALREADY_PASSING_OUTCOME and outcome == PROHIBITED_OUTCOME:
            remaining = list(self._notes.drain())
            if kept in remaining:
                remaining.remove(kept)
            for item in remaining:
                self._notes.add(item)
            self._notes.add(clause)
            self._clause = (outcome, clause)


def state_unit(value: object, name: str) -> tuple[str, str]:
    if isinstance(value, list) and len(value) == 2:
        word, unit_id = value
        if isinstance(word, str) and isinstance(unit_id, str):
            return word, unit_id
    raise ValueError(f"{name} is not a word and an id")


def _state_clause(outcome: object, clause: object) -> tuple[str, str]:
    if not isinstance(outcome, str) or outcome not in _CLAUSE_PREFIXES:
        raise ValueError("the kept clause's outcome is unknown")
    if not isinstance(clause, str) or not clause.startswith(_CLAUSE_PREFIXES[outcome]):
        raise ValueError(f"the kept clause's text is not one of {outcome}")
    return outcome, clause
