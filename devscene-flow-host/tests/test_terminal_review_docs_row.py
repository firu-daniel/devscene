"""The rule this file exists to enforce: with a `TerminalDrive`, `run_review_docs_row` drives the
docs phase of the round it is given over the headless graph, one agent a call, from the survey to
the tick of `R5d`, and starts no agent CLI. The round's own section and prompts do not change with a
newer review file on disk, and a target an earlier section left open is taken over. No function node
runs over the user's edit of the target list, and a file of the user's that the round has no target
for is still there after the tick. An answer about the switched-off phase settles it only when this
round asked, whether or not a stop came before it was read; an older round's is asked about again
and reported as consumed. Without a round number nothing runs.

The graph and the plugin are the real ones, read only. The run copy, the main checkout and its
commit wrapper, which really commits, are `docs_drive_run.py`'s, planted under `tmp_path`; the test
itself is each agent. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- What a round shares with a typed task run's row: `test_terminal_docs_row.py`.
- The same row without a terminal: `test_review_docs_run.py`.
- Which files the clean-up before the tick puts back: `test_docs_survey_step.py`.
- That the engine runs the row in a typed round, and that it archives the consumed pairs.
"""

import asyncio
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Interrupt, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_docs_run import run_review_docs_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_questions import archive_answered
from devscene_flow_host.host.walking import open_walker
from docs_drive_run import (
    CLARIFICATIONS,
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    LEDGER,
    LIST,
    LIST_SUBJECT,
    PAUSE,
    ROUND_1,
    SETUP,
    SETUP_TARGET,
    STATE,
    DocsDriveRun,
    phase_off_question,
    reviews,
    section_list,
    since_commands,
    survey_section,
    surveys,
    writes,
)
from session_events import return_block
from task_planning_run import forbid_agent_cli

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "user_review_docs_survey.graph.json"
)
_PROMPT: Final = "harness-runs/task_prompts/feat_x_task_prompt.md"
_REVIEW: Final = "harness-runs/user_reviews/feat_x_review.md"
_NEWER_REVIEW: Final = "harness-runs/user_reviews/feat_x_review_2.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_LEDGER_TEXT: Final = (
    "# Flow progress\n\n## Run mode\n- phases: parity=false, qa=false, docs=true\n\n"
    "## Phases\n- [x] RG.     Gates\n- [ ] R5d.    Docs\n"
    f"  - screened: {_PROMPT} sha256={_ABC_SHA}\n"
    f"  - screened: {_REVIEW} sha256={_ABC_SHA}\n"
)
_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_USAGE_DOC: Final = "docs/usage.md"
_USAGE: Final = "`usage` · update · docs/usage.md\n  - reason: the first change\n  - hints:\n"
_TICK_SUBJECT: Final = "chore: Flow progress R5d for feat_x"
_ROUND_START: Final = "start round 1"
_RECHECK: Final = "D: the docs phase was stopped before its end; checking its target list again"
_SWITCHED_OFF: Final = "user_review_docs_survey switched_off"
_ASKED_TITLE: Final = "The docs phase was found off at switched_off"
# The outcomes that lead from `check` to each function node the user's list edit must stop at,
# `(outcome, node)` each.
_TO_NEXT: Final = (("open", "check"),)
_GUARDED_NODES: Final[Mapping[str, tuple[tuple[str, str], ...]]] = {
    "check": (),
    "commit": (("survey", "check"), ("targets", "survey")),
    "land": (("written", "check"),),
    "next": _TO_NEXT,
    "save": (*_TO_NEXT, ("save", "next")),
    "close": (*_TO_NEXT, ("close", "next")),
    "finish": (*_TO_NEXT, ("done", "next")),
}


class _TypedRound(DocsDriveRun):
    """The planted run in round 1, its review and task prompt screened, after a task run whose
    section of the target list holds `earlier`; each `call` builds a new drive, as a process
    would."""

    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        earlier: Sequence[tuple[str, str]] = (("x", _USAGE),),
        index: bool = False,
    ) -> None:
        super().__init__(tmp_path, monkeypatch, index=index)
        self._home = tmp_path
        self._called = forbid_agent_cli(tmp_path, monkeypatch)
        self.task_surveyed = self.commit_id("HEAD")
        self.land(
            {
                ".gitignore": f"{STATE}/.flow_walker_state/\n{STATE}/scratch/\n",
                LIST: section_list(survey_section("task", self.task_surveyed, *earlier)),
            },
            "end the task run",
        )
        self.land(
            {"src/b.py": "fixed\n", _PROMPT: "abc", _REVIEW: "abc", LEDGER: _LEDGER_TEXT},
            _ROUND_START,
        )
        self.surveyed = self.commit_id("HEAD")

    def call(self, *, round_number: int | None = 1) -> RowOutcome | PendingAgent:
        self.lines = []
        self.terminal = TerminalDrive(self.worktree, STATE, "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.worktree,
            main_repo=self._home / "main",
            state_dir=STATE,
            graph=_GRAPH,
            log_path=self._home / "logs" / "row.log",
            formatter="true",
            observations=Observations(),
            narrate=self.terminal.narrate,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": ""},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("claude",),
            shared_args=(),
            venv=None,
            scratch=self._home / "scratch",
            terminal=self.terminal,
        )
        row = run_review_docs_row(request, worked_in_this_drive=False, round_number=round_number)
        try:
            return asyncio.run(row)
        except AgentsNeeded:
            [agent] = self.terminal.pending()
            return agent
        finally:
            assert not self._called.exists(), self._called.read_text(encoding="utf-8")

    def asks(self, node: str) -> PendingAgent:
        """One call that must end at `node`."""
        answer = self.call()
        assert isinstance(answer, PendingAgent), (answer, self.lines)
        assert answer.node == node
        return answer

    def plays(self, node: str, entry: Mapping[str, object]) -> None:
        document, files = entry["return"], entry.get("writes", {})
        assert isinstance(document, dict) and isinstance(files, dict)
        self.leave(files)
        self.leave({f"{STATE}/scratch/flow-walker-feat_x/{node}.md": return_block(document)})

    def surveys_to_write(self, *targets: Mapping[str, object]) -> None:
        self.asks("survey")
        self.plays("survey", surveys(*targets))
        self.asks("write")

    def writes_the_guide(self) -> RowOutcome | PendingAgent:
        """From the guide's writer to the call after its passed review."""
        self.plays("write", writes(_GUIDE_DOC, "# Guide\n"))
        self.asks("review")
        self.plays("review", reviews("guide"))
        return self.call()

    def plant_pair(self, n: int, raised_by: str, *, title: str = "Q") -> None:
        question = f"# {title}\n\nRaised by: {raised_by} (script-driven planning)\n\n## Q1 — Go?\n"
        self.leave({f"{CLARIFICATIONS}/question_{n}.md": question})
        self.answer(n)

    def in_clarifications(self, name: str) -> bool:
        return (self.worktree / CLARIFICATIONS / name).is_file()

    def read(self, rel: str) -> str:
        return (self.worktree / rel).read_text(encoding="utf-8")

    def list_with(self, *own: tuple[str, str]) -> str:
        """The target list with the task run's done section and this round's."""
        return section_list(
            survey_section("task", self.task_surveyed, ("x", _USAGE)),
            survey_section(ROUND_1, self.surveyed, *own),
        )


# --- the whole row ------------------------------------------------------------------------------


def test_a_round_goes_from_the_survey_to_the_tick_one_agent_a_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch, index=True)
    names, diff = since_commands(run.task_surveyed, run.surveyed)
    guide = (
        "mode: update\n"
        "Target: action: new, doc_slug: guide, output_path: docs/guide.md\n"
        "Reason: a new command\n"
        "Entry hints: src/a.py\n"
        "doc_type and doc_title: for action new, choose them from the change; for action update, "
        "keep the document's own.\n"
        "Branch diff: run both commands, the names first.\n"
        f"{names}\n{diff}\n"
        "Current content, for action update: the file at output_path."
    )
    guide_review = (
        "mode: update\n"
        "doc_path: docs/guide.md\n"
        "Target: action: new, slug: guide\n"
        "diff_ref: run both commands, the names first.\n"
        f"{names}\n{diff}\n"
        "findings_path: harness-runs/docs_catalog/reviews/guide/review_{n}.md\n"
        "iteration: {n}"
    )
    steps: list[tuple[str, str, int, str, dict[str, object]]] = [
        (
            "survey",
            "docs survey",
            0,
            "mode: survey\n"
            "Branch diff: run both commands, the names first. Together they are the whole range to "
            "survey.\n"
            f"{names}\n{diff}\n"
            "Index: docs/INDEX.md, where it exists.\n"
            "Docs tree: docs/",
            surveys(GUIDE_TARGET, SETUP_TARGET),
        ),
        ("write", "docs write", 0, guide, writes(_GUIDE_DOC, "# Guide\n")),
        (
            "review",
            "docs review",
            0,
            guide_review.replace("{n}", "0"),
            reviews("guide", outcome="FAIL", summary="a wrong flag"),
        ),
        (
            "revise",
            "docs revise",
            0,
            f"{guide}\nfindings_file: harness-runs/docs_catalog/reviews/guide/review_0.md",
            writes(_GUIDE_DOC, "# Guide\n\nRevised.\n"),
        ),
        ("review", "docs review", 1, guide_review.replace("{n}", "1"), reviews("guide", 1)),
        (
            "write",
            "docs write",
            0,
            "mode: update\n"
            "Target: action: update, doc_slug: setup, output_path: docs/setup.md\n"
            "Reason: a flag was renamed\n"
            "Entry hints: \n"
            "doc_type and doc_title: for action new, choose them from the change; for action "
            "update, keep the document's own.\n"
            "Branch diff: run both commands, the names first.\n"
            f"{names}\n{diff}\n"
            "Current content, for action update: the file at output_path.",
            writes(_SETUP_DOC, "# Setup\n\nThe new flag.\n"),
        ),
        (
            "review",
            "docs review",
            0,
            "mode: update\n"
            "doc_path: docs/setup.md\n"
            "Target: action: update, slug: setup\n"
            "diff_ref: run both commands, the names first.\n"
            f"{names}\n{diff}\n"
            "findings_path: harness-runs/docs_catalog/reviews/setup/review_0.md\n"
            "iteration: 0",
            reviews("setup"),
        ),
        (
            "index",
            "docs index",
            0,
            "mode: update\n"
            "Target: action: update, doc_slug: index, output_path: docs/INDEX.md\n"
            "Fold these documents, written in this run, into the map:\n"
            "- guide · new · docs/guide.md\n"
            "- setup · update · docs/setup.md\n"
            "Fold in too any new entry of harness-runs/docs_catalog/needs_review.md and "
            "harness-runs/docs_catalog/parity_gaps.md, where they exist.\n"
            "Branch diff: run both commands, the names first.\n"
            f"{names}\n{diff}\n"
            "Current content: the file at output_path.",
            writes("docs/INDEX.md", "# Index\n\n- guide\n- setup\n- usage\n"),
        ),
    ]
    for node, label, iteration, prompt, entry in steps:
        agent = "docs-reviewer" if node == "review" else "docs-writer"
        heartbeat = f"[D · {label} · iter {iteration}] → {agent}"
        assert run.call() == PendingAgent(node, agent, prompt, 0, heartbeat)
        run.plays(node, entry)
    assert run.call() == RowOutcome("handed_off", ())

    assert run.committed(LIST) == run.list_with(("x", GUIDE), ("x", SETUP), ("x", INDEX))
    assert run.committed(_GUIDE_DOC) == "# Guide\n\nRevised.\n"
    assert run.subjects()[:6] == [
        _TICK_SUBJECT,
        "docs: update Index",
        "docs: update Setup",
        "docs: new Guide",
        LIST_SUBJECT,
        _ROUND_START,
    ]
    assert "- [x] R5d." in run.committed(LEDGER)
    assert (run.uncommitted_docs(), run.questions()) == ([], [])


def test_a_target_an_earlier_section_left_open_is_taken_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch, earlier=[("x", _USAGE), (" ", SETUP)])
    run.surveys_to_write(GUIDE_TARGET)
    assert run.committed(LIST) == section_list(
        survey_section(
            "task",
            run.task_surveyed,
            ("x", _USAGE),
            ("-", f"{SETUP}  - cause: moved to user_review round 1\n"),
        ),
        survey_section(ROUND_1, run.surveyed, (" ", GUIDE), (" ", SETUP)),
    )
    written = run.writes_the_guide()
    assert isinstance(written, PendingAgent)
    assert "doc_slug: setup, output_path: docs/setup.md\n" in written.prompt


# --- the round ----------------------------------------------------------------------------------


def test_a_newer_review_file_changes_neither_the_heading_nor_the_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    run.leave({_NEWER_REVIEW: "# Another review\n"})
    run.surveys_to_write(GUIDE_TARGET)
    assert run.writes_the_guide() == RowOutcome("handed_off", ())
    assert run.committed(LIST) == run.list_with(("x", GUIDE))
    assert "- [x] R5d." in run.committed(LEDGER)


def test_without_its_number_a_typed_round_runs_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    with pytest.raises(ValueError) as raised:
        run.call(round_number=None)
    assert str(raised.value) == "the docs row of a round in a terminal needs the round's number"
    assert (run.subjects()[0], run.status(), run.lines) == (_ROUND_START, "", [])


# --- the user's files ---------------------------------------------------------------------------


@pytest.mark.parametrize("node", list(_GUARDED_NODES))
def test_a_function_node_asks_over_the_users_edit_of_the_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, node: str
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    own = run.list_with((" ", GUIDE))
    run.land({LIST: own}, "plant the round's section")
    # An answered park of the node, whose answer runs the node itself again.
    walker = open_walker(run.worktree, "feat_x", _GRAPH)
    walker.start("check")
    for outcome, current in _GUARDED_NODES[node]:
        walker.next(outcome, current)
    assert isinstance(walker.next("error", node), Interrupt)
    run.plant_pair(1, f"user_review_docs_survey {node}")

    mine = own.replace("a new command", "my reason")
    run.leave({LIST: mine})
    assert run.call() == RowOutcome("park", (1,))
    question = run.question(2)
    assert f"Raised by: user_review_docs_survey {node} (script-driven planning)\n" in question
    assert (
        f"you have uncommitted changes in files this run would put back or commit: {LIST}."
    ) in question
    assert run.read(LIST) == mine
    assert run.committed(LIST) == own


def test_a_document_the_round_has_no_target_for_stays_the_users(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    run.leave({_USAGE_DOC: "# Mine\n"})
    run.surveys_to_write(GUIDE_TARGET)
    assert run.writes_the_guide() == RowOutcome("handed_off", ())
    assert "- [x] R5d." in run.committed(LEDGER)
    assert run.read(_USAGE_DOC) == "# Mine\n"
    assert run.uncommitted_docs() == [f" M {_USAGE_DOC}"]


# --- the answers about the switched-off phase ---------------------------------------------------


@pytest.mark.parametrize("on", [True, False], ids=["on", "off"])
def test_a_phase_turned_off_in_the_round_goes_on_by_its_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    run.switch_docs(False)
    assert run.call() == RowOutcome("park", ())
    assert run.question(1) == phase_off_question("user_review_docs_survey", "R5d", live="false")

    run.answer(1)
    if not on:
        assert run.call() == RowOutcome("handed_off", (1,))
        assert "- [-] R5d." in run.committed(LEDGER)
        return
    run.switch_docs(True)
    run.asks("survey")
    assert run.terminal.consumed() == (1,)
    assert run.questions() == ["question_1.md"]


def test_an_answer_a_pause_left_unread_still_counts_for_the_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    run.switch_docs(False)
    assert run.call() == RowOutcome("park", ())
    run.answer(1)
    run.leave({PAUSE: ""})
    assert run.call() == RowOutcome("pause", ())
    run.clear(PAUSE)
    assert run.call() == RowOutcome("handed_off", (1,))
    assert run.lines[0] == _RECHECK
    assert "- [-] R5d." in run.committed(LEDGER)


def test_an_older_rounds_answer_is_archived_and_the_round_asks_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    run.plant_pair(1, _SWITCHED_OFF, title=_ASKED_TITLE)
    run.switch_docs(False)
    answer = run.call()
    assert answer == RowOutcome("park", (1,))
    assert "- [ ] R5d." in run.read(LEDGER)
    assert run.question(2) == phase_off_question("user_review_docs_survey", "R5d", live="false")
    archive_answered(run.worktree, STATE, "feat_x", (1,))
    assert not run.in_clarifications("question_1.md")
    assert run.in_clarifications("question_2.md")

    run.answer(2)
    assert run.call() == RowOutcome("handed_off", (2,))
    assert "- [-] R5d." in run.committed(LEDGER)


def test_an_older_rounds_answer_is_consumed_with_the_phase_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _TypedRound(tmp_path, monkeypatch)
    run.plant_pair(1, _SWITCHED_OFF, title=_ASKED_TITLE)
    run.asks("survey")
    assert run.terminal.consumed() == (1,)
