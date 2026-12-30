"""The `task_docs_survey` and `user_review_docs_survey` graphs' four document dispatches, `write`,
`review`, `revise` and `index`: `DocsDocumentsPromptBuilder`, their `AgentPromptBuilder`, and
`DocsDocumentsExecutor`, a `graphscene.Executor` over an inner one that keeps each answer in the
target's progress record, with `DocsDocumentsState`, what the graph's `next` node hands to both.

The rule: an answer is in the progress record before the walk moves on, so a drive that ends right
after it loses nothing, and no answer of an agent faults the run.
- `DocsDocumentsPromptBuilder` cuts the four blocks at construction, and raises `ValueError` for a
  node with no `promptSource` or whose heading carries a block count other than 1. Each call fills
  the block's tokens in one pass. The findings file and the iteration come from the progress record,
  so a retried dispatch gets the same prompt. A value not held is a `ValueError`, before any launch.
- Only `document_heartbeat` and `agent_heartbeat` decide the iteration a heartbeat carries.
- `DocsDocumentsExecutor.run` narrates the node's `heartbeat` and `TARGET_LINE`, stores `agent_out`
  in the record before a `write`, `revise` or `index` agent goes out, then acts on the inner result:
  - `written`, `PASS` and `FAIL` are checked against the files on disk and move the record's step;
  - `phase_disabled` and `blocker` keep the step and put their reason in `cause`;
  - a refused answer is `Failed("infra")`, so GraphScene retries the dispatch, and an `OSError` is
    `Failed("agent")`. Every `Failed` but `undelivered` keeps the step and puts its reason in
    `cause`. `undelivered` is returned as it came, with nothing further recorded.
  A `cause` is also one `FAILED_LINE`.
- A refused `doc_path` that is a document of the docs tree goes back to `HEAD`, or is deleted when
  untracked, so no later commit takes it. A path `may_put_back` refuses stays as it is. That, and a
  failure to put a document back, is one `NOT_PUT_BACK_LINE`, and the refusal stays as it is.
- The executor reads only a target's `slug` and `path`, so a docs catalog run can hand it a state of
  its own. `phase` opens each of its own lines; the heartbeat is the graph's.
- With `keep_gaps`, the `parity_gaps` of an accepted `written` answer are added to the record's
  `gaps`, each once and in order; without it they are ignored.
- An instruction an agent reported instead of following is kept in `reports` whatever became of the
  answer that carried it, with one `agent-contract` observation the first time.
- `_flat` and `_clean` are the only way a text of an agent or of a failure reaches a comparison, the
  log, a `Failed` or the record: one line, encodable as UTF-8 and, from `_clean`, free of this
  machine's paths. A `doc_path` is compared before its machine paths are taken out and before any
  file is looked up.

Deliberately not covered:
- Choosing the target and writing its first record: the `next` node's.
- The limit on revisions, `needs_review.md` and every commit: the `next`, `save` and `close` nodes'.
- A `findings_file` that differs from the record's `review_path`: the file at `review_path` decides.
- A file written elsewhere that the answer does not name: it stays on disk.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath
from typing import Final, Protocol, TypeVar

from graphscene import Dispatch, DispatchNode, Executor, Failed, FlowGraph, NodeResult

from devscene_flow_host.host.docs_files import in_docs_root, next_review_path, put_back
from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    PASSED_STEP,
    WRITTEN_STEP,
    DocsProgressStore,
    TargetProgress,
    document_digest,
)
from devscene_flow_host.host.docs_survey_dispatch import (
    CAUSE_FIELDS,
    UNTRUSTED_REPORT_PREFIX,
    dispatch_block,
)
from devscene_flow_host.host.entry_loop import REVISE_NODE
from devscene_flow_host.host.loop_prompts import FAIL_OUTCOME, PASS_OUTCOME, render_loop_template
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_targets import DocsTarget
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.machine_paths import machine_path_cleaner
from devscene_flow_host.records.survey_range import SurveyRange
from devscene_flow_host.records.text import encodable_line

WRITE_NODE: Final = "write"
REVIEW_NODE: Final = "review"
INDEX_NODE: Final = "index"
DOCUMENT_NODES: Final = (WRITE_NODE, REVIEW_NODE, REVISE_NODE, INDEX_NODE)
WRITTEN_OUTCOME: Final = "written"
TARGET_LINE: Final = "{phase}: docs target {slug}: {path}"
NOTE_LINE: Final = "{phase}: docs {node} of {slug} note: {note}"
FAILED_LINE: Final = "{phase}: docs {node} of {slug} failed: {cause}"
NOT_PUT_BACK_LINE: Final = "{phase}: docs {node} of {slug}: '{path}' was not put back: {cause}"
CHANGED_BEFORE_CAUSE: Final = "it was already uncommitted when the agent went out"
_WRITTEN_DOCUMENT_LINE: Final = "- {slug} · {action} · {path}"

_Target = TypeVar("_Target")


class DocumentTarget(Protocol):
    @property
    def slug(self) -> str: ...

    @property
    def path(self) -> str: ...


class DocumentTargetState(Protocol):
    @property
    def target(self) -> DocumentTarget | None: ...


@dataclass
class DocsDocumentsState:
    """`written` holds the section's written documents, for the index."""

    target: DocsTarget | None = None
    range: SurveyRange | None = None
    written: tuple[DocsTarget, ...] = ()


class DocsDocumentsPromptBuilder:
    def __init__(
        self,
        graph: FlowGraph,
        *,
        plugin_dir: Path,
        state: DocsDocumentsState,
        progress: DocsProgressStore,
        state_dir: str,
    ) -> None:
        self._state = state
        self._progress = progress
        self._state_dir = state_dir
        self._blocks = {
            name: dispatch_block(graph, plugin_dir, name, builder="DocsDocumentsPromptBuilder")
            for name in DOCUMENT_NODES
        }

    def __call__(self, dispatch: Dispatch) -> str:
        block = self._blocks.get(dispatch.node)
        if block is None:
            raise ValueError(f"graph has no document dispatch node '{dispatch.node}'")
        target = _held_target(self._state.target)
        survey_range = self._state.range
        if survey_range is None:
            raise ValueError("the docs phase holds no range")
        values = {
            "action": target.action,
            "slug": target.slug,
            "output_path": target.path,
            "reason": target.reason,
            "hints": target.hints,
            "names_command": survey_range.names_command,
            "diff_command": survey_range.diff_command,
            "state_dir": self._state_dir,
        }
        if dispatch.node in (REVIEW_NODE, REVISE_NODE):
            record = _held_record(self._progress)
            if record.review_path is None:
                raise ValueError("the docs progress record names no review file")
            values["findings_path"] = record.review_path
            values["findings_file"] = record.review_path
            values["iteration"] = str(record.fixes)
        if dispatch.node == INDEX_NODE:
            if not self._state.written:
                raise ValueError("the docs phase holds no written document for the index")
            values["written_documents"] = "\n".join(
                _WRITTEN_DOCUMENT_LINE.format(slug=each.slug, action=each.action, path=each.path)
                for each in self._state.written
            )
        return render_loop_template(block, values)


class DocsDocumentsExecutor:
    def __init__(
        self,
        inner: Executor,
        *,
        graph: FlowGraph,
        documents: Callable[[str], Mapping[str, object] | None],
        state: DocumentTargetState,
        progress: DocsProgressStore,
        repo_root: Path,
        main_repo: Path,
        state_dir: str,
        home: str | None,
        narrate: Callable[[str], None],
        observations: Observations,
        phase: str = "D",
        keep_gaps: bool = False,
        may_put_back: Callable[[str], bool] = lambda rel: True,
    ) -> None:
        self._inner = inner
        self._graph = graph
        self._documents = documents
        self._state = state
        self._progress = progress
        self._repo_root = repo_root
        self._state_dir = state_dir
        self._narrate = narrate
        self._observations = observations
        self._phase = phase
        self._keep_gaps = keep_gaps
        self._may_put_back = may_put_back
        self._take_out_paths = machine_path_cleaner(
            worktree=str(repo_root), main_repo=str(main_repo), home=home
        )

    async def run(self, dispatch: Dispatch) -> NodeResult:
        name = dispatch.node
        node = self._graph.nodes.get(name)
        if name not in DOCUMENT_NODES or not isinstance(node, DispatchNode):
            raise ValueError(f"graph has no document dispatch node '{name}'")
        target = _held_target(self._state.target)
        try:
            record = _held_record(self._progress)
            if name != REVIEW_NODE and not record.agent_out:
                record = replace(record, agent_out=True)
                self._progress.write(record)
        except OSError as error:
            return self._logged(name, target, Failed("agent", self._clean(str(error))))
        self._narrate(document_heartbeat(node, record))
        self._narrate(TARGET_LINE.format(phase=self._phase, slug=target.slug, path=target.path))
        result = await self._inner.run(dispatch)
        if isinstance(result, Failed):
            if result.failure == "undelivered":
                return result
            return self._failed(
                name, target, record, Failed(result.failure, self._clean(result.reason))
            )
        document = self._documents(name) or {}
        record = self._with_reports(name, target, record, document)
        try:
            answered = self._answered(name, target, record, result.outcome, document)
            self._progress.write(answered)
        except ValueError as error:
            return self._failed(name, target, record, Failed("infra", self._clean(str(error))))
        except OSError as error:
            reason = self._clean(f"the answer was not recorded: {error}")
            return self._failed(name, target, record, Failed("agent", reason))
        if result.outcome in CAUSE_FIELDS:
            self._log_failure(name, target, answered.cause or "")
        return result

    def _answered(
        self,
        node: str,
        target: DocumentTarget,
        record: TargetProgress,
        outcome: str,
        document: Mapping[str, object],
    ) -> TargetProgress:
        if outcome in CAUSE_FIELDS:
            return replace(record, cause=self._text(document, CAUSE_FIELDS[outcome]))
        if node == REVIEW_NODE and outcome in (PASS_OUTCOME, FAIL_OUTCOME):
            return self._reviewed(record, outcome, document)
        if node != REVIEW_NODE and outcome == WRITTEN_OUTCOME:
            return self._written(node, target, record, document)
        raise ValueError(f"the answer has the outcome '{outcome}', which '{node}' does not take")

    def _written(
        self,
        node: str,
        target: DocumentTarget,
        record: TargetProgress,
        document: Mapping[str, object],
    ) -> TargetProgress:
        self._check_doc_path(node, target, document)
        path = self._repo_root / target.path
        digest = None if path.is_symlink() else document_digest(path)
        if digest is None:
            raise ValueError(f"the answer names '{target.path}', which is not a regular file")
        if self._keep_gaps:
            gaps = dict.fromkeys([*record.gaps, *self._texts(document, "parity_gaps")])
            record = replace(record, gaps=tuple(gaps))
        if node == INDEX_NODE:
            return replace(record, step=PASSED_STEP, digest=digest, cause=None, agent_out=False)
        return replace(
            record,
            step=WRITTEN_STEP,
            digest=digest,
            review_path=next_review_path(self._repo_root, self._state_dir, target.slug),
            cause=None,
            fixes=record.fixes + (1 if node == REVISE_NODE else 0),
            agent_out=False,
        )

    def _check_doc_path(
        self, node: str, target: DocumentTarget, document: Mapping[str, object]
    ) -> None:
        value = document.get("doc_path")
        named = self._flat(value) if isinstance(value, str) else ""
        if not named:
            raise ValueError("the answer has no text 'doc_path'")
        # An agent may report the worktree by its resolved path, `/private/var/…` for `/var/…`.
        accepted = (
            PurePosixPath(target.path),
            PurePosixPath(self._repo_root / target.path),
            PurePosixPath(self._repo_root.resolve() / target.path),
        )
        if PurePosixPath(named) not in accepted:
            self._put_back_named(node, target, named)
            raise ValueError(f"the answer names '{self._clean(named)}', not '{target.path}'")

    def _put_back_named(self, node: str, target: DocumentTarget, named: str) -> None:
        try:
            rel = self._in_run_copy(PurePosixPath(named))
            if rel is None:
                return
            docs_root = read_config(self._repo_root).docs_root
            if docs_root is None or not in_docs_root(rel, docs_root):
                return
            if not self._may_put_back(rel):
                raise RecordError(CHANGED_BEFORE_CAUSE)
            put_back(self._repo_root, rel)
        except Exception as error:
            self._narrate(
                NOT_PUT_BACK_LINE.format(
                    phase=self._phase,
                    node=node,
                    slug=target.slug,
                    path=self._clean(named),
                    cause=self._clean(str(error)),
                )
            )

    def _in_run_copy(self, path: PurePosixPath) -> str | None:
        if not path.is_absolute():
            return str(path)
        for root in (self._repo_root, self._repo_root.resolve()):
            if path.is_relative_to(root):
                return str(path.relative_to(root))
        return None

    def _reviewed(
        self, record: TargetProgress, outcome: str, document: Mapping[str, object]
    ) -> TargetProgress:
        summary = self._text(document, "summary")
        missed = dict.fromkeys([*record.missed, *self._texts(document, "missed_docs")])
        record = replace(record, cause=None, missed=tuple(missed))
        if outcome == PASS_OUTCOME:
            return replace(record, step=PASSED_STEP)
        if record.review_path is None:
            raise ValueError("the docs progress record names no review file")
        findings = self._repo_root / record.review_path
        if not findings.is_file() or findings.stat().st_size == 0:
            raise ValueError(f"{FAIL_OUTCOME} left no findings in '{record.review_path}'")
        return replace(record, step=FAILED_STEP, summary=summary)

    def _with_reports(
        self,
        node: str,
        target: DocumentTarget,
        record: TargetProgress,
        document: Mapping[str, object],
    ) -> TargetProgress:
        if node == REVIEW_NODE:
            summary = document.get("summary")
            found = [self._clean(summary)] if isinstance(summary, str) else []
            reports = [text for text in found if UNTRUSTED_REPORT_PREFIX in text]
        else:
            notes = self._texts(document, "notes")
            for note in notes:
                self._narrate(
                    NOTE_LINE.format(phase=self._phase, node=node, slug=target.slug, note=note)
                )
            reports = [note for note in notes if note.startswith(UNTRUSTED_REPORT_PREFIX)]
        new = [text for text in dict.fromkeys(reports) if text not in record.reports]
        for text in new:
            self._observations.add(
                "agent-contract",
                f"The docs {node} of {target.slug} reported an untrusted instruction "
                "it did not follow",
                text,
                "a person should read the quoted text in its source",
            )
        return replace(record, reports=(*record.reports, *new))

    def _failed(
        self, node: str, target: DocumentTarget, record: TargetProgress, failed: Failed
    ) -> Failed:
        self._logged(node, target, failed)
        try:
            self._progress.write(replace(record, cause=failed.reason))
        except OSError as error:
            reason = self._clean(f"the cause was not recorded: {error}")
            self._logged(node, target, Failed("agent", reason))
        return failed

    def _logged(self, node: str, target: DocumentTarget, failed: Failed) -> Failed:
        self._log_failure(node, target, failed.reason)
        return failed

    def _log_failure(self, node: str, target: DocumentTarget, cause: str) -> None:
        self._narrate(
            FAILED_LINE.format(phase=self._phase, node=node, slug=target.slug, cause=cause)
        )

    def _text(self, document: Mapping[str, object], field: str) -> str:
        value = document.get(field)
        text = self._clean(value) if isinstance(value, str) else ""
        if not text:
            raise ValueError(f"the answer has no text '{field}'")
        return text

    def _texts(self, document: Mapping[str, object], field: str) -> list[str]:
        values = document.get(field)
        if not isinstance(values, list):
            return []
        cleaned = [self._clean(value) for value in values if isinstance(value, str)]
        return [text for text in cleaned if text]

    def _clean(self, text: str) -> str:
        return self._take_out_paths(self._flat(text)).strip()

    def _flat(self, text: str) -> str:
        return encodable_line(text).strip()


def document_heartbeat(node: DispatchNode, record: TargetProgress) -> str:
    return node.heartbeat.replace("{iteration}", str(record.fixes))


def agent_heartbeat(name: str, node: DispatchNode, progress: DocsProgressStore) -> str:
    """The heartbeat of any agent of a docs run; one that works on no document is at iteration 0."""
    record = progress.read() if name in DOCUMENT_NODES else None
    if record is None:
        return node.heartbeat.replace("{iteration}", "0")
    return document_heartbeat(node, record)


def _held_target(target: _Target | None) -> _Target:
    if target is None:
        raise ValueError("the docs phase holds no target")
    return target


def _held_record(progress: DocsProgressStore) -> TargetProgress:
    record = progress.read()
    if record is None:
        raise ValueError("the docs phase holds no progress record")
    return record
