"""The rule this file exists to enforce: in a run typed in a terminal, no closing step that starts
no agent writes or commits over a change of the user's in its own file. It asks, asks again while
the change stands, and goes on once it is committed or moved away. A change in another closing file
stops nothing, what the run itself left on disk is never asked about, a round's own block included
when the guard is given the round, and without a terminal nothing is asked at all.

`GuardedClosingFunctions` stands over an inner host that records its calls. The three rows run over
the real graphs, read only, each call with a new `TerminalDrive` and a new `Observations`, as a new
process would. The run copy, a git repository with the machine's `git` configuration shut out, and
the main checkout are planted under `tmp_path`; the commit wrapper is a fake that makes real
commits and refuses each artifact kind a planted `refuse` file lists. Every expected value is a
literal written from the task plan's rules.

Deliberately not covered:
- Which changes are the user's: `tests/test_closing_files.py`.
- The rows without a terminal, but for one case: `tests/test_observations_run.py`,
  `tests/test_clarification_digest_run.py` and `tests/test_run_complete_run.py`.
- The statistics row, whose graph starts with an agent.
"""

import asyncio
import json
import os
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

from devscene_flow_host.host.clarification_digest_run import run_clarification_digest_row
from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.observations import Observations, ObservationsTarget
from devscene_flow_host.host.observations_run import run_observations_row
from devscene_flow_host.host.run_complete_run import run_run_complete_row
from devscene_flow_host.host.single_row import RowOutcome, RowRequest
from devscene_flow_host.host.terminal_closing import GuardedClosingFunctions, guarded_functions
from devscene_flow_host.host.terminal_drive import TerminalDrive
from devscene_flow_host.host.walking import open_walker
from round_fixtures import commit, git

_FLOWS: Final = Path(__file__).resolve().parents[2] / "cli/templates/scripts/flows"
_STATISTICS: Final = "state/branch_statistics/feat_x/statistics.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_DIGEST: Final = "state/clarification_digests/feat_x.md"
_SUMMARY: Final = "state/run_summaries/feat_x.md"
_CLOSING: Final = (_STATISTICS, _OBSERVATIONS, _DIGEST, _SUMMARY)
_FILE_OF: Final = {
    "write_closing_observations": _OBSERVATIONS,
    "commit_observations": _OBSERVATIONS,
    "write_clarification_digest": _DIGEST,
    "commit_clarification_digest": _DIGEST,
    "write_run_summary": _SUMMARY,
    "commit_run_summary": _SUMMARY,
}
_UNGUARDED: Final = (
    "check_run_complete",
    "tick_observations",
    "tick_clarification_digest",
    "tick_run_complete",
)
_LEDGER_REL: Final = "state/flow_progress/feat_x_progress.md"
_CLARIFICATIONS: Final = "state/clarifications/feat_x"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def _refused(rel: str) -> str:
    return (
        "you have uncommitted changes in files this run would put back or commit: "
        f"{rel}. Commit them or move them away, then answer."
    )


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


# --- the guard ----------------------------------------------------------------------------------


class _Inner:
    def __init__(self) -> None:
        self.ran: list[str] = []
        self.act: Callable[[], None] = lambda: None
        self.result: NodeResult = Completed("done")

    def provides(self, function: str) -> bool:
        return function == "tick_observations"

    async def run(self, call: Call) -> NodeResult:
        self.ran.append(call.function)
        self.act()
        return self.result


class _Guarded:
    def __init__(self, tmp_path: Path) -> None:
        self.copy = tmp_path / "copy"
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        config = json.dumps({"defaultBranch": "dev", "stateDir": "state"})
        commit(self.copy, [_write(self.copy / "devscene.config.json", config)], "chore: Plant")
        self.inner = _Inner()
        self.lines: list[str] = []
        self.record = ClosingFilesRecord(self.copy, "state", "feat_x")
        self.observations = Observations()
        self.observations.bind(
            ObservationsTarget(
                repo_root=self.copy,
                main_repo=tmp_path / "main",
                state_dir="state",
                branch="feat_x",
                wrapper=tmp_path / "no-wrapper",
                record=tmp_path / "logs" / "observations.json",
                home=None,
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
                users_checkout=True,
            )
        )
        self.functions = GuardedClosingFunctions(
            self.inner,
            repo_root=self.copy,
            main_repo=tmp_path / "main",
            state_dir="state",
            branch="feat_x",
            home=None,
            observations=self.observations,
            graphs={},
            narrate=self.lines.append,
        )

    def write(self, rel: str, text: str) -> None:
        _write(self.copy / rel, text)

    def answer(self, function: str) -> NodeResult:
        call = Call(node="x", function=function, args={}, counters={}, closed_round=(), passed=())
        return asyncio.run(self.functions.run(call))


@pytest.mark.parametrize("function", list(_FILE_OF))
def test_a_change_in_its_own_file_refuses_and_the_function_does_not_run(
    tmp_path: Path, function: str
) -> None:
    run = _Guarded(tmp_path)
    rel = _FILE_OF[function]
    run.write(rel, "mine\n")
    assert run.answer(function) == Failed("agent", _refused(rel))
    assert run.inner.ran == []
    assert (run.copy / rel).read_bytes() == b"mine\n"
    (run.copy / rel).unlink()
    assert run.answer(function) == Completed("done")
    assert run.inner.ran == [function]


@pytest.mark.parametrize("function", list(_FILE_OF))
def test_a_change_in_another_closing_file_lets_it_run(tmp_path: Path, function: str) -> None:
    run = _Guarded(tmp_path)
    for rel in _CLOSING:
        if rel != _FILE_OF[function]:
            run.write(rel, "mine\n")
    assert run.answer(function) == Completed("done")
    assert run.inner.ran == [function]


@pytest.mark.parametrize("function", _UNGUARDED)
def test_the_check_and_the_ticks_run_over_every_change(tmp_path: Path, function: str) -> None:
    run = _Guarded(tmp_path)
    for rel in _CLOSING:
        run.write(rel, "mine\n")
    assert run.answer(function) == Completed("done")
    assert run.inner.ran == [function]


@pytest.mark.parametrize("function", list(_FILE_OF))
def test_a_check_that_fails_refuses_without_naming_a_machine_path(
    tmp_path: Path, function: str
) -> None:
    run = _Guarded(tmp_path)
    (run.copy / ".git/HEAD").unlink()
    result = run.answer(function)
    assert isinstance(result, Failed)
    assert result.failure == "agent"
    assert result.reason.startswith("your uncommitted changes could not be checked: ")
    assert str(tmp_path) not in result.reason
    assert run.inner.ran == []


@pytest.mark.parametrize("function", list(_FILE_OF))
@pytest.mark.parametrize("result", [Completed("not_committed"), Failed("agent", "no")])
def test_what_the_function_left_is_the_runs_whatever_it_answered(
    tmp_path: Path, function: str, result: NodeResult
) -> None:
    run = _Guarded(tmp_path)
    rel = _FILE_OF[function]
    run.inner.act = lambda: run.write(rel, "abc")
    run.inner.result = result
    assert run.answer(function) == result
    assert run.record.read() == {rel: _ABC_SHA}
    assert run.answer(function) == result
    run.write(rel, "abd")
    assert run.answer(function) == Failed("agent", _refused(rel))
    assert run.inner.ran == [function, function]


@pytest.mark.parametrize("function", list(_FILE_OF))
def test_a_file_that_head_holds_leaves_no_digest(tmp_path: Path, function: str) -> None:
    run = _Guarded(tmp_path)
    rel = _FILE_OF[function]
    run.write(rel, "abc")
    run.record.note(rel)
    run.inner.act = lambda: commit(run.copy, [run.copy / rel], "chore: Record")
    assert run.answer(function) == Completed("done")
    assert run.record.read() == {}


def test_a_digest_that_cannot_be_kept_is_narrated_and_changes_no_answer(tmp_path: Path) -> None:
    run = _Guarded(tmp_path)
    run.inner.act = (run.copy / ".git/HEAD").unlink
    assert run.answer("commit_run_summary") == Completed("done")
    [line] = run.lines
    assert line.startswith(f"D: what the run left in {_SUMMARY} was not recorded: ")
    assert str(tmp_path) not in line


@pytest.mark.parametrize("review_round", [2, None])
def test_a_rounds_own_block_is_asked_about_only_without_its_round(
    tmp_path: Path, review_round: int | None
) -> None:
    run = _Guarded(tmp_path)
    git(run.copy, "branch", "dev")
    gate = "state/business_parity_user_review_reviews/feat_x/user_review_2/review_0.md"
    for rel, text in (
        ("state/user_reviews/feat_x_review_2.md", "# Review\n"),
        (gate, "verdict: PASS\n"),
    ):
        commit(run.copy, [_write(run.copy / rel, text)], "chore: Plant")
    run.write(
        _OBSERVATIONS,
        "# User-review fix round 2\n\n## A phase or reviewer changed nothing\n"
        "- **category:** optimization\n"
        "- **evidence:** the fix plan's business parity review\n"
        "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n",
    )
    request = RowRequest(
        branch="feat_x",
        worktree=run.copy,
        main_repo=tmp_path / "main",
        state_dir="state",
        graph=load_graph_file(_FLOWS / "user_review_improvement_observations.graph.json"),
        log_path=tmp_path / "run.log",
        formatter="true",
        observations=run.observations,
        narrate=run.lines.append,
        environ={},
        plugin_dir=tmp_path / "no-plugin",
        plugin_dir_added=False,
        command=(),
        shared_args=(),
        venv=None,
        scratch=tmp_path / "scratch",
    )
    run.functions = guarded_functions(request, run.inner, review_round=review_round)
    expected = Completed("done") if review_round else Failed("agent", _refused(_OBSERVATIONS))
    assert run.answer("commit_observations") == expected


def test_what_the_guard_provides_is_the_inner_hosts(tmp_path: Path) -> None:
    functions = _Guarded(tmp_path).functions
    assert functions.provides("tick_observations")
    assert not functions.provides("commit_observations")


# --- the rows -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Step:
    run: Callable[[RowRequest], Awaitable[RowOutcome]]
    flow: str
    file: str
    artifact: str
    entry: str
    not_committed: str


_DO: Final = _Step(
    run_observations_row,
    "task_improvement_observations",
    _OBSERVATIONS,
    "observations",
    "Do",
    "D: the improvement observations were not committed: "
    "commit-on-branch.sh --artifact observations exited 1: refused",
)
_DC: Final = _Step(
    run_clarification_digest_row,
    "task_clarification_digest",
    _DIGEST,
    "clarification-digest",
    "Dc",
    "D: the clarification digest was not committed: "
    "commit-on-branch.sh --artifact clarification-digest exited 1: refused",
)
_D: Final = _Step(
    run_run_complete_row,
    "task_run_complete",
    _SUMMARY,
    "run-summary",
    "D",
    "D: the run summary was not committed: "
    "commit-on-branch.sh --artifact run-summary exited 1: refused",
)
_STEPS: Final = pytest.mark.parametrize("step", [_DO, _DC, _D], ids=["Do", "Dc", "D"])

_LEDGER: Final = """# Flow progress — feat_x   (engine: task)

## Run mode
- phases: parity=false, qa=false, docs=false
- remote-skipped: none
- graph-hash: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Implementation
- [x] G.      Run gates passed
- [x] Ds.     Branch statistics resolved
- [x] Do.     Improvement observations resolved
- [x] Dc.     Clarification digest resolved
- [x] D.      Run complete
"""

_WRAPPER: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
repo="$2"
kind="$4"
if grep -qx -- "$kind" "$here/refuse" 2>/dev/null; then
  echo "error: refused"; exit 1
fi
g() { git -C "$repo" -c user.name=r -c user.email=r@r -c commit.gpgsign=false "$@"; }
flip=""
previous=""
for word in "$@"; do
  case "$previous" in --flip | --entry) flip="$word" ;; esac
  previous="$word"
done
ledger="state/flow_progress/feat_x_progress.md"
flipped=none
if [ -n "$flip" ]; then
  sed "s/^- \[ \] $flip\./- [x] $flip./" "$repo/$ledger" >"$repo/$ledger.fake"
  mv "$repo/$ledger.fake" "$repo/$ledger"
  flipped="$(grep -m 1 "^- \[x\] $flip\." "$repo/$ledger")"
fi
case "$kind" in
  observations) file=state/improvement_observations/feat_x.md ;;
  clarification-digest) file=state/clarification_digests/feat_x.md ;;
  run-summary) file=state/run_summaries/feat_x.md ;;
  ledger-flip) file="" ;;
  *) echo "error: unexpected kind $kind"; exit 2 ;;
esac
g add -- "$ledger"
if [ -n "$file" ] && [ -f "$repo/$file" ]; then g add -- "$file"; fi
if g diff --cached --quiet; then echo "error: nothing to commit"; exit 3; fi
g commit -q -m "chore: $kind" >/dev/null || { echo "error: commit failed"; exit 1; }
printf 'commit_sha: %s\n' "$(g rev-parse HEAD)"
printf 'subject: chore: %s\n' "$kind"
printf 'files_committed: 1\n'
printf 'plan_flipped: none\n'
printf 'ledger_flipped: %s\n' "$flipped"
printf 'pushed: yes\n'
"""

_SUMMARY_SCRIPT: Final = r"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
if [ -f "$here/fail-summary" ]; then
  echo "run-summary: boom" >&2; exit 2
fi
file="state/run_summaries/$2.md"
mkdir -p state/run_summaries
[ -f "$file" ] || printf '# Run summary\n' >"$file"
grep -qx '## Task run' "$file" || printf '\n## Task run\n\n- rows: 3\n' >>"$file"
printf 'written: %s\n## Task run\n- rows: 3\n' "$file"
"""


class _Typed:
    """The run with every step but `step` resolved. Its first question is the planning phase's."""

    def __init__(self, tmp_path: Path, step: _Step, *, also_open: str | None = None) -> None:
        self._tmp_path = tmp_path
        self.step = step
        self.main = tmp_path / "main"
        self.copy = tmp_path / "copy"
        self.home = tmp_path / "home"
        config = json.dumps(
            {
                "defaultBranch": "dev",
                "stateDir": "state",
                "scriptsDir": "tools",
                "phases": {"parity": False, "qa": False, "docs": False},
            }
        )
        _write(self.main / "devscene.config.json", config)
        self.wrapper = _write(self.main / "tools/commit-on-branch.sh", _WRAPPER)
        _write(self.main / "tools/run-summary.sh", _SUMMARY_SCRIPT)
        ledger = _LEDGER
        for entry in (step.entry, also_open):
            if entry is not None:
                ledger = ledger.replace(f"- [x] {entry}.", f"- [ ] {entry}.")
        self.copy.mkdir()
        git(self.copy, "init", "-q", "-b", "feat_x")
        planted = [
            _write(self.copy / "devscene.config.json", config),
            _write(self.copy / _LEDGER_REL, ledger),
            _write(self.copy / ".gitignore", "state/.flow_walker_state/\nstate/clarifications/\n"),
        ]
        commit(self.copy, planted, "chore: Plant")
        self.ask(1, "Which one?\n")
        self.answer(1)
        self._calls = 0
        self.lines: list[str] = []

    def refuse(self, *kinds: str) -> None:
        _write(self.main / "tools/refuse", "".join(f"{kind}\n" for kind in kinds))

    def ask(self, n: int, text: str) -> None:
        _write(self.copy / _CLARIFICATIONS / f"question_{n}.md", text)

    def answer(self, n: int) -> None:
        _write(self.copy / _CLARIFICATIONS / f"answer_{n}.md", "Done.\n")

    def question(self, n: int) -> str:
        return (self.copy / _CLARIFICATIONS / f"question_{n}.md").read_text(encoding="utf-8")

    def questions(self) -> int:
        return len(list((self.copy / _CLARIFICATIONS).glob("question_*.md")))

    def call(self, *, terminal: bool = True) -> RowOutcome:
        self.lines = []
        observations = Observations()
        observations.bind(
            ObservationsTarget(
                repo_root=self.copy,
                main_repo=self.main,
                state_dir="state",
                branch="feat_x",
                wrapper=self.wrapper,
                record=self._tmp_path / "logs" / "observations.json",
                home=str(self.home),
                now=datetime(2026, 11, 27, 10, 0, 0, tzinfo=UTC),
                log=self.lines.append,
                users_checkout=terminal,
            )
        )
        if self._calls:
            observations.resume()
        else:
            observations.start()
        self._calls += 1
        drive = TerminalDrive(self.copy, "state", "feat_x", narrate=self.lines.append)
        request = RowRequest(
            branch="feat_x",
            worktree=self.copy,
            main_repo=self.main,
            state_dir="state",
            graph=load_graph_file(_FLOWS / f"{self.step.flow}.graph.json"),
            log_path=self._tmp_path / "logs" / "run.log",
            formatter="true",
            observations=observations,
            narrate=self.lines.append,
            environ={**os.environ, "HARNESS_JOB_DEADLINE_EPOCH": "", "HOME": str(self.home)},
            plugin_dir=self._tmp_path / "no-plugin",
            plugin_dir_added=False,
            command=(),
            shared_args=(),
            venv=None,
            scratch=self._tmp_path / "scratch",
            terminal=drive if terminal else None,
        )

        async def run() -> RowOutcome:
            return await self.step.run(request)

        outcome = asyncio.run(run())
        observations.suspend()
        return outcome

    def subjects(self) -> list[str]:
        return git(self.copy, "log", "--format=%s").splitlines()

    def at_head(self, rel: str) -> str:
        return git(self.copy, "show", f"HEAD:{rel}")

    def ticked(self) -> bool:
        return f"- [x] {self.step.entry}." in self.at_head(_LEDGER_REL)

    def noted(self) -> dict[str, str]:
        return ClosingFilesRecord(self.copy, "state", "feat_x").read()

    def asks_about_the_file(self, n: int, node: str) -> None:
        """One call that must end at question `n`, over the user's file as it stands."""
        before, subjects = (self.copy / self.step.file).read_bytes(), self.subjects()
        assert self.call().kind == "park"
        assert self.questions() == n
        question = self.question(n)
        assert f"Raised by: {self.step.flow} {node} (script-driven planning)\n" in question
        assert f"\n{_refused(self.step.file)}\n" in question
        assert (self.copy / self.step.file).read_bytes() == before
        assert self.subjects() == subjects
        assert not self.ticked()


@_STEPS
def test_a_row_goes_from_its_first_node_to_its_tick(tmp_path: Path, step: _Step) -> None:
    run = _Typed(tmp_path, step)
    assert run.call() == RowOutcome("handed_off", ())
    assert run.subjects() == [f"chore: {step.artifact}", "chore: Plant"]
    assert run.at_head(step.file) == (run.copy / step.file).read_text(encoding="utf-8")
    assert run.ticked()
    assert (run.questions(), run.noted()) == (1, {})


@_STEPS
@pytest.mark.parametrize("node", ["write", "commit"])
@pytest.mark.parametrize("committed", [True, False], ids=["committed", "moved-away"])
def test_a_users_change_is_asked_about_until_it_is_gone(
    tmp_path: Path, step: _Step, node: str, committed: bool
) -> None:
    run = _Typed(tmp_path, step)
    if node == "commit":
        walker = open_walker(
            run.copy, "feat_x", load_graph_file(_FLOWS / f"{step.flow}.graph.json")
        )
        if step is _D:
            walker.start("check")
            walker.next("complete", "check")
        else:
            walker.start("write")
        walker.next("written", "write")
    path = _write(run.copy / step.file, "mine\n")
    run.asks_about_the_file(2, node)
    run.answer(2)
    run.asks_about_the_file(3, node)
    run.answer(3)
    if committed:
        commit(run.copy, [path], "chore: Mine")
    else:
        path.rename(tmp_path / "moved.md")
    assert run.call() == RowOutcome("handed_off", (2, 3))
    assert run.ticked()
    assert run.questions() == 3
    if committed:
        assert run.at_head(step.file).startswith("mine\n")


@_STEPS
def test_a_file_a_refused_commit_left_is_not_asked_about_in_the_next_call(
    tmp_path: Path, step: _Step
) -> None:
    run = _Typed(tmp_path, step)
    run.refuse(step.artifact)
    assert run.call() == RowOutcome("handed_off", ())
    assert step.not_committed in run.lines
    assert run.ticked()
    assert run.subjects() == ["chore: ledger-flip", "chore: Plant"]
    left = (run.copy / step.file).read_text(encoding="utf-8")
    assert list(run.noted()) == [step.file]

    # With its question gone, only the recorded digest tells the digest file from the user's.
    (run.copy / _CLARIFICATIONS / "question_1.md").unlink()
    run.refuse()
    assert run.call() == RowOutcome("handed_off", ())
    assert run.questions() == 0
    assert run.at_head(step.file) == left
    assert run.noted() == {}


@_STEPS
def test_a_failed_write_is_narrated_and_the_row_reaches_its_tick(
    tmp_path: Path, step: _Step
) -> None:
    run = _Typed(tmp_path, step)
    # A file where the step's folder belongs.
    folder = _write((run.copy / step.file).parent, "")
    commit(run.copy, [folder], "chore: Block")
    _write(run.main / "tools/fail-summary", "")
    assert run.call() == RowOutcome("handed_off", ())
    openings = {
        "Do": "observations: cannot read 'state/improvement_observations/feat_x.md': ",
        "Dc": "D: the clarification digest was not written: ",
        "D": "D: the run summary was not written: run-summary.sh write exited 2: run-summary: boom",
    }
    assert any(line.startswith(openings[step.entry]) for line in run.lines), run.lines
    assert run.ticked()
    assert run.questions() == 1


def test_a_failed_completion_check_names_the_open_entry_and_an_answer_checks_again(
    tmp_path: Path,
) -> None:
    run = _Typed(tmp_path, _D, also_open="Ds")
    for n in (2, 3):
        assert run.call().kind == "park"
        assert run.questions() == n
        assert "Raised by: task_run_complete check (script-driven planning)\n" in run.question(n)
        assert "\n- Ds — Branch statistics resolved\n" in run.question(n)
        assert not (run.copy / _SUMMARY).exists()
        assert not run.ticked()
        run.answer(n)
    _write(run.copy / _LEDGER_REL, _LEDGER.replace("- [x] D.", "- [ ] D."))
    assert run.call() == RowOutcome("handed_off", (2, 3))
    assert run.ticked()


@_STEPS
def test_without_a_terminal_nothing_is_asked_or_recorded(tmp_path: Path, step: _Step) -> None:
    run = _Typed(tmp_path, step)
    _write(run.copy / step.file, "mine\n")
    assert run.call(terminal=False) == RowOutcome("handed_off", ())
    assert run.at_head(step.file).startswith("mine\n")
    assert run.ticked()
    assert run.questions() == 1
    assert not (run.copy / "state/.flow_walker_state/closing_files").exists()
