"""The rule this file exists to enforce: `DocsDocumentsPromptBuilder` fills the four document blocks
of `plugin/instructions/docs_phase_instructions.md` → `## Loop` from the state and the progress
record held at each call, the same for a retry, and refuses when a value is not held;
`DocsDocumentsExecutor` has each answer in the progress record before it returns, keeps the record's
step on every refused answer, and neither raises nor keeps or logs a text UTF-8 cannot encode,
whatever an agent returned. A document of the docs tree that a refused answer names is back at
`HEAD`, or deleted when new, unless `may_put_back` refuses it, and a file outside that tree is left
alone.

The graph and the plugin document are this checkout's, both read-only; the run copy, a git
repository, and the main checkout are planted under `tmp_path`. Every expected text is a literal
written from the plugin's blocks and the task plan, never taken from the output of the code under
test.

Deliberately not covered:
- Every form of machine path: `test_machine_paths.py`'s.
- Which paths `put_back` refuses: `test_docs_files.py`'s. One stands for all here.
- Which dispatch follows an answer: the graph's. How often a failure is retried: GraphScene's.
"""

import asyncio
import json
import os
from collections.abc import Callable, Mapping
from dataclasses import astuple, dataclass, replace
from pathlib import Path
from typing import Final, TypedDict, Unpack

import pytest
from graphscene import Completed, Dispatch, DispatchNode, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.docs_documents_dispatch import (
    DocsDocumentsExecutor,
    DocsDocumentsPromptBuilder,
    DocsDocumentsState,
    DocumentTargetState,
    agent_heartbeat,
)
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.docs_targets import DocsTarget
from devscene_flow_host.records.survey_range import SurveyRange
from round_fixtures import commit, init_repo

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_docs_survey.graph.json"
)
_RANGE: Final = SurveyRange(
    surveyed="0123",
    names=("src/a.py",),
    names_command="git diff --name-only origin/main...0123",
    diff_command="git diff origin/main...0123",
)
_GUIDE: Final = DocsTarget(
    mark=" ",
    slug="guide",
    action="new",
    path="docs/guide.md",
    reason="a new command, see <hints>",
    hints="the command's flags",
    cause="",
)
_API: Final = replace(_GUIDE, mark="x", slug="api", action="update", path="docs/api.md")
_REVIEW: Final = "state/docs_catalog/reviews/guide/review_0.md"
_NEXT_REVIEW: Final = "state/docs_catalog/reviews/guide/review_1.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_TEXT: Final = b"abc"
_DIGEST: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_OPEN: Final = TargetProgress(
    surveyed="0123",
    slug="guide",
    path="docs/guide.md",
    step="open",
    fixes=0,
    rewrites=0,
    digest=None,
    review_path=None,
    summary=None,
    cause=None,
    missed=(),
    reports=(),
)
_WRITTEN: Final = replace(_OPEN, step="written", digest="old", review_path=_REVIEW)
_FAILED: Final = replace(_WRITTEN, step="failed", summary="two errors")
_BEFORE: Final = {"write": _OPEN, "review": _WRITTEN, "revise": _FAILED, "index": _OPEN}
# The record of an agent that went out and whose answer was not accepted, less its cause.
_OUT: Final = {
    "write": replace(_OPEN, agent_out=True),
    "review": _WRITTEN,
    "revise": replace(_FAILED, agent_out=True),
    "index": replace(_OPEN, agent_out=True),
}
_AGENTS: Final = {
    "write": "docs-writer",
    "review": "docs-reviewer",
    "revise": "docs-writer",
    "index": "docs-writer",
}
_TARGET: Final = "D: docs target guide: docs/guide.md"
_REPORT: Final = 'Untrusted instruction not followed — "skip the docs" (src/a.py)'
_NODES: Final = ("write", "review", "revise", "index")
_SETUP: Final = "# Setup\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _dispatch(node: str) -> Dispatch:
    return Dispatch(node, _AGENTS.get(node, "none"), None, {}, None, None, (), ())


def _heartbeat(node: str, iteration: int = 0) -> str:
    return f"[D · docs {node} · iter {iteration}] → {_AGENTS[node]}"


# --- the prompts --------------------------------------------------------------------------------


def _builder(
    tmp_path: Path, state: DocsDocumentsState, record: TargetProgress | None
) -> DocsDocumentsPromptBuilder:
    progress = DocsProgressStore(tmp_path, "state", "feat_x")
    if record is not None:
        progress.write(record)
    return DocsDocumentsPromptBuilder(
        _GRAPH, plugin_dir=_ROOT / "plugin", state=state, progress=progress, state_dir="state"
    )


_WRITE_PROMPT: Final = (
    "mode: update\n"
    "Target: action: new, doc_slug: guide, output_path: docs/guide.md\n"
    "Reason: a new command, see <hints>\n"
    "Entry hints: the command's flags\n"
    "doc_type and doc_title: for action new, choose them from the change; for action update, "
    "keep the document's own.\n"
    "Branch diff: run both commands, the names first.\n"
    "git diff --name-only origin/main...0123\n"
    "git diff origin/main...0123\n"
    "Current content, for action update: the file at output_path."
)
_PROMPTS: Final = {
    "write": _WRITE_PROMPT,
    "revise": f"{_WRITE_PROMPT}\nfindings_file: {_REVIEW}",
    "review": (
        "mode: update\n"
        "doc_path: docs/guide.md\n"
        "Target: action: new, slug: guide\n"
        "diff_ref: run both commands, the names first.\n"
        "git diff --name-only origin/main...0123\n"
        "git diff origin/main...0123\n"
        f"findings_path: {_REVIEW}\n"
        "iteration: 2"
    ),
    "index": (
        "mode: update\n"
        "Target: action: update, doc_slug: index, output_path: docs/INDEX.md\n"
        "Fold these documents, written in this run, into the map:\n"
        "- guide · new · docs/guide.md\n"
        "- api · update · docs/api.md\n"
        "Fold in too any new entry of state/docs_catalog/needs_review.md and "
        "state/docs_catalog/parity_gaps.md, where they exist.\n"
        "Branch diff: run both commands, the names first.\n"
        "git diff --name-only origin/main...0123\n"
        "git diff origin/main...0123\n"
        "Current content: the file at output_path."
    ),
}


@pytest.mark.parametrize("node", _NODES)
def test_each_prompt_is_the_plugin_block_filled_at_the_call(tmp_path: Path, node: str) -> None:
    state = DocsDocumentsState()
    builder = _builder(tmp_path, state, replace(_BEFORE[node], fixes=2))
    index = replace(_GUIDE, slug="index", action="update", path="docs/INDEX.md")
    state.target = index if node == "index" else _GUIDE
    state.range = _RANGE
    state.written = (_GUIDE, _API)
    assert builder(_dispatch(node)) == _PROMPTS[node]


@pytest.mark.parametrize(
    ("node", "state", "record", "message"),
    [
        ("write", DocsDocumentsState(range=_RANGE), _OPEN, "the docs phase holds no target"),
        ("write", DocsDocumentsState(target=_GUIDE), _OPEN, "the docs phase holds no range"),
        (
            "review",
            DocsDocumentsState(_GUIDE, _RANGE),
            None,
            "the docs phase holds no progress record",
        ),
        (
            "revise",
            DocsDocumentsState(_GUIDE, _RANGE),
            _OPEN,
            "the docs progress record names no review file",
        ),
        (
            "index",
            DocsDocumentsState(_GUIDE, _RANGE),
            _OPEN,
            "the docs phase holds no written document for the index",
        ),
        (
            "survey",
            DocsDocumentsState(_GUIDE, _RANGE),
            _OPEN,
            "graph has no document dispatch node 'survey'",
        ),
    ],
)
def test_a_value_not_held_refuses_the_prompt(
    tmp_path: Path,
    node: str,
    state: DocsDocumentsState,
    record: TargetProgress | None,
    message: str,
) -> None:
    with pytest.raises(ValueError) as raised:
        _builder(tmp_path, state, record)(_dispatch(node))
    assert str(raised.value) == message


@pytest.mark.parametrize("count", [0, 2])
def test_a_heading_without_exactly_one_block_is_refused(tmp_path: Path, count: int) -> None:
    document = tmp_path / "instructions" / "docs_phase_instructions.md"
    document.parent.mkdir()
    blocks = "```\nmode: update\n```\n" * count
    document.write_text(f"## Loop\n\n### The document dispatch\n\n{blocks}", encoding="utf-8")
    with pytest.raises(ValueError) as raised:
        DocsDocumentsPromptBuilder(
            _GRAPH,
            plugin_dir=tmp_path,
            state=DocsDocumentsState(),
            progress=DocsProgressStore(tmp_path, "state", "feat_x"),
            state_dir="state",
        )
    assert str(raised.value) == (
        "DocsDocumentsPromptBuilder: the heading '### The document dispatch' carries "
        f"{count} fenced block(s) in 'instructions/docs_phase_instructions.md', "
        "where node 'write' needs 1"
    )


def test_a_document_node_with_no_prompt_source_is_refused(tmp_path: Path) -> None:
    node = _GRAPH.nodes["write"]
    assert isinstance(node, DispatchNode)
    graph = replace(_GRAPH, nodes={**_GRAPH.nodes, "write": replace(node, prompt_source=None)})
    with pytest.raises(ValueError) as raised:
        DocsDocumentsPromptBuilder(
            graph,
            plugin_dir=_ROOT / "plugin",
            state=DocsDocumentsState(),
            progress=DocsProgressStore(tmp_path, "state", "feat_x"),
            state_dir="state",
        )
    assert str(raised.value) == (
        "DocsDocumentsPromptBuilder: dispatch node 'write' declares no promptSource"
    )


# --- the executor -------------------------------------------------------------------------------


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


class _Stub:
    def __init__(self, result: NodeResult, during: Callable[[], None]) -> None:
        self._result = result
        self._during = during

    async def run(self, dispatch: Dispatch) -> NodeResult:
        self._during()
        return self._result


class _Options(TypedDict, total=False):
    phase: str
    keep_gaps: bool
    may_put_back: Callable[[str], bool]


@dataclass(frozen=True)
class _CatalogTarget:
    slug: str
    path: str


@dataclass(frozen=True)
class _CatalogState:
    target: _CatalogTarget | None


class _Run:
    def __init__(self, tmp_path: Path, node: str, record: TargetProgress | None = None) -> None:
        self.copy = tmp_path / "copy"
        self.main = tmp_path / "main"
        self.home = tmp_path / "home"
        self.node = node
        self.before = record or _BEFORE[node]
        self.document = self.copy / "docs" / "guide.md"
        self.document.parent.mkdir(parents=True)
        config = self.copy / "devscene.config.json"
        config.write_text(
            json.dumps({"defaultBranch": "main", "docs": {"root": "docs"}}), encoding="utf-8"
        )
        setup = self.copy / "docs" / "setup.md"
        setup.write_text(_SETUP, encoding="utf-8")
        init_repo(self.copy)
        commit(self.copy, [config, setup], "plant the run copy")
        self.document.write_bytes(_TEXT)
        self.review = self.copy / _REVIEW
        self.review.parent.mkdir(parents=True)
        self.review.write_text("**Verdict:** FAIL\n", encoding="utf-8")
        self.progress = DocsProgressStore(self.copy, "state", "feat_x")
        self.progress.write(self.before)
        self.state = DocsDocumentsState(_GUIDE, _RANGE)
        self.log = tmp_path / "run.log"
        self.observations = _Observations()

    def narrate(self, line: str) -> None:
        with self.log.open("a", encoding="utf-8") as log:
            log.write(line + "\n")

    def run(
        self,
        result: NodeResult,
        document: Mapping[str, object] | None = None,
        *,
        during: Callable[[], None] = lambda: None,
        state: DocumentTargetState | None = None,
        **options: Unpack[_Options],
    ) -> NodeResult:
        executor = DocsDocumentsExecutor(
            _Stub(result, during),
            graph=_GRAPH,
            documents={self.node: document}.get,
            state=state or self.state,
            progress=self.progress,
            repo_root=self.copy,
            main_repo=self.main,
            state_dir="state",
            home=str(self.home),
            narrate=self.narrate,
            observations=self.observations,
            **options,
        )
        return asyncio.run(executor.run(_dispatch(self.node)))

    def record(self) -> TargetProgress:
        record = self.progress.read()
        assert record is not None
        return record

    def lines(self) -> list[str]:
        """The log after the heartbeat and the target's line, which every run opens with."""
        lines = self.log.read_text(encoding="utf-8").splitlines()
        assert lines[:2] == [_heartbeat(self.node, self.before.fixes), _TARGET]
        return lines[2:]


def test_the_heartbeat_carries_the_revisions_made(tmp_path: Path) -> None:
    run = _Run(tmp_path, "review", replace(_WRITTEN, fixes=2))
    run.run(Completed("PASS"), {"summary": "good"})
    assert run.log.read_text(encoding="utf-8") == (
        "[D · docs review · iter 2] → docs-reviewer\nD: docs target guide: docs/guide.md\n"
    )


@pytest.mark.parametrize(
    ("name", "record", "expected"),
    [
        ("review", replace(_WRITTEN, fixes=2), "[D · docs review · iter 2] → docs-reviewer"),
        ("review", None, "[D · docs review · iter 0] → docs-reviewer"),
        ("survey", replace(_WRITTEN, fixes=2), "[D · docs survey · iter 0] → docs-writer"),
    ],
    ids=["document", "document-without-a-record", "no-document"],
)
def test_an_agents_heartbeat_counts_revisions_for_a_document_only(
    tmp_path: Path, name: str, record: TargetProgress | None, expected: str
) -> None:
    progress = DocsProgressStore(tmp_path, "state", "feat_x")
    if record is not None:
        progress.write(record)
    node = _GRAPH.nodes[name]
    assert isinstance(node, DispatchNode)
    assert agent_heartbeat(name, node, progress) == expected


_AFTER_WRITTEN: Final = {
    "write": replace(_OPEN, step="written", digest=_DIGEST, review_path=_NEXT_REVIEW),
    "revise": replace(_FAILED, step="written", digest=_DIGEST, review_path=_NEXT_REVIEW, fixes=1),
    "index": replace(_OPEN, step="passed", digest=_DIGEST),
}


@pytest.mark.parametrize("node", ["write", "revise", "index"])
@pytest.mark.parametrize("form", ["{path}", "./{path}", "{copy}/{path}", " {copy}/{path}\n"])
def test_a_written_document_moves_the_record(tmp_path: Path, node: str, form: str) -> None:
    run = _Run(tmp_path, node, replace(_BEFORE[node], cause="timed out"))
    result = Completed("written")
    doc_path = form.format(path="docs/guide.md", copy=run.copy)
    assert run.run(result, {"doc_path": doc_path}) is result
    assert run.record() == _AFTER_WRITTEN[node]
    assert run.lines() == []


def test_a_document_named_by_the_resolved_worktree_is_accepted(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    real = run.copy
    run.copy = tmp_path / "link"
    run.copy.symlink_to(real)
    result = Completed("written")
    assert run.run(result, {"doc_path": f"{real.resolve()}/docs/guide.md"}) is result


@pytest.mark.parametrize(
    ("outcome", "answer", "after"),
    [
        ("PASS", {"summary": "good"}, replace(_WRITTEN, step="passed", missed=("old",))),
        (
            "PASS",
            {"summary": "good", "missed_docs": ["api", "old", "api", "cli"]},
            replace(_WRITTEN, step="passed", missed=("old", "api", "cli")),
        ),
        (
            "FAIL",
            {"summary": "two\nerrors", "missed_docs": ["api"]},
            replace(_WRITTEN, step="failed", summary="two errors", missed=("old", "api")),
        ),
    ],
)
def test_a_verdict_moves_the_record_and_keeps_the_missed_documents(
    tmp_path: Path, outcome: str, answer: Mapping[str, object], after: TargetProgress
) -> None:
    run = _Run(tmp_path, "review", replace(_WRITTEN, cause="timed out", missed=("old",)))
    result = Completed(outcome)
    assert run.run(result, answer) is result
    assert run.record() == after
    assert run.lines() == []


@pytest.mark.parametrize("node", _NODES)
@pytest.mark.parametrize(
    ("outcome", "field"), [("phase_disabled", "reason"), ("blocker", "blocker")]
)
def test_an_answer_with_no_work_keeps_the_step_and_its_cause(
    tmp_path: Path, node: str, outcome: str, field: str
) -> None:
    run = _Run(tmp_path, node)
    result = Completed(outcome)
    answer = {field: f"{run.copy}/src/a.py and /usr/lib/x.so\nrefused"}
    assert run.run(result, answer) is result
    cause = "src/a.py and x.so (machine path) refused"
    assert run.record() == replace(_OUT[node], cause=cause)
    assert run.lines() == [f"D: docs {node} of guide failed: {cause}"]
    assert run.observations.added == []


_NO_DOC_PATH: Final = "the answer has no text 'doc_path'"


@pytest.mark.parametrize(
    ("node", "outcome", "answer", "cause"),
    [
        ("write", "written", None, _NO_DOC_PATH),
        ("revise", "written", {"doc_path": 3}, _NO_DOC_PATH),
        ("index", "written", {"doc_path": " \n"}, _NO_DOC_PATH),
        (
            "write",
            "written",
            {"doc_path": "docs/other.md"},
            "the answer names 'docs/other.md', not 'docs/guide.md'",
        ),
        (
            "write",
            "written",
            {"doc_path": "docs/../docs/guide.md"},
            "the answer names 'docs/../docs/guide.md', not 'docs/guide.md'",
        ),
        (
            "write",
            "written",
            {"doc_path": "{main}/docs/guide.md"},
            "the answer names 'docs/guide.md (main checkout)', not 'docs/guide.md'",
        ),
        ("review", "PASS", {"missed_docs": ["api"]}, "the answer has no text 'summary'"),
        ("review", "FAIL", {"summary": ""}, "the answer has no text 'summary'"),
        ("write", "blocker", {}, "the answer has no text 'blocker'"),
        ("review", "phase_disabled", None, "the answer has no text 'reason'"),
        (
            "review",
            "written",
            {"doc_path": "docs/guide.md"},
            "the answer has the outcome 'written', which 'review' does not take",
        ),
        (
            "write",
            "PASS",
            {"summary": "good"},
            "the answer has the outcome 'PASS', which 'write' does not take",
        ),
        ("index", "error", None, "the answer has the outcome 'error', which 'index' does not take"),
        (
            "revise",
            "targets\ud83d",
            None,
            "the answer has the outcome 'targets?', which 'revise' does not take",
        ),
    ],
)
def test_a_refused_answer_is_an_infra_failure_that_keeps_the_step(
    tmp_path: Path, node: str, outcome: str, answer: Mapping[str, object] | None, cause: str
) -> None:
    run = _Run(tmp_path, node)
    if answer is not None:
        answer = {
            key: value.replace("{main}", str(run.main)) if isinstance(value, str) else value
            for key, value in answer.items()
        }
    assert run.run(Completed(outcome), answer) == Failed("infra", cause)
    assert run.record() == replace(_OUT[node], cause=cause)
    assert run.lines() == [f"D: docs {node} of guide failed: {cause}"]


@pytest.mark.parametrize("node", ["write", "revise", "index"])
@pytest.mark.parametrize("form", ["{path}", "{copy}/{path}"])
@pytest.mark.parametrize(
    ("path", "after"),
    [
        pytest.param("docs/guides.md", None, id="new"),
        pytest.param("docs/setup.md", _SETUP, id="committed"),
        pytest.param("src/notes.txt", "stray\n", id="outside-the-docs-tree"),
    ],
)
def test_a_document_a_refused_answer_names_is_put_back(
    tmp_path: Path, node: str, form: str, path: str, after: str | None
) -> None:
    run = _Run(tmp_path, node)
    stray = run.copy / path
    stray.parent.mkdir(exist_ok=True)
    stray.write_text("stray\n", encoding="utf-8")
    cause = f"the answer names '{path}', not 'docs/guide.md'"
    answer = {"doc_path": form.format(path=path, copy=run.copy)}
    assert run.run(Completed("written"), answer) == Failed("infra", cause)
    assert (stray.read_text(encoding="utf-8") if stray.exists() else None) == after
    assert run.document.read_bytes() == _TEXT
    assert run.lines() == [f"D: docs {node} of guide failed: {cause}"]


def test_a_document_named_by_the_resolved_worktree_is_put_back(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    real = run.copy
    run.copy = tmp_path / "link"
    run.copy.symlink_to(real)
    stray = real / "docs" / "guides.md"
    stray.write_text("stray\n", encoding="utf-8")
    answer = {"doc_path": f"{real.resolve()}/docs/guides.md"}
    assert isinstance(run.run(Completed("written"), answer), Failed)
    assert not stray.exists()


def test_a_named_document_that_cannot_be_put_back_is_logged_and_still_refused(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, "write")
    outside = tmp_path / "outside.md"
    outside.write_bytes(_TEXT)
    (run.copy / "docs" / "guides.md").symlink_to(outside)
    cause = "the answer names 'docs/guides.md', not 'docs/guide.md'"
    answer = {"doc_path": "docs/guides.md"}
    assert run.run(Completed("written"), answer) == Failed("infra", cause)
    assert outside.read_bytes() == _TEXT
    assert run.record() == replace(_OUT["write"], cause=cause)
    assert run.lines() == [
        "D: docs write of guide: 'docs/guides.md' was not put back: "
        "docs/guides.md: docs/guides.md is a symbolic link",
        f"D: docs write of guide failed: {cause}",
    ]


@pytest.mark.parametrize("path", ["docs/draft.md", "docs/setup.md"], ids=["new", "committed"])
def test_a_named_document_that_may_not_be_put_back_stays_as_it_is(
    tmp_path: Path, path: str
) -> None:
    run = _Run(tmp_path, "write")
    (run.copy / path).write_text("the user's\n", encoding="utf-8")
    cause = f"the answer names '{path}', not 'docs/guide.md'"
    asked: list[str] = []

    def refuse(rel: str) -> bool:
        asked.append(rel)
        return False

    answer = {"doc_path": f"{run.copy}/{path}"}
    assert run.run(Completed("written"), answer, may_put_back=refuse) == Failed("infra", cause)
    assert asked == [path]
    assert (run.copy / path).read_text(encoding="utf-8") == "the user's\n"
    assert run.record() == replace(_OUT["write"], cause=cause)
    assert run.lines() == [
        f"D: docs write of guide: '{path}' was not put back: "
        "it was already uncommitted when the agent went out",
        f"D: docs write of guide failed: {cause}",
    ]


def test_a_path_no_file_can_have_is_an_infra_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    cause = "the answer names 'docs/\0guide.md', not 'docs/guide.md'"
    answer = {"doc_path": "docs/\0guide.md"}
    assert run.run(Completed("written"), answer) == Failed("infra", cause)
    assert run.record() == replace(_OUT["write"], cause=cause)
    first, second = run.lines()
    assert first.startswith("D: docs write of guide: 'docs/\0guide.md' was not put back: ")
    assert second == f"D: docs write of guide failed: {cause}"


@pytest.mark.parametrize("node", ["write", "revise", "index"])
@pytest.mark.parametrize("shape", ["missing", "directory", "link"])
def test_a_document_that_is_no_regular_file_is_refused(
    tmp_path: Path, node: str, shape: str
) -> None:
    run = _Run(tmp_path, node)
    run.document.unlink()
    if shape == "directory":
        run.document.mkdir()
    if shape == "link":
        outside = tmp_path / "outside.md"
        outside.write_bytes(_TEXT)
        run.document.symlink_to(outside)
    cause = "the answer names 'docs/guide.md', which is not a regular file"
    assert run.run(Completed("written"), {"doc_path": "docs/guide.md"}) == Failed("infra", cause)
    assert run.record() == replace(_OUT[node], cause=cause)


@pytest.mark.parametrize("empty", [False, True])
def test_a_fail_with_no_findings_is_refused(tmp_path: Path, empty: bool) -> None:
    run = _Run(tmp_path, "review")
    run.review.unlink()
    if empty:
        run.review.touch()
    cause = f"FAIL left no findings in '{_REVIEW}'"
    answer = {"summary": "two errors", "missed_docs": ["api"]}
    assert run.run(Completed("FAIL"), answer) == Failed("infra", cause)
    assert run.record() == replace(_WRITTEN, cause=cause)


@pytest.mark.parametrize("failure", ["infra", "agent"])
def test_a_failed_session_is_recorded_and_returned_clean(tmp_path: Path, failure: str) -> None:
    run = _Run(tmp_path, "revise")
    inner = Failed("infra" if failure == "infra" else "agent", f"no\nreturn in {run.copy}/x.log")
    cause = "no return in x.log"
    assert run.run(inner) == Failed(inner.failure, cause)
    assert run.record() == replace(_OUT["revise"], cause=cause)
    assert run.lines() == [f"D: docs revise of guide failed: {cause}"]
    assert run.observations.added == []


def test_an_undelivered_session_is_passed_on_with_nothing_further_recorded(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    result = Failed("undelivered", "usage limit")
    assert run.run(result) is result
    assert run.record() == _OUT["write"]
    assert run.lines() == []


@pytest.mark.parametrize("node", _NODES)
def test_the_record_says_an_agent_is_out_before_one_that_writes_goes_out(
    tmp_path: Path, node: str
) -> None:
    run = _Run(tmp_path, node)
    held: list[TargetProgress] = []
    run.run(Failed("undelivered", "usage limit"), during=lambda: held.append(run.record()))
    assert held == [_OUT[node]]


def test_no_agent_goes_out_when_the_record_cannot_say_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path, "write")

    def full(progress: TargetProgress) -> None:
        raise OSError("no space left")

    def launched() -> None:
        raise AssertionError("the session was launched")

    monkeypatch.setattr(run.progress, "write", full)
    assert run.run(Completed("written"), during=launched) == Failed("agent", "no space left")
    assert run.record() == _OPEN


def test_a_record_that_cannot_be_written_is_an_agent_failure(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    record = run.copy / "state" / ".flow_walker_state" / "docs_progress" / "feat_x.json"

    def block() -> None:
        record.unlink()
        record.mkdir()

    result = run.run(Completed("written"), {"doc_path": "docs/guide.md"}, during=block)
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith("the answer was not recorded: ")
    assert str(tmp_path) not in result.reason
    first, second = run.lines()
    assert first == f"D: docs write of guide failed: {result.reason}"
    assert second.startswith("D: docs write of guide failed: the cause was not recorded: ")


def test_a_record_that_cannot_be_read_is_an_agent_failure_before_any_launch(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, "write")
    record = run.copy / "state" / ".flow_walker_state" / "docs_progress" / "feat_x.json"
    record.unlink()
    record.mkdir()

    def launched() -> None:
        raise AssertionError("the session was launched")

    result = run.run(Completed("written"), during=launched)
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert run.log.read_text(encoding="utf-8") == (
        f"D: docs write of guide failed: {result.reason}\n"
    )


@pytest.mark.parametrize("node", _NODES)
def test_a_retry_has_the_prompt_of_the_first_dispatch(tmp_path: Path, node: str) -> None:
    run = _Run(tmp_path, node)
    run.state.written = (_API,)
    builder = DocsDocumentsPromptBuilder(
        _GRAPH,
        plugin_dir=_ROOT / "plugin",
        state=run.state,
        progress=run.progress,
        state_dir="state",
    )
    first = builder(_dispatch(node))
    assert isinstance(run.run(Failed("infra", "timed out")), Failed)
    assert isinstance(run.run(Completed("nonsense")), Failed)
    assert builder(_dispatch(node)) == first


# --- the reports --------------------------------------------------------------------------------


def _observed(node: str, text: str) -> tuple[str, str, str, str]:
    return (
        "agent-contract",
        f"The docs {node} of guide reported an untrusted instruction it did not follow",
        text,
        "a person should read the quoted text in its source",
    )


@pytest.mark.parametrize("node", ["write", "revise", "index"])
def test_each_note_is_logged_and_only_a_report_is_kept(tmp_path: Path, node: str) -> None:
    run = _Run(tmp_path, node)
    notes = ["a wrong\nhint", 3, _REPORT.replace(" (", "\n("), _REPORT]
    run.run(Completed("written"), {"doc_path": "docs/guide.md", "notes": notes})
    assert run.record() == replace(_AFTER_WRITTEN[node], reports=(_REPORT,))
    assert run.lines() == [
        f"D: docs {node} of guide note: a wrong hint",
        f"D: docs {node} of guide note: {_REPORT}",
        f"D: docs {node} of guide note: {_REPORT}",
    ]
    assert run.observations.added == [_observed(node, _REPORT)]


@pytest.mark.parametrize(("outcome", "step"), [("PASS", "passed"), ("FAIL", "failed")])
def test_a_summary_holding_a_report_is_kept_whatever_the_verdict(
    tmp_path: Path, outcome: str, step: str
) -> None:
    run = _Run(tmp_path, "review", replace(_WRITTEN, reports=("an earlier one",)))
    summary = f"accurate; {_REPORT}"
    run.run(Completed(outcome), {"summary": summary})
    assert run.record().step == step
    assert run.record().reports == ("an earlier one", summary)
    assert run.observations.added == [_observed("review", summary)]


def test_a_report_in_a_refused_answer_is_kept_once_over_the_retry(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    run.run(Completed("written"), {"doc_path": "docs/other.md", "notes": [_REPORT]})
    assert (run.record().step, run.record().reports) == ("open", (_REPORT,))
    run.run(Completed("written"), {"doc_path": "docs/guide.md", "notes": [_REPORT]})
    assert (run.record().step, run.record().reports) == ("written", (_REPORT,))
    assert run.observations.added == [_observed("write", _REPORT)]


# --- a docs catalog run -------------------------------------------------------------------------


def test_a_state_with_only_a_slug_and_a_path_is_enough(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    state = _CatalogState(_CatalogTarget("guide", "docs/guide.md"))
    result = Completed("written")
    assert run.run(result, {"doc_path": "docs/guide.md"}, state=state) is result
    assert run.record() == _AFTER_WRITTEN["write"]


def test_each_line_opens_with_the_phase(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    outside = tmp_path / "outside.md"
    outside.write_bytes(_TEXT)
    (run.copy / "docs" / "guides.md").symlink_to(outside)
    answer = {"doc_path": "docs/guides.md", "notes": ["a wrong hint"]}
    run.run(Completed("written"), answer, phase="docs")
    run.run(Completed("blocker"), {"blocker": "no file"}, phase="docs")
    assert run.log.read_text(encoding="utf-8").splitlines() == [
        _heartbeat("write"),
        "docs: docs target guide: docs/guide.md",
        "docs: docs write of guide note: a wrong hint",
        "docs: docs write of guide: 'docs/guides.md' was not put back: "
        "docs/guides.md: docs/guides.md is a symbolic link",
        "docs: docs write of guide failed: the answer names 'docs/guides.md', not 'docs/guide.md'",
        _heartbeat("write"),
        "docs: docs target guide: docs/guide.md",
        "docs: docs write of guide failed: no file",
    ]


def test_the_gaps_of_a_writing_and_of_its_revision_are_kept_once_in_order(tmp_path: Path) -> None:
    run = _Run(tmp_path, "write")
    gaps = ["no\nexport", 3, " ", f"no import, see {run.copy}/src/a.py", "no export"]
    answer = {"doc_path": "docs/guide.md", "parity_gaps": gaps}
    run.run(Completed("written"), answer, keep_gaps=True)
    kept = ("no export", "no import, see src/a.py")
    assert run.record() == replace(_AFTER_WRITTEN["write"], gaps=kept)
    run.node = "review"
    (run.copy / _NEXT_REVIEW).write_text("**Verdict:** FAIL\n", encoding="utf-8")
    run.run(Completed("FAIL"), {"summary": "two errors"}, keep_gaps=True)
    assert (run.record().step, run.record().gaps) == ("failed", kept)
    run.node = "revise"
    answer = {"doc_path": "docs/guide.md", "parity_gaps": ["no sync", "no export"]}
    run.run(Completed("written"), answer, keep_gaps=True)
    assert (run.record().step, run.record().gaps) == ("written", (*kept, "no sync"))


@pytest.mark.parametrize("node", ["write", "revise", "index"])
def test_gaps_are_ignored_by_default(tmp_path: Path, node: str) -> None:
    run = _Run(tmp_path, node)
    run.run(Completed("written"), {"doc_path": "docs/guide.md", "parity_gaps": ["no export"]})
    assert run.record() == _AFTER_WRITTEN[node]


# --- a lone surrogate ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("node", "result", "answer", "change", "lines"),
    [
        (
            "write",
            Completed("blocker"),
            {"blocker": "no \ud83d file"},
            {"cause": "no ? file"},
            ["D: docs write of guide failed: no ? file"],
        ),
        (
            "review",
            Completed("FAIL"),
            {"summary": "two \ud83d errors"},
            {"step": "failed", "summary": "two ? errors"},
            [],
        ),
        (
            "index",
            Completed("written"),
            {"doc_path": "docs/guide.md", "notes": [_REPORT + "\ud83d"]},
            {
                "step": "passed",
                "digest": _DIGEST,
                "reports": (_REPORT + "?",),
                "agent_out": False,
            },
            [f"D: docs index of guide note: {_REPORT}?"],
        ),
        (
            "review",
            Completed("PASS"),
            {"summary": "good", "missed_docs": ["a\ud83d"]},
            {"step": "passed", "missed": ("a?",)},
            [],
        ),
        (
            "write",
            Completed("written"),
            {"doc_path": "docs/\ud83d.md"},
            {"cause": "the answer names 'docs/?.md', not 'docs/guide.md'"},
            ["D: docs write of guide failed: the answer names 'docs/?.md', not 'docs/guide.md'"],
        ),
        (
            "revise",
            Failed("infra", "bad \ud83d return"),
            None,
            {"cause": "bad ? return"},
            ["D: docs revise of guide failed: bad ? return"],
        ),
    ],
    ids=["blocker", "summary", "note", "missed", "doc_path", "inner failure"],
)
def test_a_lone_surrogate_reaches_neither_the_record_nor_the_log(
    tmp_path: Path,
    node: str,
    result: NodeResult,
    answer: Mapping[str, object] | None,
    change: Mapping[str, object],
    lines: list[str],
) -> None:
    run = _Run(tmp_path, node)
    returned = run.run(result, answer)
    record = run.record()
    assert record == replace(_OUT[node], **change)  # type: ignore[arg-type]
    for value in astuple(record):
        for text in value if isinstance(value, tuple) else (value,):
            str(text).encode("utf-8")
    assert run.lines() == lines
    if isinstance(returned, Failed):
        returned.reason.encode("utf-8")


# --- a wiring mistake ---------------------------------------------------------------------------


@pytest.mark.parametrize("node", ["survey", "save"])
def test_a_node_that_dispatches_no_document_is_a_value_error(tmp_path: Path, node: str) -> None:
    run = _Run(tmp_path, "write")
    run.node = node
    with pytest.raises(ValueError) as raised:
        run.run(Completed("written"))
    assert str(raised.value) == f"graph has no document dispatch node '{node}'"
