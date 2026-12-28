"""The rule this file exists to enforce: with a `TerminalDrive`, `run_review_statistics_row` hands
the round's statistics writer out with the headless round's prompt and takes its return in a call
with a new drive, to one commit that ticks `R5s`; a writer that leaves the file as `HEAD` holds it
is narrated and `R5s` ticked alone. A walk saved at `commit` with `R5s` open sends the writer out
again: with no question over a file the run left, a headless drive's included, and only after one
over the user's edit, which leaves the walk where it was until the user has committed the edit. No
writer goes out over a review file edited since it was screened, while a return that is owed is
taken; a newer review file stops nothing. Without a round number nothing runs.

The graph and the plugin are the real ones, read only. The run copy, a git repository with the
machine's `git` configuration shut out, and the main checkout are planted under `tmp_path`; the
commit wrapper is a fake that makes real commits under the real wrapper's subjects. The test itself
is the writer. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- What a round's row shares with a typed task run's: `tests/test_terminal_statistics_row.py`.
- Which changes are the user's: `tests/test_closing_files.py`.
- The same row without a terminal: `tests/test_review_statistics_run.py`.
- That the engine runs the row in a typed round.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, load_graph_file

from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_statistics_run import run_review_statistics_row
from devscene_flow_host.host.screened_prompt import PromptEdited
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import AgentsNeeded, PendingAgent, TerminalDrive
from devscene_flow_host.host.terminal_record import TerminalRecordStore
from devscene_flow_host.host.walking import open_walker
from round_fixtures import commit, git
from session_events import return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = load_graph_file(
    _ROOT / "cli/templates/scripts/flows/user_review_branch_statistics.graph.json"
)
_FILE: Final = "state/branch_statistics/feat_x/statistics.md"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_REVIEW: Final = "state/user_reviews/feat_x_review.md"
_NEWER_REVIEW: Final = "state/user_reviews/feat_x_review_2.md"
_RETURN: Final = "state/scratch/flow-walker-feat_x/write.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_LEDGER: Final = (
    "# Flow progress\n\n- [x] R5d.    Docs\n- [ ] R5s.    Statistics\n"
    f"  - screened: {_REVIEW} sha256={_ABC_SHA}\n"
)
_TASK_STATISTICS: Final = "# Statistics\n"
_ROUND_STATISTICS: Final = "# Statistics\n\nRound 1\n"
_WRITER: Final = PendingAgent(
    "write",
    "statistics-plan-writer",
    "Update branch statistics. Branch: feat_x. Story index: "
    "state/story_plans/feat_x_story_plan.md. User reviews: all "
    "state/user_reviews/feat_x_review*.md. Output: "
    "state/branch_statistics/feat_x/statistics.md.",
)
_WRITTEN: Final = return_block(
    {
        "outcome": "written",
        "statistics_file": _FILE,
        "story_points_total": 10,
        "issue_cost_total": 2,
        "story_plan_tasks": 1,
        "user_review_issues": 1,
        "success_rate": "80%",
        "status": "post-user-review",
    }
)
_HEARTBEAT: Final = "[D · statistics · iter 0] → statistics-plan-writer"
_REWRITE: Final = (
    "D: the branch statistics written before the drive stopped were not committed; "
    "writing them again"
)
_REFUSED: Final = (
    "you have uncommitted changes in files this run would put back or commit: "
    "state/branch_statistics/feat_x/statistics.md. Commit them or move them away, then answer."
)
_HANDED_OFF: Final = RowOutcome("handed_off", ())
_COMMITTED: Final = ["chore: Update branch statistics for feat_x", "chore: Plant"]

_WRAPPER: Final = r"""#!/usr/bin/env bash
repo="$2"
kind="$4"
g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
ledger="state/flow_progress/feat_x_progress.md"
case "$kind" in
  statistics-update)
    subject="chore: Update branch statistics for feat_x"
    g add -- state/branch_statistics/feat_x/statistics.md ;;
  ledger-flip) subject="chore: Flow progress R5s for feat_x" ;;
  *) echo "error: unexpected artifact $kind"; exit 1 ;;
esac
sed "s/^- \[ \] R5s\./- [x] R5s./" "$repo/$ledger" >"$repo/$ledger.fake"
mv "$repo/$ledger.fake" "$repo/$ledger"
g add -- "$ledger"
if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi
g commit -q -m "$subject" >/dev/null || { echo "error: commit failed"; exit 1; }
printf 'commit_sha: %s\n' "$(g rev-parse HEAD)"
printf 'subject: %s\n' "$subject"
printf 'files_committed: 1\n'
printf 'plan_flipped: none\n'
printf 'ledger_flipped: %s\n' "$(grep -m 1 "^- \[x\] R5s\." "$repo/$ledger")"
printf 'pushed: yes\n'
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _TypedRound:
    """Round 1 with its review screened and the task run's statistics committed; each `call` builds
    a new drive, as a process would."""

    def __init__(self, tmp_path: Path) -> None:
        self._tmp_path = tmp_path
        self._main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        config = json.dumps({"defaultBranch": "dev", "stateDir": "state", "scriptsDir": "tools"})
        for path, text in (
            (self._main / "devscene.config.json", config),
            (self._main / "tools/commit-on-branch.sh", _WRAPPER),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        planted = {
            "devscene.config.json": config,
            _LEDGER_REL: _LEDGER,
            _REVIEW: "abc",
            _FILE: _TASK_STATISTICS,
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

    def call(self, *, round_number: int | None = 1) -> RowOutcome | PendingAgent:
        self.lines = []
        self.terminal = TerminalDrive(self.copy, "state", "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self._main,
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
        row = run_review_statistics_row(
            request, worked_in_this_drive=False, round_number=round_number
        )
        try:
            return asyncio.run(row)
        except AgentsNeeded:
            [agent] = self.terminal.pending()
            return agent

    def typed_again(self) -> RowOutcome | PendingAgent:
        """The call after the user typed the command again, which clears the terminal record."""
        store = TerminalRecordStore(self.copy, "state", "feat_x")
        with store.lock():
            store.clear()
        return self.call()

    def writes(self, text: str) -> None:
        self.write(_FILE, text)
        self.write(_RETURN, _WRITTEN)

    def stops_before_the_commit(self) -> None:
        """The writer's return is taken, and STOP leaves the walk at `commit`."""
        assert self.call() == _WRITER
        self.writes("abc")
        stop = self.write("state/STOP", "")
        assert self.call() == RowOutcome("stop", ())
        stop.unlink()
        assert self.record.read() == {_FILE: _ABC_SHA}
        assert self.saved_node() == "commit"

    def saved_node(self) -> str:
        saved = open_walker(self.copy, "feat_x", _GRAPH).current()
        assert isinstance(saved, Call)
        return saved.node

    def question(self, n: int) -> str:
        return (self.copy / _CLARIFICATIONS / f"question_{n}.md").read_text(encoding="utf-8")

    def questions(self) -> int:
        return len(list((self.copy / _CLARIFICATIONS).glob("question_*.md")))

    def subjects(self) -> list[str]:
        return git(self.copy, "log", "--format=%s").splitlines()

    def at_head(self, rel: str) -> str:
        return git(self.copy, "show", f"HEAD:{rel}")

    def ticked(self) -> bool:
        return "- [x] R5s." in self.at_head(_LEDGER_REL)


# --- the writer's return ------------------------------------------------------------------------


def test_the_updated_file_is_one_commit_with_r5s_ticked(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    assert run.call() == _WRITER
    assert run.lines == [_HEARTBEAT]
    run.writes(_ROUND_STATISTICS)
    assert run.call() == _HANDED_OFF
    assert run.subjects() == _COMMITTED
    assert run.at_head(_FILE) == _ROUND_STATISTICS
    assert run.ticked()
    assert run.questions() == 0


def test_a_file_left_as_head_holds_it_is_narrated_and_r5s_ticked_alone(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    assert run.call() == _WRITER
    run.write(_RETURN, _WRITTEN)
    assert run.call() == _HANDED_OFF
    assert (
        "D: the branch statistics were not committed: the writer returned written and left "
        "state/branch_statistics/feat_x/statistics.md as HEAD holds it"
    ) in run.lines
    assert run.subjects() == ["chore: Flow progress R5s for feat_x", "chore: Plant"]
    assert run.ticked()
    assert run.questions() == 0


# --- a walk saved at the commit -----------------------------------------------------------------


@pytest.mark.parametrize("headless", [False, True], ids=["typed", "headless"])
def test_the_runs_own_file_is_written_again_with_no_question(
    tmp_path: Path, headless: bool
) -> None:
    run = _TypedRound(tmp_path)
    if headless:
        # A headless drive notes no digest: only its saved walk shows whose the file is.
        walker = open_walker(run.copy, "feat_x", _GRAPH)
        walker.start("write")
        walker.next("written", "write")
        run.write(_FILE, "abc")
    else:
        run.stops_before_the_commit()
    assert run.typed_again() == _WRITER
    assert run.lines == [_REWRITE, _HEARTBEAT]
    assert run.questions() == 0
    run.writes(_ROUND_STATISTICS)
    assert run.call() == _HANDED_OFF
    assert run.subjects() == _COMMITTED
    assert run.at_head(_FILE) == _ROUND_STATISTICS


def test_the_users_edit_is_asked_about_before_the_file_is_written_again(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    run.stops_before_the_commit()
    path = run.write(_FILE, "mine\n")
    assert run.typed_again() == RowOutcome("park", ())
    question = run.question(1)
    assert "Raised by: user_review_branch_statistics write (script-driven planning)\n" in question
    assert f"\n{_REFUSED}\n" in question
    # The question still stands: nothing runs, and the walk is kept.
    assert run.typed_again() == RowOutcome("park", ())
    assert _REWRITE not in run.lines
    assert (run.questions(), run.saved_node()) == (1, "commit")

    run.write(f"{_CLARIFICATIONS}/answer_1.md", "Done.\n")
    assert run.typed_again() == RowOutcome("park", (1,))
    assert (run.questions(), run.saved_node()) == (2, "commit")
    assert path.read_text(encoding="utf-8") == "mine\n"
    assert run.subjects() == ["chore: Plant"]

    run.write(f"{_CLARIFICATIONS}/answer_2.md", "Done.\n")
    commit(run.copy, [path], "chore: Mine")
    assert run.typed_again() == _WRITER
    assert run.lines == [_REWRITE, _HEARTBEAT]
    assert run.terminal.consumed() == (1, 2)
    assert run.questions() == 2


# --- the round's input files --------------------------------------------------------------------


def test_no_writer_goes_out_over_an_edited_review(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    run.write(_REVIEW, "abc, and more")
    with pytest.raises(PromptEdited) as raised:
        run.call()
    assert str(raised.value) == (
        "the review file state/user_reviews/feat_x_review.md was not screened as it is now"
    )
    assert (run.terminal.pending(), run.lines) == ((), [])


def test_an_owed_return_is_taken_although_the_review_was_edited(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    assert run.call() == _WRITER
    run.write(_REVIEW, "abc, and more")
    run.writes(_ROUND_STATISTICS)
    assert run.call() == _HANDED_OFF
    assert run.subjects() == _COMMITTED


def test_a_newer_review_file_stops_nothing(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    run.write(_NEWER_REVIEW, "# Another review\n")
    assert run.call() == _WRITER
    run.writes(_ROUND_STATISTICS)
    assert run.call() == _HANDED_OFF
    assert run.ticked()


def test_without_its_number_a_typed_round_runs_nothing(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    with pytest.raises(ValueError) as raised:
        run.call(round_number=None)
    assert str(raised.value) == (
        "the statistics row of a round in a terminal needs the round's number"
    )
    assert (run.subjects(), run.lines) == (["chore: Plant"], [])
