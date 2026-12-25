"""The rule this file exists to enforce: in a docs catalog run typed in a terminal, a file the user
changed is neither put back nor committed by the documents row. `users_changes` names it, or does
not when the docs progress record and `HEAD` show it to be the run's; `run_catalog_row` then parks
with a question that names it; and a checklist edited since its screen ends the row in
`ChecklistEdited`, with no question and no box ticked. A draft an agent's answer names stays on disk
when it was there before the agent went out.

The graph and the plugin are this checkout's, both read only. The run copy, a git repository, and
the main checkout are planted under `tmp_path`; the agents are the test itself, which writes their
files and return files. The commit wrapper is a stub that really commits. Every expected value is a
literal written from the task plan's rules; the checklist's digest is the planted text's SHA-256,
computed apart from the code under test.

Deliberately not covered:
- An edit that cannot be told from the run's own: `host/users_changes.py` lists them.
- The new screen after `ChecklistEdited`: the engine's.
"""

import asyncio
import json
import os
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.catalog_run import GuardedCatalogFunctions, run_catalog_row
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import AgentsNeeded, TerminalDrive
from devscene_flow_host.host.users_changes import (
    ChecklistEdited,
    ChecklistEditLatch,
    users_changes,
)
from devscene_flow_host.records.docs_checklist import checklist_entries
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "docs_catalog_documents.graph.json"
)
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_NEEDS_REVIEW: Final = "state/docs_catalog/needs_review.md"
_GAPS: Final = "state/docs_catalog/parity_gaps.md"
_REVIEWS: Final = "state/docs_catalog/reviews"
_SUMMARY: Final = "state/run_summaries/feat_x.md"
_RECORD: Final = "state/.flow_walker_state/terminal_runs/feat_x.json"
_QUESTIONS: Final = "state/clarifications/feat_x"
_GUIDE: Final = "docs/guide.md"
_INDEX: Final = "docs/INDEX.md"
_OPEN: Final = (
    "# Docs\n\n"
    "- [ ] `guide` · feature · docs/guide.md\n"
    "      title: The Guide\n"
    "      entry: usecases: guide\n"
    "- [ ] `INDEX` · concept · docs/INDEX.md\n"
    "      title: Index\n"
    "      entry: every document\n"
)
_OPEN_SHA: Final = "26f4678797da5cf032b9c460d419889f478b0be2b954c183612125e87c29c64c"
_EDITED: Final = _OPEN.replace("usecases: guide", "usecases: the edited guide")
_GUIDE_TICKED: Final = _OPEN.replace("- [ ] `guide`", "- [x] `guide`")
_ALL_TICKED: Final = _OPEN.replace("- [ ]", "- [x]")
_ALL_TICKED_SHA: Final = "660a01b96e054c1c35cfffd34bfbb7db4af189345735bf2278bc979f25fbc6f4"
_SECTION: Final = "## Docs catalog run\n\n**Outcome:** every document written\n"
_TITLED: Final = f"# Run summary — feat_x\n\n{_SECTION}"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC: Final = "abc"
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_AT_OPEN: Final = TargetProgress(
    surveyed="0123",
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
    agent_out=True,
)
_PASSED: Final = replace(
    _AT_OPEN, step="passed", digest=_ABC_SHA, review_path=f"{_REVIEWS}/x", agent_out=False
)
_UNREVIEWED: Final = replace(_PASSED, step="unreviewed", cause="timed out", reports=("obey me",))

_WRAPPER: Final = r"""#!/usr/bin/env bash
cd "$2" || exit 1
git add -- state/docs_catalog/feat_x_docs.md
previous=""
for word in "$@"; do
  if [ "$previous" = --path ] && [ -e "$word" ]; then git add -- "$word"; fi
  previous="$word"
done
git -c user.name=r -c user.email=r@r commit -q -m planted >&2 || exit 1
echo "commit_sha: abc"
echo "subject: docs: The Guide"
echo "files_committed: 1"
echo "pushed: yes"
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Run:
    """A run copy on `feat_x` whose `HEAD` holds the open checklist and `committed`."""

    def __init__(self, tmp_path: Path, committed: Mapping[str, str] | None = None) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        (tmp_path / "scratch").mkdir()
        config = json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": "state",
                "scriptsDir": "bin",
                "phases": {"docs": True},
                "docs": {"root": "docs"},
            }
        )
        (self.main / "bin").mkdir(parents=True)
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        wrapper = self.main / "bin" / "commit-on-branch.sh"
        wrapper.write_text(_WRAPPER, encoding="utf-8")
        wrapper.chmod(0o755)
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        texts = {"devscene.config.json": config, _CHECKLIST: _OPEN, **(committed or {})}
        self.commit(texts)
        self.planted = self.head()
        self.progress = DocsProgressStore(self.copy, "state", "feat_x")
        self.lines: list[str] = []

    def write(self, rel: str, text: str) -> None:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, texts: Mapping[str, str]) -> None:
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.copy, [self.copy / rel for rel in texts], "chore: Plant")

    def read(self, rel: str) -> str:
        return (self.copy / rel).read_text(encoding="utf-8")

    def head(self) -> str:
        return git(self.copy, "rev-parse", "HEAD").strip()

    def questions(self) -> list[str]:
        folder = self.copy / _QUESTIONS
        return [path.read_text(encoding="utf-8") for path in sorted(folder.glob("question_*.md"))]

    def changes(self) -> tuple[str, ...]:
        return users_changes(self.copy, "state", "feat_x")

    def call(self, screened: str | None = _OPEN_SHA) -> RowOutcome | str:
        """One call with a new drive; the node whose agent it asks for, or the row's outcome."""
        self.lines = []
        drive = TerminalDrive(self.copy, "state", "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            state_dir="state",
            graph=_GRAPH,
            log_path=self._tmp_path / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=drive.narrate,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": ""},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
            terminal=drive,
            screened_checklist=screened,
        )
        try:
            return asyncio.run(run_catalog_row(request))
        except AgentsNeeded:
            [agent] = drive.pending()
            return agent.node

    def returns(self, node: str, document: Mapping[str, object]) -> None:
        self.write(f"state/scratch/flow-walker-feat_x/{node}.md", return_block(document))

    def writes_guide(self) -> None:
        self.write(_GUIDE, _ABC)
        self.returns("write", {"outcome": "written", "doc_path": _GUIDE})

    def passes_review(self) -> None:
        findings = f"{_REVIEWS}/guide/review_0.md"
        self.write(findings, "verdict: PASS\n")
        self.returns("review", {"outcome": "PASS", "findings_file": findings, "summary": "good"})

    def assert_asked_about(self, rel: str, text: str) -> None:
        """The call ends in one question naming `rel`; the file and `HEAD` are as they were."""
        assert self.call() == RowOutcome("park")
        [question] = self.questions()
        assert (
            f"you have uncommitted changes in files this run would put back or commit: {rel}. "
            "Commit them or move them away, then answer.\n"
        ) in question
        assert self.read(rel) == text
        assert self.head() == self.planted
        assert self.read(_CHECKLIST) == _OPEN


# --- the user's ---------------------------------------------------------------------------------


@pytest.mark.parametrize("rel", [_GUIDE, _INDEX])
@pytest.mark.parametrize("tracked", [False, True])
def test_a_draft_at_an_open_entrys_path_is_asked_about(
    tmp_path: Path, rel: str, tracked: bool
) -> None:
    run = _Run(tmp_path, {rel: "# Committed\n"} if tracked else None)
    run.write(rel, "# My draft\n")
    assert run.changes() == (rel,)
    run.assert_asked_about(rel, "# My draft\n")


def test_a_deleted_document_of_an_open_entry_is_the_users_change(tmp_path: Path) -> None:
    run = _Run(tmp_path, {_GUIDE: "# Committed\n"})
    (run.copy / _GUIDE).unlink()
    assert run.changes() == (_GUIDE,)
    assert run.call() == RowOutcome("park")
    assert not (run.copy / _GUIDE).exists()
    assert run.head() == run.planted


def test_a_document_edited_after_its_review_passed_is_asked_about(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.call() == "write"
    run.writes_guide()
    assert run.call() == "review"
    run.passes_review()
    run.write(_GUIDE, "abc, and my edit\n")
    run.assert_asked_about(_GUIDE, "abc, and my edit\n")


@pytest.mark.parametrize("committed", [None, "# Committed\n"], ids=["untracked", "tracked"])
def test_a_draft_after_the_entrys_writer_failed_is_asked_about(
    tmp_path: Path, committed: str | None
) -> None:
    run = _Run(tmp_path, None if committed is None else {_GUIDE: committed})
    assert run.call() == "write"
    run.write(_GUIDE, "# Half a gui")
    run.returns("write", {"outcome": "blocker", "blocker": "no source"})
    assert run.call() == RowOutcome("unfinished")
    assert run.changes() == ()
    run.write(_GUIDE, "# My draft\n")
    assert run.changes() == (_GUIDE,)
    run.assert_asked_about(_GUIDE, "# My draft\n")


def test_a_document_edited_after_a_failed_review_is_asked_about(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.call() == "write"
    run.writes_guide()
    assert run.call() == "review"
    findings = f"{_REVIEWS}/guide/review_0.md"
    run.write(findings, "verdict: FAIL\n")
    run.returns("review", {"outcome": "FAIL", "findings_file": findings, "summary": "an error"})
    run.write("state/STOP", "")
    assert run.call() == RowOutcome("stop")
    (run.copy / "state" / "STOP").unlink()
    record = run.progress.read()
    assert record is not None and record.step == "failed"
    assert run.changes() == ()
    run.write(_GUIDE, "abc, corrected\n")
    assert run.changes() == (_GUIDE,)
    run.assert_asked_about(_GUIDE, "abc, corrected\n")


@pytest.mark.parametrize("rel", [_NEEDS_REVIEW, _GAPS])
@pytest.mark.parametrize("text", ["- kept\n- mine\n", "- mine\n"])
def test_an_edited_register_is_asked_about(tmp_path: Path, rel: str, text: str) -> None:
    run = _Run(tmp_path, {rel: "- kept\n"})
    run.write(rel, text)
    assert run.changes() == (rel,)
    run.assert_asked_about(rel, text)


def test_a_file_in_the_review_folder_before_any_record_is_asked_about(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    mine, other = f"{_REVIEWS}/guide/mine.md", f"{_REVIEWS}/other/mine.md"
    run.write(other, "mine\n")
    assert run.changes() == ()
    run.write(mine, "mine\n")
    assert run.changes() == (mine,)
    run.assert_asked_about(mine, "mine\n")


@pytest.mark.parametrize(
    ("committed", "text"),
    [
        (None, "my notes\n"),
        (None, f"{_TITLED}\n## Mine\n"),
        ("# Run summary\n", f"# My summary\n\n{_SECTION}"),
    ],
    ids=["no-section", "a-section-after", "the-head-edited"],
)
def test_an_edited_run_summary_is_asked_about(
    tmp_path: Path, committed: str | None, text: str
) -> None:
    run = _Run(tmp_path, None if committed is None else {_SUMMARY: committed})
    run.write(_SUMMARY, text)
    assert run.changes() == (_SUMMARY,)
    run.assert_asked_about(_SUMMARY, text)


# --- not the user's, or not the row's -----------------------------------------------------------


def test_an_unrelated_edited_file_is_neither_named_nor_touched(tmp_path: Path) -> None:
    run = _Run(tmp_path, {"docs/other.md": "# Other\n", "src/a.py": "a\n"})
    mine = {"docs/other.md": "# Mine\n", "src/a.py": "b\n", "docs/draft.md": "# Draft\n"}
    for rel, text in mine.items():
        run.write(rel, text)
    assert run.changes() == ()
    assert run.call() == "write"
    run.writes_guide()
    assert run.call() == "review"
    run.passes_review()
    assert run.call() == "write"
    assert {rel: run.read(rel) for rel in mine} == mine
    assert git(run.copy, "show", "HEAD:docs/other.md") == "# Other\n"
    assert git(run.copy, "show", f"HEAD:{_GUIDE}") == _ABC
    assert git(run.copy, "ls-files", "docs/draft.md") == ""


def test_a_ticked_entrys_document_is_not_the_rows(tmp_path: Path) -> None:
    run = _Run(tmp_path, {_CHECKLIST: _GUIDE_TICKED})
    run.write(_GUIDE, "# Mine\n")
    assert run.changes() == ()


@pytest.mark.parametrize("rel", [_NEEDS_REVIEW, _GAPS])
def test_an_edited_register_is_not_the_rows_once_every_entry_is_ticked(
    tmp_path: Path, rel: str
) -> None:
    run = _Run(tmp_path, {_CHECKLIST: _ALL_TICKED, rel: "- kept\n"})
    run.write(rel, "- kept\n- mine\n")
    assert run.changes() == ()
    assert run.read(rel) == "- kept\n- mine\n"


def test_an_edited_run_summary_is_not_the_rows_once_head_holds_its_section(
    tmp_path: Path,
) -> None:
    committed = f"# Run summary\n\n{_SECTION}"
    run = _Run(tmp_path, {_CHECKLIST: _ALL_TICKED, _SUMMARY: committed})
    run.write(_SUMMARY, f"{committed}mine\n")
    assert run.changes() == ()
    assert run.call(_ALL_TICKED_SHA) == RowOutcome("handed_off")
    assert run.questions() == []
    assert run.read(_SUMMARY) == f"{committed}mine\n"
    assert run.head() == run.planted


@pytest.mark.parametrize("step", ["open", "failed"])
def test_a_half_written_document_is_the_runs(tmp_path: Path, step: str) -> None:
    run = _Run(tmp_path, {_GUIDE: "# Committed\n"})
    run.write(_GUIDE, "# Half a gui")
    run.progress.write(replace(_AT_OPEN, step=step))
    assert run.changes() == ()
    run.write(_INDEX, "# Mine\n")
    assert run.changes() == (_INDEX,)
    assert run.read(_GUIDE) == "# Half a gui"


def test_an_interrupted_writers_document_is_put_back_and_written_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, {_GUIDE: "# Committed\n"})
    run.write(_GUIDE, "# Half a gui")
    run.progress.write(_AT_OPEN)
    assert run.call() == "write"
    assert run.read(_GUIDE) == "# Committed\n"
    assert (run.head(), run.questions()) == (run.planted, [])


def test_a_later_steps_document_is_the_runs_while_its_digest_is_the_records(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)
    run.write(_GUIDE, _ABC)
    run.write(f"{_REVIEWS}/guide/review_0.md", "verdict: PASS\n")
    run.progress.write(_PASSED)
    assert run.changes() == ()
    run.write(_GUIDE, "abcd")
    assert run.changes() == (_GUIDE,)
    assert run.head() == run.planted


@pytest.mark.parametrize("committed", [None, "- kept\n", "- kept"])
def test_the_registers_of_a_save_that_was_cut_short_are_the_runs(
    tmp_path: Path, committed: str | None
) -> None:
    planted = {} if committed is None else {_NEEDS_REVIEW: committed, _GAPS: committed}
    run = _Run(tmp_path, planted)
    surveyed = checklist_entries(_OPEN)[0].digest
    record = replace(_UNREVIEWED, surveyed=surveyed, gaps=("no undo", "no export"))
    run.write(_GUIDE, _ABC)
    run.progress.write(record)
    # The wrapper refuses, so the save leaves its registers uncommitted.
    wrapper = run.main / "bin" / "commit-on-branch.sh"
    wrapper.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
    assert run.call() == RowOutcome("unfinished")
    before = "" if committed is None else "- kept\n"
    needs_review, gaps = run.read(_NEEDS_REVIEW), run.read(_GAPS)
    assert needs_review.startswith(before)
    assert len(needs_review.removeprefix(before).splitlines()) == 2
    opening = "" if committed is None else "- kept\n\n"
    assert gaps == f"{opening}## guide\n- no undo\n- no export\n"
    assert run.changes() == ()
    assert run.head() == run.planted

    run.write(_NEEDS_REVIEW, needs_review + "- mine\n")
    run.write(_GAPS, gaps + "- mine\n")
    assert run.changes() == (_NEEDS_REVIEW, _GAPS)
    assert run.call() == RowOutcome("park")
    assert (run.read(_NEEDS_REVIEW), run.read(_GAPS)) == (
        needs_review + "- mine\n",
        gaps + "- mine\n",
    )
    assert run.head() == run.planted


@pytest.mark.parametrize(
    ("committed", "text"),
    [
        (None, _TITLED),
        ("# Run summary\n", f"# Run summary\n\n{_SECTION}"),
        ("# Run summary", f"# Run summary\n\n{_SECTION}"),
    ],
    ids=["no-summary", "a-summary", "no-final-newline"],
)
def test_a_summary_with_only_the_docs_section_added_is_the_runs(
    tmp_path: Path, committed: str | None, text: str
) -> None:
    run = _Run(tmp_path, None if committed is None else {_SUMMARY: committed})
    run.write(_SUMMARY, text)
    assert run.changes() == ()
    assert (run.read(_SUMMARY), run.head()) == (text, run.planted)


# --- the summary functions ----------------------------------------------------------------------


class _Inner:
    def __init__(self) -> None:
        self.ran: list[str] = []

    def provides(self, function: str) -> bool:
        return function == "leave_catalog_entry"

    async def run(self, call: Call) -> NodeResult:
        self.ran.append(call.function)
        return Completed("done")


def _guarded(
    run: _Run, checklist: str | None = _OPEN_SHA
) -> tuple[GuardedCatalogFunctions, _Inner, ChecklistEditLatch]:
    inner, edits = _Inner(), ChecklistEditLatch()
    guarded = GuardedCatalogFunctions(
        inner,
        repo_root=run.copy,
        main_repo=run.main,
        state_dir="state",
        branch="feat_x",
        home=None,
        checklist=checklist,
        edits=edits,
    )
    return guarded, inner, edits


def _answer(guarded: GuardedCatalogFunctions, function: str) -> NodeResult:
    call = Call(node="x", function=function, args={}, counters={}, closed_round=(), passed=())
    return asyncio.run(guarded.run(call))


@pytest.mark.parametrize(
    "function",
    [
        "next_catalog_entry",
        "commit_catalog_entry",
        "write_catalog_summary",
        "commit_catalog_summary",
    ],
)
def test_each_guarded_function_does_not_run_over_the_users_change(
    tmp_path: Path, function: str
) -> None:
    run = _Run(tmp_path)
    guarded, inner, edits = _guarded(run)
    assert _answer(guarded, function) == Completed("done")
    run.write(_SUMMARY, "mine\n")
    assert _answer(guarded, function) == Failed(
        "agent",
        "you have uncommitted changes in files this run would put back or commit: "
        "state/run_summaries/feat_x.md. Commit them or move them away, then answer.",
    )
    assert (inner.ran, edits.edited) == ([function], False)
    assert run.read(_SUMMARY) == "mine\n"


def test_leaving_an_entry_is_not_guarded(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.write(_SUMMARY, "mine\n")
    guarded, inner, _ = _guarded(run, checklist=None)
    assert guarded.provides("leave_catalog_entry")
    assert not guarded.provides("another")
    assert _answer(guarded, "leave_catalog_entry") == Completed("done")
    assert inner.ran == ["leave_catalog_entry"]


def test_changes_that_cannot_be_read_are_a_failure_and_never_raised(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    (run.copy / "devscene.config.json").unlink()
    guarded, inner, _ = _guarded(run)
    result = _answer(guarded, "write_catalog_summary")
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith("your uncommitted changes could not be checked: ")
    assert str(tmp_path) not in result.reason
    assert inner.ran == []


# --- an edited checklist ------------------------------------------------------------------------


@pytest.mark.parametrize("function", ["next_catalog_entry", "commit_catalog_entry"])
def test_a_function_that_reads_an_edited_checklist_does_not_run(
    tmp_path: Path, function: str
) -> None:
    run = _Run(tmp_path)
    run.write(_CHECKLIST, _EDITED)
    guarded, inner, edits = _guarded(run)
    assert _answer(guarded, function) == Failed(
        "agent", "the docs checklist has changed since it was screened"
    )
    assert (inner.ran, edits.edited) == ([], True)


def test_a_checklist_edited_before_next_ends_the_row_with_no_question(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    run.write(_CHECKLIST, _EDITED)
    with pytest.raises(ChecklistEdited):
        run.call()
    assert run.progress.read() is None
    assert (run.questions(), run.read(_CHECKLIST), run.head()) == ([], _EDITED, run.planted)


def test_a_checklist_edited_before_save_ends_the_row_with_no_question(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.call() == "write"
    run.writes_guide()
    assert run.call() == "review"
    run.passes_review()
    run.write(_CHECKLIST, _EDITED)
    with pytest.raises(ChecklistEdited):
        run.call()
    record = run.progress.read()
    assert record is not None and record.step == "passed"
    assert run.read(_GUIDE) == _ABC
    assert (run.questions(), run.read(_CHECKLIST), run.head()) == ([], _EDITED, run.planted)


def test_after_a_committed_document_the_run_may_commit_the_checklist_at_head(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path)
    assert run.call() == "write"
    run.writes_guide()
    assert run.call() == "review"
    run.passes_review()
    assert run.call() == "write"
    assert git(run.copy, "show", f"HEAD:{_CHECKLIST}") == _GUIDE_TICKED
    screened = json.loads(run.read(_RECORD))["checklist"]
    assert screened != _OPEN_SHA

    run.write(_INDEX, "# Index\n")
    run.returns("write", {"outcome": "written", "doc_path": _INDEX})
    assert run.call(screened) == "review"
    findings = f"{_REVIEWS}/index/review_0.md"
    run.returns("review", {"outcome": "PASS", "findings_file": findings, "summary": "good"})
    assert run.call(screened) == RowOutcome("handed_off")
    assert git(run.copy, "show", f"HEAD:{_CHECKLIST}") == _ALL_TICKED


# --- a document an answer names -----------------------------------------------------------------


@pytest.mark.parametrize("committed", [None, "# Committed\n"], ids=["untracked", "tracked"])
def test_a_users_document_an_answer_names_is_not_put_back(
    tmp_path: Path, committed: str | None
) -> None:
    draft = "docs/draft.md"
    run = _Run(tmp_path, None if committed is None else {draft: committed})
    run.write(draft, "# My draft\n")
    for _ in range(2):
        assert run.call() == "write"
        assert draft in json.loads(run.read(_RECORD))["users_paths"]
        run.returns("write", {"outcome": "written", "doc_path": draft})
    # The first answer was taken by the loop's second call, whose lines these are.
    assert [line for line in run.lines if "put back" in line] == [
        "docs: docs write of guide: 'docs/draft.md' was not put back: "
        "it was already uncommitted when the agent went out"
    ]
    assert (
        "docs: docs write of guide failed: the answer names 'docs/draft.md', not 'docs/guide.md'"
    ) in run.lines
    assert run.read(draft) == "# My draft\n"
    assert (run.questions(), run.head()) == ([], run.planted)


def test_a_file_the_agent_created_and_named_is_put_back(tmp_path: Path) -> None:
    run = _Run(tmp_path)
    assert run.call() == "write"
    run.write("docs/stray.md", "# Stray\n")
    run.returns("write", {"outcome": "written", "doc_path": "docs/stray.md"})
    assert run.call() == "write"
    assert not (run.copy / "docs" / "stray.md").exists()
    assert not any("put back" in line for line in run.lines)
