"""The rule this file exists to enforce: with a `TerminalDrive`, `run_review_observations_row` makes
one commit that ticks `R5o` and whose file holds, in order, the entries an earlier call recorded,
the session's notes and the round's block; a newer review file changes none of it. A walk saved at
`commit` with `R5o` open, as a call or as an answered question, is written again: the block is in
the commit once and nothing is asked about it. A change of the user's is asked about at `write`
while it stands. A refused commit is narrated and `R5o` ticked alone, the file back at `HEAD` and
the recorded entries still in the record. Without a round number nothing runs.

The graph is the real one, read only. The run copy, a git repository with the machine's `git`
configuration shut out, and the main checkout are planted under `tmp_path`; the commit wrapper is a
fake that makes real commits under the real wrapper's subjects and refuses each artifact kind a
planted `refuse` file lists. Each call has a new `TerminalDrive` and a new `Observations`, as a new
process would. Every expected value is a literal written from the task plan's rules.

Deliberately not covered:
- Which conditions of a round are derived: `tests/test_round_closing_observations.py`.
- Which changes are the user's: `tests/test_closing_files.py`.
- The same row without a terminal: `tests/test_review_observations_run.py`.
- That the engine runs the row in a typed round.
"""

import asyncio
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Interrupt, load_graph_file

from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.review_observations_run import run_review_observations_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.walking import open_walker
from round_fixtures import commit, git

_GRAPH: Final = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_improvement_observations.graph.json"
)
_FILE: Final = "state/improvement_observations/feat_x.md"
_NOTES: Final = "state/scratch/session_observations/feat_x/user_review_2.md"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_LEDGER: Final = (
    "# Flow progress\n\n- [x] R5s.    Statistics\n- [ ] R5o.    Improvement observations\n"
)
_AT_HEAD: Final = (
    "# Run driver — 2026-11-26T09:00:00Z\n\n"
    "## An older problem\n"
    "- **category:** convention\n"
    "- **evidence:** an older run\n"
    "- **cost this run:** none\n\n"
)
_NOTE: Final = (
    "## The page had to be loaded twice\n"
    "- **category:** silent-failure\n"
    "- **evidence:** the first load stayed empty\n"
    "- **cost this run:** one more load\n\n"
)
_RECORDED: Final = (
    "# Run driver — 2026-11-27T10:00:00Z\n\n"
    "## A call was slow\n"
    "- **category:** tooling-gap\n"
    "- **evidence:** an earlier call\n"
    "- **cost this run:** one minute\n\n"
)
_BLOCK: Final = (
    "# User-review fix round 2\n\n"
    "## A phase or reviewer changed nothing\n"
    "- **category:** optimization\n"
    "- **evidence:** the fix plan's business parity review\n"
    "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n"
)
_ADDED: Final = _RECORDED + _NOTE + _BLOCK
_REWRITE: Final = (
    "D: the closing observations written before the drive stopped were not committed; "
    "writing them again"
)
_REFUSED: Final = (
    "you have uncommitted changes in files this run would put back or commit: "
    "state/improvement_observations/feat_x.md. Commit them or move them away, then answer."
)
_LOGGED: Final = "chore: Log improvement observations for feat_x"
_PLANTED: Final = ["chore: Plant round", "chore: Plant"]
_HANDED_OFF: Final = RowOutcome("handed_off", ())

_WRAPPER: Final = r"""#!/usr/bin/env bash
repo="$2"
kind="$4"
if grep -qx -- "$kind" "$(dirname "$0")/refuse" 2>/dev/null; then
  echo "error: refused"; exit 1
fi
g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
ledger="state/flow_progress/feat_x_progress.md"
case "$kind" in
  observations)
    subject="chore: Log improvement observations for feat_x"
    g add -- state/improvement_observations/feat_x.md ;;
  ledger-flip) subject="chore: Flow progress R5o for feat_x" ;;
  *) echo "error: unexpected artifact $kind"; exit 1 ;;
esac
sed "s/^- \[ \] R5o\./- [x] R5o./" "$repo/$ledger" >"$repo/$ledger.fake"
mv "$repo/$ledger.fake" "$repo/$ledger"
g add -- "$ledger"
if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi
g commit -q -m "$subject" >/dev/null || { echo "error: commit failed"; exit 1; }
printf 'commit_sha: %s\n' "$(g rev-parse HEAD)"
printf 'subject: %s\n' "$subject"
printf 'files_committed: 1\n'
printf 'plan_flipped: none\n'
printf 'ledger_flipped: %s\n' "$(grep -m 1 "^- \[x\] R5o\." "$repo/$ledger")"
printf 'pushed: yes\n'
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _TypedRound:
    """Round 2 up to its observations: an earlier call recorded one entry, the session noted
    another, and the round's files hold one closing condition."""

    def __init__(self, tmp_path: Path) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        self.record = tmp_path / "logs" / "observations.json"
        config = json.dumps({"defaultBranch": "dev", "stateDir": "state", "scriptsDir": "tools"})
        self.wrapper = self.main / "tools/commit-on-branch.sh"
        self.wrapper.parent.mkdir(parents=True)
        self.wrapper.write_text(_WRAPPER, encoding="utf-8")
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "dev")
        commit(self.copy, [self.write("devscene.config.json", config)], "chore: Plant")
        git(self.copy, "checkout", "-q", "-b", "feat_x")
        gate = "state/business_parity_user_review_reviews/feat_x/user_review_2/review_0.md"
        planted = {
            _LEDGER_REL: _LEDGER,
            _FILE: _AT_HEAD,
            "state/user_reviews/feat_x_review_2.md": "# Review\n",
            gate: "verdict: PASS\n",
            ".gitignore": "state/.flow_walker_state/\nstate/clarifications/\nstate/scratch/\n",
        }
        paths = [self.write(rel, text) for rel, text in planted.items()]
        commit(self.copy, paths, "chore: Plant round")
        self.write(_NOTES, _NOTE)
        self.lines: list[str] = []
        earlier = self._observations()
        earlier.start()
        earlier.add("tooling-gap", "A call was slow", "an earlier call", "one minute")
        earlier.suspend()

    def write(self, rel: str, text: str) -> Path:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _observations(self) -> Observations:
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.copy,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=self.wrapper,
                record=self.record,
                home=str(self._tmp_path / "home"),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
                closing_label="",
                users_checkout=True,
            )
        )
        return observations

    def call(self, *, round_number: int | None = 2) -> RowOutcome:
        self.lines = []
        observations = self._observations()
        observations.resume()
        terminal = TerminalDrive(self.copy, "state", "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            state_dir="state",
            graph=_GRAPH,
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=observations,
            narrate=terminal.narrate,
            environ={
                **os.environ,
                "HARNESS_JOB_DEADLINE_EPOCH": "",
                "HOME": str(self._tmp_path / "home"),
            },
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
            terminal=terminal,
        )
        outcome = asyncio.run(
            run_review_observations_row(
                request, worked_in_this_drive=False, round_number=round_number
            )
        )
        observations.suspend()
        return outcome

    def is_killed_at_the_commit(self, *, asked: bool) -> None:
        """What a call leaves that wrote the file and never committed it. With `asked` it ended at
        a question, which is answered."""
        observations = self._observations()
        observations.resume()
        observations.add(
            "silent-failure",
            "The page had to be loaded twice",
            "the first load stayed empty",
            "one more load",
        )
        observations.suspend()
        (self.copy / _NOTES).unlink()
        self.write(_FILE, _AT_HEAD + _ADDED)
        walker = open_walker(self.copy, "feat_x", _GRAPH)
        walker.start("write")
        saved = walker.next("written", "write")
        assert isinstance(saved, Call)
        if asked:
            saved = walker.next("error", "commit")
            assert isinstance(saved, Interrupt)
            self.write(
                f"{_CLARIFICATIONS}/question_1.md",
                "# A call failed at commit (commit_observations)\n\n"
                "Raised by: user_review_improvement_observations commit (script-driven planning)\n",
            )
            self.answer(1)
        assert saved.node == "commit"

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
        return "- [x] R5o." in self.at_head(_LEDGER_REL)


# --- the step's one commit ----------------------------------------------------------------------


@pytest.mark.parametrize("newer_review", [False, True], ids=["alone", "newer-review"])
def test_one_commit_holds_the_recorded_entries_the_notes_and_the_block(
    tmp_path: Path, newer_review: bool
) -> None:
    run = _TypedRound(tmp_path)
    if newer_review:
        run.write("state/user_reviews/feat_x_review_3.md", "# Another review\n")
    assert run.call() == _HANDED_OFF
    assert run.subjects() == [_LOGGED, *_PLANTED]
    assert run.at_head(_FILE) == _AT_HEAD + _ADDED
    assert run.ticked()
    assert not (run.copy / _NOTES).exists()
    assert run.questions() == 0
    assert _REWRITE not in run.lines


def test_a_refused_commit_ticks_alone_and_keeps_the_recorded_entries(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    (run.main / "tools/refuse").write_text("observations\n", encoding="utf-8")
    assert run.call() == _HANDED_OFF
    assert (
        "D: the improvement observations were not committed: "
        "commit-on-branch.sh --artifact observations exited 1: refused"
    ) in run.lines
    assert run.subjects() == ["chore: Flow progress R5o for feat_x", *_PLANTED]
    assert run.ticked()
    assert (run.copy / _FILE).read_text(encoding="utf-8") == _AT_HEAD
    assert json.loads(run.record.read_text(encoding="utf-8"))["text"] == _RECORDED + _NOTE
    assert run.questions() == 0


# --- a walk saved at the commit -----------------------------------------------------------------


@pytest.mark.parametrize("asked", [False, True], ids=["call", "answered"])
def test_a_walk_saved_at_the_commit_is_written_again_with_no_question(
    tmp_path: Path, asked: bool
) -> None:
    run = _TypedRound(tmp_path)
    run.is_killed_at_the_commit(asked=asked)
    assert run.call() == RowOutcome("handed_off", (1,) if asked else ())
    assert _REWRITE in run.lines
    assert run.questions() == (1 if asked else 0)
    assert run.subjects() == [_LOGGED, *_PLANTED]
    assert run.at_head(_FILE) == _AT_HEAD + _ADDED
    assert run.ticked()


# --- the user's change --------------------------------------------------------------------------


def test_the_users_change_is_asked_about_until_it_is_committed(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    users = _AT_HEAD + "## Mine\n\n"
    path = run.write(_FILE, users)
    for n, consumed in ((1, ()), (2, (1,))):
        assert run.call() == RowOutcome("park", consumed)
        assert run.questions() == n
        question = run.question(n)
        assert (
            "Raised by: user_review_improvement_observations write (script-driven planning)\n"
        ) in question
        assert f"\n{_REFUSED}\n" in question
        assert path.read_text(encoding="utf-8") == users
        assert run.subjects() == _PLANTED
        run.answer(n)
    commit(run.copy, [path], "chore: Mine")
    assert run.call() == RowOutcome("handed_off", (1, 2))
    assert run.questions() == 2
    assert run.subjects() == [_LOGGED, "chore: Mine", *_PLANTED]
    assert run.at_head(_FILE) == users + _ADDED
    assert run.ticked()


# --- the round ----------------------------------------------------------------------------------


def test_without_its_number_a_typed_round_runs_nothing(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    with pytest.raises(ValueError) as raised:
        run.call(round_number=None)
    assert str(raised.value) == (
        "the observations row of a round in a terminal needs the round's number"
    )
    assert (run.subjects(), run.lines) == (_PLANTED, [])
