"""The rule this file exists to enforce: `host/docs_survey_run.py` → `run_docs_survey_row` drives
the `task_docs_survey` row to one of its exits and, when it hands off, names `Dd` as the next entry
exactly when the ledger still has it open. Targets hand off with `Dd` open; an empty survey and a
survey that fails on every attempt hand off with it ticked, and neither asks anything; a docs phase
that is off, and an agent that answers `phase_disabled`, change no ledger. A saved call at `commit`
is continued with no second survey, and a drive stopped at `survey` checks again before it surveys;
a drive that dispatches nothing reads no plugin file, so it builds no `ClaudeExecutor`. A pause
names the pending node under phase `D`. A refused tick parks at `tick`, and its answer re-runs the
tick alone.

The graph is the real `cli/templates/scripts/flows/task_docs_survey.graph.json` and the plugin the
real `plugin/`, both read only. The run copy, a git repository with the machine's `git`
configuration shut out, and the main checkout are planted under `tmp_path`. The `docs-writer` is
`fake_planning_agent`. The commit wrapper is `drive_scripts.return_block` behind a refusal a planted
`refuse` file turns on; it makes no commit, and a refused call is not in the record. Every expected
value is a literal written from the task plan's rules, never taken from the output of the code under
test.

Deliberately not covered:
- The check, the commit and the tick themselves: `tests/test_docs_survey_step.py`.
- The survey's prompt and each answer it refuses: `tests/test_docs_survey_dispatch.py`.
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
from devscene_flow_host.host.docs_survey_run import run_docs_survey_row
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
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
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] G.      Gates\n- [ ] Dd.     Docs\n"
_TICKED_LEDGER: Final = "# Flow progress\n\n- [x] G.      Gates\n- [x] Dd.     Docs\n"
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
_NONE_ENTRY: Final = {"return": {"outcome": "targets_none", "reason": "only names changed"}}
_BLOCKER_ENTRY: Final = {"return": {"outcome": "blocker", "blocker": "docs/INDEX.md: refused"}}
_HEARTBEAT: Final = "[D · docs survey · iter 0] → docs-writer"
_COMMIT: Final = "commit-on-branch.sh --artifact docs-targets --push"
_COMMIT_FLIP: Final = "commit-on-branch.sh --artifact docs-targets --flip Dd --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry Dd --push"


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class _Row:
    def __init__(
        self, tmp_path: Path, returns: Sequence[Mapping[str, object]] = (), *, docs: bool = True
    ) -> None:
        """`returns` is the docs-writer's script, one entry per session; `docs` is the run copy's
        `phases.docs`. The branch changes `src/a.py`, which needs a survey."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.home = tmp_path / "home"
        self.record = tmp_path / "record"
        self.record.mkdir()
        (tmp_path / "scratch").mkdir()
        config = json.dumps(
            {
                "defaultBranch": "dev",
                "stateDir": _STATE,
                "scriptsDir": "tools",
                "phases": {"docs": docs},
                "docs": {"root": "docs"},
            }
        )
        _write(self.main / "devscene.config.json", config)
        planted = _write(self.worktree / "devscene.config.json", config)
        git(self.worktree, "init", "-q", "-b", "dev")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        commit(self.worktree, [_write(self.worktree / "src" / "a.py", "a = 1\n")], "feat: Change")
        self._ledger = _write(self.worktree / _LEDGER_REL, _OPEN_LEDGER)
        wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if [ -f "$(dirname "$0")/refuse" ]; then echo "error: refused"; exit 1; fi\n'
            + return_block(_LEDGER_REL, self.record),
        )
        wrapper.chmod(0o755)
        self._refuse = self.main / "tools" / "refuse"
        self._calls_log = tmp_path / "calls.jsonl"
        self._command = fake_planning_agent.plant(
            tmp_path,
            {
                "calls_log": str(self._calls_log),
                "returns": {"docs-writer": [dict(r) for r in returns]},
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

    def prompts(self) -> list[str]:
        return [str(call["prompt"]) for call in fake_planning_agent.read_calls(self._calls_log)]

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def ledger(self) -> str:
        return self._ledger.read_text(encoding="utf-8")

    def target_list(self) -> str:
        return (self.worktree / _LIST_REL).read_text(encoding="utf-8")

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


# --- the hand-offs ------------------------------------------------------------------------------


def test_targets_are_committed_and_leave_the_entry_to_the_engine_session(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY])
    assert row.drive() == RowOutcome("handed_off", (), "Dd")
    assert len(row.prompts()) == 1
    assert row.prompts()[0].startswith("mode: survey\n")
    assert row.prompts()[0].endswith("\nDocs tree: docs/")
    assert "- [ ] `guide` · new · docs/guide.md\n" in row.target_list()
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _OPEN_LEDGER
    assert row.lines[0] == _HEARTBEAT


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


def test_a_docs_phase_that_is_off_leaves_the_entry_open_with_no_session(tmp_path: Path) -> None:
    row = _Row(tmp_path, docs=False)
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), "Dd")
    assert row.prompts() == []
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


def test_an_agent_that_finds_the_phase_disabled_leaves_the_entry_open(tmp_path: Path) -> None:
    row = _Row(
        tmp_path, [{"return": {"outcome": "phase_disabled", "reason": "phases.docs is false"}}]
    )
    assert row.drive() == RowOutcome("handed_off", (), "Dd")
    assert len(row.prompts()) == 1
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


# --- the resumed drives -------------------------------------------------------------------------


def test_a_saved_commit_is_made_with_no_second_session(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    _write(
        row.worktree / _LIST_REL,
        "# Documentation targets — feat_x\n\n"
        "## Survey — task\n"
        "- surveyed: 1234567\n"
        "- result: targets\n"
        "- [ ] `guide` · new · docs/guide.md\n"
        "  - reason: a new command\n"
        "  - hints:\n",
    )
    walker = open_walker(row.worktree, _BRANCH, _GRAPH)
    walker.start("check")
    walker.next("survey", "check")
    saved = walker.next("targets", "survey")
    assert isinstance(saved, Call)
    assert saved.node == "commit"
    assert row.drive_without_plugin() == RowOutcome("handed_off", (), "Dd")
    assert row.prompts() == []
    assert row.commits() == [_COMMIT]


def test_a_drive_stopped_at_the_survey_checks_again_and_surveys(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY])
    walker = open_walker(row.worktree, _BRANCH, _GRAPH)
    walker.start("check")
    saved = walker.next("survey", "check")
    assert isinstance(saved, Dispatch)
    assert row.drive() == RowOutcome("handed_off", (), "Dd")
    assert len(row.prompts()) == 1
    assert row.commits() == [_COMMIT]


# --- the pause and the park ---------------------------------------------------------------------


def test_a_pause_names_the_pending_node_under_phase_d(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_TARGETS_ENTRY])
    _write(row.worktree / _STATE / "PAUSE", "")
    assert row.drive_without_plugin() == RowOutcome("pause")
    progress = (row.worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: D\n- next step: call check\n" in progress
    assert row.lines == ["PAUSED: feat_x — D"]
    assert row.prompts() == []


def test_a_refused_tick_parks_once_and_its_answer_re_runs_the_tick_alone(tmp_path: Path) -> None:
    row = _Row(tmp_path, [_BLOCKER_ENTRY])
    row.refuse(True)
    assert row.drive() == RowOutcome("park")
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
    assert len(row.prompts()) == 1
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
