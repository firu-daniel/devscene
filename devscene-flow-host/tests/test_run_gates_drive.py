"""The rule this file exists to enforce: the shipped `task_run_gates` graph, driven through
`host/run_gates_run.py` → `run_gates_row` over a planted repository, takes every route
`plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round`,
`### G.1 Run the gates`, `### G.2 Write and review the test fix plan`, `### G.3 Commit the test fix
plan` and `### G.5 Re-run, and the round cap` settle for the driver — a pass commits `G` `[x]`
then pushes; a fail writes, gates, commits and pushes the plan, then hands off at `G`; a gate
`FAIL` revises then gates again; a `fixable: 0` plan commits, pushes and parks, a drive runs
nothing while that park is unanswered, and its answer runs answer mode, which either re-runs the
gates as round 2 or hands off at `G`, the pair consumed either way; a writer's `questions` parks,
naming the index only under the clause; a fail at the round cap hands off at `G` with no dispatch;
an untracked draft index is removed before `write`; an in-session answer hands off at `G`; a G.0
arm of `fix` hands off and one of `answer` enters answer mode, neither launching; a complete round
1 launches round 2; a refusal parks until answered; PAUSE tries to end the round and a resumed
drive launches it again; STOP tries to end the round and halts; a run that never starts is
relaunched once, then parks. The other suites test the parts; this one shows them composed.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json`, and the plugin
directory this checkout's `plugin/`, both read only. The worktree is a `git init` repository under
`tmp_path` with its `devscene.config.json` and ledger committed; the main checkout's launcher is
planted through `fake_launcher.plant_launcher`, its commit wrapper is a stub that commits the
ledger and the `--plan` and `--extra` paths it is given, and its push script a stub, both logging
their argv to one `calls.log`, with `PD_GATE_POLL_SECS=0`. Every agent session is
`fake_planning_agent.py`, each drive scripted afresh in its own directory, every return in the
shape its plugin return schema declares; a scripted writer also writes the index its return names.
PAUSE and STOP are planted by the narrator when the gates heartbeat is narrated, so each lands at
the wait's first poll. The process table is `_empty_process_table`, never the host's `ps`: the
fake launcher starts no supervisor. Every expected value is a literal written from the task plan
and the core, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A real `bwrap` round: the launcher is the fake; a sandboxed round is recorded by hand from a
  real run.
- The watcher's stall watchdog (`autonomous-watcher.sh` → `check_stalled_runs`): a real run's.
- A GitHub job's budget stop: a real run's, recorded by hand.
- The cap's escalation naming every round's log: the engine session's, from G.1, after the
  hand-off this file asserts.
- The G.4 fix loop over an index with open entries: a later item; here it ends at the hand-off.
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
from fake_planning_agent import plant, read_calls
from round_fixtures import commit, git

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_PLUGIN_DIR: Final = _ROOT / "plugin"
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
_CONSUMED_NOT_FIXABLE: Final = (
    "# Index\n\nfixable: 0\n\nPark answer consumed: question_1.md\n\n"
    "## Not fixable on this branch\n\n- a\n"
)
_CONSUMED_OPEN: Final = "# Index\n\nPark answer consumed: question_1.md\n\n1. [ ] **Fix 1** — a\n"
_DRAFT: Final = "# A draft a killed drive left\n"
_FINDINGS_DIR_1: Final = "harness-runs/test_fix_plans/feat_x_task_round_1/"
_REVIEWS_1: Final = "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/"
_LOG_1: Final = "harness-runs/test_run_logs/feat_x/task_round_1.log"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_PAIR_1: Final = (
    " Park answer: harness-runs/clarifications/feat_x/question_1.md"
    " + harness-runs/clarifications/feat_x/answer_1.md."
)
_WRITE_PROMPT: Final = (
    f"Write the test fix plan. Branch: feat_x. Test log: {_LOG_1}. Earlier logs: none. "
    f"Output: {_INDEX_1}."
)
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_SUBJECT: Final = "chore: Flow progress G for feat_x"
_FAIL: Final = f"fail {_LOG_1}"
_HAND_OFF: Final = "G: the engine session runs Phase G from here"
_PARKED: Final = "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
_G2_STILL_PARKED: Final = "PARKED: feat_x — the park at G.2 is still unanswered; no node ran"
_WRITER_PARK: Final = (
    "# Phase G test-fix-plan-writer\n\n"
    "Raised by: Phase G test-fix-plan-writer (Run gates, round 1) (script-driven planning)\n"
)
_WRITER_BEAT_0: Final = "[G · test-fix-plan · iter 0] → test-fix-plan-writer"
_GATE_BEAT_0: Final = "[G · test-fix-plan · arch · iter 0] → architecture-reviewer"
_PLAN_COMMITTED_1: Final = f"G: round 1's test fix plan committed: {_SHA} {_SUBJECT}"
_ROUTE_FIX_1: Final = "G: round 1's test fix plan has open entries; the engine session runs G.4"
_ANSWER_MODE_1: Final = (
    "G: round 1 is pending an answer; the driver writes its test fix plan in answer mode"
)
_PLAN_COMMIT: Final = (
    f"commit --repo {{worktree}} --unit review_plan_file --plan {_INDEX_1} --extra {_REVIEWS_1}"
)
_WRAPPER: Final = f"""#!/usr/bin/env bash
here="$(cd "$(dirname "$0")" && pwd -P)"
printf 'commit %s\\n' "$*" >>"$here/calls.log"
paths=({_LEDGER_REL})
while [ $# -gt 0 ]; do
  case "$1" in
    --plan|--extra) [ -e "$2" ] && paths+=("$2"); shift 2 ;;
    *) shift ;;
  esac
done
git -c user.name=r -c user.email=r@r -c commit.gpgsign=false add -- "${{paths[@]}}" >&2
git -c user.name=r -c user.email=r@r -c commit.gpgsign=false commit -q --allow-empty \\
  -m '{_SUBJECT}' >&2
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
    tmp_path: Path,
    main: Path,
    worktree: Path,
    *,
    on_heartbeat: Path | None = None,
    returns: dict[str, object] | None = None,
) -> tuple[RunGatesOutcome, list[str]]:
    lines: list[str] = []

    def narrate(line: str) -> None:
        lines.append(line)
        if on_heartbeat is not None and line.endswith("] → run-test-suite.sh"):
            _write(on_heartbeat, "")

    # A fresh directory per drive, so each drive's scripted returns start at its first entry.
    agent_dir = tmp_path / "agents" / str(len(_agent_dirs(tmp_path)) + 1)
    agent_dir.mkdir(parents=True)
    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
    command = plant(
        agent_dir, {"calls_log": str(agent_dir / "calls.jsonl"), "returns": returns or {}}
    )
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
        plugin_dir=_PLUGIN_DIR,
        command=command,
        scratch=scratch,
    )
    return asyncio.run(run_gates_row(request)), lines


def _agent_dirs(tmp_path: Path) -> list[Path]:
    root = tmp_path / "agents"
    found = root.iterdir() if root.is_dir() else iter(())
    return sorted(found, key=lambda path: int(path.name))


def _dispatches(tmp_path: Path) -> list[tuple[str, str]]:
    """Every agent session of every drive, in order, as `(agent, prompt)`."""
    return [
        (str(call["agent"]), str(call["prompt"]))
        for directory in _agent_dirs(tmp_path)
        for call in read_calls(directory / "calls.jsonl")
    ]


def _writer(*entries: dict[str, object]) -> dict[str, object]:
    return {"test-fix-plan-writer": list(entries)}


def _returned(index_text: str, *, fixable: int) -> dict[str, object]:
    return {
        "return": {
            "outcome": "returned",
            "fix_plan_file": _INDEX_1,
            "fix_plan_dir": _FINDINGS_DIR_1,
            "fixable": fixable,
            "not_fixable": 1 - fixable,
        },
        "writes": {_INDEX_1: index_text},
    }


def _questions_return(question: str) -> dict[str, object]:
    return {"return": {"outcome": "questions", "questions": [question]}}


def _nodes(outcome: RunGatesOutcome) -> list[str]:
    return [row.split()[1] for row in outcome.session_rows]


def _in_order(lines: list[str], expected: list[str]) -> bool:
    """Whether `expected` appears in `lines` in this order, other lines allowed between."""
    remaining = iter(lines)
    return all(any(line == wanted for line in remaining) for wanted in expected)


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


# Route 2 — G.1 "`fail <log>` otherwise → … go to **G.2**"; G.2 writes and gates the plan; G.3
# commits it with no `--flip`, pushes, and hands an open entry to G.4.
def test_a_fail_writes_gates_commits_and_hands_off_at_g(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    outcome, lines = _drive(tmp_path, main, worktree, returns=_writer(_returned(_OPEN, fixable=1)))
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("handed_off", (), "G")
    assert _nodes(outcome) == ["write", "gate"]
    assert [agent for agent, _ in _dispatches(tmp_path)] == [
        "test-fix-plan-writer",
        "architecture-reviewer",
    ]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _OPEN
    assert _committed_ledger(worktree) == _LEDGER
    assert _calls(main) == [
        _PLAN_COMMIT.format(worktree=worktree),
        f"push --hold-workflows {worktree}",
    ]
    assert _in_order(
        lines,
        [
            "G: round 1 runs its gates",
            "[G · gates · round 1] → run-test-suite.sh",
            f"[G · gates · round 1] {_FAIL}",
            _WRITER_BEAT_0,
            _GATE_BEAT_0,
            _PLAN_COMMITTED_1,
            _ROUTE_FIX_1,
            _HAND_OFF,
        ],
    )
    assert lines[-1] == _HAND_OFF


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
def test_an_answered_not_fixable_index_enters_answer_mode_without_launching(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _NOT_FIXABLE)
    question = f"Raised by: Phase G gates\n\n{_INDEX_1}\n"
    _write(worktree / _CLARIFICATIONS / "question_1.md", question)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Ship it.\n")
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_CONSUMED_OPEN, fixable=1))
    )
    assert outcome.kind == "handed_off"
    assert _argv(record) == []
    assert lines[0] == _ANSWER_MODE_1
    dispatches = _dispatches(tmp_path)
    assert dispatches[0][0] == "test-fix-plan-writer"
    assert dispatches[0][1].endswith(_PAIR_1)
    assert _nodes(outcome)[0] == "answer"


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


# Route 11 — G.2 "`FAIL` → re-dispatch the writer … per architecture findings", with no clause off
# answer mode, then the gate again on the next free review index.
def test_a_gate_fail_revises_then_gates_again(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    returns: dict[str, object] = {
        **_writer(_returned(_OPEN, fixable=1), _returned(_OPEN, fixable=1)),
        "architecture-reviewer": [{"return": {"outcome": "FAIL", "must_fix_count": 1}}],
    }
    outcome, lines = _drive(tmp_path, main, worktree, returns=returns)
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("handed_off", (), "G")
    assert _nodes(outcome) == ["write", "gate", "revise", "gate"]
    dispatches = _dispatches(tmp_path)
    assert [agent for agent, _ in dispatches] == [
        "test-fix-plan-writer",
        "architecture-reviewer",
        "test-fix-plan-writer",
        "architecture-reviewer",
    ]
    assert dispatches[0][1] == _WRITE_PROMPT
    assert dispatches[1][1].endswith("\niteration: 0")
    assert dispatches[2][1] == (
        f"Revise the test fix plan at {_INDEX_1} per architecture findings: "
        f"{_REVIEWS_1}review_0.md."
    )
    assert (worktree / _REVIEWS_1 / "review_0.md").is_file()
    assert dispatches[3][1].endswith("\niteration: 1")
    assert _in_order(
        lines,
        [
            _WRITER_BEAT_0,
            _GATE_BEAT_0,
            "[G · test-fix-plan · iter 1] → test-fix-plan-writer",
            "[G · test-fix-plan · arch · iter 1] → architecture-reviewer",
            _PLAN_COMMITTED_1,
            _ROUTE_FIX_1,
            _HAND_OFF,
        ],
    )


def _unfixable_round_one(tmp_path: Path) -> tuple[Path, Path, Path]:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.pending(_FAIL), fake_launcher.pending("pass")]
    )
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_NOT_FIXABLE, fixable=0))
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("park", (), None)
    assert _nodes(outcome) == ["write"]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _NOT_FIXABLE
    assert _calls(main) == [
        _PLAN_COMMIT.format(worktree=worktree),
        f"push --hold-workflows {worktree}",
    ]
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(_WRITER_PARK)
    assert f"Test fix plan: {_INDEX_1}\n" in question
    assert _committed_ledger(worktree) == _LEDGER
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == _LEDGER
    assert _in_order(
        lines,
        [
            f"[G · gates · round 1] {_FAIL}",
            _WRITER_BEAT_0,
            _PLAN_COMMITTED_1,
            "G: round 1's test fix plan has nothing the branch can fix",
            _PARKED,
        ],
    )
    assert lines[-1] == _PARKED

    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park")
    assert lines == [_G2_STILL_PARKED]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert [agent for agent, _ in _dispatches(tmp_path)] == ["test-fix-plan-writer"]
    assert _questions(worktree) == ["question_1.md"]

    _write(worktree / _CLARIFICATIONS / "answer_1.md", "It is the CI image; skip it.\n")
    return main, worktree, record


# Route 12 — G.3 "`fixable: 0` … park", left only by its answer, then G.0's answer arm; (a) the
# answer called for no code change, so G.5 re-runs the gates as round 2, which passes.
def test_a_fixable_zero_park_answered_with_no_code_change_reruns_as_round_two(
    tmp_path: Path,
) -> None:
    main, worktree, record = _unfixable_round_one(tmp_path)
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_CONSUMED_NOT_FIXABLE, fixable=0))
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("handed_off", (1,), None)
    assert _nodes(outcome) == ["answer"]
    agent, prompt = _dispatches(tmp_path)[-1]
    assert agent == "test-fix-plan-writer"
    assert prompt.endswith(_PAIR_1)
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _CONSUMED_NOT_FIXABLE
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_2"]
    assert _calls(main)[2:] == [
        _PLAN_COMMIT.format(worktree=worktree),
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --artifact ledger-flip --entry G",
        f"push --hold-workflows {worktree}",
    ]
    assert _committed_ledger(worktree) == _TICKED
    assert _in_order(
        lines,
        [
            _ANSWER_MODE_1,
            _WRITER_BEAT_0,
            _PLAN_COMMITTED_1,
            "G: round 1's answer called for no code change; the gates run again",
            "G: round 2 runs its gates",
            "[G · gates · round 2] pass",
            f"G: ledger entry G ticked: {_SHA} {_SUBJECT}",
        ],
    )


# Route 13 — the same park, (b) answered with a fix: the gate passes, G.3 commits it, and the open
# entry hands off at G with the pair consumed.
def test_a_fixable_zero_park_answered_with_a_fix_hands_off_at_g(tmp_path: Path) -> None:
    main, worktree, record = _unfixable_round_one(tmp_path)
    outcome, lines = _drive(
        tmp_path, main, worktree, returns=_writer(_returned(_CONSUMED_OPEN, fixable=1))
    )
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("handed_off", (1,), "G")
    assert _nodes(outcome) == ["answer", "gate"]
    agent, prompt = _dispatches(tmp_path)[1]
    assert agent == "test-fix-plan-writer"
    assert prompt.endswith(_PAIR_1)
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _CONSUMED_OPEN
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _calls(main)[2:] == [
        _PLAN_COMMIT.format(worktree=worktree),
        f"push --hold-workflows {worktree}",
    ]
    assert _committed_ledger(worktree) == _LEDGER
    assert _in_order(
        lines, [_ANSWER_MODE_1, _WRITER_BEAT_0, _GATE_BEAT_0, _PLAN_COMMITTED_1, _ROUTE_FIX_1]
    )
    assert lines[-1] == _HAND_OFF


# Route 14 — G.2 "`questions` → `<escalate>`"; off answer mode the park never names the index.
def test_a_writer_escalation_without_the_clause_parks_without_the_index(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    returns = _writer(_questions_return("Skip the flaky test?"))
    outcome, lines = _drive(tmp_path, main, worktree, returns=returns)
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("park", (), None)
    assert _dispatches(tmp_path) == [("test-fix-plan-writer", _WRITE_PROMPT)]
    question = _question(worktree, 1)
    assert question.startswith(_WRITER_PARK)
    assert "## Q1 — Skip the flaky test?\n" in question
    assert _INDEX_1 not in question
    assert _calls(main) == []
    assert lines[-1] == _PARKED


# Route 15 — the same escalation from answer mode names the index, so its answer returns there.
def test_an_answer_mode_escalation_parks_naming_the_index(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _NOT_FIXABLE)
    question = f"{_WRITER_PARK}\nTest fix plan: {_INDEX_1}\n"
    _write(worktree / _CLARIFICATIONS / "question_1.md", question)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Ask the platform team.\n")
    returns = _writer(_questions_return("Which team owns the CI image?"))
    outcome, lines = _drive(tmp_path, main, worktree, returns=returns)
    assert (outcome.kind, outcome.consumed, outcome.next_entry) == ("park", (), None)
    assert _nodes(outcome) == ["answer"]
    assert _argv(record) == []
    assert _questions(worktree) == ["question_1.md", "question_2.md"]
    raised = _question(worktree, 2)
    assert raised.startswith(_WRITER_PARK)
    assert f"Test fix plan: {_INDEX_1}\n" in raised
    assert "## Q1 — Which team owns the CI image?\n" in raised
    assert _calls(main) == []
    assert lines[-1] == _PARKED


# Route 16 — G.5 "`MAX_GATE_ROUNDS = 5`, counting gate runs": a fail at round 5 hands off at G for
# the engine session to escalate, with no G.2 dispatch and no commit.
def test_a_fail_at_the_round_cap_hands_off_at_g_with_no_dispatch(tmp_path: Path) -> None:
    fail_5 = "fail harness-runs/test_run_logs/feat_x/task_round_5.log"
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending(fail_5)])
    indices = [
        _write(worktree / f"harness-runs/test_fix_plans/feat_x_task_round_{j}.md", _DONE)
        for j in range(1, 5)
    ]
    commit(worktree, indices, "plant four complete rounds")
    commits = _commit_count(worktree)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), "G", ())
    assert _argv(record) == [f"{worktree} task_round_5"]
    assert _dispatches(tmp_path) == []
    assert _calls(main) == []
    assert _commit_count(worktree) == commits
    assert lines == [
        "G: round 5 runs its gates",
        "[G · gates · round 5] → run-test-suite.sh",
        f"[G · gates · round 5] {fail_5}",
        "G: round 5 failed at the cap of 5 gate runs; the engine session escalates from G.1",
        _HAND_OFF,
    ]


# Route 17 — an untracked round-1 index a killed drive left is no plan of this drive: it is
# removed before `write`, and the writer's own index is the one committed.
def test_an_untracked_draft_index_is_removed_before_write(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    _write(worktree / _INDEX_1, _DRAFT)
    outcome, lines = _drive(tmp_path, main, worktree, returns=_writer(_returned(_OPEN, fixable=1)))
    assert (outcome.kind, outcome.next_entry) == ("handed_off", "G")
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == _OPEN
    assert _in_order(
        lines,
        [
            f"[G · gates · round 1] {_FAIL}",
            f"G: removed {_INDEX_1}, which git does not track, before the test fix plan's dispatch",
            _WRITER_BEAT_0,
            _PLAN_COMMITTED_1,
        ],
    )
