"""The rule this file exists to enforce: in a docs phase typed in a terminal, no function node runs
over a change of the user's that it would put back or commit, and every other one runs; and no agent
goes out over an input file that was not screened, a round's review file included, while a return
that is owed is always taken.

`GuardedDocsFunctions` stands over an inner host that records its calls, and `ScreenedExecutor` over
the real `DocsDocumentsExecutor` and `TerminalExecutor`. Every repository is planted under
`tmp_path`, with the machine's `git` configuration shut out. Every expected value is a literal.

Deliberately not covered:
- Which files are the user's: `test_docs_phase_changes.py`'s.
- The row the two wrappers are put into, and the question the graph asks.
"""

import asyncio
import json
import os
from functools import partial
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, Dispatch, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.claude_executor import SessionUsage
from devscene_flow_host.host.docs_documents_dispatch import (
    DocsDocumentsExecutor,
    DocsDocumentsState,
)
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.screened_prompt import (
    PromptEdited,
    require_screened_fixes,
    require_screened_prompt,
)
from devscene_flow_host.host.terminal_docs_phase import GuardedDocsFunctions, ScreenedExecutor
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalDrive, TerminalExecutor
from devscene_flow_host.records.docs_targets import DocsTarget
from devscene_flow_host.records.plugin_contracts import AgentContract
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_docs_survey.graph.json"
)
_LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_GUIDE: Final = "docs/guide.md"
_CONFIG: Final = "devscene.config.json"
_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_RETURN: Final = "state/scratch/flow-walker-feat_x/write.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_OPEN: Final = (
    "# Documentation targets — feat_x\n\n## Survey — task\n"
    "- surveyed: 0123abc\n- result: targets\n"
    f"- [ ] `guide` · update · {_GUIDE}\n  - reason: a new flag\n  - hints:\n"
)
# One change of the user's of each kind.
_EDITS: Final = {
    _LIST: _OPEN.replace("a new flag", "my reason"),
    _GUIDE: "# Mine\n",
    _REGISTER: "- mine\n",
}
_LOOKS_AT: Final = {
    "check_docs_survey": [_LIST],
    "commit_docs_targets": [_LIST],
    "next_docs_target": [_LIST, _GUIDE, _REGISTER],
    "commit_docs_document": [_LIST, _GUIDE, _REGISTER],
    "close_docs_target": [_LIST, _GUIDE, _REGISTER],
    "finish_docs_list": [_LIST, _REGISTER],
    "settle_docs_phase_off": [],
    "tick_docs_survey": [],
}
_REFUSED: Final = (
    "you have uncommitted changes in files this run would put back or commit: {paths}. "
    "Commit them or move them away, then answer."
)


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _config(docs: object) -> str:
    config = {
        "defaultBranch": "main",
        "stateDir": "state",
        "scriptsDir": "bin",
        "phases": {"docs": docs},
        "docs": {"root": "docs"},
    }
    return json.dumps(config)


class _Inner:
    def __init__(self) -> None:
        self.ran: list[str] = []

    def provides(self, function: str) -> bool:
        return function == "tick_docs_survey"

    async def run(self, call: Call) -> NodeResult:
        self.ran.append(call.function)
        return Completed("done")


class _Copy:
    """A run copy on `feat_x` whose `HEAD` holds a list with one open target and its document."""

    def __init__(self, tmp_path: Path, *, target_list: str = _OPEN) -> None:
        self.root = tmp_path / "copy"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "feat_x")
        texts = {
            _CONFIG: _config(True),
            ".gitignore": "state/.flow_walker_state/\nstate/scratch/\n",
            _LIST: target_list,
            _GUIDE: "# Guide\n",
        }
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], "chore: Plant")
        self.inner = _Inner()

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def guarded(self) -> GuardedDocsFunctions:
        return GuardedDocsFunctions(
            self.inner,
            repo_root=self.root,
            main_repo=self.root.parent / "main",
            state_dir="state",
            branch="feat_x",
            home=None,
            run="task",
        )

    def answer(self, function: str) -> NodeResult:
        call = Call(node="x", function=function, args={}, counters={}, closed_round=(), passed=())
        return asyncio.run(self.guarded().run(call))


# --- the function nodes -------------------------------------------------------------------------


@pytest.mark.parametrize("rel", [_LIST, _GUIDE, _REGISTER], ids=["list", "document", "record"])
@pytest.mark.parametrize("function", list(_LOOKS_AT))
def test_a_function_runs_only_over_a_change_it_does_not_look_at(
    tmp_path: Path, function: str, rel: str
) -> None:
    copy = _Copy(tmp_path)
    copy.write(rel, _EDITS[rel])
    result = copy.answer(function)
    if rel in _LOOKS_AT[function]:
        assert result == Failed("agent", _REFUSED.format(paths=rel))
        assert copy.inner.ran == []
    else:
        assert result == Completed("done")
        assert copy.inner.ran == [function]
    assert (copy.root / rel).read_text(encoding="utf-8") == _EDITS[rel]


def test_every_change_a_function_looks_at_is_in_the_one_sentence(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    for rel, text in _EDITS.items():
        copy.write(rel, text)
    everything = _REFUSED.format(paths=f"{_LIST}, {_GUIDE}, {_REGISTER}")
    assert copy.answer("next_docs_target") == Failed("agent", everything)
    without_document = _REFUSED.format(paths=f"{_LIST}, {_REGISTER}")
    assert copy.answer("finish_docs_list") == Failed("agent", without_document)
    assert copy.inner.ran == []


@pytest.mark.parametrize("function", list(_LOOKS_AT))
def test_a_function_runs_over_no_change_and_once_the_change_is_gone(
    tmp_path: Path, function: str
) -> None:
    copy = _Copy(tmp_path)
    assert copy.answer(function) == Completed("done")
    copy.write(_LIST, _EDITS[_LIST])
    copy.answer(function)
    copy.write(_LIST, _OPEN)
    copy.inner.ran.clear()
    assert copy.answer(function) == Completed("done")
    assert copy.inner.ran == [function]


@pytest.mark.parametrize("config", [_config(False), _config("yes"), "{"])
def test_the_check_is_not_guarded_while_the_docs_phase_is_not_on(
    tmp_path: Path, config: str
) -> None:
    copy = _Copy(tmp_path)
    copy.write(_LIST, _EDITS[_LIST])
    copy.write(_CONFIG, config)
    assert copy.answer("check_docs_survey") == Completed("done")
    assert copy.inner.ran == ["check_docs_survey"]


def test_the_check_runs_over_a_committed_list_that_does_not_parse(tmp_path: Path) -> None:
    broken = _OPEN.replace("- result: targets", "- result: some")
    copy = _Copy(tmp_path, target_list=broken)
    copy.write(_LIST, _OPEN)
    assert copy.answer("check_docs_survey") == Completed("done")
    assert copy.inner.ran == ["check_docs_survey"]


@pytest.mark.parametrize("function", [name for name, looked in _LOOKS_AT.items() if looked])
def test_a_check_that_fails_refuses_without_naming_a_machine_path(
    tmp_path: Path, function: str
) -> None:
    copy = _Copy(tmp_path)
    (copy.root / ".git/HEAD").unlink()
    result = copy.answer(function)
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith("your uncommitted changes could not be checked: ")
    assert str(tmp_path) not in result.reason
    assert copy.inner.ran == []


def test_what_the_host_provides_is_the_inner_ones(tmp_path: Path) -> None:
    guarded = _Copy(tmp_path).guarded()
    assert guarded.provides("tick_docs_survey")
    assert not guarded.provides("another")


# --- the agents ---------------------------------------------------------------------------------

_WRITE: Final = Dispatch("write", "docs-writer", None, {}, None, None, (), ())
_CONTRACT: Final = AgentContract(
    "docs-writer",
    (),
    {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["outcome", "doc_path"],
        "properties": {"outcome": {"enum": ["written"]}, "doc_path": {"type": "string"}},
    },
)
_TARGET: Final = DocsTarget(
    mark=" ",
    slug="guide",
    action="update",
    path=_GUIDE,
    reason="a new flag",
    hints="",
    cause="",
)
_AT_OPEN: Final = TargetProgress(
    surveyed="0123abc",
    slug="guide",
    path=_GUIDE,
    step="open",
    fixes=0,
    rewrites=0,
    digest=None,
    review_path=None,
    summary=None,
    cause=None,
    missed=(),
    reports=(),
    agent_out=False,
)


class _Returns:
    def __init__(self) -> None:
        self.documents: dict[str, dict[str, object]] = {}

    def record(self, usage: SessionUsage) -> None:
        if usage.return_document is not None:
            self.documents[usage.node] = dict(usage.return_document)


class _Typed:
    """The copy with a screened prompt and `guide` at its first step; `call` starts one process.
    With `of_round` the check is round 1's, whose review file is screened too."""

    def __init__(self, tmp_path: Path, *, of_round: bool = False) -> None:
        self.copy = _Copy(tmp_path)
        self.require_screened = (
            partial(require_screened_fixes, number=1) if of_round else require_screened_prompt
        )
        screened = ""
        for rel in (_PROMPT, _REVIEW) if of_round else (_PROMPT,):
            self.copy.write(rel, "abc")
            screened += f"  - screened: {rel} sha256={_ABC_SHA}\n"
        self.copy.write(_LEDGER, f"# Flow progress\n\n## Planning\n{screened}")
        self.progress = DocsProgressStore(self.copy.root, "state", "feat_x")
        self.progress.write(_AT_OPEN)
        self.lines: list[str] = []
        self.call()

    def call(self) -> None:
        root = self.copy.root
        self.drive = TerminalDrive(root, "state", "feat_x", narrate=self.lines.append)
        returns = _Returns()
        agents = TerminalExecutor(
            contracts={"docs-writer": _CONTRACT},
            prompt_builder=lambda _dispatch: "Write it.\n",
            usage_sink=returns,
            cwd=root,
            drive=self.drive,
        )
        documents = DocsDocumentsExecutor(
            agents,
            graph=_GRAPH,
            documents=returns.documents.get,
            state=DocsDocumentsState(target=_TARGET),
            progress=self.progress,
            repo_root=root,
            main_repo=root.parent / "main",
            state_dir="state",
            home=None,
            narrate=self.lines.append,
            observations=Observations(),
        )
        self.executor = self.drive.wrap(
            ScreenedExecutor(
                documents,
                drive=self.drive,
                repo_root=root,
                state_dir="state",
                branch="feat_x",
                require_screened=self.require_screened,
            )
        )

    def run(self) -> NodeResult:
        return asyncio.run(self.executor.run(_WRITE))

    def hands_out(self) -> None:
        with pytest.raises(AgentsNeeded):
            self.run()
        self.drive.hold("task_docs_survey", {}, checklist=None)

    def record_bytes(self) -> dict[Path, bytes]:
        folder = self.copy.root / "state/.flow_walker_state"
        return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def test_an_agent_goes_out_over_the_screened_prompt(tmp_path: Path) -> None:
    typed = _Typed(tmp_path)
    typed.hands_out()
    record = typed.progress.read()
    assert record is not None and record.agent_out
    assert [agent.node for agent in typed.drive.pending()] == ["write"]


def test_no_agent_goes_out_over_an_edited_prompt_and_the_record_stays(tmp_path: Path) -> None:
    typed = _Typed(tmp_path)
    typed.copy.write(_PROMPT, "abc, and more")
    before = typed.record_bytes()
    assert before
    with pytest.raises(PromptEdited):
        typed.run()
    assert typed.record_bytes() == before
    assert (typed.drive.pending(), typed.lines) == ((), [])


def test_an_owed_return_is_taken_over_an_edited_prompt(tmp_path: Path) -> None:
    typed = _Typed(tmp_path)
    typed.hands_out()
    typed.copy.write(_GUIDE, "abc")
    typed.copy.write(_RETURN, return_block({"outcome": "written", "doc_path": _GUIDE}))
    typed.copy.write(_PROMPT, "abc, and more")
    typed.call()
    assert typed.run() == Completed("written")
    record = typed.progress.read()
    assert record is not None
    assert (record.step, record.digest) == ("written", _ABC_SHA)


def test_no_agent_of_a_round_goes_out_over_an_edited_review(tmp_path: Path) -> None:
    typed = _Typed(tmp_path, of_round=True)
    typed.copy.write(_REVIEW, "abc, and more")
    before = typed.record_bytes()
    with pytest.raises(PromptEdited) as raised:
        typed.run()
    assert str(raised.value) == (
        "the review file state/user_reviews/feat_x_review.md was not screened as it is now"
    )
    assert typed.record_bytes() == before
    assert typed.drive.pending() == ()


def test_an_owed_return_of_a_round_is_taken_over_an_edited_review(tmp_path: Path) -> None:
    typed = _Typed(tmp_path, of_round=True)
    typed.hands_out()
    typed.copy.write(_GUIDE, "abc")
    typed.copy.write(_RETURN, return_block({"outcome": "written", "doc_path": _GUIDE}))
    typed.copy.write(_REVIEW, "abc, and more")
    typed.call()
    assert typed.run() == Completed("written")


def test_an_attempt_repeated_in_the_same_call_is_screened_again(tmp_path: Path) -> None:
    typed = _Typed(tmp_path)
    typed.hands_out()
    typed.copy.write(_RETURN, "I could not finish.")
    typed.copy.write(_PROMPT, "abc, and more")
    typed.call()
    failed = typed.run()
    assert isinstance(failed, Failed)
    assert failed.failure == "infra"
    before = typed.record_bytes()
    with pytest.raises(PromptEdited):
        typed.run()
    assert typed.record_bytes() == before
    assert typed.drive.pending() == ()
