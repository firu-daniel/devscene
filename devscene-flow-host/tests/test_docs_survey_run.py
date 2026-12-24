"""The rule this file exists to enforce: `host/docs_survey_run.py` → `run_docs_survey_row` drives
the `task_docs_survey` row to one of its exits and never hands off with `Dd` open. A target is
written, reviewed and committed, and the row hands off with `Dd` ticked; so do an empty survey, a
survey that fails on every attempt and a committed list that cannot be read, which stays as it is,
and none of them asks anything. A docs phase that is off and an agent that answers `phase_disabled`
park with one question; its answer writes the documents with the phase on, and with it off marks
`Dd` `[-]` with no session. `consumed` names a pair raised at `switched_off` exactly when the drive
acted on it, and every other pair of the graph whenever a walk ran. A saved call at `commit` is
continued with no second survey, and one at `save` with no session at all; a drive stopped at
`survey` checks again before it surveys, and one paused at `review` reviews the document without
writing it again. A drive
that dispatches nothing reads no plugin file, so it builds no `ClaudeExecutor`. A pause names the
pending node under phase `D`. A refused tick parks at `tick`, and its answer re-runs the tick alone.

The graph is the real `cli/templates/scripts/flows/task_docs_survey.graph.json` and the plugin the
real `plugin/`, both read only. The run copy, a git repository with the machine's `git`
configuration shut out, and the main checkout are planted under `tmp_path`. The agents are
`fake_planning_agent`'s. The commit wrapper is `drive_scripts.return_block` after a real commit of
the target list and of each existing `--path`, since the walk reads `HEAD`; it never commits the
ledger. A planted `refuse` file makes it refuse the ledger's tick, and a refused call is not in the
record. Every expected value is a literal written from the task plan's rules, never taken from the
output of the code under test.

Deliberately not covered:
- The check, the commit and the tick themselves: `tests/test_docs_survey_step.py`.
- The survey's prompt and each answer it refuses: `tests/test_docs_survey_dispatch.py`.
- The documents' prompts and answers, and each failure of one:
  `tests/test_docs_documents_dispatch.py`, `tests/test_docs_next_target.py` and
  `tests/test_docs_document_commits.py`.
- The entry rules and halts every row shares: `tests/test_single_row.py`.
- Whether the engine runs the row, and where it hands off: the engine's own suites.
"""

import asyncio
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Dispatch, load_graph_file

import fake_planning_agent
from devscene_flow_host.host.docs_progress import (
    DocsProgressStore,
    TargetProgress,
    document_digest,
)
from devscene_flow_host.host.docs_survey_run import run_docs_survey_row
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from docs_drive_run import phase_off_question
from drive_scripts import drive_record, return_block
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_docs_survey.graph.json"
)
_PLUGIN_DIR: Final = _ROOT / "plugin"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LIST_REL: Final = "harness-runs/docs_catalog/feat_x_doc_targets.md"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_RUN_MODE: Final = "# Flow progress\n\n## Run mode\n- phases: parity=false, qa=false, docs={docs}\n"
_OPEN_LEDGER: Final = (
    _RUN_MODE.format(docs="true") + "\n## Phases\n- [x] G.      Gates\n- [ ] Dd.     Docs\n"
)
_TICKED_LEDGER: Final = (
    _RUN_MODE.format(docs="true") + "\n## Phases\n- [x] G.      Gates\n- [x] Dd.     Docs\n"
)
_SKIPPED_LEDGER: Final = (
    _RUN_MODE.format(docs="false") + "\n## Phases\n- [x] G.      Gates\n- [-] Dd.     Docs\n"
)
_TARGETS_ENTRY: Final = {
    "return": {
        "outcome": "targets",
        "targets": [
            {
                "action": "new",
                "slug": "guide",
                "output_path": "docs/guide.md",
                "reason": "a new command",
                "entry_hints": "",
            }
        ],
    }
}
_DOCUMENT_REL: Final = "docs/guide.md"
_DOCUMENT: Final = "# Guide\n"
_WRITTEN: Final = {"outcome": "written", "doc_path": _DOCUMENT_REL}
_WRITTEN_ENTRY: Final = {"return": _WRITTEN, "writes": {_DOCUMENT_REL: _DOCUMENT}}
_PASS_ENTRY: Final = {
    "return": {
        "outcome": "PASS",
        "findings_file": "harness-runs/docs_catalog/reviews/guide/review_0.md",
        "summary": "accurate",
    }
}
_LIST: Final = (
    "# Documentation targets — feat_x\n\n"
    "## Survey — task\n"
    "- surveyed: 1234567\n"
    "- result: targets\n"
    "- [ ] `guide` · new · docs/guide.md\n"
    "  - reason: a new command\n"
    "  - hints:\n"
)
_NONE_ENTRY: Final = {"return": {"outcome": "targets_none", "reason": "only names changed"}}
_BLOCKER_ENTRY: Final = {"return": {"outcome": "blocker", "blocker": "docs/INDEX.md: refused"}}
_HEARTBEAT: Final = "[D · docs survey · iter 0] → docs-writer"
_COMMIT: Final = "commit-on-branch.sh --artifact docs-targets --push"
_COMMIT_FLIP: Final = "commit-on-branch.sh --artifact docs-targets --flip Dd --push"
_COMMIT_DOCUMENT: Final = (
    "commit-on-branch.sh --artifact docs-document --path docs/guide.md "
    "--path harness-runs/docs_catalog/needs_review.md "
    "--path harness-runs/docs_catalog/reviews/guide --push"
)
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry Dd --push"

# Called as `--repo <worktree> --artifact <kind> …`.
_REAL_COMMIT: Final = (
    'if [ "$4" = ledger-flip ]; then\n'
    '  if [ -f "$(dirname "$0")/refuse" ]; then echo "error: refused"; exit 1; fi\n'
    "else\n"
    '  cd "$2" || exit 1\n'
    '  g() { git -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }\n'
    f"  g add -- {_LIST_REL}\n"
    '  previous=""\n'
    '  for word in "$@"; do\n'
    '    if [ "$previous" = --path ] && [ -e "$word" ]; then g add -- "$word"; fi\n'
    '    previous="$word"\n'
    "  done\n"
    '  g diff --cached --quiet || g commit -q -m "planted $4" >&2 || exit 1\n'
    "fi\n"
)


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _config(docs: object) -> str:
    return json.dumps(
        {
            "defaultBranch": "dev",
            "stateDir": _STATE,
            "scriptsDir": "tools",
            "phases": {"docs": docs},
            "docs": {"root": "docs"},
        }
    )


class _Row:
    def __init__(
        self,
        tmp_path: Path,
        returns: Sequence[Mapping[str, object]] = (),
        reviews: Sequence[Mapping[str, object]] = (),
        *,
        docs: bool = True,
    ) -> None:
        """`returns` is the docs-writer's script and `reviews` the docs-reviewer's, one entry per
        session; `docs` is the run copy's `phases.docs`. The branch changes `src/a.py`, which needs
        a survey."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.home = tmp_path / "home"
        self.record = tmp_path / "record"
        self.record.mkdir()
        (tmp_path / "scratch").mkdir()
        config = _config(docs)
        _write(self.main / "devscene.config.json", config)
        planted = _write(self.worktree / "devscene.config.json", config)
        git(self.worktree, "init", "-q", "-b", "dev")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        commit(self.worktree, [_write(self.worktree / "src" / "a.py", "a = 1\n")], "feat: Change")
        self._ledger = _write(self.worktree / _LEDGER_REL, _OPEN_LEDGER)
        wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n" + _REAL_COMMIT + return_block(_LEDGER_REL, self.record),
        )
        wrapper.chmod(0o755)
        self._refuse = self.main / "tools" / "refuse"
        self._calls_log = tmp_path / "calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {
                "calls_log": str(self._calls_log),
                "returns": {
                    "docs-writer": [dict(r) for r in returns],
                    "docs-reviewer": [dict(r) for r in reviews],
                },
            },
        )
        self.lines: list[str] = []

    def drive(self, *, plugin_dir: Path = _PLUGIN_DIR) -> RowOutcome:
        self.lines = []
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=_GRAPH,
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": "", "HOME": str(self.home)},
            plugin_dir=plugin_dir,
            plugin_dir_added=False,
            command=self._command,
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_docs_survey_row(request))

    def drive_without_plugin(self) -> RowOutcome:
        """Building the `ClaudeExecutor` would fail here, since it reads the plugin."""
        return self.drive(plugin_dir=self._tmp_path / "no-plugin")

    def refuse(self, refused: bool) -> None:
        if refused:
            _write(self._refuse, "")
        else:
            self._refuse.unlink()

    def switch_docs(self, docs: object) -> None:
        planted = _write(self.worktree / "devscene.config.json", _config(docs))
        commit(self.worktree, [planted], "chore: Switch the docs phase")

    def answer(self, n: int) -> None:
        _write(self.worktree / _CLARIFICATIONS / f"answer_{n}.md", "Done.\n")

    def plant_pair(self, n: int, raised_by: str) -> None:
        _write(
            self.worktree / _CLARIFICATIONS / f"question_{n}.md",
            f"# Q\n\nRaised by: {raised_by} (script-driven planning)\n\n## Q1 — Go on?\n",
        )
        self.answer(n)

    def question(self, n: int) -> str:
        path = self.worktree / _CLARIFICATIONS / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def signal(self, name: str) -> Path:
        return _write(self.worktree / _STATE / name, "")

    def prompts(self) -> list[str]:
        return [str(call["prompt"]) for call in fake_planning_agent.read_calls(self._calls_log)]

    def sessions(self) -> list[object]:
        return [call["agent"] for call in fake_planning_agent.read_calls(self._calls_log)]

    def plant_list(self, text: str) -> None:
        path = _write(self.worktree / _LIST_REL, text)
        commit(self.worktree, [path], "chore: Plant list")

    def at_head(self, rel: str) -> str:
        return git(self.worktree, "show", f"HEAD:{rel}")

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def ledger(self) -> str:
        return self._ledger.read_text(encoding="utf-8")

    def target_list(self) -> str:
        return (self.worktree / _LIST_REL).read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


# --- the hand-offs ------------------------------------------------------------------------------


def test_a_target_is_written_reviewed_and_committed_and_the_entry_ticked(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY, _WRITTEN_ENTRY], [_PASS_ENTRY])
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert row.sessions() == ["docs-writer", "docs-writer", "docs-reviewer"]
    survey, write, review = row.prompts()
    assert survey.startswith("mode: survey\n")
    assert survey.endswith("\nDocs tree: docs/")
    assert write.startswith(
        "mode: update\nTarget: action: new, doc_slug: guide, output_path: docs/guide.md\n"
        "Reason: a new command\n"
    )
    assert review.startswith("mode: update\ndoc_path: docs/guide.md\n")
    assert "\nfindings_path: harness-runs/docs_catalog/reviews/guide/review_0.md\n" in review
    assert "- [x] `guide` · new · docs/guide.md\n" in row.at_head(_LIST_REL)
    assert row.at_head(_DOCUMENT_REL) == _DOCUMENT
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT, _TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []
    assert row.lines[0] == _HEARTBEAT


def test_a_list_after_a_section_that_does_not_parse_is_kept_and_the_entry_ticked(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    planted = (
        "# Documentation targets — feat_x\n\n"
        "## Survey — user_review round 1\n"
        "- surveyed: 1234567\n" + _LIST.removeprefix("# Documentation targets — feat_x\n")
    )
    row.plant_list(planted)
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert row.target_list() == planted
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []
    assert row.lines[0] == (
        "D: the committed docs target list does not parse: "
        f"{row.worktree / _LIST_REL}: no '- result:' line under '## Survey — user_review round 1'"
    )


def test_an_empty_survey_ticks_the_entry_with_the_list(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_NONE_ENTRY])
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert "- result: none\n- reason: only names changed\n" in row.target_list()
    assert row.commits() == [_COMMIT_FLIP]
    assert row.ledger() == _TICKED_LEDGER


def test_the_requests_home_is_taken_out_of_the_list(tmp_path: Path) -> None:
    reason = f"only {tmp_path / 'home'}/notes.md changed"
    row = _Row(tmp_path, [{"return": {"outcome": "targets_none", "reason": reason}}])
    assert row.drive().kind == "handed_off"
    assert "- reason: only ~/notes.md changed\n" in row.target_list()


def test_a_survey_failing_on_every_attempt_ticks_the_entry_and_asks_nothing(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path, [{"return": {"outcome": "targets"}}] * 3)
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert len(row.prompts()) == 3
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []


# --- the docs phase found off -------------------------------------------------------------------

_FINDS_OFF: Final = {"return": {"outcome": "phase_disabled", "reason": "phases.docs is false"}}
_answered = pytest.mark.parametrize("on", [True, False], ids=["with-documents", "without"])


def _parked(tmp_path: Path, *, by_agent: bool = False) -> _Row:
    """`by_agent` leaves `phases.docs` on, and the survey's agent reports it off."""
    finds = [_FINDS_OFF] if by_agent else []
    row = _Row(tmp_path, [*finds, _TARGETS_ENTRY, _WRITTEN_ENTRY], [_PASS_ENTRY], docs=by_agent)
    assert (row.drive() if by_agent else row.drive_without_plugin()) == RowOutcome("park")
    assert row.sessions() == ["docs-writer"] * len(finds)
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER
    assert row.questions() == ["question_1.md"]
    live = "true" if by_agent else "false"
    question = row.question(1)
    assert question == phase_off_question("task_docs_survey", "Dd", live=live)
    assert str(tmp_path) not in question
    return row


def _assert_carried_on(row: _Row, *, on: bool, before: int = 0) -> None:
    """`before` is how many docs sessions ran before the answer."""
    documents = ["docs-writer", "docs-writer", "docs-reviewer"] if on else []
    assert row.sessions() == ["docs-writer"] * before + documents
    assert row.commits() == ([_COMMIT, _COMMIT_DOCUMENT, _TICK] if on else [_TICK])
    assert row.ledger() == (_TICKED_LEDGER if on else _SKIPPED_LEDGER)
    assert row.questions() == ["question_1.md"]


@_answered
def test_a_phase_that_is_off_asks_and_its_answer_is_acted_on(tmp_path: Path, on: bool) -> None:
    row = _parked(tmp_path)
    assert row.drive_without_plugin() == RowOutcome("park")
    assert row.lines == [
        "PARKED: feat_x — the park at switched_off is still unanswered; no node ran"
    ]
    assert (row.questions(), row.commits()) == (["question_1.md"], [])

    if on:
        row.switch_docs(True)
    row.answer(1)
    assert row.drive() == RowOutcome("handed_off", (1,), None)
    _assert_carried_on(row, on=on)


@_answered
def test_an_agent_that_finds_the_phase_disabled_asks_the_same(tmp_path: Path, on: bool) -> None:
    row = _parked(tmp_path, by_agent=True)
    if not on:
        row.switch_docs(False)
    row.answer(1)
    assert row.drive() == RowOutcome("handed_off", (1,), None)
    _assert_carried_on(row, on=on, before=1)


def test_an_answer_with_a_value_that_is_neither_is_used_and_asked_again(tmp_path: Path) -> None:
    row = _parked(tmp_path)
    row.switch_docs("yes")
    row.answer(1)
    assert row.drive_without_plugin() == RowOutcome("park", (1,))
    assert row.questions() == ["question_1.md", "question_2.md"]
    assert row.question(2) == phase_off_question(
        "task_docs_survey", "Dd", live="a value that is neither true nor false"
    )
    assert row.ledger() == _OPEN_LEDGER


def test_an_unread_answer_is_not_consumed_while_another_nodes_pair_is(tmp_path: Path) -> None:
    row = _parked(tmp_path)
    row.plant_pair(2, "task_docs_survey tick")
    row.plant_pair(3, "user_review_docs_survey switched_off")
    row.answer(1)
    pause = row.signal("PAUSE")
    assert row.drive_without_plugin() == RowOutcome("pause", (2,))
    pause.unlink()
    assert row.drive_without_plugin() == RowOutcome("handed_off", (1, 2), None)
    assert row.ledger() == _SKIPPED_LEDGER


# --- the resumed drives -------------------------------------------------------------------------


def test_a_saved_commit_is_made_with_no_second_survey(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY], [_PASS_ENTRY])
    _write(row.worktree / _LIST_REL, _LIST)
    walker = open_walker(row.worktree, _BRANCH, _GRAPH)
    walker.start("check")
    walker.next("survey", "check")
    saved = walker.next("targets", "survey")
    assert isinstance(saved, Call)
    assert saved.node == "commit"
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert row.sessions() == ["docs-writer", "docs-reviewer"]
    assert row.prompts()[0].startswith("mode: update\n")
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT, _TICK]


def test_a_saved_save_is_continued_with_no_session(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.plant_list(_LIST)
    document = _write(row.worktree / _DOCUMENT_REL, _DOCUMENT)
    DocsProgressStore(row.worktree, _STATE, _BRANCH).write(
        TargetProgress(
            surveyed="1234567",
            slug="guide",
            path=_DOCUMENT_REL,
            step="passed",
            fixes=0,
            rewrites=0,
            digest=document_digest(document),
            review_path=None,
            summary=None,
            cause=None,
            missed=(),
            reports=(),
        )
    )
    walker = open_walker(row.worktree, _BRANCH, _GRAPH)
    walker.start("check")
    walker.next("open", "check")
    saved = walker.next("save", "next")
    assert isinstance(saved, Call)
    assert saved.node == "save"
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert row.sessions() == []
    assert row.commits() == [_COMMIT_DOCUMENT, _TICK]
    assert row.at_head(_DOCUMENT_REL) == _DOCUMENT
    assert row.ledger() == _TICKED_LEDGER


def test_a_drive_stopped_at_the_survey_checks_again_and_surveys(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY, _WRITTEN_ENTRY], [_PASS_ENTRY])
    walker = open_walker(row.worktree, _BRANCH, _GRAPH)
    walker.start("check")
    saved = walker.next("survey", "check")
    assert isinstance(saved, Dispatch)
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert [prompt.splitlines()[0] for prompt in row.prompts()] == [
        "mode: survey",
        "mode: update",
        "mode: update",
    ]
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT, _TICK]


# --- the pause and the park ---------------------------------------------------------------------


def test_a_drive_paused_at_the_review_reviews_without_writing_again(tmp_path: Path) -> None:
    pausing = {
        "return": _WRITTEN,
        "writes": {_DOCUMENT_REL: _DOCUMENT, f"{_STATE}/PAUSE": ""},
    }
    row = _Row(tmp_path, [_TARGETS_ENTRY, pausing], [_PASS_ENTRY])
    assert row.drive() == RowOutcome("pause")
    assert row.sessions() == ["docs-writer", "docs-writer"]
    progress = (row.worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: D\n- next step: call review\n" in progress

    (row.worktree / _STATE / "PAUSE").unlink(missing_ok=True)
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert row.sessions() == ["docs-writer", "docs-writer", "docs-reviewer"]
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT, _TICK]
    assert row.at_head(_DOCUMENT_REL) == _DOCUMENT
    assert row.ledger() == _TICKED_LEDGER


def test_a_pause_names_the_pending_node_under_phase_d(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY])
    _write(row.worktree / _STATE / "PAUSE", "")
    assert row.drive_without_plugin() == RowOutcome("pause")
    progress = (row.worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: D\n- next step: call check\n" in progress
    assert row.lines == ["PAUSED: feat_x — D"]
    assert row.prompts() == []


@pytest.mark.parametrize(
    ("returns", "reviews", "commits"),
    [
        pytest.param([_BLOCKER_ENTRY], [], [], id="after-a-failed-survey"),
        pytest.param(
            [_TARGETS_ENTRY, _WRITTEN_ENTRY],
            [_PASS_ENTRY],
            [_COMMIT, _COMMIT_DOCUMENT],
            id="after-the-documents",
        ),
    ],
)
def test_a_refused_tick_parks_once_and_its_answer_re_runs_the_tick_alone(
    tmp_path: Path,
    returns: list[Mapping[str, object]],
    reviews: list[Mapping[str, object]],
    commits: list[str],
) -> None:
    row = _Row(tmp_path, returns, reviews)
    sessions = len(returns) + len(reviews)
    row.refuse(True)
    assert row.drive() == RowOutcome("park")
    assert row.commits() == commits
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at tick (tick_docs_survey)\n\n"
        "Raised by: task_docs_survey tick (script-driven planning)\n"
    )

    assert row.drive() == RowOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at tick is still unanswered; no node ran"]
    assert row.questions() == ["question_1.md"]

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.refuse(False)
    assert row.drive_without_plugin() == RowOutcome("handed_off", (1,), None)
    assert len(row.prompts()) == sessions
    assert row.commits() == [*commits, _TICK]
    assert row.ledger() == _TICKED_LEDGER
