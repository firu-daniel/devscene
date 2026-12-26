"""The rule this file exists to enforce: with a `TerminalDrive`, `run_statistics_row` hands the
statistics writer out with the headless run's prompt and goes on, in a call with a new drive, with
its return, to the commit that ticks `Ds` or to the tick alone. A writer that fails and a commit
that is refused are narrated and walked past. A change of the user's in the statistics file is asked
about before the writer goes out, and at the commit when it was made after the return was taken;
one that stands is asked about again. What an interrupted writer left is no change of the user's.
No writer goes out over an edited task prompt, and a return that is owed is taken all the same.

The graph and the plugin are the real ones, read only. The run copy, a git repository with the
machine's `git` configuration shut out, and the main checkout are planted under `tmp_path`; the
commit wrapper is a fake that makes real commits and refuses the artifact kind a planted `refuse`
file names. The test itself is the writer. Every expected value is a literal written from the task
plan's rules.

Deliberately not covered:
- Which changes are the user's: `tests/test_closing_files.py`. The guard on its own:
  `tests/test_terminal_closing.py`.
- PAUSE, the undelivered limit and the counters over a drive: `tests/test_terminal_drive.py`.
- The same row without a terminal: `tests/test_statistics_run.py`.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.statistics_run import run_statistics_row
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli/templates/scripts/flows/task_branch_statistics.graph.json"
)
_FILE: Final = "state/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_TASK_PROMPT: Final = "state/task_prompts/feat_x_task_prompt.md"
_RETURN: Final = "state/scratch/flow-walker-feat_x/write.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_LEDGER: Final = (
    "# Flow progress\n\n- [x] G.      Gates\n- [ ] Ds.     Statistics\n"
    f"  - screened: {_TASK_PROMPT} sha256={_ABC_SHA}\n"
)
_WRITER: Final = PendingAgent(
    "write",
    "statistics-plan-writer",
    "Write branch statistics. Branch: feat_x. Story index: "
    "state/story_plans/feat_x_story_plan.md. Output: "
    "state/branch_statistics/feat_x/statistics.md.",
)
_HEARTBEAT: Final = "[D · statistics · iter 0] → statistics-plan-writer"
_WRITTEN: Final = return_block(
    {
        "outcome": "written",
        "statistics_file": _FILE,
        "story_points_total": 10,
        "issue_cost_total": 0,
        "story_plan_tasks": 1,
        "user_review_issues": 0,
        "success_rate": "n/a",
        "status": "pre-user-review",
    }
)
_REFUSED: Final = (
    "you have uncommitted changes in files this run would put back or commit: "
    "state/branch_statistics/feat_x/statistics.md. Commit them or move them away, then answer."
)
_HANDED_OFF: Final = RowOutcome("handed_off", ())
_COMMITTED: Final = ["chore: statistics", "chore: Plant"]
_TICKED_ALONE: Final = ["chore: ledger-flip", "chore: Plant"]

_WRAPPER: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
repo="$2"
kind="$4"
if grep -qx -- "$kind" "$here/refuse" 2>/dev/null; then
  echo "error: refused"; exit 1
fi
g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
ledger="state/flow_progress/feat_x_progress.md"
file="state/branch_statistics/feat_x/statistics.md"
sed "s/^- \[ \] Ds\./- [x] Ds./" "$repo/$ledger" >"$repo/$ledger.fake"
mv "$repo/$ledger.fake" "$repo/$ledger"
g add -- "$ledger"
if [ "$kind" = statistics ]; then g add -- "$file"; fi
if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi
g commit -q -m "chore: $kind" >/dev/null || { echo "error: commit failed"; exit 1; }
printf 'commit_sha: %s\n' "$(g rev-parse HEAD)"
printf 'subject: chore: %s\n' "$kind"
printf 'files_committed: 1\n'
printf 'plan_flipped: none\n'
printf 'ledger_flipped: %s\n' "$(grep -m 1 "^- \[x\] Ds\." "$repo/$ledger")"
printf 'pushed: yes\n'
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _Typed:
    """The planted run; each `call` builds a new drive, as a process would."""

    def __init__(self, tmp_path: Path) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        config = json.dumps({"defaultBranch": "dev", "stateDir": "state", "scriptsDir": "tools"})
        for path, text in (
            (self.main / "devscene.config.json", config),
            (self.main / "tools/commit-on-branch.sh", _WRAPPER),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        planted = {
            "devscene.config.json": config,
            _LEDGER_REL: _LEDGER,
            _TASK_PROMPT: "abc",
            ".gitignore": "state/.flow_walker_state/\nstate/clarifications/\nstate/scratch/\n",
        }
        commit(self.copy, [self.write(rel, text) for rel, text in planted.items()], "chore: Plant")
        self.record = ClosingFilesRecord(self.copy, "state", "feat_x")
        self.lines: list[str] = []

    def write(self, rel: str, text: str) -> Path:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def refuse(self, kind: str) -> None:
        (self.main / "tools/refuse").write_text(f"{kind}\n", encoding="utf-8")

    def call(self) -> RowOutcome | PendingAgent:
        self.lines = []
        self.terminal = TerminalDrive(self.copy, "state", "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            state_dir="state",
            graph=_GRAPH,
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.terminal.narrate,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": "", "HOME": str(self._tmp_path)},
            plugin_dir=_ROOT / "plugin",
            plugin_dir_added=False,
            command=("false",),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
            terminal=self.terminal,
        )
        try:
            return asyncio.run(run_statistics_row(request))
        except AgentsNeeded:
            [agent] = self.terminal.pending()
            return agent

    def typed_again(self) -> RowOutcome | PendingAgent:
        """The call after the user typed the command again, which clears the terminal record."""
        store = TerminalRecordStore(self.copy, "state", "feat_x")
        with store.lock():
            store.clear()
        return self.call()

    def handed_out(self) -> dict[str, object]:
        path = self.copy / "state/.flow_walker_state/terminal_runs/feat_x.json"
        document = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(document, dict)
        return document

    def answer(self, n: int) -> None:
        self.write(f"{_CLARIFICATIONS}/answer_{n}.md", "Done.\n")

    def question(self, n: int) -> str:
        return (self.copy / _CLARIFICATIONS / f"question_{n}.md").read_text(encoding="utf-8")

    def questions(self) -> int:
        return len(list((self.copy / _CLARIFICATIONS).glob("question_*.md")))

    def subjects(self) -> list[str]:
        return git(self.copy, "log", "--format=%s").splitlines()

    def at_head(self, rel: str) -> str:
        return git(self.copy, "show", f"HEAD:{rel}")

    def ticked(self) -> bool:
        return "- [x] Ds." in self.at_head(_LEDGER_REL)

    def asks(self, n: int, node: str) -> None:
        """One call that must end at question `n`, over the user's file as it stands."""
        before, subjects = (self.copy / _FILE).read_bytes(), self.subjects()
        outcome = self.typed_again()
        assert isinstance(outcome, RowOutcome), (outcome, self.lines)
        assert outcome.kind == "park"
        assert self.terminal.pending() == ()
        assert self.questions() == n
        assert f"Raised by: task_branch_statistics {node} (script-driven planning)\n" in (
            self.question(n)
        )
        assert f"\n{_REFUSED}\n" in self.question(n)
        assert (self.copy / _FILE).read_bytes() == before
        assert self.subjects() == subjects
        assert not self.ticked()

    def stops_before_the_commit(self) -> None:
        """The writer's return is taken, and STOP cuts the row before its commit."""
        assert self.call() == _WRITER
        self.write(_FILE, "abc")
        self.write(_RETURN, _WRITTEN)
        stop = self.write("state/STOP", "")
        assert self.call() == RowOutcome("stop", ())
        stop.unlink()
        assert self.record.read() == {_FILE: _ABC_SHA}
        assert self.subjects() == ["chore: Plant"]


# --- the writer's return ------------------------------------------------------------------------


def test_the_written_file_is_committed_with_ds_ticked(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    assert run.call() == _WRITER
    assert run.lines == [_HEARTBEAT]
    held = run.handed_out()
    assert (held["flow"], held["row_state"], held["checklist"]) == (
        "task_branch_statistics",
        {},
        None,
    )
    run.write(_FILE, "# Statistics\n")
    run.write(_RETURN, _WRITTEN)
    assert run.call() == _HANDED_OFF
    assert _HEARTBEAT not in run.lines
    assert run.subjects() == _COMMITTED
    assert run.at_head(_FILE) == "# Statistics\n"
    assert run.ticked()
    assert (run.questions(), run.record.read()) == (0, {})


def test_a_writer_that_wrote_nothing_is_narrated_and_ds_ticked(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    run.call()
    run.write(_RETURN, return_block({"outcome": "not_written", "cause": "no story index"}))
    assert run.call() == _HANDED_OFF
    assert "D: no branch statistics: no story index" in run.lines
    assert run.subjects() == _TICKED_ALONE
    assert run.ticked()
    assert run.questions() == 0


def test_a_writer_that_fails_three_times_is_narrated_and_ds_ticked(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    failed = "D: the statistics writer failed: the result carries no return block"
    assert run.call() == _WRITER
    for _ in range(2):
        run.write(_FILE, "# Half")
        run.write(_RETURN, "I could not finish.")
        assert run.call() == _WRITER
        assert run.lines.count(failed) == 1
        assert run.record.read() == {}
    run.write(_RETURN, "I could not finish.")
    assert run.call() == _HANDED_OFF
    assert run.lines.count(failed) == 1
    assert run.subjects() == _TICKED_ALONE
    assert run.ticked()
    assert run.questions() == 0
    assert list(run.record.read()) == [_FILE]


def test_a_written_return_without_a_file_is_narrated_and_ds_ticked(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    run.call()
    run.write(_RETURN, _WRITTEN)
    assert run.call() == _HANDED_OFF
    assert (
        "D: the branch statistics were not committed: the writer returned written and wrote no "
        "state/branch_statistics/feat_x/statistics.md"
    ) in run.lines
    assert run.subjects() == _TICKED_ALONE
    assert run.ticked()
    assert run.questions() == 0


def test_a_refused_commit_is_narrated_ds_ticked_and_the_file_stays_the_runs(
    tmp_path: Path,
) -> None:
    run = _Typed(tmp_path)
    run.refuse("statistics")
    run.call()
    run.write(_FILE, "abc")
    run.write(_RETURN, _WRITTEN)
    assert run.call() == _HANDED_OFF
    assert (
        "D: the branch statistics were not committed: "
        "commit-on-branch.sh --artifact statistics exited 1: refused"
    ) in run.lines
    assert run.subjects() == _TICKED_ALONE
    assert run.ticked()
    assert run.questions() == 0
    assert run.record.read() == {_FILE: _ABC_SHA}


# --- the user's changes -------------------------------------------------------------------------


@pytest.mark.parametrize("committed", [True, False], ids=["committed", "moved-away"])
def test_a_users_change_is_asked_about_before_the_writer_goes_out(
    tmp_path: Path, committed: bool
) -> None:
    run = _Typed(tmp_path)
    path = run.write(_FILE, "mine\n")
    run.asks(1, "write")
    assert run.lines == ["PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"]
    assert run.typed_again() == RowOutcome("park", ())
    assert run.questions() == 1
    run.answer(1)
    run.asks(2, "write")
    run.answer(2)
    if committed:
        commit(run.copy, [path], "chore: Mine")
    else:
        path.rename(tmp_path / "moved.md")
    assert run.typed_again() == _WRITER
    assert run.terminal.consumed() == (1, 2)
    run.write(_FILE, "# Statistics\n")
    run.write(_RETURN, _WRITTEN)
    assert run.call() == RowOutcome("handed_off", (1, 2))
    assert run.at_head(_FILE) == "# Statistics\n"
    assert run.questions() == 2


def test_a_check_that_fails_is_asked_about_and_made_again(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    head = run.copy / ".git/HEAD"
    text = head.read_text(encoding="utf-8")
    head.unlink()
    assert run.call() == RowOutcome("park", ())
    assert run.terminal.pending() == ()
    question = run.question(1)
    assert "Raised by: task_branch_statistics write (script-driven planning)\n" in question
    assert "\nyour uncommitted changes could not be checked: " in question
    assert str(tmp_path) not in question
    head.write_text(text, encoding="utf-8")
    run.answer(1)
    assert run.typed_again() == _WRITER


def test_a_users_change_after_the_return_is_asked_about_at_the_commit(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    run.stops_before_the_commit()
    path = run.write(_FILE, "mine\n")
    run.asks(1, "commit")
    run.answer(1)
    run.asks(2, "commit")
    run.answer(2)
    commit(run.copy, [path], "chore: Mine")
    assert run.typed_again() == RowOutcome("handed_off", (1, 2))
    assert run.at_head(_FILE) == "mine\n"
    assert run.ticked()


def test_an_untouched_file_is_committed_after_a_stop_with_no_question(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    run.stops_before_the_commit()
    assert run.typed_again() == _HANDED_OFF
    assert run.subjects() == _COMMITTED
    assert run.at_head(_FILE) == "abc"
    assert run.questions() == 0


def test_an_interrupted_writers_file_raises_no_question_and_it_goes_out_again(
    tmp_path: Path,
) -> None:
    run = _Typed(tmp_path)
    run.write(_FILE, "abc")
    run.record.note(_FILE)
    assert run.call() == _WRITER
    assert run.record.read() == {}
    run.write(_FILE, "# Half a fi")
    assert run.typed_again() == _WRITER
    assert run.questions() == 0


# --- the task prompt ----------------------------------------------------------------------------


def test_an_edited_prompt_hands_no_writer_out_and_notes_the_used_answer(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    path = run.write(_FILE, "mine\n")
    run.asks(1, "write")
    run.answer(1)
    path.unlink()
    run.write(_TASK_PROMPT, "abc, and more")
    with pytest.raises(PromptEdited):
        run.typed_again()
    assert (run.terminal.consumed(), run.terminal.pending()) == ((1,), ())
    assert _HEARTBEAT not in run.lines
    assert not (run.copy / "state/.flow_walker_state/terminal_runs/feat_x.json").exists()


def test_an_owed_return_is_taken_although_the_prompt_was_edited(tmp_path: Path) -> None:
    run = _Typed(tmp_path)
    run.call()
    run.write(_TASK_PROMPT, "abc, and more")
    run.write(_FILE, "# Statistics\n")
    run.write(_RETURN, _WRITTEN)
    assert run.call() == _HANDED_OFF
    assert run.subjects() == _COMMITTED
    assert run.ticked()
