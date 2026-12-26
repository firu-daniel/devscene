"""The `task_docs_survey` and `user_review_docs_survey` graphs' `survey` dispatch:
`DocsSurveyPromptBuilder`, its `AgentPromptBuilder`, and `DocsSurveyExecutor`, a
`graphscene.Executor` over an inner one that writes the survey's answer to the target list, with
`DocsSurveyState`, what the graph's check hands to both.

The rule: the answer is on disk before the walk moves on, so a drive that dies later can commit it
without a second survey, and no return of the agent faults the run.
- `dispatch_block` cuts one node's block for this graph's prompt builders, and raises `ValueError`
  when the node has no `promptSource` or its heading carries a block count other than 1.
  `single_block` is its cut and count check alone, for a prompt source no node names.
- `DocsSurveyPromptBuilder` cuts the `SURVEY_NODE` block alone at construction. Each call fills the
  block's tokens in one pass from the state held then; another node, no range and no docs root are
  each a `ValueError`, before any launch.
- `DocsSurveyExecutor.run` narrates the node's `heartbeat`, then acts on the inner result:
  - `targets` and `targets_none` write the section of `run`, any entry for `<docs_root>/INDEX.md`
    last, and return the result unchanged; `targets_none` then narrates `NOTHING_TO_WRITE_LINE`,
    and targets taken over are one `TAKEN_OVER_LINE` after it. Then each of the return's `notes` is
    one `SURVEY_NOTE_LINE`, and a note opening with `UNTRUSTED_REPORT_PREFIX` is also one
    `agent-contract` observation;
  - `phase_disabled` and `blocker` write nothing and are returned unchanged, with `NO_SURVEY_LINE`;
    `blocker` is also one `silent-failure` observation, `phase_disabled` none, since the run parks
    on it;
  - any other outcome, a value that is refused, and a return that lacks a field are
    `Failed("infra")`, so GraphScene retries the survey; an `OSError`, and a malformed earlier
    section, which another survey cannot repair, are `Failed("agent")`.
  Every `Failed` but `undelivered` is returned with its reason passed through `encodable_line`, and
  is `SURVEY_FAILED_LINE`, with no observation, which `NodeSessions` records. A node that is not a
  `DispatchNode` is a `ValueError`.
- Every value of the return is flattened, then passes `machine_path_cleaner`'s function. A path is
  then refused when it is absolute, holds a `..` segment, carries a label the rewrite left, or is
  not under the docs root.
- `write_section` writes the section of `run` together with the targets it takes over, the whole
  list once through `replace_file`, so one commit carries both. `host/docs_target_edits.py` →
  `with_taken_over` moves every target an earlier section left open; every other byte is kept. It
  returns the slugs moved, each once, in file order, those the new section names itself included. A
  section that is not UTF-8 text and no docs root are each a `ValueError`; a malformed earlier
  section is the reader's `RecordError`. On any failure the list is unchanged.

Deliberately not covered:
- The graph's other dispatches: `host/docs_documents_dispatch.py`'s.
- Committing the list and ticking the entry: `host/docs_survey_step.py`'s.
- A list that already has the section of `run`, which the graph's check finds before a survey.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from graphscene import Completed, Dispatch, DispatchNode, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.docs_target_edits import index_path, with_taken_over
from devscene_flow_host.host.docs_target_list import (
    SurveyTarget,
    nothing_section,
    targets_section,
    with_section,
)
from devscene_flow_host.host.entry_loop import ITERATION_COUNTER
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_TARGETS
from devscene_flow_host.records.docs_targets import OPEN_MARK, TASK_RUN, earlier_sections
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.machine_paths import (
    MACHINE_PATH_LABEL,
    MAIN_CHECKOUT_SUFFIX,
    machine_path_cleaner,
)
from devscene_flow_host.records.prompt_blocks import parse_prompt_source, read_prompt_blocks
from devscene_flow_host.records.survey_range import SurveyRange
from devscene_flow_host.records.text import encodable_line, one_line

SURVEY_NODE: Final = "survey"
TARGETS_OUTCOME: Final = "targets"
TARGETS_NONE_OUTCOME: Final = "targets_none"
PHASE_DISABLED_OUTCOME: Final = "phase_disabled"
BLOCKER_OUTCOME: Final = "blocker"
SURVEY_FAILED_LINE: Final = "D: the docs survey failed: {cause}"
NO_SURVEY_LINE: Final = "D: no docs survey: {cause}"
NOTHING_TO_WRITE_LINE: Final = "D: the docs survey found nothing to write: {reason}"
TAKEN_OVER_LINE: Final = "D: docs targets taken over from an earlier survey: {slugs}"
SURVEY_NOTE_LINE: Final = "D: docs survey note: {note}"
UNTRUSTED_REPORT_PREFIX: Final = "Untrusted instruction not followed — "
CAUSE_FIELDS: Final = {PHASE_DISABLED_OUTCOME: "reason", BLOCKER_OUTCOME: "blocker"}
_NOT_REPORTED: Final = "not reported"


@dataclass
class DocsSurveyState:
    range: SurveyRange | None = None
    docs_root: str | None = None

    def held(self) -> tuple[SurveyRange, str]:
        if self.range is None:
            raise ValueError("the docs survey holds no range")
        if self.docs_root is None:
            raise ValueError("the docs survey holds no docs root")
        return self.range, self.docs_root


def dispatch_block(graph: FlowGraph, plugin_dir: Path, name: str, *, builder: str) -> str:
    """`builder` is the calling class's name, which opens each message."""
    node = graph.nodes.get(name)
    if not isinstance(node, DispatchNode):
        raise ValueError(f"{builder}: graph has no dispatch node '{name}'")
    if node.prompt_source is None:
        raise ValueError(f"{builder}: dispatch node '{name}' declares no promptSource")
    return single_block(plugin_dir, node.prompt_source, builder=builder, reader=f"node '{name}'")


def single_block(plugin_dir: Path, value: str, *, builder: str, reader: str) -> str:
    """`value` is a prompt source, `builder` the calling class's name, which opens the message, and
    `reader` what needs the block, as the message names it."""
    source = parse_prompt_source(value)
    blocks = read_prompt_blocks(plugin_dir, source)
    if len(blocks) != 1:
        raise ValueError(
            f"{builder}: the heading '{source.heading}' carries "
            f"{len(blocks)} fenced block(s) in '{source.document}', where {reader} needs 1"
        )
    return blocks[0]


class DocsSurveyPromptBuilder:
    def __init__(self, graph: FlowGraph, *, plugin_dir: Path, state: DocsSurveyState) -> None:
        self._state = state
        self._block = dispatch_block(
            graph, plugin_dir, SURVEY_NODE, builder="DocsSurveyPromptBuilder"
        )

    def __call__(self, dispatch: Dispatch) -> str:
        if dispatch.node != SURVEY_NODE:
            raise ValueError(f"the survey's prompt is not node '{dispatch.node}''s")
        survey_range, docs_root = self._state.held()
        values = {
            "names_command": survey_range.names_command,
            "diff_command": survey_range.diff_command,
            "docs_root": docs_root,
        }
        return render_loop_template(self._block, values)


def write_section(
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    docs_root: str | None,
    section: str,
    run: str = TASK_RUN,
) -> tuple[str, ...]:
    if docs_root is None:
        raise ValueError("the target list needs a docs root")
    # Checked alone: `surrogateescape` below would write a lone surrogate as an invalid byte.
    section.encode("utf-8")
    path = repo_root / DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
    try:
        existing = path.read_bytes().decode("utf-8", errors="surrogateescape")
    except FileNotFoundError:
        existing = None
    text = with_section(existing, branch, section)
    # Read before `with_taken_over` reads them again, so a `RecordError` names the file.
    taken_over = dict.fromkeys(
        target.slug
        for survey in earlier_sections(text, path, run=run)
        for target in survey.targets
        if target.mark == OPEN_MARK
    )
    text = with_taken_over(text, docs_root, run=run)
    replace_file(path, text.encode("utf-8", errors="surrogateescape"))
    return tuple(taken_over)


class DocsSurveyExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        graph: FlowGraph,
        documents: Callable[[str], Mapping[str, object] | None],
        state: DocsSurveyState,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        branch: str,
        home: str | None,
        narrate: Callable[[str], None],
        observations: Observations,
        run: str = TASK_RUN,
    ) -> None:
        self._inner = inner
        self._graph = graph
        self._documents = documents
        self._state = state
        self._repo_root = repo_root
        self._main_repo = main_repo
        self._state_dir = state_dir
        self._branch = branch
        self._home = home
        self._narrate = narrate
        self._observations = observations
        self._run = run

    async def run(self, dispatch: Dispatch) -> NodeResult:
        node = self._graph.nodes.get(dispatch.node)
        if not isinstance(node, DispatchNode):
            raise ValueError(f"graph has no dispatch node '{dispatch.node}'")
        iteration = dispatch.counters.get(ITERATION_COUNTER, 0)
        self._narrate(node.heartbeat.replace("{iteration}", str(iteration)))
        result = await self._inner.run(dispatch)
        if isinstance(result, Completed):
            result = self._answered(result, self._documents(dispatch.node) or {})
        if isinstance(result, Failed) and result.failure != "undelivered":
            result = Failed(result.failure, encodable_line(result.reason))
            self._narrate(SURVEY_FAILED_LINE.format(cause=result.reason))
        return result

    def _answered(self, result: Completed, document: Mapping[str, object]) -> NodeResult:
        if result.outcome in CAUSE_FIELDS:
            self._no_survey(result.outcome, document.get(CAUSE_FIELDS[result.outcome]))
            return result
        try:
            taken_over = write_section(
                repo_root=self._repo_root,
                state_dir=self._state_dir,
                branch=self._branch,
                docs_root=self._state.docs_root,
                section=self._section(result.outcome, document),
                run=self._run,
            )
        except ValueError as error:
            return Failed("infra", one_line(str(error)))
        except (OSError, RecordError) as error:
            return Failed("agent", one_line(f"the target list was not written: {error}"))
        if result.outcome == TARGETS_NONE_OUTCOME:
            reason = one_line(_text(document, "reason")).strip()
            self._narrate(NOTHING_TO_WRITE_LINE.format(reason=reason))
        if taken_over:
            slugs = encodable_line(", ".join(taken_over))
            self._narrate(TAKEN_OVER_LINE.format(slugs=slugs))
        self._report_notes(document)
        return result

    def _report_notes(self, document: Mapping[str, object]) -> None:
        notes = document.get("notes")
        if not isinstance(notes, list):
            return
        for note in notes:
            if not isinstance(note, str):
                continue
            text = encodable_line(note).strip()
            self._narrate(SURVEY_NOTE_LINE.format(note=text))
            if text.startswith(UNTRUSTED_REPORT_PREFIX):
                self._observations.add(
                    "agent-contract",
                    "The docs survey reported an untrusted instruction it did not follow",
                    text,
                    "a person should read the quoted text in its source",
                )

    def _no_survey(self, outcome: str, reported: object) -> None:
        cause = encodable_line(reported) if isinstance(reported, str) else _NOT_REPORTED
        self._narrate(NO_SURVEY_LINE.format(cause=cause))
        if outcome == PHASE_DISABLED_OUTCOME:
            return
        self._observations.add(
            "silent-failure",
            "The docs survey was not made",
            cause,
            "the driver records no documentation targets for the branch",
        )

    def _section(self, outcome: str, document: Mapping[str, object]) -> str:
        survey_range, docs_root = self._state.held()
        clean = self._cleaner()
        if outcome == TARGETS_NONE_OUTCOME:
            reason = clean(_text(document, "reason"))
            return nothing_section(survey_range.surveyed, reason, run=self._run)
        if outcome != TARGETS_OUTCOME:
            raise ValueError(f"the survey returned the outcome '{outcome}', which it may not")
        items = document.get("targets")
        if not isinstance(items, list):
            raise ValueError("the survey's return has no list 'targets'")
        targets = [_target(item, clean, PurePosixPath(docs_root)) for item in items]
        index = index_path(docs_root)
        targets.sort(key=lambda target: PurePosixPath(target.output_path) == index)
        return targets_section(survey_range.surveyed, targets, run=self._run)

    def _cleaner(self) -> Callable[[str], str]:
        clean = machine_path_cleaner(
            worktree=str(self._repo_root), main_repo=str(self._main_repo), home=self._home
        )
        return lambda text: clean(one_line(text)).strip()


def _target(item: object, clean: Callable[[str], str], docs_root: PurePosixPath) -> SurveyTarget:
    if not isinstance(item, Mapping):
        raise ValueError("an item of the survey's 'targets' is not an object")
    path = clean(_text(item, "output_path"))
    _check_path(path, docs_root)
    return SurveyTarget(
        action=clean(_text(item, "action")),
        slug=clean(_text(item, "slug")),
        output_path=path,
        reason=clean(_text(item, "reason")),
        hints=clean(_text(item, "entry_hints")),
    )


def _text(values: Mapping[str, object], field: str) -> str:
    value = values.get(field)
    if not isinstance(value, str):
        raise ValueError(f"the survey's return has no text '{field}'")
    return value


def _check_path(path: str, docs_root: PurePosixPath) -> None:
    parsed = PurePosixPath(path)
    if parsed.is_absolute():
        raise ValueError(f"the target path '{path}' is absolute")
    if ".." in parsed.parts:
        raise ValueError(f"the target path '{path}' holds a '..' segment")
    # A path in the main checkout is rewritten to `docs/x.md (main checkout)`, under the docs root.
    if MAIN_CHECKOUT_SUFFIX in path or MACHINE_PATH_LABEL in path:
        raise ValueError(f"the target path '{path}' is outside the run copy")
    if docs_root not in parsed.parents:
        raise ValueError(f"the target path '{path}' is not under '{docs_root}/'")
