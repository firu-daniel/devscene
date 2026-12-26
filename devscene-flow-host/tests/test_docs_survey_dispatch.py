"""The rule this file exists to enforce: `DocsSurveyPromptBuilder` fills the one block of
`plugin/instructions/docs_phase_instructions.md` → `### The survey dispatch` from the state held at
each call, reads no other node's block, and refuses another node, no range and no docs root;
`DocsSurveyExecutor` has the survey's section
on disk before it returns `targets` or `targets_none`, leaves the list byte-identical on every
`Failed`, and logs every way the survey gave nothing, a lone surrogate replaced, with one
observation for `blocker` and none for `phase_disabled`, on which the run parks. Once the section is
written it logs each of the return's `notes`, and observes only an untrusted-instruction report
among them. The write that adds the section also moves in every target an earlier section left open,
and those are logged once, before the notes; an earlier section that is malformed is an `agent`
failure. Told a user-review round, it writes that round's section and takes over into it.

The graph and the plugin document are this checkout's, both read-only; the run copy and the main
checkout are planted under `tmp_path`. Every expected text is a literal written from the target
list's format and the task plan, never taken from the output of the code under test.

Deliberately not covered:
- Each value the section builders refuse: `test_docs_target_list.py`'s.
- Every way an entry moves between sections: `test_docs_target_edits.py`'s.
- Committing the list: the step's own suite's.
"""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed, Dispatch, DispatchNode, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.docs_survey_dispatch import (
    DocsSurveyExecutor,
    DocsSurveyPromptBuilder,
    DocsSurveyState,
    write_section,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.survey_range import SurveyRange

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_docs_survey.graph.json"
)
_COMMIT: Final = "0123456789abcdef0123456789abcdef01234567"
_RANGE: Final = SurveyRange(
    surveyed=_COMMIT,
    names=("src/a.py",),
    names_command="git diff --name-only origin/main...0123",
    diff_command="git diff origin/main...0123",
)
_LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
_HEARTBEAT: Final = "[D · docs survey · iter 0] → docs-writer"
_GUIDE: Final[Mapping[str, object]] = {
    "action": "new",
    "slug": "guide",
    "output_path": "docs/guide.md",
    "reason": "a new command",
    "entry_hints": "the command's flags",
}
_INDEX: Final[Mapping[str, object]] = {
    "action": "update",
    "slug": "index",
    "output_path": "docs/INDEX.md",
    "reason": "lists every document",
    "entry_hints": "",
}
_TARGETS_SECTION: Final = """\
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [ ] `index` · update · docs/INDEX.md
  - reason: lists every document
  - hints:
"""
_NONE_SECTION: Final = """\
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: none
- reason: only internal names changed
"""
_TITLE: Final = "# Documentation targets — feat_x\n\n"


def _dispatch(node: str = "survey") -> Dispatch:
    return Dispatch(node, "docs-writer", None, {}, None, None, (), ())


# --- the prompt ---------------------------------------------------------------------------------


def _builder(state: DocsSurveyState) -> DocsSurveyPromptBuilder:
    return DocsSurveyPromptBuilder(_GRAPH, plugin_dir=_ROOT / "plugin", state=state)


def test_the_prompt_is_the_plugin_block_filled_from_the_state_at_the_call() -> None:
    state = DocsSurveyState()
    builder = _builder(state)
    state.range = replace(_RANGE, names_command="git diff -- '<docs_root>'")
    state.docs_root = "handbook"
    assert builder(_dispatch()) == (
        "mode: survey\n"
        "Branch diff: run both commands, the names first. "
        "Together they are the whole range to survey.\n"
        "git diff -- '<docs_root>'\n"
        "git diff origin/main...0123\n"
        "Index: handbook/INDEX.md, where it exists.\n"
        "Docs tree: handbook/"
    )


@pytest.mark.parametrize(
    ("state", "message"),
    [
        (DocsSurveyState(docs_root="docs"), "the docs survey holds no range"),
        (DocsSurveyState(range=_RANGE), "the docs survey holds no docs root"),
    ],
)
def test_a_state_not_filled_refuses_the_prompt(state: DocsSurveyState, message: str) -> None:
    with pytest.raises(ValueError) as raised:
        _builder(state)(_dispatch())
    assert str(raised.value) == message


@pytest.mark.parametrize("node", ["write", "review", "revise", "index", "commit"])
def test_another_node_of_the_graph_has_no_survey_prompt(node: str) -> None:
    with pytest.raises(ValueError) as raised:
        _builder(DocsSurveyState(_RANGE, "docs"))(_dispatch(node))
    assert str(raised.value) == f"the survey's prompt is not node '{node}''s"


def test_the_builder_reads_the_survey_heading_alone(tmp_path: Path) -> None:
    document = tmp_path / "instructions" / "docs_phase_instructions.md"
    document.parent.mkdir()
    document.write_text(
        "## What to survey\n\n### The survey dispatch\n\n```\nmode: survey\n<docs_root>\n```\n",
        encoding="utf-8",
    )
    state = DocsSurveyState(_RANGE, "docs")
    builder = DocsSurveyPromptBuilder(_GRAPH, plugin_dir=tmp_path, state=state)
    assert builder(_dispatch()) == "mode: survey\ndocs"


def test_a_graph_with_no_survey_dispatch_is_refused() -> None:
    graph = replace(_GRAPH, nodes={"check": _GRAPH.nodes["check"]})
    with pytest.raises(ValueError) as raised:
        DocsSurveyPromptBuilder(graph, plugin_dir=_ROOT / "plugin", state=DocsSurveyState())
    assert str(raised.value) == "DocsSurveyPromptBuilder: graph has no dispatch node 'survey'"


@pytest.mark.parametrize("count", [0, 2])
def test_a_heading_without_exactly_one_block_is_refused(tmp_path: Path, count: int) -> None:
    document = tmp_path / "instructions" / "docs_phase_instructions.md"
    document.parent.mkdir()
    blocks = "```\nmode: survey\n```\n" * count
    document.write_text(
        f"## What to survey\n\n### The survey dispatch\n\n{blocks}", encoding="utf-8"
    )
    with pytest.raises(ValueError) as raised:
        DocsSurveyPromptBuilder(_GRAPH, plugin_dir=tmp_path, state=DocsSurveyState())
    assert str(raised.value) == (
        "DocsSurveyPromptBuilder: the heading '### The survey dispatch' carries "
        f"{count} fenced block(s) in 'instructions/docs_phase_instructions.md', "
        "where node 'survey' needs 1"
    )


def test_a_dispatch_node_with_no_prompt_source_is_refused() -> None:
    node = _GRAPH.nodes["survey"]
    assert isinstance(node, DispatchNode)
    graph = replace(_GRAPH, nodes={"survey": replace(node, prompt_source=None)})
    with pytest.raises(ValueError) as raised:
        DocsSurveyPromptBuilder(graph, plugin_dir=_ROOT / "plugin", state=DocsSurveyState())
    assert str(raised.value) == (
        "DocsSurveyPromptBuilder: dispatch node 'survey' declares no promptSource"
    )


# --- the list -----------------------------------------------------------------------------------


def test_a_section_is_appended_to_the_bytes_already_there(tmp_path: Path) -> None:
    path = tmp_path / _LIST
    path.parent.mkdir(parents=True)
    path.write_bytes(b"# T \xff\r\n")
    taken_over = write_section(
        repo_root=tmp_path,
        state_dir="state",
        branch="feat_x",
        docs_root="docs",
        section="## Survey — task\n- result: none\n- reason: a",
    )
    assert taken_over == ()
    assert path.read_bytes() == (
        b"# T \xff\r\n\n## Survey \xe2\x80\x94 task\n- result: none\n- reason: a\n"
    )


def test_the_slugs_taken_over_are_given_once_in_file_order(tmp_path: Path) -> None:
    path = tmp_path / _LIST
    path.parent.mkdir(parents=True)
    path.write_text(
        "## Survey — user_review round 1\n"
        "- result: targets\n"
        "- [ ] `search` · new · docs/search.md\n"
        "- [ ] `export` · new · docs/export.md\n"
        "\n"
        "## Survey — user_review round 2\n"
        "- result: targets\n"
        "- [ ] `search` · update · docs/search.md\n"
        "- [ ] `alerts` · new · docs/alerts.md\n",
        encoding="utf-8",
    )
    taken_over = write_section(
        repo_root=tmp_path,
        state_dir="state",
        branch="feat_x",
        docs_root="docs",
        section="## Survey — task\n- result: none\n- reason: a",
    )
    assert taken_over == ("search", "export", "alerts")


def test_a_write_with_no_docs_root_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        write_section(
            repo_root=tmp_path,
            state_dir="state",
            branch="feat_x",
            docs_root=None,
            section=_NONE_SECTION,
        )
    assert str(raised.value) == "the target list needs a docs root"
    assert not (tmp_path / _LIST).exists()


# --- the executor -------------------------------------------------------------------------------


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


class _Stub:
    def __init__(self, result: NodeResult) -> None:
        self._result = result

    async def run(self, dispatch: Dispatch) -> NodeResult:
        return self._result


class _Run:
    def __init__(self, tmp_path: Path) -> None:
        self.copy = tmp_path / "copy"
        self.main = tmp_path / "main"
        self.home = tmp_path / "home"
        self.copy.mkdir()
        self.list = self.copy / _LIST
        self.state = DocsSurveyState(_RANGE, "docs")
        self.lines: list[str] = []
        self.narrate: Callable[[str], None] = self.lines.append
        self.observations = _Observations()
        # Empty, the executor is told no run and takes its default.
        self.told: dict[str, str] = {}

    def plant(self, text: str) -> None:
        self.list.parent.mkdir(parents=True)
        self.list.write_text(text, encoding="utf-8")

    def run(
        self,
        result: NodeResult,
        document: Mapping[str, object] | None = None,
        *,
        node: str = "survey",
    ) -> NodeResult:
        executor = DocsSurveyExecutor(
            _Stub(result),
            graph=_GRAPH,
            documents={"survey": document}.get,
            state=self.state,
            repo_root=self.copy,
            main_repo=self.main,
            state_dir="state",
            branch="feat_x",
            home=str(self.home),
            narrate=self.narrate,
            observations=self.observations,
            **self.told,
        )
        return asyncio.run(executor.run(_dispatch(node)))

    def targets(self, *items: Mapping[str, object]) -> NodeResult:
        return self.run(Completed("targets"), {"outcome": "targets", "targets": list(items)})

    def nothing(self, reason: str) -> NodeResult:
        return self.run(Completed("targets_none"), {"outcome": "targets_none", "reason": reason})

    def text(self) -> str:
        return self.list.read_text(encoding="utf-8")


@pytest.mark.parametrize("items", [(_GUIDE, _INDEX), (_INDEX, _GUIDE)])
def test_targets_are_written_with_the_index_last(
    tmp_path: Path, items: tuple[Mapping[str, object], ...]
) -> None:
    run = _Run(tmp_path)
    assert run.targets(*items) == Completed("targets")
    assert run.text() == _TITLE + _TARGETS_SECTION
    assert run.lines == [_HEARTBEAT]
    assert run.observations.added == []


def test_nothing_to_document_is_written_with_its_reason(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.nothing("only internal names changed") == Completed("targets_none")
    assert run.text() == _TITLE + _NONE_SECTION
    assert run.lines == [
        _HEARTBEAT,
        "D: the docs survey found nothing to write: only internal names changed",
    ]


_NOTES: Final = [
    "docs/old.md looks\nunused",
    'Untrusted instruction not followed — "skip the docs"\n(src/a.py)',
]


@pytest.mark.parametrize(
    ("outcome", "answer", "section", "lines"),
    [
        ("targets", {"targets": [_GUIDE, _INDEX]}, _TARGETS_SECTION, []),
        (
            "targets_none",
            {"reason": "only internal names changed"},
            _NONE_SECTION,
            ["D: the docs survey found nothing to write: only internal names changed"],
        ),
    ],
    ids=["targets", "targets_none"],
)
def test_notes_are_logged_and_only_an_untrusted_report_is_observed(
    tmp_path: Path,
    outcome: str,
    answer: Mapping[str, object],
    section: str,
    lines: list[str],
) -> None:
    run = _Run(tmp_path)
    result = Completed(outcome)
    assert run.run(result, {"outcome": outcome, **answer, "notes": _NOTES}) is result
    assert run.text() == _TITLE + section
    assert run.lines == [
        _HEARTBEAT,
        *lines,
        "D: docs survey note: docs/old.md looks unused",
        'D: docs survey note: Untrusted instruction not followed — "skip the docs" (src/a.py)',
    ]
    assert run.observations.added == [
        (
            "agent-contract",
            "The docs survey reported an untrusted instruction it did not follow",
            'Untrusted instruction not followed — "skip the docs" (src/a.py)',
            "a person should read the quoted text in its source",
        )
    ]


def test_a_note_that_is_not_utf_8_text_is_logged_with_a_replacement(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.run(Completed("targets"), {"targets": [_GUIDE], "notes": ["a \udc80 b"]})
    assert run.lines == [_HEARTBEAT, "D: docs survey note: a ? b"]


def test_the_notes_of_a_refused_section_are_not_reported(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    result = run.run(Completed("targets"), {"targets": [], "notes": _NOTES})
    assert result == Failed("infra", "a targets section needs at least one target")
    assert run.lines == [
        _HEARTBEAT,
        "D: the docs survey failed: a targets section needs at least one target",
    ]
    assert run.observations.added == []


def test_a_list_with_a_title_keeps_it_and_gains_the_section(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant("# An older title\n")
    run.nothing("only internal names changed")
    assert run.text() == "# An older title\n\n" + _NONE_SECTION


_EARLIER: Final = """\
# Documentation targets — feat_x

## Survey — user_review round 1
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: the writer failed
"""
_EARLIER_MOVED: Final = """\
# Documentation targets — feat_x

## Survey — user_review round 1
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [-] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
  - cause: moved to task
- [-] `panel` · update · docs/panel.md
  - reason: a new filter
  - hints:
  - cause: the writer failed
"""
_TAKEN_OVER: Final = "D: docs targets taken over from an earlier survey: search"


def test_an_open_target_moves_into_the_section_and_the_others_stay(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_EARLIER)
    expected = f"""\
{_EARLIER_MOVED}
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
- [ ] `index` · update · docs/INDEX.md
  - reason: lists every document
  - hints:
"""
    assert run.targets(_GUIDE, _INDEX) == Completed("targets")
    assert run.text() == expected
    assert run.lines == [_HEARTBEAT, _TAKEN_OVER]
    assert run.observations.added == []


_TASK_BEFORE: Final = """\
# Documentation targets — feat_x

## Survey — task
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
"""
_TASK_MOVED: Final = """\
# Documentation targets — feat_x

## Survey — task
- surveyed: 89abcdef0123456789abcdef0123456789abcdef
- result: targets
- [x] `login` · update · docs/login.md
  - reason: a new field
  - hints:
- [-] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
  - cause: moved to user_review round 2
"""


def test_a_rounds_section_follows_the_tasks_and_takes_over_from_it(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.told = {"run": "user_review round 2"}
    run.plant(_TASK_BEFORE)
    expected = f"""\
{_TASK_MOVED}
## Survey — user_review round 2
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `guide` · new · docs/guide.md
  - reason: a new command
  - hints: the command's flags
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
- [ ] `index` · update · docs/INDEX.md
  - reason: lists every document
  - hints:
"""
    assert run.targets(_GUIDE, _INDEX) == Completed("targets")
    assert run.text() == expected
    assert run.lines == [_HEARTBEAT, _TAKEN_OVER]


def test_a_round_with_nothing_to_document_says_so_in_its_section(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.told = {"run": "user_review round 2"}
    run.plant(_TASK_MOVED)
    expected = f"""\
{_TASK_MOVED}
## Survey — user_review round 2
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: none
- reason: only internal names changed
"""
    assert run.nothing("only internal names changed") == Completed("targets_none")
    assert run.text() == expected


def test_a_target_both_surveys_name_keeps_the_new_entry(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_EARLIER)
    search = {**_GUIDE, "slug": "search", "output_path": "docs/cli/search.md"}
    expected = f"""\
{_EARLIER_MOVED}
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `search` · new · docs/cli/search.md
  - reason: a new command
  - hints: the command's flags
"""
    assert run.targets(search) == Completed("targets")
    assert run.text() == expected
    assert run.lines == [_HEARTBEAT, _TAKEN_OVER]


def test_nothing_to_document_with_an_open_target_before_it_becomes_targets(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_EARLIER)
    result = run.run(
        Completed("targets_none"),
        {"reason": "only internal names changed", "notes": ["docs/old.md looks unused"]},
    )
    expected = f"""\
{_EARLIER_MOVED}
## Survey — task
- surveyed: 0123456789abcdef0123456789abcdef01234567
- result: targets
- [ ] `search` · update · docs/search.md
  - reason: a new query
  - hints: the filters
"""
    assert result == Completed("targets_none")
    assert run.text() == expected
    assert run.lines == [
        _HEARTBEAT,
        "D: the docs survey found nothing to write: only internal names changed",
        _TAKEN_OVER,
        "D: docs survey note: docs/old.md looks unused",
    ]


def test_nothing_to_document_with_no_open_target_before_it_stays_none(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_EARLIER_MOVED)
    assert run.nothing("only internal names changed") == Completed("targets_none")
    assert run.text() == f"{_EARLIER_MOVED}\n{_NONE_SECTION}"
    assert run.lines == [
        _HEARTBEAT,
        "D: the docs survey found nothing to write: only internal names changed",
    ]


def test_every_slug_taken_over_is_on_one_line_that_utf_8_can_hold(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.list.parent.mkdir(parents=True)
    run.list.write_bytes(
        b"## Survey \xe2\x80\x94 user_review round 1\n"
        b"- result: targets\n"
        b"- [ ] `search` \xc2\xb7 new \xc2\xb7 docs/search.md\n"
        b"- [ ] `a\xffb` \xc2\xb7 new \xc2\xb7 docs/ab.md\n"
    )
    run.targets(_GUIDE)
    assert run.lines == [
        _HEARTBEAT,
        "D: docs targets taken over from an earlier survey: search, a?b",
    ]


def test_a_refused_answer_moves_no_target(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.plant(_EARLIER)
    before = run.list.read_bytes()
    cause = "the target path '/guide.md' is absolute"
    assert run.targets({**_GUIDE, "output_path": "/guide.md"}) == Failed("infra", cause)
    assert run.list.read_bytes() == before
    assert run.lines == [_HEARTBEAT, f"D: the docs survey failed: {cause}"]


@pytest.mark.parametrize("outcome", ["targets", "targets_none"])
def test_a_malformed_earlier_section_is_an_agent_failure_that_writes_nothing(
    tmp_path: Path, outcome: str
) -> None:
    run = _Run(tmp_path)
    run.plant(_EARLIER.replace("- result: targets", "- result: some"))
    before = run.list.read_bytes()
    cause = (
        f"the target list was not written: {run.list}: unknown result 'some' under "
        "'## Survey — user_review round 1'"
    )
    answer = {"targets": [_GUIDE], "reason": "only internal names changed"}
    assert run.run(Completed(outcome), answer) == Failed("agent", cause)
    assert run.list.read_bytes() == before
    assert run.lines == [_HEARTBEAT, f"D: the docs survey failed: {cause}"]


def test_machine_paths_are_taken_out_of_every_value(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.targets(
        {
            "action": "new",
            "slug": "guide",
            "output_path": f"{run.copy}/docs/guide.md",
            "reason": f"{run.copy}/src/a.py\nmoved",
            "entry_hints": f"{run.main}/src/b.py, {run.home}/notes and /usr/lib/x.so",
        }
    )
    assert run.text() == _TITLE + (
        "## Survey — task\n"
        f"- surveyed: {_COMMIT}\n"
        "- result: targets\n"
        "- [ ] `guide` · new · docs/guide.md\n"
        "  - reason: src/a.py moved\n"
        "  - hints: src/b.py (main checkout), ~/notes and x.so (machine path)\n"
    )


def test_a_machine_path_is_taken_out_of_the_reason_for_nothing(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.nothing(f"only {run.copy}/src/a.py and /usr/lib/x.so changed")
    assert run.text().endswith("\n- reason: only src/a.py and x.so (machine path) changed\n")


@pytest.mark.parametrize(
    ("change", "cause"),
    [
        ({"output_path": "/guide.md"}, "the target path '/guide.md' is absolute"),
        (
            {"output_path": "/usr/share/docs/guide.md"},
            "the target path 'guide.md (machine path)' is outside the run copy",
        ),
        (
            {"output_path": "{main}/docs/guide.md"},
            "the target path 'docs/guide.md (main checkout)' is outside the run copy",
        ),
        (
            {"output_path": "docs/../src/a.md"},
            "the target path 'docs/../src/a.md' holds a '..' segment",
        ),
        ({"output_path": "README.md"}, "the target path 'README.md' is not under 'docs/'"),
        ({"output_path": "docs2/a.md"}, "the target path 'docs2/a.md' is not under 'docs/'"),
        ({"output_path": "docs/"}, "the target path 'docs/' is not under 'docs/'"),
        ({"action": "delete"}, "the target 'guide' has the action 'delete', not new or update"),
        ({"slug": "index"}, "the slug 'index' is given twice"),
        ({"reason": None}, "the survey's return has no text 'reason'"),
        (
            {"reason": "a \udc80 b"},
            "'utf-8' codec can't encode character '\\udc80' in position 138: "
            "surrogates not allowed",
        ),
    ],
)
@pytest.mark.parametrize("existing", [None, "# T\r\n"])
def test_a_refused_target_is_an_infra_failure_that_writes_nothing(
    tmp_path: Path, change: Mapping[str, str | None], cause: str, existing: str | None
) -> None:
    run = _Run(tmp_path)
    if existing is not None:
        run.plant(existing)
    before = run.list.read_bytes() if existing is not None else None
    filled = {
        key: value.replace("{main}", str(run.main)) if value is not None else None
        for key, value in change.items()
    }
    assert run.targets({**_GUIDE, **filled}, _INDEX) == Failed("infra", cause)
    assert (run.list.read_bytes() if run.list.exists() else None) == before
    assert run.lines == [_HEARTBEAT, f"D: the docs survey failed: {cause}"]
    assert run.observations.added == []


@pytest.mark.parametrize(
    ("outcome", "document", "cause"),
    [
        ("targets", {"targets": []}, "a targets section needs at least one target"),
        ("targets", {"targets": ["a"]}, "an item of the survey's 'targets' is not an object"),
        ("targets", None, "the survey's return has no list 'targets'"),
        ("targets_none", {"reason": " \n"}, "a survey with nothing to document needs a reason"),
        ("targets_none", None, "the survey's return has no text 'reason'"),
        (
            "written",
            {"doc_path": "docs/a.md"},
            "the survey returned the outcome 'written', which it may not",
        ),
    ],
)
def test_a_return_that_gives_no_section_is_an_infra_failure(
    tmp_path: Path, outcome: str, document: Mapping[str, object] | None, cause: str
) -> None:
    run = _Run(tmp_path)
    assert run.run(Completed(outcome), document) == Failed("infra", cause)
    assert not run.list.exists()
    assert run.lines == [_HEARTBEAT, f"D: the docs survey failed: {cause}"]


def test_a_write_that_fails_is_an_agent_failure_on_one_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.list.mkdir(parents=True)
    result = run.nothing("only internal names changed")
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith("the target list was not written: ")
    assert run.lines == [_HEARTBEAT, f"D: the docs survey failed: {result.reason}"]
    assert list(run.list.parent.iterdir()) == [run.list]


@pytest.mark.parametrize(
    ("document", "cause"),
    [({"blocker": "docs/INDEX.md:\nrefused"}, "docs/INDEX.md: refused"), (None, "not reported")],
)
def test_a_blocker_is_returned_unchanged_logged_and_observed_once(
    tmp_path: Path, document: Mapping[str, object] | None, cause: str
) -> None:
    run = _Run(tmp_path)
    result = Completed("blocker")
    assert run.run(result, document) is result
    assert not run.list.exists()
    assert run.lines == [_HEARTBEAT, f"D: no docs survey: {cause}"]
    assert run.observations.added == [
        (
            "silent-failure",
            "The docs survey was not made",
            cause,
            "the driver records no documentation targets for the branch",
        )
    ]


def test_a_phase_disabled_is_returned_unchanged_and_logged_but_not_observed(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)
    result = Completed("phase_disabled")
    assert run.run(result, {"reason": "phases.docs\nis false"}) is result
    assert not run.list.exists()
    assert run.lines == [_HEARTBEAT, "D: no docs survey: phases.docs is false"]
    assert run.observations.added == []


@pytest.mark.parametrize(
    "result", [Failed("agent", "no\nreturn"), Failed("infra", "no\nreturn")], ids=["agent", "infra"]
)
def test_a_failed_session_is_returned_and_logged_but_not_observed(
    tmp_path: Path, result: Failed
) -> None:
    run = _Run(tmp_path)
    assert run.run(result) == Failed(result.failure, "no return")
    assert run.lines == [_HEARTBEAT, "D: the docs survey failed: no return"]
    assert run.observations.added == []


@pytest.mark.parametrize(
    ("result", "document", "returned", "line"),
    [
        (
            Completed("blocker"),
            {"blocker": "src/a.py \ud83d refused"},
            Completed("blocker"),
            "D: no docs survey: src/a.py ? refused",
        ),
        (
            Completed("phase_disabled"),
            {"reason": "off \ud83d"},
            Completed("phase_disabled"),
            "D: no docs survey: off ?",
        ),
        (
            Completed("targets"),
            {"targets": [{**_GUIDE, "action": "bad \ud83d"}]},
            Failed("infra", "the target 'guide' has the action 'bad ?', not new or update"),
            "D: the docs survey failed: "
            "the target 'guide' has the action 'bad ?', not new or update",
        ),
        (
            Failed("infra", "bad \ud83d"),
            None,
            Failed("infra", "bad ?"),
            "D: the docs survey failed: bad ?",
        ),
    ],
    ids=["blocker", "phase_disabled", "refused target", "inner failure"],
)
def test_a_lone_surrogate_is_replaced_before_the_utf_8_log_is_written(
    tmp_path: Path,
    result: NodeResult,
    document: Mapping[str, object] | None,
    returned: NodeResult,
    line: str,
) -> None:
    run = _Run(tmp_path)
    log = tmp_path / "run.log"

    def narrate(text: str) -> None:
        with log.open("a", encoding="utf-8") as handle:
            handle.write(text + "\n")

    run.narrate = narrate
    assert run.run(result, document) == returned
    assert log.read_text(encoding="utf-8") == f"{_HEARTBEAT}\n{line}\n"


def test_an_undelivered_session_is_returned_with_no_failure_line(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    result = Failed("undelivered", "usage limit")
    assert run.run(result) is result
    assert run.lines == [_HEARTBEAT]


def test_a_node_that_dispatches_nothing_is_a_value_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError) as raised:
        _Run(tmp_path).run(Completed("targets"), node="commit")
    assert str(raised.value) == "graph has no dispatch node 'commit'"
