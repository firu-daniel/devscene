"""The rule this file exists to enforce: `host/review_digest_run.py` → `run_review_digest_row` runs
a user-review round's digest row over the real graph in one call, with no active round. A drive with
a question writes the digest, makes one `clarification-digest --flip R5c` commit and hands off; one
with no question ticks `R5c` alone; a refused commit goes to the tick; a refused tick parks at
`tick`, raised by `user_review_clarification_digest tick`, and its answer re-runs the tick alone. A
saved `Call` at `commit` or `tick` with `R5c` open in `HEAD` restarts at `write`, narrating
`REWRITE_LINE` and holding each block once, whether or not the uncommitted digest is still on disk;
with `R5c` resolved in `HEAD` nothing is written. A question a session left at `commit`, once
answered, restarts at `write` too while the digest on disk is as `HEAD` has it, and goes on at
`commit` with an uncommitted digest. STOP before `write` names the user-review engine's command,
and `write` is exempt from the deadline only in a drive no row ran in before it.
And `unfinished_digest_paths` names the digest only while `HEAD`'s ledger has `R5o` resolved and
`R5c` open.

The graph is the real `cli/templates/scripts/flows/user_review_clarification_digest.graph.json`,
read only. The worktree, a git repository whose `HEAD` holds the planted ledger, and the main
checkout are planted under `tmp_path`. The commit wrapper is `drive_scripts.return_block` behind a
refusal of each artifact kind a planted `refuse` file lists, and, behind a planted `nothing` file,
an exit `3` nothing-to-commit that logs its own calls. Every expected value is a literal written
from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- The phase-table row and the row's resolved check: `tests/test_phases.py` and
  `tests/test_engine_run.py`.
- Whole drives and their interruptions: `tests/test_user_review_digest_drive.py` and
  `tests/test_user_review_digest_interruptions.py`.
- The digest's text, its commit, its put-back and the tick themselves:
  `tests/test_clarification_digest.py` and `tests/test_clarification_digest_step.py`.
"""

import asyncio
import json
import os
import shlex
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Interrupt, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_digest_run import (
    run_review_digest_row,
    unfinished_digest_paths,
)
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.walking import open_walker
from drive_scripts import drive_record, return_block
from round_fixtures import commit, git

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_clarification_digest.graph.json"
)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_DIGEST: Final = "harness-runs/clarification_digests/feat_x.md"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_OPEN_LEDGER: Final = "# Flow progress\n\n- [x] R5o. Observations\n- [ ] R5c. Digest\n"
_TICKED_LEDGER: Final = "# Flow progress\n\n- [x] R5o. Observations\n- [x] R5c. Digest\n"
_OBSERVATIONS_OPEN_LEDGER: Final = "# Flow progress\n\n- [ ] R5o. Observations\n- [ ] R5c. Digest\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_COMMIT: Final = "commit-on-branch.sh --artifact clarification-digest --flip R5c --push"
_TICK: Final = "commit-on-branch.sh --artifact ledger-flip --entry R5c --push"
_REWRITE: Final = (
    "D: the drive stopped before the clarification digest was committed; running the step again"
)
_STOP_LINE: Final = (
    "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
    "/devscene:branch-start-user-review-fix-autonomous to continue."
)
_FIRST_BLOCK: Final = "## question_1\n\nWritten by the stopped drive.\n"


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
    def __init__(self, tmp_path: Path, *, ledger: str = _OPEN_LEDGER) -> None:
        """`ledger` is what `HEAD` and the worktree hold."""
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.worktree = tmp_path / "copy"
        self.home = tmp_path / "home"
        self.record = tmp_path / "record"
        self.record.mkdir()
        config = json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "tools"})
        _write(self.main / "devscene.config.json", config)
        planted = _write(self.worktree / "devscene.config.json", config)
        git(self.worktree, "init", "-q", "-b", "main")
        commit(self.worktree, [planted], "chore: Plant")
        git(self.worktree, "checkout", "-q", "-b", _BRANCH)
        ledger_file = _write(self.worktree / _LEDGER_REL, ledger)
        commit(self.worktree, [ledger_file], "chore: Plant ledger")
        self._nothing_log = self.record / "nothing.log"
        nothing_log = shlex.quote(str(self._nothing_log))
        wrapper = _write(
            self.main / "tools" / "commit-on-branch.sh",
            "#!/usr/bin/env bash\n"
            'if [ -f "$(dirname "$0")/nothing" ]; then\n'
            f"  printf '%s\\n' \"commit-on-branch.sh ${{*:3}}\" >>{nothing_log}\n"
            '  echo "error: nothing to commit"; exit 3\n'
            "fi\n"
            'if grep -qx -- "$4" "$(dirname "$0")/refuse" 2>/dev/null; then\n'
            '  echo "error: refused"; exit 1\n'
            "fi\n" + return_block(_LEDGER_REL, self.record),
        )
        wrapper.chmod(0o755)
        self.lines: list[str] = []

    def ask(self, index: int, question: str, answer: str) -> None:
        _write(self.worktree / _CLARIFICATIONS / f"question_{index}.md", question)
        _write(self.worktree / _CLARIFICATIONS / f"answer_{index}.md", answer)

    def refuse(self, *kinds: str) -> None:
        _write(self.main / "tools" / "refuse", "".join(f"{kind}\n" for kind in kinds))

    def answer_nothing_to_commit(self) -> None:
        _write(self.main / "tools" / "nothing", "")

    def drive(self, *, worked: bool = False, deadline: str = "") -> RowOutcome:
        self.lines = []
        request = RowRequest(
            branch=_BRANCH,
            worktree=self.worktree,
            main_repo=self.main,
            state_dir=_STATE,
            graph=load_graph_file(_GRAPH),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
            narrate=self.lines.append,
            environ={
                **os.environ,
                "HARNESS_JOB_DEADLINE_EPOCH": deadline,
                "HOME": str(self.home),
            },
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
        )
        return asyncio.run(run_review_digest_row(request, worked_in_this_drive=worked))

    def save_call(self, outcome: str) -> str:
        """Saves the walk at the call `outcome` leads `write` to, and returns its node."""
        walker = open_walker(self.worktree, _BRANCH, load_graph_file(_GRAPH))
        walker.start("write")
        saved = walker.next(outcome, "write")
        assert isinstance(saved, Call)
        return saved.node

    def save_answered_commit(self, index: int) -> None:
        """Saves the walk at a question of `commit`, `question_<index>`, which is answered."""
        assert self.save_call("written") == "commit"
        walker = open_walker(self.worktree, _BRANCH, load_graph_file(_GRAPH))
        assert isinstance(walker.next("error", "commit"), Interrupt)
        self.ask(
            index,
            "# A call failed at commit (commit_clarification_digest)\n\n"
            "Raised by: user_review_clarification_digest commit (script-driven planning)\n",
            "Done.\n",
        )

    def commits(self) -> list[str]:
        return drive_record(self.record)

    def nothing_calls(self) -> list[str]:
        if not self._nothing_log.exists():
            return []
        return self._nothing_log.read_text(encoding="utf-8").splitlines()

    def ledger(self) -> str:
        return (self.worktree / _LEDGER_REL).read_text(encoding="utf-8")

    def digest(self) -> str | None:
        path = self.worktree / _DIGEST
        return path.read_text(encoding="utf-8") if path.exists() else None

    def questions(self) -> list[str]:
        return sorted(p.name for p in (self.worktree / _CLARIFICATIONS).glob("question_*.md"))


# --- one drive ----------------------------------------------------------------------------------


def test_a_drive_writes_commits_once_and_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask(1, f"Read {row.home}/notes.md?\n", "The first.\n")
    assert row.drive() == RowOutcome("handed_off", ())
    digest = row.digest()
    assert digest is not None
    assert digest.count("## question_1\n") == 1
    assert "\nRead ~/notes.md?\n" in digest
    assert "\nThe first.\n" in digest
    assert row.commits() == [_COMMIT]
    assert row.ledger() == _TICKED_LEDGER
    assert _REWRITE not in row.lines


def test_no_question_only_ticks(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.digest() is None
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == []


def test_a_refused_commit_goes_to_the_tick_and_hands_off(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask(1, "Which one?\n", "The first.\n")
    row.refuse("clarification-digest")
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert row.questions() == ["question_1.md"]


def test_a_refused_commit_leaves_a_committed_digest_as_head_holds_it(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    commit(row.worktree, [_write(row.worktree / _DIGEST, _FIRST_BLOCK)], "chore: Plant digest")
    row.ask(1, "Which one?\n", "The first.\n")
    row.ask(2, "And then?\n", "The second.\n")
    row.refuse("clarification-digest")
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.commits() == [_TICK]
    assert row.digest() == _FIRST_BLOCK


def test_a_refused_tick_parks_at_tick_and_its_answer_re_runs_the_tick_alone(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    row.refuse("ledger-flip")
    assert row.drive() == RowOutcome("park", ())
    assert row.commits() == []
    assert row.questions() == ["question_1.md"]
    question = (row.worktree / _CLARIFICATIONS / "question_1.md").read_text(encoding="utf-8")
    assert question.startswith(
        "# A call failed at tick (tick_clarification_digest)\n\n"
        "Raised by: user_review_clarification_digest tick (script-driven planning)\n"
    )

    _write(row.worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    row.refuse()
    assert row.drive() == RowOutcome("handed_off", (1,))
    assert row.commits() == [_TICK]
    assert row.ledger() == _TICKED_LEDGER
    assert _REWRITE not in row.lines
    # The park's own question is on disk, so a drive that ran `write` again would digest it.
    assert row.digest() is None


def test_stop_before_write_names_the_user_review_command(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask(1, "Which one?\n", "The first.\n")
    _write(row.worktree / _STATE / "STOP", "")
    assert row.drive().kind == "stop"
    assert _STOP_LINE in row.lines
    assert row.digest() is None
    assert row.commits() == []
    assert row.ledger() == _OPEN_LEDGER


def test_a_past_deadline_stops_write_only_in_a_drive_that_has_worked(tmp_path: Path) -> None:
    row = _Row(tmp_path)
    row.ask(1, "Which one?\n", "The first.\n")
    assert row.drive(worked=True, deadline="1").kind == "budget"
    assert row.digest() is None
    assert row.commits() == []
    assert row.drive(deadline="1") == RowOutcome("handed_off", ())
    assert row.commits() == [_COMMIT]


# --- the re-entry rule --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("outcome", "node"), [("written", "commit"), ("nothing", "tick")], ids=["commit", "tick"]
)
@pytest.mark.parametrize("on_disk", [True, False], ids=["digest_on_disk", "digest_removed"])
def test_a_saved_call_with_r5c_open_in_head_runs_the_step_again(
    tmp_path: Path, outcome: str, node: str, on_disk: bool
) -> None:
    row = _Row(tmp_path)
    row.ask(1, "Which one?\n", "The first.\n")
    row.ask(2, "Asked since?\n", "The second.\n")
    if on_disk:
        _write(row.worktree / _DIGEST, _FIRST_BLOCK)
    assert row.save_call(outcome) == node
    assert row.drive() == RowOutcome("handed_off", ())
    assert row.lines[0] == _REWRITE
    assert row.lines.count(_REWRITE) == 1
    assert row.commits() == [_COMMIT]
    digest = row.digest()
    assert digest is not None
    assert digest.startswith(_FIRST_BLOCK) is on_disk
    assert digest.count("## question_1\n") == 1
    assert digest.count("## question_2\n") == 1
    assert row.ledger() == _TICKED_LEDGER


def test_a_saved_commit_with_r5c_resolved_in_head_writes_nothing(tmp_path: Path) -> None:
    row = _Row(tmp_path, ledger=_TICKED_LEDGER)
    row.ask(1, "Which one?\n", "The first.\n")
    assert row.save_call("written") == "commit"
    row.answer_nothing_to_commit()
    assert row.drive() == RowOutcome("handed_off", ())
    assert _REWRITE not in row.lines
    assert row.nothing_calls() == [_COMMIT]
    assert row.commits() == []
    assert row.digest() is None


@pytest.mark.parametrize("held", [False, True], ids=["both_absent", "head_holds_it"])
def test_an_answered_commit_with_the_digest_as_head_has_it_runs_the_step_again(
    tmp_path: Path, held: bool
) -> None:
    row = _Row(tmp_path)
    if held:
        commit(row.worktree, [_write(row.worktree / _DIGEST, _FIRST_BLOCK)], "chore: Plant digest")
    row.ask(2, "Which one?\n", "The first.\n")
    row.save_answered_commit(3)
    assert row.drive() == RowOutcome("handed_off", (3,))
    assert row.lines.count(_REWRITE) == 1
    assert row.commits() == [_COMMIT]
    digest = row.digest()
    assert digest is not None
    assert digest.startswith(_FIRST_BLOCK) is held
    assert digest.count("## question_2\n") == 1
    assert row.ledger() == _TICKED_LEDGER


def test_an_answered_commit_with_an_uncommitted_digest_goes_on_at_the_commit(
    tmp_path: Path,
) -> None:
    row = _Row(tmp_path)
    _write(row.worktree / _DIGEST, _FIRST_BLOCK)
    row.ask(2, "Which one?\n", "The first.\n")
    row.save_answered_commit(3)
    assert row.drive() == RowOutcome("handed_off", (3,))
    assert _REWRITE not in row.lines
    assert row.commits() == [_COMMIT]
    assert row.digest() == _FIRST_BLOCK
    assert row.ledger() == _TICKED_LEDGER


# --- the paths a stopped drive leaves ------------------------------------------------------------


@pytest.mark.parametrize(
    ("ledger", "expected"),
    [
        (_OBSERVATIONS_OPEN_LEDGER, ()),
        (_OPEN_LEDGER, ("harness-runs/clarification_digests/feat_x.md",)),
        (_TICKED_LEDGER, ()),
    ],
    ids=["r5o_open", "r5o_resolved_r5c_open", "both_resolved"],
)
def test_the_unfinished_paths_follow_heads_ledger(
    tmp_path: Path, ledger: str, expected: tuple[str, ...]
) -> None:
    _write(tmp_path / _LEDGER_REL, ledger)
    git(tmp_path, "init", "-q", "-b", _BRANCH)
    commit(tmp_path, [tmp_path / _LEDGER_REL], "plant")
    assert unfinished_digest_paths(tmp_path, _STATE, _BRANCH) == expected


def test_no_committed_ledger_leaves_no_unfinished_path(tmp_path: Path) -> None:
    _write(tmp_path / "README.md", "x\n")
    git(tmp_path, "init", "-q", "-b", _BRANCH)
    commit(tmp_path, [tmp_path / "README.md"], "plant")
    _write(tmp_path / _LEDGER_REL, _OPEN_LEDGER)
    assert unfinished_digest_paths(tmp_path, _STATE, _BRANCH) == ()
