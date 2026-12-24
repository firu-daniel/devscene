"""The rule this file exists to enforce: `host/run_gates_run.py` → `run_gates_row` drives the
`task_run_gates` row to one of its exits and acts on it — a pass ticks `G` and hands off with no
entry, whether the launcher or, on its `in-session`, the run copy's own suite ran the round; a
launcher refusal parks once, raised by `task_run_gates gates`, and starts no suite; a saved
unanswered park runs nothing; an answered one re-runs the launcher and is consumed; PAUSE mid-wait
tries to end the round and writes the `G` pause record; STOP and the kill switch mid-wait try to end
the round and halt; a push's `branch_gone` parks. An open `task_run_gates <node>` question parks
with nothing run; a writer's `questions` stop parks once, naming the index only under the
`Park answer:` clause; a round-1 not-fixable stop parks naming round 1's index, which its
answer then makes round 1's `answer` arm;
an answered pair raised by a graph node off the `answer` arm is consumed; a pending answer pair is
consumed only once G.3's commit lands; the launcher receives none of the flow host's Python
variables nor its `<venv>/bin` `PATH` entry, and the rest of the environment unchanged.
On an open round the driver runs the fix loop: the drive publishes and restores first; an
implementer's `blocker` parks once, naming the finding with its round and quoting the blocker; that
park's answer reaches the finding's next implementer and is consumed only once the finding's commit
lands, while one naming a closed finding is consumed as unread; a saved call of the loop is never
continued, the drive starting at `resolve`; an answered function park is, with nothing restored. A
`fail` at the round cap parks, naming the logs that exist, the latest index and the round's
`.commit` file.

The graph is the real `cli/templates/scripts/flows/task_run_gates.graph.json` and the plugin the
real `plugin/`, both read only. The worktree is a `git init` repository under `tmp_path` with its
own `devscene.config.json`; the main checkout's launcher is planted through
`fake_launcher.plant_launcher`, its commit wrapper is a stub that commits the `--plan` path when
given one, ticking the finding its `--id` names unless a planted `landed_wrong` file makes that one
call report no tick, its push script a stub printing a planted line, and its restore script a stub
reporting one restored file; the three log their argv to one `calls.log`, with
`PD_GATE_POLL_SECS=0`. Each agent is `fake_claude` behind `_SESSION`, which picks the agent's
scenario by its `--agent` value and first writes the files that scenario's `writes.json` names.
PAUSE, STOP and the kill switch are planted by the narrator when the gates heartbeat is narrated,
so each lands mid-wait. The process table is `_empty_process_table`, never the host's `ps`: the
fake launcher starts no supervisor. Every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test.

Deliberately not covered:
- The function nodes' own outcomes: `tests/test_run_gates.py`.
- The gate round's launch, wait and round-ending step: `tests/test_gate_round.py`.
- A failed call's park text: `tests/test_call_failures.py`.
- The fix loop's whole routes, end to end: `tests/test_run_gates_drive.py`.
"""

import asyncio
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Final

import pytest
from graphscene import Call, load_graph_file

import fake_launcher
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.gate_rounds import GateRound, resolve_gate_round
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates_run import (
    RunGatesOutcome,
    RunGatesRequest,
    run_gates_row,
)
from devscene_flow_host.host.walking import open_walker
from devscene_flow_host.records.review_park import ReviewParkPair
from fake_claude import plant
from fake_launcher import LauncherStep
from round_fixtures import commit, git
from session_events import init_event, result_event, return_block

_ROOT: Final = Path(__file__).resolve().parents[2]
_GRAPH: Final = _ROOT / "cli" / "templates" / "scripts" / "flows" / "task_run_gates.graph.json"
_PLUGIN_DIR: Final = _ROOT / "plugin"
_WRITER: Final = "test-fix-plan-writer"
_WRITER_TOOLS: Final = ("Read", "Write", "Edit", "Bash", "Glob", "Grep")
_INDEX_1: Final = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_NOT_FIXABLE: Final = "# Index\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
_INDEX_LINE: Final = f"Test fix plan: {_INDEX_1}"
_QUESTIONS: Final = {"outcome": "questions", "questions": ["Which suite owns the flake?"]}
_NOT_FIXABLE_RETURN: Final = {
    "outcome": "returned",
    "fix_plan_file": _INDEX_1,
    "fix_plan_dir": "harness-runs/test_fix_plans/feat_x_task_round_1/",
    "fixable": 0,
    "not_fixable": 1,
}
_UNFIXABLE_RAISER: Final = "Raised by: task_run_gates unfixable_push (script-driven planning)"
# Picks the agent's scenario directory by the `--agent` value, writes its `writes.json` files under
# the session's cwd, then becomes `fake_claude` with the executor's argv.
_SESSION: Final = (
    "import json, os, pathlib, sys\n"
    "rest = sys.argv[2:]\n"
    "agent = rest[rest.index('--agent') + 1].split(':')[-1]\n"
    "base = pathlib.Path(sys.argv[1]) / agent\n"
    "writes = base / 'writes.json'\n"
    "if writes.exists():\n"
    "    for rel, text in json.loads(writes.read_text(encoding='utf-8')).items():\n"
    "        path = pathlib.Path(rel)\n"
    "        path.parent.mkdir(parents=True, exist_ok=True)\n"
    "        path.write_text(text, encoding='utf-8')\n"
    "prefix = json.loads((base / 'prefix.json').read_text(encoding='utf-8'))\n"
    "os.execv(prefix[0], [*prefix, *rest])\n"
)
_STATE: Final = "harness-runs"
_BRANCH: Final = "feat_x"
_LEDGER_REL: Final = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER: Final = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_TICKED: Final = "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
_CLARIFICATIONS: Final = "harness-runs/clarifications/feat_x"
_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_HEARTBEAT: Final = "[G · gates · round 1] → run-test-suite.sh"
_FAIL: Final = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
_GONE: Final = "push-branch.sh: the remote no longer has feat_x"
_WRAPPER: Final = """import pathlib, subprocess, sys
args = sys.argv[1:]
sha = "0123456789abcdef0123456789abcdef01234567"
subject = "chore: Flow progress G for feat_x"
landed_wrong = pathlib.Path(__file__).with_name("landed_wrong")
if "--id" in args and landed_wrong.exists():
    landed_wrong.unlink()
elif "--plan" in args:
    repo, plan = args[args.index("--repo") + 1], args[args.index("--plan") + 1]
    git = ["git", "-C", repo, "-c", "user.name=r", "-c", "user.email=r@r"]
    git += ["-c", "commit.gpgsign=false"]
    subject = "chore: Test fix plan for feat_x"
    if "--id" in args:
        entry = f"**Finding {args[args.index('--id') + 1]}** — "
        index = pathlib.Path(repo, plan)
        text = index.read_text(encoding="utf-8")
        index.write_text(text.replace(f"[ ] {entry}", f"[x] {entry}"), encoding="utf-8")
        subject = "fix: A finding"
        print(f"plan_flipped: 1. [x] {entry}a")
    subprocess.run([*git, "add", "--", plan], check=True)
    subprocess.run([*git, "commit", "-q", "-m", subject], check=True)
    sha = subprocess.run(
        [*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
print(f"commit_sha: {sha}")
print(f"subject: {subject}")
print("files_committed: 1")
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _setup(
    tmp_path: Path, script: Sequence[LauncherStep], *, push_line: str = ""
) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    _write(
        worktree / "devscene.config.json",
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE,
                "scriptsDir": "scripts",
                "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
            }
        ),
    )
    _write(worktree / _LEDGER_REL, _LEDGER)
    git(worktree, "init", "-q", "-b", _BRANCH)
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    scripts = main / fake_launcher.SCRIPTS_DIR
    _write(scripts / "wrapper.py", _WRAPPER)
    wrapper = _write(
        scripts / "commit-on-branch.sh",
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'commit %s\\n\' "$*" >>"$here/calls.log"\n'
        f'exec "{sys.executable}" "$here/wrapper.py" "$@"\n',
    )
    wrapper.chmod(0o755)
    for name, verb, line in (
        ("push-branch.sh", "push", push_line),
        ("restore-run-copy.sh", "restore", "restored: 1 tracked, 0 untracked"),
    ):
        script_path = _write(
            scripts / name,
            "#!/usr/bin/env bash\n"
            'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
            f'printf \'{verb} %s\\n\' "$*" >>"$here/calls.log"\n'
            f"echo '{line}'\n",
        )
        script_path.chmod(0o755)
    return main, worktree, record


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


def _agent(
    tmp_path: Path,
    agent: str,
    document: Mapping[str, object],
    writes: Mapping[str, str] | None = None,
) -> None:
    directory = tmp_path / "agents" / agent
    directory.mkdir(parents=True, exist_ok=True)
    steps = [
        {"stdout": init_event(_WRITER_TOOLS)},
        {"stdout": result_event(return_block(document))},
    ]
    prefix = plant(directory, {"argv_file": str(directory / "argv.json"), "steps": steps})
    _write(directory / "prefix.json", json.dumps(list(prefix)))
    if writes is not None:
        _write(directory / "writes.json", json.dumps(dict(writes)))


def _drive(
    tmp_path: Path,
    main: Path,
    worktree: Path,
    *,
    on_heartbeat: Path | None = None,
    environ: Mapping[str, str] | None = None,
    venv: Path | None = None,
) -> tuple[RunGatesOutcome, list[str]]:
    lines: list[str] = []

    def narrate(line: str) -> None:
        lines.append(line)
        if on_heartbeat is not None and line == _HEARTBEAT:
            _write(on_heartbeat, "")

    scratch = tmp_path / "scratch"
    scratch.mkdir(exist_ok=True)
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
        environ={**(os.environ if environ is None else environ), "PD_GATE_POLL_SECS": "0"},
        read_process_table=_empty_process_table,
        plugin_dir=_PLUGIN_DIR,
        plugin_dir_added=False,
        command=(sys.executable, "-c", _SESSION, str(tmp_path / "agents")),
        shared_args=(),
        venv=venv,
        scratch=scratch,
    )
    return asyncio.run(run_gates_row(request)), lines


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _ledger(worktree: Path) -> str:
    return (worktree / _LEDGER_REL).read_text(encoding="utf-8")


def _question(worktree: Path, index: int) -> str:
    return (worktree / _CLARIFICATIONS / f"question_{index}.md").read_text(encoding="utf-8")


def _questions(worktree: Path) -> list[str]:
    return sorted(path.name for path in (worktree / _CLARIFICATIONS).glob("question_*.md"))


def _pause_progress(worktree: Path) -> str:
    return (worktree / _STATE / "PAUSE_PROGRESS.md").read_text(encoding="utf-8")


# --- End ----------------------------------------------------------------------------------------


def test_a_pass_ticks_g_and_hands_off_with_no_entry(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _ledger(worktree) == _TICKED
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert lines == [
        "G: round 1 runs its gates",
        _HEARTBEAT,
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} chore: Flow progress G for feat_x",
    ]


def test_the_launcher_receives_none_of_the_flow_hosts_python_environment(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    venv = tmp_path / "flow-host-venv"
    path = os.environ["PATH"]
    environ = {
        **os.environ,
        "VIRTUAL_ENV": str(venv),
        "UV_PROJECT_ENVIRONMENT": str(venv),
        "PYTHONPATH": str(tmp_path / "main-flow-host" / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHOME": str(tmp_path / "python-home"),
        "PATH": f"{venv / 'bin'}{os.pathsep}{path}",
        "GATES_UNRELATED": "kept as given",
    }
    outcome, _ = _drive(tmp_path, main, worktree, environ=environ, venv=venv)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    received = fake_launcher.received_environ(record)
    flow_host_variables = {
        "VIRTUAL_ENV",
        "UV_PROJECT_ENVIRONMENT",
        "PYTHONPATH",
        "PYTHONDONTWRITEBYTECODE",
        "PYTHONHOME",
    }
    assert flow_host_variables & received.keys() == set()
    assert received["PATH"] == path
    assert received["GATES_UNRELATED"] == "kept as given"


def test_an_unsandboxed_pass_ticks_g_and_hands_off_with_no_entry(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.in_session()])
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (), None)
    assert _ledger(worktree) == _TICKED
    assert (_argv(record), _argv(suite)) == ([f"{worktree} task_round_1"], ["task_round_1"])
    assert lines == [
        "G: round 1 runs its gates",
        _HEARTBEAT,
        "G: the main checkout's profile has the sandbox off; the driver runs task_round_1 "
        "unsandboxed",
        "[G · gates · round 1] pass",
        f"G: ledger entry G ticked: {_SHA} chore: Flow progress G for feat_x",
    ]


# --- parks --------------------------------------------------------------------------------------


def test_a_launcher_refusal_parks_raised_by_the_gates_node(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, [fake_launcher.pending("pass")])
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _argv(suite) == []
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert "launch-sandboxed-gates.sh: not a run copy" in question
    assert lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
    assert _ledger(worktree) == _LEDGER


def test_an_unanswered_saved_park_runs_nothing(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    _drive(tmp_path, main, worktree)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at gates is still unanswered; no node ran"]
    assert _argv(record) == [f"{worktree} task_round_1"]
    assert _questions(worktree) == ["question_1.md"]


def test_an_answered_park_reissues_the_launcher_and_is_consumed(tmp_path: Path) -> None:
    main, worktree, record = _setup(
        tmp_path, [fake_launcher.refuse("not a run copy"), fake_launcher.pending("pass")]
    )
    _drive(tmp_path, main, worktree)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Fixed.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_1", f"{worktree} task_round_1"]
    assert _ledger(worktree) == _TICKED


def test_an_engine_session_phase_g_pair_is_never_consumed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")])
    _write(worktree / _CLARIFICATIONS / "question_1.md", "Raised by: Phase G gates\n\nWhy?\n")
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Ship it.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome.consumed == ()


def test_a_push_branch_gone_parks(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")], push_line=_GONE)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert question.startswith("# Planning escalated at push (branch_gone)\n")
    assert "Raised by: push (script-driven planning)\n" in question
    assert lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"


# --- dispatch parks and answer pairs ------------------------------------------------------------


def _plant_answer_tree(worktree: Path) -> None:
    """Round 1's not-fixable index committed, and its park answered: G.0's `answer` arm."""
    commit(worktree, [_write(worktree / _INDEX_1, _NOT_FIXABLE)], "plant index")
    _write(
        worktree / _CLARIFICATIONS / "question_1.md",
        f"# Not fixable\n\n{_UNFIXABLE_RAISER}\n\nTest fix plan: {_INDEX_1}\n",
    )
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Fix it here.\n")


def test_an_open_dispatch_node_question_parks_with_nothing_run(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _write(
        worktree / _CLARIFICATIONS / "question_1.md",
        "# Asked\n\nRaised by: task_run_gates write (script-driven planning)\n\n## Q1 — Why?\n",
    )
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == ["PARKED: feat_x — the park at write is still unanswered; no node ran"]
    assert _argv(record) == []
    assert _questions(worktree) == ["question_1.md"]
    assert _ledger(worktree) == _LEDGER


def test_a_writer_questions_stop_with_no_index_parks_without_the_index_line(
    tmp_path: Path,
) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    _agent(tmp_path, _WRITER, _QUESTIONS)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(
        "# Phase G round 1: test-fix-plan-writer escalated (questions)\n\n"
        "Raised by: task_run_gates write (script-driven planning)\n"
    )
    assert "## Q1 — Which suite owns the flake?" in question
    assert str(worktree / "harness-runs/test_run_logs/feat_x/task_round_1.commit") in question
    assert "Test fix plan:" not in question
    assert lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"


def test_a_writer_questions_stop_on_an_answer_tree_names_the_index_and_holds_the_pair(
    tmp_path: Path,
) -> None:
    main, worktree, record = _setup(tmp_path, [])
    _plant_answer_tree(worktree)
    _agent(tmp_path, _WRITER, _QUESTIONS)
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _argv(record) == []
    question = _question(worktree, 2)
    assert question.startswith("# Phase G round 1: test-fix-plan-writer escalated (questions)\n")
    assert f"\n{_INDEX_LINE}\n" in question


def test_a_round_one_not_fixable_stop_parks_naming_round_one(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    _agent(tmp_path, _WRITER, _NOT_FIXABLE_RETURN, {_INDEX_1: _NOT_FIXABLE})
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert question.startswith(
        "# Phase G round 1: nothing on the test fix plan is the branch's to fix\n\n"
        "Raised by: task_run_gates unfixable_push (script-driven planning)\n"
    )
    assert "\nTest fix plan: harness-runs/test_fix_plans/feat_x_task_round_1.md\n" in question
    assert lines[-1] == "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Fix it here.\n")
    assert resolve_gate_round(worktree, _STATE, _BRANCH, "task") == GateRound(
        1,
        "answer",
        (
            ReviewParkPair(
                1,
                "harness-runs/clarifications/feat_x/question_1.md",
                "harness-runs/clarifications/feat_x/answer_1.md",
            ),
        ),
    )


def test_an_answered_dispatch_node_pair_on_a_run_tree_is_consumed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")])
    _write(
        worktree / _CLARIFICATIONS / "question_1.md",
        "# Asked\n\nRaised by: task_run_gates write (script-driven planning)\n\n## Q1 — Why?\n",
    )
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Because.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)


def test_a_pending_answer_pair_is_consumed_once_g3_lands(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_answer_tree(worktree)
    answered = (
        _NOT_FIXABLE + "\nPark answer consumed: harness-runs/clarifications/feat_x/answer_1.md\n"
    )
    _agent(tmp_path, _WRITER, _NOT_FIXABLE_RETURN, {_INDEX_1: answered})
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert _argv(record) == [f"{worktree} task_round_2"]
    assert git(worktree, "show", f"HEAD:{_INDEX_1}") == answered


# --- the fix loop -------------------------------------------------------------------------------

_IMPLEMENTER: Final = "layer-implementer"
_OPEN_PLAN: Final = (
    "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
    "1. [ ] **Finding 1** — a _(layer: general)_\n\n## Must Fix\n\n### 1. a\n"
)
_SECOND_OPEN_PLAN: Final = (
    "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
    "1. [x] **Finding 1** — a _(layer: general)_\n2. [ ] **Finding 2** — b _(layer: general)_\n\n"
    "## Must Fix\n\n### 1. a\n\n### 2. b\n"
)
_BLOCKED: Final = {"outcome": "blocker", "blocker": "the fixture's owner is unknown"}
_PARKED: Final = "PARKED: feat_x — 1 question(s) at harness-runs/clarifications/feat_x/"
_PUBLISHED: Final = "publish: pushed"
_RESTORED: Final = "restored: 1 tracked, 0 untracked"
_FIX_LINE: Final = "G: round 1's test fix plan has open findings; the driver fixes them"
_ITEM_1_BEAT: Final = "[G · Item 1 · general · iter 0] → layer-implementer"


def _calls(main: Path) -> list[str]:
    log = main / fake_launcher.SCRIPTS_DIR / "calls.log"
    return log.read_text(encoding="utf-8").splitlines()


def _plant_index(worktree: Path, text: str) -> None:
    commit(worktree, [_write(worktree / _INDEX_1, text)], "plant index")


def _prompt(tmp_path: Path) -> str:
    argv: list[str] = json.loads(
        (tmp_path / "agents" / _IMPLEMENTER / "argv.json").read_text(encoding="utf-8")
    )
    return argv[argv.index("-p") + 1]


def _blocked_park(tmp_path: Path) -> tuple[Path, Path, RunGatesOutcome, list[str]]:
    """Round 1 open on one finding, whose implementer returned `blocker`; round 2 would pass."""
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN_PLAN)
    _agent(tmp_path, _IMPLEMENTER, _BLOCKED)
    outcome, lines = _drive(tmp_path, main, worktree)
    return main, worktree, outcome, lines


def test_an_implementer_blocker_parks_naming_the_finding_and_its_round(tmp_path: Path) -> None:
    main, worktree, outcome, lines = _blocked_park(tmp_path)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == [_PUBLISHED, _RESTORED, _FIX_LINE, _ITEM_1_BEAT, _PARKED]
    assert _calls(main) == [f"push --hold-workflows {worktree}", f"restore {worktree}"]
    assert _questions(worktree) == ["question_1.md"]
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates implement (script-driven planning)\n" in question
    assert (
        "The G loop escalated at `implement`, reason `blocker`, on Finding 1 of gate round 1.\n"
    ) in question
    assert "~~~~text\nthe fixture's owner is unknown\n~~~~\n" in question


def test_an_answered_finding_park_reaches_the_implementer_and_is_consumed_on_its_commit(
    tmp_path: Path,
) -> None:
    main, worktree, _, _ = _blocked_park(tmp_path)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "The cli team owns it.\n")
    _agent(tmp_path, _IMPLEMENTER, {"outcome": "implemented"})
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    prompt = _prompt(tmp_path)
    assert "context_notes: answered escalation of Finding 1 of gate round 1 — " in prompt
    assert "\nThe cli team owns it.\n" in prompt
    assert (
        f"commit --repo {worktree} --unit review_item --plan {_INDEX_1} --id 1 --require-work"
    ) in _calls(main)
    assert _ledger(worktree) == _TICKED


def test_an_answered_finding_park_is_kept_when_the_finding_blocks_again(tmp_path: Path) -> None:
    main, worktree, _, _ = _blocked_park(tmp_path)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "The cli team owns it.\n")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert "\nThe cli team owns it.\n" in _prompt(tmp_path)
    assert _questions(worktree) == ["question_1.md", "question_2.md"]


def test_an_answered_pair_naming_a_closed_finding_is_consumed_as_unread(tmp_path: Path) -> None:
    main, worktree, _, _ = _blocked_park(tmp_path)
    _write(worktree / _CLARIFICATIONS / "answer_1.md", "The cli team owns it.\n")
    _plant_index(worktree, _SECOND_OPEN_PLAN)
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (1,), None)
    assert "The cli team owns it." not in _prompt(tmp_path)
    assert "on Finding 2 of gate round 1.\n" in _question(worktree, 2)


def test_a_saved_loop_call_on_the_fix_arm_starts_again_at_resolve(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [])
    _plant_index(worktree, _OPEN_PLAN)
    walker = open_walker(worktree, _BRANCH, load_graph_file(_GRAPH))
    walker.start("resolve")
    walker.next("fix", "resolve")
    walker.next("next", "pick")
    walker.next("implemented", "implement")
    saved = walker.next("last_layer", "advance")
    assert isinstance(saved, Call)
    assert saved.node == "commit"
    _agent(tmp_path, _IMPLEMENTER, _BLOCKED)
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert lines == [_PUBLISHED, _RESTORED, _FIX_LINE, _ITEM_1_BEAT, _PARKED]
    assert _calls(main) == [f"push --hold-workflows {worktree}", f"restore {worktree}"]
    assert _argv(record) == []


def test_an_answered_landed_wrong_commit_is_re_run_alone_with_nothing_restored(
    tmp_path: Path,
) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending("pass")])
    _plant_index(worktree, _OPEN_PLAN)
    _agent(tmp_path, _IMPLEMENTER, {"outcome": "implemented"})
    _write(main / fake_launcher.SCRIPTS_DIR / "landed_wrong", "")
    outcome, _ = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    assert "Raised by: task_run_gates commit (script-driven planning)\n" in _question(worktree, 1)
    first = len(_calls(main))

    _write(worktree / _CLARIFICATIONS / "answer_1.md", "Continue.\n")
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("handed_off", (1,), None)
    assert lines[:2] == [_PUBLISHED, "restore: kept for an answered function-node park"]
    assert lines[2].startswith("Item 1 committed: ")
    assert _ITEM_1_BEAT not in lines
    assert _calls(main)[first : first + 3] == [
        f"push --hold-workflows {worktree}",
        f"commit --repo {worktree} --unit review_item --plan {_INDEX_1} --id 1 --require-work",
        f"push --hold-workflows {worktree}",
    ]
    assert f"restore {worktree}" not in _calls(main)[first:]


def test_a_fail_at_the_round_cap_parks_naming_the_logs_that_exist(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(_FAIL)])
    for j in range(1, 5):
        index = worktree / f"harness-runs/test_fix_plans/feat_x_task_round_{j}.md"
        commit(worktree, [_write(index, "1. [x] **Finding 1** — a\n")], f"plant round {j}")
    lane = "harness-runs/test_run_logs/feat_x"
    for j in (1, 5):
        _write(worktree / lane / f"task_round_{j}.log", "failed\n")
    outcome, lines = _drive(tmp_path, main, worktree)
    assert outcome == RunGatesOutcome("park", (), None)
    question = _question(worktree, 1)
    assert "Raised by: task_run_gates gates (script-driven planning)\n" in question
    assert f"- `{lane}/task_round_1.log`\n- `{lane}/task_round_5.log`\n" in question
    assert "task_round_2.log" not in question
    assert "Latest test fix plan: harness-runs/test_fix_plans/feat_x_task_round_4.md\n" in question
    assert str(worktree / lane / "task_round_5.commit") in question
    assert lines[-1] == _PARKED


# --- halts mid-wait -----------------------------------------------------------------------------


def test_pause_mid_wait_tries_to_end_the_round_and_writes_the_g_pause(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=worktree / _STATE / "PAUSE")
    assert outcome == RunGatesOutcome("pause", (), None)
    assert _argv(record) == [f"{worktree} task_round_1"]
    progress = _pause_progress(worktree)
    assert "- phase: G\n- next step: call resolve\n" in progress
    assert lines[-1] == "PAUSED: feat_x — G"
    assert _ledger(worktree) == _LEDGER


def _halted(
    tmp_path: Path, plant: Callable[[Path, Path], Path]
) -> tuple[RunGatesOutcome, list[str], Path]:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending()])
    outcome, lines = _drive(tmp_path, main, worktree, on_heartbeat=plant(main, worktree))
    return outcome, lines, record


def test_stop_mid_wait_is_stop(tmp_path: Path) -> None:
    outcome, lines, record = _halted(tmp_path, lambda _, worktree: worktree / _STATE / "STOP")
    assert outcome == RunGatesOutcome("stop", (), None)
    assert lines[-2] == "G: STOP during task_round_1: no round in flight to end"
    assert lines[-1] == (
        "Halted by STOP file at harness-runs/STOP. Delete the file and re-run "
        "/devscene:branch-start-plan-autonomous to continue."
    )
    assert len(_argv(record)) == 1


def test_the_kill_switch_mid_wait_is_kill_switch(tmp_path: Path) -> None:
    outcome, lines, record = _halted(tmp_path, lambda main, _: main / _STATE / "AUTONOMOUS_STOP")
    assert outcome == RunGatesOutcome("kill_switch", (), None)
    assert lines[-2] == "G: AUTONOMOUS_STOP during task_round_1: no round in flight to end"
    assert lines[-1] == (
        f"halted: the global kill switch {tmp_path / 'main' / _STATE / 'AUTONOMOUS_STOP'} "
        "is present"
    )
    assert len(_argv(record)) == 1
