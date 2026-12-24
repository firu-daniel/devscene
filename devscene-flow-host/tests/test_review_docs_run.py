"""The rule this file exists to enforce: `host/review_docs_run.py` → `run_review_docs_row` drives
the active user-review round's docs row over the real graph and starts again at `check` whenever a
stopped drive left a saved call. A target is written, reviewed and committed in the round's own
section, the task run's section unchanged, and `R5d` ticked. A saved call at any function node but
`check`, with `R5d` open in `HEAD`, narrates `RECHECK_LINE` and checks again: no second survey, each
document committed once, the list byte for byte where the docs phase was switched off, which asks
with `R5d` open, or where the committed list became unreadable, which ticks `R5d`. An answer raised
at `switched_off` marks `R5d` `[-]` with the phase off and goes on to the documents with it on. A
drive paused before it reads the answer does not consume it; the next one checks again, and
consumes it only where the phase is off. With `R5d` resolved in `HEAD` the saved walk goes on
where it is. A refused tick parks once, raised by `user_review_docs_survey tick`, and its answer
re-runs the tick alone. A document left modified is put back before the tick. No active round is a
`RecordError`; STOP names the user-review engine's command; a past deadline holds back the first
call only in a drive that has worked.

The graph is the real `cli/templates/scripts/flows/user_review_docs_survey.graph.json` and the
plugin the real `plugin/`, both read only. The run copy, a git repository with the machine's `git`
configuration shut out, whose `HEAD` holds round 1's review, the ledger and a target list with a
task section, and the main checkout are planted under `tmp_path`. The agents are
`fake_planning_agent`'s. The commit wrapper is `drive_scripts.return_block` after a real commit of
the target list and of each existing `--path`, since the walk reads `HEAD`; it never commits the
ledger. A planted `refuse` file makes it refuse the ledger's tick, and a refused call is not in the
record. Every expected value is a literal written from the task plan's rules, never taken from the
output of the code under test.

Deliberately not covered:
- What a round shares with the task run's row: `tests/test_docs_survey_run.py`.
- Each node's own work: `tests/test_docs_survey_step.py` and the documents' suites it names.
- Whether the engine runs the row, and where it hands off: the engine's own suites.
"""

import asyncio
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, load_graph_file

import fake_planning_agent
from devscene_flow_host.host.docs_progress import (
    DocsProgressStore,
    TargetProgress,
    document_digest,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_docs_run import run_review_docs_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.errors import RecordError
from docs_drive_run import phase_off_question
from drive_scripts import drive_record, return_block
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli" / "templates" / "scripts" / "flows" / "user_review_docs_survey.graph.json"
)
_PLUGIN_DIR: Final = _ROOT / "plugin"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LIST_REL: Final = "harness-runs/docs_catalog/feat_x_doc_targets.md"
_REVIEW_REL: Final = "harness-runs/user_reviews/feat_x_review.md"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_RUN_MODE: Final = "# Flow progress\n\n## Run mode\n- phases: parity=false, qa=false, docs={docs}\n"
_OPEN_LEDGER: Final = (
    _RUN_MODE.format(docs="true") + "\n## Phases\n- [x] RG.     Gates\n- [ ] R5d.    Docs\n"
)
_TICKED_LEDGER: Final = (
    _RUN_MODE.format(docs="true") + "\n## Phases\n- [x] RG.     Gates\n- [x] R5d.    Docs\n"
)
_SKIPPED_LEDGER: Final = (
    _RUN_MODE.format(docs="false") + "\n## Phases\n- [x] RG.     Gates\n- [-] R5d.    Docs\n"
)
_OLD_REL: Final = "docs/old.md"
_DOCUMENT_REL: Final = "docs/guide.md"
_DOCUMENT: Final = "# Guide\n"
_SURVEYED: Final = "1234567"
_ROUND_HEADING: Final = "## Survey — user_review round 1\n"
_OPEN_ENTRY: Final = "- [ ] `guide` · new · docs/guide.md\n"
_WRITTEN_MARKED: Final = "- [x] `guide` · new · docs/guide.md\n"
_ENTRY_TAIL: Final = "  - reason: a new command\n  - hints:\n"
_ROUND_OPENING: Final = f"\n{_ROUND_HEADING}- surveyed: {_SURVEYED}\n- result: targets\n"
_OPEN_SECTION: Final = _ROUND_OPENING + _OPEN_ENTRY + _ENTRY_TAIL
_DONE_SECTION: Final = _ROUND_OPENING + _WRITTEN_MARKED + _ENTRY_TAIL
_TARGETS_ENTRY: Final = {
    "return": {
        "outcome": "targets",
        "targets": [
            {
                "action": "new",
                "slug": "guide",
                "output_path": _DOCUMENT_REL,
                "reason": "a new command",
                "entry_hints": "",
            }
        ],
    }
}
_WRITTEN_ENTRY: Final = {
    "return": {"outcome": "written", "doc_path": _DOCUMENT_REL},
    "writes": {_DOCUMENT_REL: _DOCUMENT},
}
_PASS_ENTRY: Final = {
    "return": {
        "outcome": "PASS",
        "findings_file": "harness-runs/docs_catalog/reviews/guide/review_0.md",
        "summary": "accurate",
    }
}
_COMMIT: Final = "commit-on-branch.sh --artifact docs-targets --push"
_COMMIT_DOCUMENT: Final = (
    "commit-on-branch.sh --artifact docs-document --path docs/guide.md "
    "--path harness-runs/docs_catalog/needs_review.md "
    "--path harness-runs/docs_catalog/reviews/guide --push"
)
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry R5d --push"
_RECHECK: Final = "D: the docs phase was stopped before its end; checking its target list again"
_STOP_LINE: Final = (
    "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
    "/devscene:branch-start-user-review-fix-autonomous to continue."
)
# The outcomes that lead from `check` to a saved call at each function node, `(outcome, node)` each.
_TO_COMMIT: Final = (("survey", "check"), ("targets", "survey"))
_TO_LAND: Final = (("written", "check"),)
_TO_NEXT: Final = (("open", "check"),)
_TO_SAVE: Final = (*_TO_NEXT, ("save", "next"))
_TO_CLOSE: Final = (*_TO_NEXT, ("close", "next"))
_TO_FINISH: Final = (*_TO_NEXT, ("done", "next"))
_TO_TICK: Final = (*_TO_FINISH, ("finished", "finish"))
_SAVED_CALLS: Final = {
    "switched_off": (("phase_off", "check"),),
    "commit": _TO_COMMIT,
    "land": _TO_LAND,
    "next": _TO_NEXT,
    "save": _TO_SAVE,
    "close": _TO_CLOSE,
    "finish": _TO_FINISH,
    "tick": _TO_TICK,
}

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


def _config(*, docs: bool) -> str:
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
        ledger: str = _OPEN_LEDGER,
        review: bool = True,
    ) -> None:
        """`returns` is the docs-writer's script and `reviews` the docs-reviewer's, one entry per
        session; `ledger` is what `HEAD` and the run copy hold; `review` makes round 1 active. The
        round changes `src/b.py` after the task run's survey, which needs a survey."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.record = tmp_path / "record"
        self.record.mkdir()
        (tmp_path / "scratch").mkdir()
        _write(self.main / "devscene.config.json", _config(docs=True))
        planted = _write(self.worktree / "devscene.config.json", _config(docs=True))
        git(self.worktree, "init", "-q", "-b", "dev")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        commit(self.worktree, [_write(self.worktree / "src" / "a.py", "a = 1\n")], "feat: Change")
        surveyed = git(self.worktree, "rev-parse", "HEAD").strip()
        self.task_list = (
            "# Documentation targets — feat_x\n\n"
            "## Survey — task\n"
            f"- surveyed: {surveyed}\n"
            "- result: targets\n"
            "- [x] `old` · new · docs/old.md\n"
            "  - reason: the first command\n"
            "  - hints:\n"
        )
        files = [
            _write(self.worktree / _OLD_REL, "# Old\n"),
            _write(self.worktree / _LIST_REL, self.task_list),
            _write(self.worktree / "src" / "b.py", "b = 1\n"),
            _write(self.worktree / _LEDGER_REL, ledger),
        ]
        if review:
            files.append(_write(self.worktree / _REVIEW_REL, "# Review\n"))
        commit(self.worktree, files, "fix: Change again")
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

    def drive(
        self, *, plugin_dir: Path = _PLUGIN_DIR, worked: bool = False, deadline: str = ""
    ) -> RowOutcome:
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
            environ={
                **os.environ,
                "HARNESS_JOB_DEADLINE_EPOCH": deadline,
                "HOME": str(self._tmp_path / "home"),
            },
            plugin_dir=plugin_dir,
            plugin_dir_added=False,
            command=self._command,
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_review_docs_row(request, worked_in_this_drive=worked))

    def drive_without_plugin(self) -> RowOutcome:
        """Building the `ClaudeExecutor` would fail here, since it reads the plugin."""
        return self.drive(plugin_dir=self._tmp_path / "no-plugin")

    def save_call(self, node: str) -> None:
        walker = open_walker(self.worktree, _BRANCH, _GRAPH)
        saved = walker.start("check")
        for outcome, current in _SAVED_CALLS[node]:
            saved = walker.next(outcome, current)
        assert isinstance(saved, Call)
        assert saved.node == node

    def saved_node(self) -> str:
        saved = open_walker(self.worktree, _BRANCH, _GRAPH).current()
        assert isinstance(saved, Call)
        return saved.node

    def commit_list(self, text: str) -> None:
        commit(self.worktree, [_write(self.worktree / _LIST_REL, text)], "chore: Plant list")

    def commit_document(self) -> None:
        document = _write(self.worktree / _DOCUMENT_REL, _DOCUMENT)
        commit(self.worktree, [document], "docs: new Guide")

    def switch_docs(self, on: bool) -> None:
        config = _write(self.worktree / "devscene.config.json", _config(docs=on))
        commit(self.worktree, [config], "chore: Switch the docs phase")

    def answer(self, n: int) -> None:
        _write(self.worktree / _CLARIFICATIONS / f"answer_{n}.md", "Fixed.\n")

    def question(self, n: int) -> str:
        path = self.worktree / _CLARIFICATIONS / f"question_{n}.md"
        return path.read_text(encoding="utf-8")

    def pass_document(self) -> None:
        """The document on disk, reviewed and not committed."""
        document = _write(self.worktree / _DOCUMENT_REL, _DOCUMENT)
        DocsProgressStore(self.worktree, _STATE, _BRANCH).write(
            TargetProgress(
                surveyed=_SURVEYED,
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

    def refuse(self, refused: bool) -> None:
        if refused:
            _write(self._refuse, "")
        else:
            self._refuse.unlink()

    def prompts(self) -> list[str]:
        return [str(call["prompt"]) for call in fake_planning_agent.read_calls(self._calls_log)]

    def sessions(self) -> list[object]:
        return [call["agent"] for call in fake_planning_agent.read_calls(self._calls_log)]

    def at_head(self, rel: str) -> str:
        return git(self.worktree, "show", f"HEAD:{rel}")

    def commits_of(self, rel: str) -> int:
        return len(git(self.worktree, "log", "--format=%H", "--", rel).splitlines())

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def target_list(self) -> str:
        return (self.worktree / _LIST_REL).read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


# --- one drive ----------------------------------------------------------------------------------


def test_a_target_is_written_reviewed_and_committed_in_the_rounds_section(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY, _WRITTEN_ENTRY], [_PASS_ENTRY])
    surveyed = git(row.worktree, "rev-parse", "HEAD").strip()
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert row.sessions() == ["docs-writer", "docs-writer", "docs-reviewer"]
    assert row.at_head(_LIST_REL) == (
        f"{row.task_list}\n{_ROUND_HEADING}- surveyed: {surveyed}\n- result: targets\n"
        f"{_WRITTEN_MARKED}{_ENTRY_TAIL}"
    )
    assert row.at_head(_DOCUMENT_REL) == _DOCUMENT
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT, _TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []
    assert _RECHECK not in row.lines


def test_a_document_left_modified_is_put_back_before_the_tick(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.commit_document()
    row.commit_list(row.task_list + _DONE_SECTION)
    old = _write(row.worktree / _OLD_REL, "# Half of a rewrite\n")
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert old.read_text(encoding="utf-8") == "# Old\n"
    assert row.commits() == [_TICK]


def test_no_active_round_is_a_record_error(tmp_path: Path) -> None:
    row = _Row(tmp_path, review=False)
    with pytest.raises(RecordError) as raised:
        row.drive_without_plugin()
    assert str(raised.value) == "no user-review round is active on 'feat_x'"
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


# --- the re-entry rule --------------------------------------------------------------------------


def test_a_saved_next_is_checked_again_with_no_second_survey(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_WRITTEN_ENTRY], [_PASS_ENTRY])
    row.commit_list(row.task_list + _OPEN_SECTION)
    row.save_call("next")
    assert row.drive() == RowOutcome("handed_off", (), None)
    assert row.lines[0] == _RECHECK
    assert row.lines.count(_RECHECK) == 1
    assert row.sessions() == ["docs-writer", "docs-reviewer"]
    assert row.prompts()[0].startswith("mode: update\n")
    assert row.commits() == [_COMMIT_DOCUMENT, _TICK]
    assert row.commits_of(_DOCUMENT_REL) == 1
    assert row.at_head(_LIST_REL) == row.task_list + _DONE_SECTION
    assert row.ledger() == _TICKED_LEDGER


def test_a_saved_save_is_checked_again_and_commits_the_document_once(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.commit_list(row.task_list + _OPEN_SECTION)
    row.pass_document()
    row.save_call("save")
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert row.lines[0] == _RECHECK
    assert row.sessions() == []
    assert row.commits() == [_COMMIT_DOCUMENT, _TICK]
    assert row.commits_of(_DOCUMENT_REL) == 1
    assert row.at_head(_LIST_REL) == row.task_list + _DONE_SECTION
    assert row.ledger() == _TICKED_LEDGER


def test_a_saved_tick_is_checked_again_and_commits_no_document_again(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.commit_document()
    row.commit_list(row.task_list + _DONE_SECTION)
    row.save_call("tick")
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert row.lines[0] == _RECHECK
    assert row.sessions() == []
    assert row.commits() == [_TICK]
    assert row.commits_of(_DOCUMENT_REL) == 1
    assert row.ledger() == _TICKED_LEDGER


@pytest.mark.parametrize("node", list(_SAVED_CALLS))
def test_a_docs_phase_switched_off_asks_and_leaves_the_entry_and_the_list_as_they_are(
    tmp_path: Path, node: str
) -> None:
    row = _Row(tmp_path)
    row.commit_list(row.task_list + _OPEN_SECTION)
    row.save_call(node)
    row.switch_docs(False)
    assert row.drive_without_plugin() == RowOutcome("park")
    assert row.lines[0] == _RECHECK
    assert row.sessions() == []
    assert row.commits() == []
    assert row.target_list() == row.task_list + _OPEN_SECTION
    assert row.ledger() == _OPEN_LEDGER
    assert row.questions() == ["question_1.md"]
    question = row.question(1)
    assert question == phase_off_question("user_review_docs_survey", "R5d", live="false")
    assert str(tmp_path) not in question


def test_a_committed_list_that_became_unreadable_is_kept_and_the_entry_ticked(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    row.save_call("next")
    unreadable = f"{row.task_list}\n{_ROUND_HEADING}- surveyed: {_SURVEYED}\n{_OPEN_ENTRY}"
    row.commit_list(unreadable)
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert row.lines[0] == _RECHECK
    assert row.sessions() == []
    assert row.commits() == [_TICK]
    assert row.target_list() == unreadable
    assert row.ledger() == _TICKED_LEDGER


def test_a_saved_check_is_no_stopped_phase(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.commit_document()
    row.commit_list(row.task_list + _DONE_SECTION)
    open_walker(row.worktree, _BRANCH, _GRAPH).start("check")
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert _RECHECK not in row.lines
    assert row.commits() == [_TICK]


def test_a_saved_tick_with_r5d_resolved_in_head_goes_on_at_the_tick(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_TICKED_LEDGER)
    row.commit_list(row.task_list + _OPEN_SECTION)
    row.save_call("tick")
    # `check` would ask here.
    row.switch_docs(False)
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), None)
    assert _RECHECK not in row.lines
    assert row.commits() == [_TICK]


# --- the answered docs phase --------------------------------------------------------------------

_answered = pytest.mark.parametrize("on", [True, False], ids=["with-documents", "without"])


def _parked(tmp_path: Path, *, by_agent: bool = False) -> _Row:
    """`by_agent` leaves `phases.docs` on, and the survey's agent reports it off."""
    finds = (
        [{"return": {"outcome": "phase_disabled", "reason": "phases.docs is false"}}]
        if by_agent
        else []
    )
    row = _Row(tmp_path, [*finds, _TARGETS_ENTRY, _WRITTEN_ENTRY], [_PASS_ENTRY])
    if not by_agent:
        row.switch_docs(False)
    assert row.drive() == RowOutcome("park")
    assert row.sessions() == ["docs-writer"] * len(finds)
    live = "true" if by_agent else "false"
    assert row.question(1) == phase_off_question("user_review_docs_survey", "R5d", live=live)
    return row


def _assert_carried_on(row: _Row, *, on: bool, before: int = 0) -> None:
    """`before` is how many docs sessions ran before the answer."""
    documents = ["docs-writer", "docs-writer", "docs-reviewer"] if on else []
    assert row.sessions() == ["docs-writer"] * before + documents
    assert row.commits() == ([_COMMIT, _COMMIT_DOCUMENT, _TICK] if on else [_TICK])
    assert row.ledger() == (_TICKED_LEDGER if on else _SKIPPED_LEDGER)
    assert row.questions() == ["question_1.md"]


@_answered
@pytest.mark.parametrize("by_agent", [False, True], ids=["found-by-the-check", "by-the-agent"])
def test_an_answered_phase_is_acted_on_at_its_own_node(
    tmp_path: Path, by_agent: bool, on: bool
) -> None:
    row = _parked(tmp_path, by_agent=by_agent)
    if on != by_agent:
        row.switch_docs(on)
    row.answer(1)
    assert row.drive() == RowOutcome("handed_off", (1,), None)
    assert _RECHECK not in row.lines
    _assert_carried_on(row, on=on, before=int(by_agent))


def test_an_unanswered_park_runs_nothing(tmp_path: Path) -> None:
    row = _parked(tmp_path)
    assert row.drive_without_plugin() == RowOutcome("park")
    assert row.lines == [
        "PARKED: feat_x — the park at switched_off is still unanswered; no node ran"
    ]
    assert (row.questions(), row.commits()) == (["question_1.md"], [])


@_answered
def test_an_answer_a_pause_left_unread_is_read_after_the_next_check(
    tmp_path: Path, on: bool
) -> None:
    row = _parked(tmp_path)
    if on:
        row.switch_docs(True)
    row.answer(1)
    pause = _write(row.worktree / _STATE / "PAUSE", "")
    assert row.drive_without_plugin() == RowOutcome("pause")
    assert row.saved_node() == "switched_off"
    pause.unlink()

    # With the phase on, the documents need no answer, so the pair is not consumed.
    assert row.drive() == RowOutcome("handed_off", () if on else (1,), None)
    assert row.lines[0] == _RECHECK
    _assert_carried_on(row, on=on)


# --- the park and the halts ---------------------------------------------------------------------


def test_a_refused_tick_parks_once_and_its_answer_re_runs_the_tick_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY, _WRITTEN_ENTRY], [_PASS_ENTRY])
    row.refuse(True)
    assert row.drive() == RowOutcome("park")
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT]
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at tick (tick_docs_survey)\n\n"
        "Raised by: user_review_docs_survey tick (script-driven planning)\n"
    )

    assert row.drive() == RowOutcome("park")
    assert row.lines == ["PARKED: feat_x — the park at tick is still unanswered; no node ran"]
    assert row.questions() == ["question_1.md"]

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.refuse(False)
    # `check` would ask here.
    row.switch_docs(False)
    assert row.drive_without_plugin() == RowOutcome("handed_off", (1,), None)
    assert _RECHECK not in row.lines
    assert len(row.prompts()) == 3
    assert row.commits() == [_COMMIT, _COMMIT_DOCUMENT, _TICK]
    assert row.ledger() == _TICKED_LEDGER


def test_stop_names_the_user_review_command(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(row.worktree / _STATE / "STOP", "")
    assert row.drive_without_plugin().kind == "stop"
    assert _STOP_LINE in row.lines
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


def test_a_past_deadline_holds_back_the_first_call_only_in_a_drive_that_has_worked(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    row.commit_list(row.task_list + _OPEN_SECTION)
    assert row.drive(worked=True, deadline="1").kind == "budget"
    assert row.saved_node() == "check"
    assert row.drive(deadline="1").kind == "budget"
    assert row.saved_node() == "next"
