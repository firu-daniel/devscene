"""The rule this file exists to enforce: the shipped `task_run_gates` graph, driven through
`host/run_gates_run.py` → `run_gates_row` over a planted repository, takes every route
`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` and
`### G.1 Run the gates` settle — a pass commits `G` `[x]` then pushes; a fail or an in-session
answer hands off at `G`; a G.0 arm of `fix` or `answer` hands off without launching; a complete
round 1 launches round 2; a refusal parks until answered; PAUSE tries to end the round and a
resumed drive launches it again; STOP tries to end the round and halts; a run that never starts is
relaunched once, then parks. The other suites test the parts; this one shows them composed.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json`, read only. The
worktree is a `git init` repository under `tmp_path` with its `devscene.config.json` and ledger
committed; the main checkout's launcher is planted through `fake_launcher.plant_launcher`, its
commit wrapper is a stub that commits the ledger and its push script a stub, both logging their
argv to one `calls.log`, with `PD_GATE_POLL_SECS=0`. PAUSE and STOP are planted by the narrator
when the gates heartbeat is narrated, so each lands at the wait's first poll. The process table is
`_empty_process_table`, never the host's `ps`: the fake launcher starts no supervisor. Every
expected line is a literal written from the task plan's rules, never taken from the output of the
code under test, and no case asserts a duration.

Deliberately not covered:
- A real `bwrap` round: the launcher is the fake; a sandboxed round is recorded by hand from a
  real run.
- The watcher's stall watchdog (`autonomous-watcher.sh` → `check_stalled_runs`): a real run's.
- A GitHub job's budget stop: a real run's, recorded by hand.
"""

import asyncio
import json
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

import fake_launcher
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates_run import (
    RunGatesOutcome,
    RunGatesRequest,
    run_gates_row,
)
from fake_launcher import LauncherStep
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_CONFIG_REL: Final = "devscene.config.json"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER: Final = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_TICKED: Final = "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
_INDEX_1: Final = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_OPEN: Final = "# Index\n\nEach entry opens `[ ]`.\n\n1. [ ] **Fix 1** — a\n"
_DONE: Final = "# Index\n\nEach entry opens `[ ]`.\n\n1. [x] **Fix 1** — a\n"
_NOT_FIXABLE: Final = (
    "# Index\n\nfixable: 0\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
)
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_SUBJECT: Final = "chore: Flow progress G for feat_x"
_FAIL: Final = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
_HAND_OFF: Final = "G: the engine session runs Phase G from here"
_PARKED: Final = "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
_WRAPPER: Final = f"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
printf 'commit %s\\n' "$*" >>"$here/calls.log"
git -c user.name=r -c user.email=r@r -c commit.gpgsign=false add -- {_LEDGER_REL} >&2
git -c user.name=r -c user.email=r@r -c commit.gpgsign=false commit -q -m '{_SUBJECT}' >&2
printf 'commit_sha: {_SHA}\\nsubject: {_SUBJECT}\\nfiles_committed: 1\\n'
"""
_PUSH: Final = """#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
printf 'push %s\\n' "$*" >>"$here/calls.log"
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _executable(path: Path, text: str) -> None:
    _write(path, text).chmod(0o755)


def _setup(tmp_path: Path, script: Sequence[LauncherStep]) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    config = _write(
        worktree / _CONFIG_REL,
        json.dumps({"defaultBranch": "main", "stateDir": _STATE, "scriptsDir": "scripts"}),
    )
    ledger = _write(worktree / _LEDGER_REL, _LEDGER)
    git(worktree, "init", "-q", "-b", _BRANCH)
    commit(worktree, [config, ledger], "plant the run copy")
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    scripts = main / fake_launcher.SCRIPTS_DIR
    _executable(scripts / "commit-on-branch.sh", _WRAPPER)
    _executable(scripts / "push-branch.sh", _PUSH)
    return main, worktree, record


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


def _drive(
    tmp_path: Path, main: Path, worktree: Path, *, on_heartbeat: Path | None = None
) -> tuple[RunGatesOutcome, list[str]]:
    lines: list[str] = []

    def narrate(line: str) -> None:
        lines.append(line)
        if on_heartbeat is not None and line.endswith("] → run-test-suite.sh"):
            _write(on_heartbeat, "")

    request = RunGatesRequest(
        branch=_BRANCH,
        worktree=worktree,
        main_repo=main,
        state_dir=_STATE,
        graph=load_graph_file(_GRAPH),
        log_path=tmp_path / "logs" / "run.log",
        formatter="true",
        observations=Observations(),
        narrate=narrate,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        read_process_table=_empty_process_table,
    )
    return asyncio.run(run_gates_row(request)), lines


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _calls(main: Path) -> list[str]:
    log = main / fake_launcher.SCRIPTS_DIR / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _committed_ledger(worktree: Path) -> str:
    return git(worktree, "show", f"HEAD:{_LEDGER_REL}")


def _commit_count(worktree: Path) -> str:
    return git(worktree, "rev-list", "--count", "HEAD").strip()


def _question(worktree: Path, index: int) -> str:
    return (worktree / _CLARIFICATIONS / f"question_{index}.md").read_text(encoding="utf-8")


def _questions(worktree: Path) -> list[str]:
    return sorted(path.name for path in (worktree / _CLARIFICATIONS).glob("question_*.md"))


def _plant_index(worktree: Path, text: str) -> None:
    commit(worktree, [_write(worktree / _INDEX_1, text)], f"plant {_INDEX_1}")


# Route 1 — G.0 "**None** → run **G.1**"; G.1 "`pass` → leave the phase for **Phase D**".
def test_no_index_and_a_pass_commits_g_ticked_then_pushes(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _committed_ledger(worktree) == _TICKED
    assert _calls(main) == [
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 2 — G.1 "`fail <log>` otherwise → bind `<log>` to the printed path and go to **G.2**".
def test_no_index_and_a_fail_hands_off_at_g_with_no_commit(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G")
    assert _committed_ledger(worktree) == _LEDGER
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == _LEDGER
    assert _commit_count(worktree) == "1"
    assert _calls(main) == []
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        f"[G · gates · round 1] {_FAIL}",
        _HAND_OFF,
    ]


# Route 3 — G.1 step 2 "`in-session` — issue the run form below".
def test_an_in_session_answer_hands_off_at_g_launching_once(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.in_session()])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G")
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _committed_ledger(worktree) == _LEDGER
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "G: the launcher answered in-session, so the engine session runs this round",
        _HAND_OFF,
    ]


# Route 4 — G.0 "**Tracked, with a `[ ]` entry** — … Resume at **G.4** on it; do not re-run the
# gates for this round."
def test_a_tracked_open_index_hands_off_to_g4_without_launching(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G")
    assert _argv(record) == []
    assert lines == [
        "G: round 1's test fix plan is in flight; the engine session resumes at G.4",
        _HAND_OFF,
    ]


# Route 5 — G.0 "**Pending an answer** — an answered `fixable: 0` park … Resume at **G.2 for this
# round, in answer mode**; do **not** run G.1." The story index's first top risk: a pending answer
# misread as complete would launch round 2 here.
def test_an_answered_not_fixable_index_hands_off_to_g2_without_launching(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _NOT_FIXABLE)
    question = f"Raised by: Phase G gates\n\n{_INDEX_1}\n"
    _write(worktree / _CLARIFICATIONS / "question_1.md", question)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Ship it.\n")
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G")
    assert _argv(record) == []
    assert lines == [
        "G: round 1 is pending an answer; the engine session resumes at G.2",
        _HAND_OFF,
    ]


# Route 6 — G.0 "`<gate_round>` = 1 + the number of complete indices."
def test_a_complete_round_one_launches_round_two(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _DONE)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert _committed_ledger(worktree) == _TICKED
    assert lines == [
        "G: round 2 runs its gates",
        "[G · gates · round 2] → run-test-suite.sh",
        "[G · gates · round 2] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 7 — G.1 "**No verdict line** — the launcher refused on stderr … → `<escalate>`, … quoting
# the launcher's or the wrapper's one stderr line."
def test_a_refusal_parks_until_answered_then_relaunches(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.refuse("not a run copy"), fake_launcher.pending("pass")]
    )
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "```text\nlaunch-sandboxed-gates.sh: not a run copy\n```\n" in question
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        _PARKED,
    ]

    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at gates is still unanswered; no node ran"]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _questions(worktree) == ["question_1.md"]

    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    assert _committed_ledger(worktree) == _TICKED


# Route 8 — G.1 "The one exception is the run driver's own wait, which tries to end the round's
# process group on STOP, the kill switch or a PAUSE, best effort".
def test_pause_tries_to_end_the_round_and_a_resumed_drive_launches_it_again(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path,
        [fake_launcher.pending(), fake_launcher.pending("pass")],
    )
    pause = worktree / _STATE / "PAUSE"
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=pause)
    assert outcome == RunGatesOutcome("pause", (), None)
    assert _argv(record) == [f"{worktree} task_round_1"]
    progress = (worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")
    assert "- phase: G\n- next step: call resolve\n" in progress
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "G: PAUSE during task_round_1: no round in flight to end",
        "PAUSED: feat_x — G",
    ]
    assert _committed_ledger(worktree) == _LEDGER

    pause.unlink()
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _argv(record) == [
        f"{worktree} task_round_1",
        f"{worktree} task_round_1",
    ]
    assert _committed_ledger(worktree) == _TICKED
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
    ]


# Route 9 — Phase G's driver paragraph "STOP, the kill switch and a PAUSE during the wait each make
# the driver try to end the round's process group, which it finds and signals itself, best effort".
def test_stop_mid_wait_tries_to_end_the_round_and_halts(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=worktree / _STATE / "STOP")
    assert outcome == RunGatesOutcome("stop", (), None)
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines[-2:] == [
        "G: STOP during task_round_1: no round in flight to end",
        "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue.",
    ]
    assert _committed_ledger(worktree) == _LEDGER


# Route 10 — G.1 "A `--wait` refusal (no run in flight, nothing on stdout) is the no-verdict-line
# case below."
def test_a_run_that_never_starts_is_relaunched_once_then_parks(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending_dead(), fake_launcher.pending_dead()]
    )
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "```text\nno run in flight for task_round_1\n```\n" in question
    assert lines == [
        "G: round 1 runs its gates",
        "[G · gates · round 1] → run-test-suite.sh",
        "G: no run in flight for task_round_1; launching it once more",
        _PARKED,
    ]
