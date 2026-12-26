"""The rule this file exists to enforce: with a `TerminalDrive`, `run_docs_survey_row` ends at each
agent it needs and goes on, in a call with a new drive, with that agent's return, from the survey to
the tick of `Dd`. Every prompt is the block of `docs_phase_instructions.md` with its values filled
in. An answer that fails its check is handed out again with the same prompt, and the third failure
closes the target. A file that was uncommitted when the agents went out is never put back, one an
agent made is, and no function node runs over the user's edit of a target's document. An answer is
given to `note_consumed` by the call that used it alone, whether that call ended at an agent or at
an edited task prompt, and a held push notes none.

The graph and the plugin are the real ones, read only. The run copy, the main checkout and its
commit wrapper, which really commits, are `docs_drive_run.py`'s, planted under `tmp_path`; the test
itself is each agent. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- The guard and the screen on their own: `test_terminal_docs_phase.py`. The stored state's form:
  `test_docs_row_state.py`.
- Attempts, STOP and PAUSE over a drive: `test_terminal_drive.py`.
- The same row without a terminal: `test_docs_survey_run.py`.
"""

import asyncio
import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.docs_survey_run import run_docs_survey_row
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushError
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_questions import archive_answered
from docs_drive_run import (
    BASE_DOCUMENTS,
    CLARIFICATIONS,
    DD_SUBJECT,
    GUIDE,
    GUIDE_TARGET,
    INDEX,
    LEDGER,
    LIST,
    LIST_SUBJECT,
    SETUP,
    SETUP_TARGET,
    STATE,
    DocsDriveRun,
    ledger,
    phase_off_question,
    reviews,
    surveys,
    target_list,
    whole_branch_commands,
    writes,
)
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_docs_survey.graph.json"
)
_PROMPT: Final = "harness-runs/task_prompts/feat_x_task_prompt.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_SCREENED: Final = (
    f"  - screened: {_PROMPT} "
    "sha256=ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\n"
)
_RECORD: Final = "harness-runs/.flow_walker_state/terminal_runs/feat_x.json"
_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_USAGE_DOC: Final = "docs/usage.md"
_INDEX_DOC: Final = "docs/INDEX.md"
_UNUSABLE: Final = "I could not finish."
_FINDS_OFF: Final = {"return": {"outcome": "phase_disabled", "reason": "phases.docs is false"}}


class _Typed(DocsDriveRun):
    """The planted run with its task prompt screened; each `call` builds a new drive, as a process
    would."""

    def __init__(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, index: bool = False
    ) -> None:
        super().__init__(tmp_path, monkeypatch, index=index)
        self.home = tmp_path
        self.land(
            {
                ".gitignore": f"{STATE}/.flow_walker_state/\n{STATE}/scratch/\n",
                _PROMPT: "abc",
                LEDGER: ledger(dd=" ", ds=" ") + _SCREENED,
            },
            "screen the task prompt",
        )
        self.surveyed = self.commit_id("HEAD")

    def call(self) -> RowOutcome | PendingAgent:
        self.lines = []
        self.terminal = TerminalDrive(self.worktree, STATE, "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.worktree,
            main_repo=self.home / "main",
            state_dir=STATE,
            graph=_GRAPH,
            log_path=self.home / "logs" / "row.log",
            formatter="true",
            observations=Observations(),
            narrate=self.terminal.narrate,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": ""},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self.home / "scratch",
            terminal=self.terminal,
        )
        try:
            return asyncio.run(run_docs_survey_row(request))
        except AgentsNeeded:
            [agent] = self.terminal.pending()
            return agent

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
        self.returns(node, return_block(document))

    def returns(self, node: str, text: str) -> None:
        self.leave({f"{STATE}/scratch/flow-walker-feat_x/{node}.md": text})

    def surveys_to_write(self, *targets: Mapping[str, object]) -> PendingAgent:
        self.asks("survey")
        self.plays("survey", surveys(*targets))
        return self.asks("write")

    def archive(self, *indices: int) -> None:
        archive_answered(self.worktree, STATE, "feat_x", indices)

    def plant_pair(self, n: int, raised_by: str) -> None:
        question = f"# Q\n\nRaised by: {raised_by} (script-driven planning)\n\n## Q1 — Go on?\n"
        self.leave({f"{CLARIFICATIONS}/question_{n}.md": question})
        self.answer(n)

    def read(self, rel: str) -> str:
        return (self.worktree / rel).read_text(encoding="utf-8")

    def files(self) -> dict[Path, bytes]:
        return {
            path: path.read_bytes()
            for path in self.worktree.rglob("*")
            if path.is_file() and ".git" not in path.parts
        }


# --- the whole row ------------------------------------------------------------------------------


def test_the_row_goes_from_the_survey_to_the_tick_one_agent_a_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch, index=True)
    names, diff = whole_branch_commands(run.surveyed)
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
            writes(_INDEX_DOC, "# Index\n\n- guide\n- setup\n- usage\n"),
        ),
    ]
    for node, label, iteration, prompt, entry in steps:
        agent = "docs-reviewer" if node == "review" else "docs-writer"
        heartbeat = f"[D · {label} · iter {iteration}] → {agent}"
        assert run.call() == PendingAgent(node, agent, prompt, 0, heartbeat)
        assert json.loads(run.read(_RECORD))["checklist"] is None
        run.plays(node, entry)
    assert run.call() == RowOutcome("handed_off", ())

    assert run.committed(LIST) == target_list(
        run.surveyed, ("x", GUIDE), ("x", SETUP), ("x", INDEX)
    )
    assert run.committed(_GUIDE_DOC) == "# Guide\n\nRevised.\n"
    assert run.subjects()[:6] == [
        DD_SUBJECT,
        "docs: update Index",
        "docs: update Setup",
        "docs: new Guide",
        LIST_SUBJECT,
        "screen the task prompt",
    ]
    assert "- [x] Dd." in run.committed(LEDGER)
    assert (run.uncommitted_docs(), run.questions(), run.sessions()) == ([], [], [])


# --- an answer that fails its check -------------------------------------------------------------


def test_a_failing_answer_is_asked_again_and_the_third_closes_the_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    first = run.surveys_to_write(SETUP_TARGET)
    for _ in range(2):
        run.leave({_SETUP_DOC: "# Half a set"})
        run.returns("write", _UNUSABLE)
        assert run.call() == first
    run.returns("write", _UNUSABLE)
    assert run.call() == RowOutcome("handed_off", ())
    skipped = f"{SETUP}  - cause: the result carries no return block\n"
    assert run.committed(LIST) == target_list(run.surveyed, ("-", skipped))
    assert run.read(_SETUP_DOC) == BASE_DOCUMENTS[_SETUP_DOC]
    assert "- [x] Dd." in run.committed(LEDGER)


# --- the user's files ---------------------------------------------------------------------------


def test_a_file_the_user_had_open_stays_when_the_writer_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.leave({_USAGE_DOC: "# Mine\n"})
    first = run.surveys_to_write(GUIDE_TARGET)
    run.returns("write", return_block({"outcome": "written", "doc_path": _USAGE_DOC}))
    assert run.call() == first
    assert run.read(_USAGE_DOC) == "# Mine\n"
    assert (
        "D: docs write of guide: 'docs/usage.md' was not put back: "
        "it was already uncommitted when the agent went out"
    ) in run.lines


def test_a_file_the_writer_made_itself_is_put_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    first = run.surveys_to_write(GUIDE_TARGET)
    run.plays("write", writes(_USAGE_DOC, "# Not asked for\n"))
    assert run.call() == first
    assert run.read(_USAGE_DOC) == BASE_DOCUMENTS[_USAGE_DOC]
    run.plays("write", writes("docs/other.md", "# Not asked for\n"))
    assert run.call() == first
    assert not (run.worktree / "docs/other.md").exists()


def test_a_function_node_asks_before_it_puts_back_the_users_edit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.asks("survey")
    run.plays("survey", surveys(SETUP_TARGET))
    run.leave({_SETUP_DOC: "# Mine\n"})
    assert run.call() == RowOutcome("park")
    assert run.read(_SETUP_DOC) == "# Mine\n"
    question = run.question(1)
    assert "Raised by: task_docs_survey next (script-driven planning)\n" in question
    assert (
        "you have uncommitted changes in files this run would put back or commit: docs/setup.md."
    ) in question


# --- the answers --------------------------------------------------------------------------------


@pytest.mark.parametrize("on", [True, False], ids=["on", "off"])
def test_a_phase_turned_off_while_a_writer_is_out_uses_its_answer_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on: bool
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.surveys_to_write(GUIDE_TARGET, SETUP_TARGET)
    run.switch_docs(False)
    run.plays("write", writes(_GUIDE_DOC, "# Guide\n"))
    run.asks("review")
    run.plays("review", reviews("guide"))
    assert run.call() == RowOutcome("park")
    assert run.terminal.consumed() == ()
    assert run.question(1) == phase_off_question("task_docs_survey", "Dd", live="false")

    run.answer(1)
    if not on:
        assert run.call() == RowOutcome("handed_off", (1,))
        assert "- [-] Dd." in run.committed(LEDGER)
        return
    run.switch_docs(True)
    run.asks("write")
    assert run.terminal.consumed() == (1,)
    run.plays("write", writes(_SETUP_DOC, "# Setup\n\nThe new flag.\n"))
    run.asks("review")
    assert run.terminal.consumed() == ()
    run.plays("review", reviews("setup"))
    assert run.call() == RowOutcome("handed_off", ())
    assert "- [x] Dd." in run.committed(LEDGER)


def test_a_survey_agent_that_reports_the_phase_off_after_an_answer_asks_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.asks("survey")
    run.plays("survey", _FINDS_OFF)
    assert run.call() == RowOutcome("park")
    run.answer(1)
    run.asks("survey")
    assert run.terminal.consumed() == (1,)
    run.archive(*run.terminal.consumed())
    run.plays("survey", _FINDS_OFF)
    assert run.call() == RowOutcome("park")
    assert (run.worktree / CLARIFICATIONS / "question_2.md").is_file()


def test_a_call_that_ends_at_an_agent_notes_the_graphs_own_answers_it_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.plant_pair(1, "task_docs_survey tick")
    run.plant_pair(2, "task_docs_survey switched_off")
    run.plant_pair(3, "user_review_docs_survey tick")
    run.asks("survey")
    assert run.terminal.consumed() == (1,)


def test_an_edited_prompt_notes_the_used_answer_and_hands_nothing_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.asks("survey")
    run.plays("survey", _FINDS_OFF)
    assert run.call() == RowOutcome("park")
    before = run.read(_RECORD)
    run.answer(1)
    run.leave({_PROMPT: "abc, and more"})
    with pytest.raises(PromptEdited):
        run.call()
    assert (run.terminal.consumed(), run.terminal.pending()) == ((1,), ())
    assert run.read(_RECORD) == before


def test_a_held_push_notes_no_answer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run = _Typed(tmp_path, monkeypatch)
    wrapper = next((tmp_path / "main").rglob("commit-on-branch.sh"))
    text = wrapper.read_text(encoding="utf-8")
    assert text.count("pushed=yes") == 1
    wrapper.write_text(text.replace("pushed=yes", "pushed=held"), encoding="utf-8")
    run.asks("survey")
    run.plant_pair(1, "task_docs_survey tick")
    run.plays("survey", surveys(GUIDE_TARGET))
    with pytest.raises(HeldPushError):
        run.call()
    assert run.terminal.consumed() == ()


# --- a state that does not decode ---------------------------------------------------------------


def test_a_state_that_does_not_decode_is_refused_with_nothing_changed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Typed(tmp_path, monkeypatch)
    run.surveys_to_write(GUIDE_TARGET)
    run.leave({_RECORD: json.dumps({**json.loads(run.read(_RECORD)), "row_state": {"survey": {}}})})
    run.plays("write", writes(_GUIDE_DOC, "# Guide\n"))
    before = run.files()
    with pytest.raises(ValueError) as raised:
        run.call()
    assert str(raised.value) == (
        "the terminal record's state of 'task_docs_survey' does not decode: "
        "its keys are not the row's"
    )
    assert run.files() == before
