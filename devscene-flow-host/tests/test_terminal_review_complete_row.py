"""The rule this file exists to enforce: with a `TerminalDrive`, `run_review_complete_row` makes one
commit that ticks `R5` and whose summary holds the earlier sections unchanged and the round's own. A
failed check asks, naming the open entry and `R5`, writes nothing, and passes on the answer once the
correction is committed. A change of the user's in the summary is asked about at `write` and at
`commit`, again while it stands, and is never written over or committed; once it is committed or put
back, the round's section is in the step's commit once. An uncommitted section of the round that no
digest was noted for is committed with no question. Without a round number nothing runs.

The graph is the real one, read only. The run copy, a git repository with the machine's `git`
configuration shut out, and the main checkout are planted under `tmp_path`; the commit wrapper is a
fake that makes real commits under the real wrapper's subject, and `run-summary.sh` a fake that adds
round 2's section where the file lacks it. Each call has a new `TerminalDrive`, as a new process
would. A change between the write and the commit is made as the guard's `write` returns. Every
expected value is a literal written from the task plan's rules.

Deliberately not covered:
- A failed write and a refused commit: `tests/test_run_complete_step.py`.
- Which changes are the user's: `tests/test_closing_files.py`.
- The same row without a terminal: `tests/test_review_complete_run.py`.
- That the engine runs the row in a typed round.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, NodeResult, load_graph_file

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_complete_run import run_review_complete_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_closing import GuardedClosingFunctions
from devscene_flow_host.host.terminal_drive import TerminalDrive
from round_fixtures import commit, git

_GRAPH: Final = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli/templates/scripts/flows/user_review_run_complete.graph.json"
)
_FILE: Final = "state/run_summaries/feat_x.md"
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
_LEDGER: Final = """# Flow progress — feat_x   (engine: user_review, round 2)

## Run mode
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Fixing
- [{r5s}] R5s. Post-user-review statistics resolved
- [x] R5c. Clarification digest resolved
- [ ] R5. Round complete
"""
_OPEN_LEDGER: Final = _LEDGER.format(r5s="x")
_R5S_OPEN_LEDGER: Final = _LEDGER.format(r5s=" ")
_EARLIER: Final = (
    "# Run summary — feat_x\n\n## Task run\n- rows: 3\n\n## User-review round 1\n- rows: 1\n"
)
_SECTION: Final = "\n## User-review round 2\n- rows: 2\n"
_MINE: Final = _EARLIER + "\nMine.\n"
_RERUN: Final = (
    "D: the drive stopped before the round's section was committed; running the step again"
)
_REFUSED: Final = (
    "you have uncommitted changes in files this run would put back or commit: "
    "state/run_summaries/feat_x.md. Commit them or move them away, then answer."
)
_ADDED: Final = "chore: Add run summary for feat_x"
_PLANTED: Final = ["chore: Plant round", "chore: Plant"]

_WRAPPER: Final = r"""#!/usr/bin/env bash
repo="$2"
kind="$4"
g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
ledger="state/flow_progress/feat_x_progress.md"
if [ "$kind" != run-summary ]; then
  echo "error: unexpected artifact $kind"; exit 1
fi
subject="chore: Add run summary for feat_x"
sed "s/^- \[ \] R5\./- [x] R5./" "$repo/$ledger" >"$repo/$ledger.fake"
mv "$repo/$ledger.fake" "$repo/$ledger"
g add -- "$ledger" state/run_summaries/feat_x.md
g commit -q -m "$subject" >/dev/null || { echo "error: commit failed"; exit 1; }
printf 'commit_sha: %s\n' "$(g rev-parse HEAD)"
printf 'subject: %s\n' "$subject"
printf 'files_committed: 2\n'
printf 'plan_flipped: none\n'
printf 'ledger_flipped: %s\n' "$(grep -m 1 "^- \[x\] R5\." "$repo/$ledger")"
printf 'pushed: yes\n'
"""

_SUMMARY_SCRIPT: Final = r"""#!/usr/bin/env bash
if [ "$*" != "write-round feat_x" ]; then
  echo "run-summary: unexpected arguments $*" >&2; exit 2
fi
file="state/run_summaries/feat_x.md"
if grep -qx '## User-review round 2' "$file"; then
  printf 'unchanged: %s\n' "$file"
else
  printf '\n## User-review round 2\n- rows: 2\n' >>"$file"
  printf 'written: %s\n' "$file"
fi
printf '## User-review round 2\n- rows: 2\n'
"""


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


class _TypedRound:
    """Round 2 up to its completion: `HEAD`'s summary holds the task run and round 1."""

    def __init__(self, tmp_path: Path, *, ledger: str = _OPEN_LEDGER) -> None:
        self._tmp_path = tmp_path
        self.main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        config = json.dumps(
            {
                "defaultBranch": "dev",
                "stateDir": "state",
                "scriptsDir": "tools",
                "phases": {"parity": False, "qa": False, "docs": False},
            }
        )
        tools = self.main / "tools"
        tools.mkdir(parents=True)
        (tools / "commit-on-branch.sh").write_text(_WRAPPER, encoding="utf-8")
        (tools / "run-summary.sh").write_text(_SUMMARY_SCRIPT, encoding="utf-8")
        (self.main / "devscene.config.json").write_text(config, encoding="utf-8")
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "dev")
        commit(self.copy, [self.write("devscene.config.json", config)], "chore: Plant")
        git(self.copy, "checkout", "-q", "-b", "feat_x")
        planted = {
            _LEDGER_REL: ledger,
            _FILE: _EARLIER,
            ".gitignore": "state/.flow_walker_state/\nstate/clarifications/\n",
        }
        paths = [self.write(rel, text) for rel, text in planted.items()]
        commit(self.copy, paths, "chore: Plant round")
        self.lines: list[str] = []

    def write(self, rel: str, text: str) -> Path:
        path = self.copy / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def call(self, *, round_number: int | None = 2) -> RowOutcome:
        self.lines = []
        terminal = TerminalDrive(self.copy, "state", "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            state_dir="state",
            graph=_GRAPH,
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=Observations(),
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
        return asyncio.run(
            run_review_complete_row(request, worked_in_this_drive=False, round_number=round_number)
        )

    def questions(self) -> int:
        return len(list((self.copy / _CLARIFICATIONS).glob("question_*.md")))

    def question(self, n: int) -> str:
        return (self.copy / _CLARIFICATIONS / f"question_{n}.md").read_text(encoding="utf-8")

    def answer(self, n: int) -> None:
        self.write(f"{_CLARIFICATIONS}/answer_{n}.md", "Done.\n")

    def summary(self) -> str:
        return (self.copy / _FILE).read_text(encoding="utf-8")

    def subjects(self) -> list[str]:
        return git(self.copy, "log", "--format=%s").splitlines()

    def at_head(self, rel: str) -> str:
        return git(self.copy, "show", f"HEAD:{rel}")

    def ticked(self) -> bool:
        return "- [x] R5." in self.at_head(_LEDGER_REL)

    def asks(self, n: int, node: str, consumed: tuple[int, ...]) -> None:
        """One call that ends at question `n`, the user's change left as it is, and its answer."""
        assert self.call() == RowOutcome("park", consumed)
        assert self.questions() == n
        question = self.question(n)
        assert (
            f"Raised by: user_review_run_complete {node} (script-driven planning)\n"
        ) in question
        assert f"\n{_REFUSED}\n" in question
        assert self.summary() == _MINE
        assert self.subjects() == _PLANTED
        self.answer(n)


def _edits_after_the_write(monkeypatch: pytest.MonkeyPatch, run: _TypedRound) -> None:
    guarded = GuardedClosingFunctions.run

    async def edited(self: GuardedClosingFunctions, call: Call) -> NodeResult:
        result = await guarded(self, call)
        if call.node == "write":
            run.write(_FILE, _MINE)
        return result

    monkeypatch.setattr(GuardedClosingFunctions, "run", edited)


@pytest.mark.parametrize("left", [False, True], ids=["nothing-left", "section-left-unnoted"])
def test_one_commit_holds_the_earlier_sections_and_the_rounds(tmp_path: Path, left: bool) -> None:
    run = _TypedRound(tmp_path)
    if left:
        run.write(_FILE, _EARLIER + _SECTION)
    assert run.call() == RowOutcome("handed_off", ())
    assert run.subjects() == [_ADDED, *_PLANTED]
    assert run.at_head(_FILE) == _EARLIER + _SECTION
    assert run.ticked()
    assert run.questions() == 0
    assert _RERUN not in run.lines


def test_a_failed_check_asks_and_passes_once_the_correction_is_committed(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path, ledger=_R5S_OPEN_LEDGER)
    assert run.call() == RowOutcome("park", ())
    assert run.questions() == 1
    question = run.question(1)
    assert "Raised by: user_review_run_complete check (script-driven planning)\n" in question
    assert "\n- R5s — Post-user-review statistics resolved\n" in question
    assert "`R5` stays open" in question
    assert run.summary() == _EARLIER
    assert run.subjects() == _PLANTED
    commit(run.copy, [run.write(_LEDGER_REL, _OPEN_LEDGER)], "chore: Correct")
    run.answer(1)
    assert run.call() == RowOutcome("handed_off", (1,))
    assert run.subjects() == [_ADDED, "chore: Correct", *_PLANTED]
    assert run.at_head(_FILE) == _EARLIER + _SECTION
    assert run.ticked()


@pytest.mark.parametrize("node", ["write", "commit"])
@pytest.mark.parametrize("stands", [False, True], ids=["settled-at-once", "asked-again"])
@pytest.mark.parametrize("committed", [True, False], ids=["committed", "put-back"])
def test_the_users_change_is_asked_about_and_the_section_is_committed_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, node: str, stands: bool, committed: bool
) -> None:
    run = _TypedRound(tmp_path)
    if node == "write":
        run.write(_FILE, _MINE)
        run.asks(1, node, ())
    else:
        with monkeypatch.context() as patched:
            _edits_after_the_write(patched, run)
            run.asks(1, node, ())
    answered: tuple[int, ...] = (1,)
    if stands:
        # A question at the commit is started again at the check, so the write asks this time.
        run.asks(2, "write", answered)
        answered = (1, 2)
    before = list(_PLANTED)
    if committed:
        commit(run.copy, [run.copy / _FILE], "chore: Mine")
        before.insert(0, "chore: Mine")
    else:
        run.write(_FILE, _EARLIER)
    assert run.call() == RowOutcome("handed_off", answered)
    assert (_RERUN in run.lines) is (node == "commit" and not stands)
    assert run.questions() == len(answered)
    assert run.subjects() == [_ADDED, *before]
    assert run.at_head(_FILE) == (_MINE if committed else _EARLIER) + _SECTION
    assert run.ticked()


def test_without_its_number_a_typed_round_runs_nothing(tmp_path: Path) -> None:
    run = _TypedRound(tmp_path)
    with pytest.raises(ValueError) as raised:
        run.call(round_number=None)
    assert str(raised.value) == (
        "the completion row of a round in a terminal needs the round's number"
    )
    assert (run.subjects(), run.lines) == (_PLANTED, [])
    assert run.summary() == _EARLIER
