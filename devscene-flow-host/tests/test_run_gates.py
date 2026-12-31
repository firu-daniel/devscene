"""The rule this file exists to enforce: `RunGatesFunctions` derives the gate round from the tree on
every call; `resolve_gate_round` answers `run`, `answer` or `fix` with G's narrated line per
arm; `run_gate_round` maps the gate round's three results to `passed` / `failed` / `interrupted`, a
`fail` at the round cap to `round_cap` however the round was started, a launcher or suite refusal to
`Failed("agent", …)`, and a non-`run` arm to `interrupted` without launching;
`commit_test_fix_plan` makes G.3's one
`--unit review_plan_file` commit, answers `unfixable` for a landed index with no readiness entry and
no `Park answer consumed:` line and `committed` otherwise, refuses a missing index before calling
the wrapper, names the leave-out list it is given, reads an already-landed commit as landed, and
calls `on_plan_committed` once per
landed commit; `flip_run_gates` refuses a round with no `pass` verdict before touching the ledger,
and otherwise ticks `G` and makes one unpushed `--artifact ledger-flip --entry G` commit;
`pick_entry`, `advance_layer` and `commit_entry` run over the open round's index through the given
fix loop, fail without one, and with no open finding answer `done`, a failure and `no_work`; a
`pick_entry` that finds no readiness entry on the `fix` arm fails instead of answering `done`;
`check_review_limit` answers through a reviewed fix loop on the `fix` arm and fails on any other;
and `RUN_GATES_FUNCTIONS` binds exactly the nine function names the two Run gates graphs use. With
a user-review round's `gate_key` and `entry`, every round, label, plan and review folder is that
key's, the flip ticks and commits that entry, `fix` narrates `FIX_LINE`, and a `task` index or lane
beside them is neither read nor changed.

The worktree is a `git init` repository under `tmp_path`, the main checkout's launcher is planted
through `fake_launcher.plant_launcher` and its commit wrapper is a stub logging its argv, with
`PD_GATE_POLL_SECS=0`; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- `push_branch`: its mapping is `host/planning_functions.py` → `push_outcome`'s, asserted by
  `tests/test_planning_functions.py`.
- The loop functions' own outcomes past the routing here: `tests/test_entry_loop.py`.
- The gate round's launch, wait and round-ending step: `tests/test_gate_round.py`.
"""

import asyncio
import json
import os
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Failed, NodeResult, load_graph_file

import fake_launcher
from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.fix_loop import GateFixLoop, fix_answers, review_gate_fix_row
from devscene_flow_host.host.gate_round import GateRoundRequest, ProcessTable
from devscene_flow_host.host.layer_reviews import LayerReviews
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.run_gates import (
    RUN_GATES_EXEMPT,
    RUN_GATES_FUNCTIONS,
    RunGatesFunctions,
)
from devscene_flow_host.records.gate_lane import gate_lane_dir
from fake_launcher import LauncherStep
from round_fixtures import commit, git

_GRAPH = load_graph_file(
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_run_gates.graph.json"
)
_STATE = "harness-runs"
_BRANCH = "feat_x"
_INDEX_1 = "harness-runs/test_fix_plans/feat_x_task_round_1.md"
_INDEX_2 = "harness-runs/test_fix_plans/feat_x_task_round_2.md"
_REVIEWS_1 = "harness-runs/test_fix_plan_reviews/feat_x_task_round_1/"
_OPEN = "# Index\n\nEach entry opens `[ ]`.\n\n1. [ ] **Fix 1** — a\n"
_NOT_FIXABLE = "# Index\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
_CONSUMED = (
    _NOT_FIXABLE + "\nPark answer consumed: harness-runs/clarifications/feat_x/answer_1.md\n"
)
_READINESS = "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
_SUBJECT = "chore: Flow progress G for feat_x"
_LEDGER_REL = "harness-runs/flow_progress/feat_x_progress.md"
_LEDGER = "# Flow progress\n\n- [x] C. Code review\n- [ ] G.      Run gates passed\n"
_SHA = "0123456789abcdef0123456789abcdef01234567"
_HEARTBEAT = "[G · gates · round 1] → run-test-suite.sh"
_WRAPPER = """import pathlib, sys
here = pathlib.Path(sys.argv[0]).parent
status = int((here / "status.txt").read_text())
if status == 0:
    print("commit_sha: 0123456789abcdef0123456789abcdef01234567")
    print("subject: chore: Flow progress G for feat_x")
    print("files_committed: 1")
    if "--id" in sys.argv:
        id = sys.argv[sys.argv.index("--id") + 1]
        print("plan_flipped: 1. [x] **Finding " + id + "** \\u2014 a")
sys.exit(status)
"""


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _setup(
    tmp_path: Path, script: Sequence[LauncherStep] = (), *, status: int = 0
) -> tuple[Path, Path, Path]:
    main = tmp_path / "main"
    worktree = tmp_path / "copy"
    (worktree / _STATE).mkdir(parents=True)
    git(worktree, "init", "-q", "-b", _BRANCH)
    record = fake_launcher.plant_launcher(main, worktree, _STATE, _BRANCH, script)
    scripts = main / fake_launcher.SCRIPTS_DIR
    (scripts / "wrapper.py").write_text(_WRAPPER, encoding="utf-8")
    (scripts / "status.txt").write_text(str(status), encoding="utf-8")
    wrapper = scripts / "commit-on-branch.sh"
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
        f'exec "{sys.executable}" "$here/wrapper.py" "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return main, worktree, record


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _verdict(worktree: Path, line: str) -> None:
    lane = gate_lane_dir(worktree, _STATE, _BRANCH)
    lane.mkdir(parents=True, exist_ok=True)
    (lane / "task_round_1.verdict").write_text(f"{line}\n", encoding="utf-8")


async def _empty_process_table(request: GateRoundRequest) -> ProcessTable:
    return ProcessTable(exit=0, stdout="")


def _run(
    main: Path,
    worktree: Path,
    node: str,
    function: str,
    on_plan_committed: Callable[[], None] = lambda: None,
    *,
    with_fix_loop: bool = False,
    leave_out: Callable[[], str | None] = lambda: None,
) -> tuple[NodeResult, list[str]]:
    lines: list[str] = []
    observations = Observations()
    fix_loop = GateFixLoop(
        repo_root=worktree,
        main_repo=main,
        state_dir=_STATE,
        branch=_BRANCH,
        observations=observations,
        narrate=lines.append,
        answers=fix_answers((), _GRAPH, repo_root=worktree),
    )
    functions = RunGatesFunctions(
        repo_root=worktree,
        main_repo=main,
        state_dir=_STATE,
        branch=_BRANCH,
        narrate=lines.append,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        observations=observations,
        read_process_table=_empty_process_table,
        on_plan_committed=on_plan_committed,
        fix_loop=fix_loop if with_fix_loop else None,
        leave_out=leave_out,
    )
    call = Call(node, function, MappingProxyType({}), MappingProxyType({}), (), ())
    return asyncio.run(functions.run(call)), lines


def _argv(record: Path) -> list[str]:
    return record.read_text(encoding="utf-8").splitlines()


def _wrapper_calls(main: Path) -> list[str]:
    log = main / fake_launcher.SCRIPTS_DIR / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


# --- the tables ---------------------------------------------------------------------------------


def test_the_table_binds_exactly_the_graphs_nine_functions() -> None:
    assert dict(RUN_GATES_FUNCTIONS) == {
        "resolve_gate_round": "run",
        "run_gate_round": "passed",
        "flip_run_gates": "committed",
        "push_branch": "pushed",
        "commit_test_fix_plan": "committed",
        "pick_entry": "next",
        "advance_layer": "last_layer",
        "commit_entry": "committed",
        "check_review_limit": "within",
    }
    assert RUN_GATES_EXEMPT == frozenset({"run_gate_round"})


def test_an_unknown_function_is_a_value_error(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    with pytest.raises(ValueError) as raised:
        _run(main, worktree, "x", "flip_ledger")
    assert str(raised.value) == "RunGatesFunctions provides no function 'flip_ledger'"


# --- resolve_gate_round -------------------------------------------------------------------------


def test_resolve_with_no_index_runs_round_one(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    result, lines = _run(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("run")
    assert lines == ["G: round 1 runs its gates"]


def _plant_answered_park(worktree: Path) -> None:
    _write(
        worktree,
        "harness-runs/clarifications/feat_x/question_1.md",
        f"Raised by: Phase G gates\n\n{_INDEX_1}\n",
    )
    _write(worktree, "harness-runs/clarifications/feat_x/answer_1.md", "Ship it.\n")


def test_resolve_pending_an_answer_answers_answer(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _NOT_FIXABLE)], "plant index")
    _plant_answered_park(worktree)
    result, lines = _run(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("answer")
    assert lines == [
        "G: round 1 is pending an answer; the driver writes its test fix plan in answer mode"
    ]


def test_resolve_with_open_findings_answers_fix(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _OPEN)], "plant index")
    result, lines = _run(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("fix")
    assert lines == ["G: round 1's test fix plan has open findings; the driver fixes them"]


# --- run_gate_round -----------------------------------------------------------------------------


def test_a_pass_is_passed(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    result, lines = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("passed")
    assert lines == [_HEARTBEAT, "[G · gates · round 1] pass"]
    assert _argv(record) == [f"{worktree} task_round_1"]


def test_a_fail_is_failed(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat_x/task_round_1.log"
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending(fail)])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("failed")


def _complete_rounds(worktree: Path, count: int) -> None:
    indices = [
        _write(worktree, f"harness-runs/test_fix_plans/feat_x_task_round_{n}.md", _NOT_FIXABLE)
        for n in range(1, count + 1)
    ]
    commit(worktree, indices, "plant complete indices")


def test_a_fail_at_the_round_cap_is_round_cap(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat_x/task_round_5.log"
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending(fail)])
    _complete_rounds(worktree, 4)
    result, lines = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("round_cap")
    assert _argv(record) == [f"{worktree} task_round_5"]
    assert lines[-1] == "G: round 5 failed at the round cap of 5; the run parks"


def test_a_fail_below_the_round_cap_is_failed(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat_x/task_round_4.log"
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending(fail)])
    _complete_rounds(worktree, 3)
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("failed")
    assert _argv(record) == [f"{worktree} task_round_4"]


def test_an_unsandboxed_pass_is_passed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, [fake_launcher.pending("pass")])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("passed")
    assert _argv(suite) == ["task_round_1"]


def test_an_unsandboxed_fail_at_the_round_cap_is_round_cap(tmp_path: Path) -> None:
    fail = "fail harness-runs/test_run_logs/feat_x/task_round_5.log"
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    suite = fake_launcher.plant_suite(worktree, _STATE, _BRANCH, [fake_launcher.pending(fail)])
    _complete_rounds(worktree, 4)
    result, lines = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("round_cap")
    assert _argv(suite) == ["task_round_5"]
    assert lines[-1] == "G: round 5 failed at the round cap of 5; the run parks"


def test_a_suite_refusal_is_an_agent_failure(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.in_session()])
    fake_launcher.plant_suite(worktree, _STATE, _BRANCH, [fake_launcher.refuse("no config")])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Failed("agent", "run-test-suite.sh: no config")


def test_a_stop_is_interrupted(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.pending()])
    (worktree / _STATE / "STOP").write_text("", encoding="utf-8")
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("interrupted")


def test_a_refusal_is_an_agent_failure(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, [fake_launcher.refuse("not a run copy")])
    result, _ = _run(main, worktree, "gates", "run_gate_round")
    assert result == Failed("agent", "launch-sandboxed-gates.sh: not a run copy")


def test_a_fix_arm_is_interrupted_and_never_launches(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    commit(worktree, [_write(worktree, _INDEX_1, _OPEN)], "plant index")
    result, lines = _run(main, worktree, "gates", "run_gate_round")
    assert result == Completed("interrupted")
    assert lines == []
    assert _argv(record) == []


# --- commit_test_fix_plan -----------------------------------------------------------------------


def _plan_commit(worktree: Path) -> str:
    return f"--repo {worktree} --unit review_plan_file --plan {_INDEX_1} --extra {_REVIEWS_1}"


def _commit_plan(main: Path, worktree: Path) -> tuple[NodeResult, list[str], list[None]]:
    calls: list[None] = []
    result, lines = _run(
        main, worktree, "commit_plan", "commit_test_fix_plan", lambda: calls.append(None)
    )
    return result, lines, calls


def test_a_plan_with_an_open_entry_is_committed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _INDEX_1, _OPEN)
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Completed("committed")
    assert _wrapper_calls(main) == [_plan_commit(worktree)]
    assert lines == [f"G: round 1's test fix plan committed: {_SHA} {_SUBJECT}"]
    assert len(calls) == 1


def test_a_leave_out_list_is_asked_once_and_named_in_the_plans_commit(tmp_path: Path) -> None:
    """With none given the call names no list: `_run_review`'s commit."""
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _INDEX_1, _OPEN)
    asked: list[None] = []

    def leave_out() -> str:
        asked.append(None)
        return "harness-runs/left"

    result, _ = _run(main, worktree, "commit_plan", "commit_test_fix_plan", leave_out=leave_out)
    assert result == Completed("committed")
    assert _wrapper_calls(main) == [
        f"--repo {worktree} --unit review_plan_file --plan {_INDEX_1} "
        f"--leave-out harness-runs/left --extra {_REVIEWS_1}"
    ]
    assert len(asked) == 1


def test_a_plan_with_no_entry_and_no_clause_is_unfixable(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _INDEX_1, _NOT_FIXABLE)
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Completed("unfixable")
    assert _wrapper_calls(main) == [_plan_commit(worktree)]
    assert lines == [f"G: round 1's test fix plan committed: {_SHA} {_SUBJECT}"]
    assert len(calls) == 1


def test_an_answer_mode_plan_with_no_entry_is_committed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _NOT_FIXABLE)], "plant index")
    _plant_answered_park(worktree)
    _write(worktree, _INDEX_1, _CONSUMED)
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Completed("committed")
    assert _wrapper_calls(main) == [_plan_commit(worktree)]
    assert lines == [f"G: round 1's test fix plan committed: {_SHA} {_SUBJECT}"]
    assert len(calls) == 1


def test_a_missing_plan_fails_before_the_wrapper(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Failed(
        "agent",
        f"commit_test_fix_plan at 'commit_plan': round 1 has no test fix plan at {_INDEX_1}",
    )
    assert _wrapper_calls(main) == []
    assert lines == []
    assert calls == []


def test_nothing_to_commit_on_a_committed_plan_reads_landed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, status=3)
    commit(worktree, [_write(worktree, _INDEX_1, _OPEN)], "plant index")
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Completed("committed")
    assert _wrapper_calls(main) == [_plan_commit(worktree)]
    assert lines == ["G: round 1's test fix plan committed: not reported"]
    assert len(calls) == 1


def test_nothing_to_commit_on_an_uncommitted_plan_is_landed_wrong(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, status=3)
    _write(worktree, _INDEX_1, _OPEN)
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Completed(
        "landed_wrong",
        f"{_INDEX_1}: the wrapper reported nothing to commit, but the index is not committed",
    )
    assert lines == []
    assert calls == []


def test_a_rerun_after_an_unfixable_commit_landed_reads_the_previous_round(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _NOT_FIXABLE)], "plant index")
    result, lines, calls = _commit_plan(main, worktree)
    assert result == Completed("unfixable")
    assert _wrapper_calls(main) == []
    assert lines == ["G: round 1's test fix plan committed: not reported"]
    assert len(calls) == 1


# --- the fix loop's functions -------------------------------------------------------------------


def _plant_findings(worktree: Path, rel: str, entries: str) -> None:
    _write(
        worktree,
        "devscene.config.json",
        json.dumps(
            {
                "defaultBranch": "main",
                "stateDir": _STATE,
                "scriptsDir": "scripts",
                "layers": [{"name": "general", "path": ".", "conventions": "g.md"}],
            }
        ),
    )
    commit(worktree, [_write(worktree, rel, f"{_READINESS}{entries}\n")], f"plant {rel}")


def test_pick_on_an_open_round_one_is_next(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: general)_")
    result, lines = _run(main, worktree, "pick", "pick_entry", with_fix_loop=True)
    assert result == Completed("next")
    assert lines == []


def test_pick_takes_the_open_round_not_a_complete_one(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [x] **Finding 1** — a _(layer: general)_")
    _plant_findings(worktree, _INDEX_2, "1. [ ] **Finding 4** — b _(layer: general)_")
    picked, _ = _run(main, worktree, "pick", "pick_entry", with_fix_loop=True)
    assert picked == Completed("next")

    # An untagged entry is refused by name, which shows the index the pick read.
    _write(worktree, _INDEX_2, f"{_READINESS}1. [ ] **Finding 4** — b\n")
    refused, _ = _run(main, worktree, "pick", "pick_entry", with_fix_loop=True)
    assert refused == Failed("agent", f"Item 1 in {_INDEX_2} carries no layer tag")


def test_advance_on_an_open_finding_is_last_layer(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: general)_")
    result, _ = _run(main, worktree, "advance", "advance_layer", with_fix_loop=True)
    assert result == Completed("last_layer")


def test_commit_on_an_open_finding_calls_the_wrapper_for_its_round(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [x] **Finding 1** — a _(layer: general)_")
    _plant_findings(worktree, _INDEX_2, "1. [ ] **Finding 4** — b _(layer: general)_")
    result, lines = _run(main, worktree, "commit", "commit_entry", with_fix_loop=True)
    assert result == Completed("committed")
    # A drive entered past `pick` requires work.
    assert _wrapper_calls(main) == [
        f"--repo {worktree} --unit review_item --plan {_INDEX_2} --id 4 --require-work"
    ]
    assert lines == [f"Item 1 committed: {_SHA} {_SUBJECT}"]


@pytest.mark.parametrize(
    ("node", "function", "expected"),
    [
        ("pick", "pick_entry", Completed("done")),
        ("commit", "commit_entry", Completed("no_work")),
        (
            "advance",
            "advance_layer",
            Failed("agent", "advance_layer at 'advance': round 2 has no open finding"),
        ),
    ],
)
def test_a_loop_function_with_no_open_finding(
    tmp_path: Path, node: str, function: str, expected: NodeResult
) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [x] **Finding 1** — a _(layer: general)_")
    result, lines = _run(main, worktree, node, function, with_fix_loop=True)
    assert result == expected
    assert lines == []
    assert _wrapper_calls(main) == []


@pytest.mark.parametrize(
    ("node", "function", "message"),
    [
        ("pick", "pick_entry", "pick_entry at 'pick': no fix loop was given"),
        ("limit", "check_review_limit", "check_review_limit at 'limit': no fix loop was given"),
        ("advance", "advance_layer", "advance_layer at 'advance': no fix loop was given"),
        ("commit", "commit_entry", "commit_entry at 'commit': no fix loop was given"),
    ],
)
def test_an_open_finding_with_no_fix_loop_fails(
    tmp_path: Path, node: str, function: str, message: str
) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [ ] **Finding 1** — a _(layer: general)_")
    result, lines = _run(main, worktree, node, function)
    assert result == Failed("agent", message)
    assert lines == []
    assert _wrapper_calls(main) == []


def test_pick_fails_on_an_open_entry_the_readiness_list_does_not_hold(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _INDEX_1, "1. [ ] **Fix 1** — a")
    result, _ = _run(main, worktree, "pick", "pick_entry", with_fix_loop=True)
    assert result == Failed(
        "agent",
        f"pick_entry at 'pick': {_INDEX_1} has an open entry its readiness list does not hold",
    )


# --- flip_run_gates -----------------------------------------------------------------------------


def test_flip_with_no_pass_verdict_fails_and_leaves_the_ledger(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _LEDGER_REL, _LEDGER)
    _verdict(worktree, "fail harness-runs/test_run_logs/feat_x/task_round_1.log")
    result, lines = _run(main, worktree, "flip", "flip_run_gates")
    assert result == Failed("agent", "flip_run_gates at 'flip': round 1 has no pass verdict")
    assert lines == []
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == _LEDGER
    assert _wrapper_calls(main) == []


def test_flip_with_a_pass_ticks_g_and_commits_it(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _write(worktree, _LEDGER_REL, _LEDGER)
    _verdict(worktree, "pass")
    result, lines = _run(main, worktree, "flip", "flip_run_gates")
    assert result == Completed("committed")
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == (
        "# Flow progress\n\n- [x] C. Code review\n- [x] G.      Run gates passed\n"
    )
    assert _wrapper_calls(main) == [f"--repo {worktree} --artifact ledger-flip --entry G"]
    assert lines == [f"G: ledger entry G ticked: {_SHA} chore: Flow progress G for feat_x"]


# --- a user-review round's gate key and ledger entry --------------------------------------------

_REVIEW_INDEX_1 = "harness-runs/test_fix_plans/feat_x_review_2_round_1.md"
_REVIEW_REVIEWS_1 = "harness-runs/test_fix_plan_reviews/feat_x_review_2_round_1/"


def _review_row(j: int) -> LoopRow:
    return review_gate_fix_row(2, j)


def _run_review(
    main: Path, worktree: Path, node: str, function: str, *, with_fix_loop: bool = False
) -> tuple[NodeResult, list[str]]:
    lines: list[str] = []
    observations = Observations()

    def reviews(row: LoopRow) -> LayerReviews:
        return LayerReviews(
            row,
            repo_root=worktree,
            state_dir=_STATE,
            branch=_BRANCH,
            cap=5,
            answered_after=lambda _unit, _layer: -1,
        )

    fix_loop = GateFixLoop(
        repo_root=worktree,
        main_repo=main,
        state_dir=_STATE,
        branch=_BRANCH,
        observations=observations,
        narrate=lines.append,
        answers=fix_answers((), _GRAPH, repo_root=worktree),
        gate_key="review_2",
        row=_review_row,
        reviews=reviews,
    )
    functions = RunGatesFunctions(
        repo_root=worktree,
        main_repo=main,
        state_dir=_STATE,
        branch=_BRANCH,
        narrate=lines.append,
        environ={**os.environ, "PD_GATE_POLL_SECS": "0"},
        observations=observations,
        read_process_table=_empty_process_table,
        fix_loop=fix_loop if with_fix_loop else None,
        gate_key="review_2",
        entry="RG",
    )
    call = Call(node, function, MappingProxyType({}), MappingProxyType({}), (), ())
    return asyncio.run(functions.run(call)), lines


def test_a_review_round_resolves_its_own_index_and_narrates_the_driver_fix_line(
    tmp_path: Path,
) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(
        worktree,
        [_write(worktree, _INDEX_1, _NOT_FIXABLE), _write(worktree, _REVIEW_INDEX_1, _OPEN)],
        "plant indices",
    )
    result, lines = _run_review(main, worktree, "resolve", "resolve_gate_round")
    assert result == Completed("fix")
    assert lines == ["G: round 1's test fix plan has open findings; the driver fixes them"]


def test_a_review_rounds_limit_answers_through_its_fix_loop_on_the_fix_arm(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _REVIEW_INDEX_1, "1. [ ] **Finding 1** — a _(layer: general)_")
    result, lines = _run_review(main, worktree, "limit", "check_review_limit", with_fix_loop=True)
    assert result == Completed("within")
    assert lines == []
    assert _wrapper_calls(main) == []


def test_a_review_rounds_limit_with_no_open_finding_fails(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    _plant_findings(worktree, _REVIEW_INDEX_1, "1. [x] **Finding 1** — a _(layer: general)_")
    result, lines = _run_review(main, worktree, "limit", "check_review_limit", with_fix_loop=True)
    assert result == Failed("agent", "check_review_limit at 'limit': round 2 has no open finding")
    assert lines == []
    assert _wrapper_calls(main) == []


def test_a_review_round_launches_its_own_label(tmp_path: Path) -> None:
    main, worktree, record = _setup(tmp_path, [fake_launcher.pending("pass")])
    commit(worktree, [_write(worktree, _INDEX_1, _OPEN)], "plant the task index")
    result, _ = _run_review(main, worktree, "gates", "run_gate_round")
    assert result == Completed("passed")
    assert _argv(record) == [f"{worktree} review_2_round_1"]
    assert (worktree / _INDEX_1).read_text(encoding="utf-8") == _OPEN


def test_a_review_round_commits_its_own_plan_and_review_folder(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    commit(worktree, [_write(worktree, _INDEX_1, _NOT_FIXABLE)], "plant the task index")
    _write(worktree, _REVIEW_INDEX_1, _OPEN)
    result, lines = _run_review(main, worktree, "commit_plan", "commit_test_fix_plan")
    assert result == Completed("committed")
    assert _wrapper_calls(main) == [
        f"--repo {worktree} --unit review_plan_file --plan {_REVIEW_INDEX_1} "
        f"--extra {_REVIEW_REVIEWS_1}"
    ]
    assert lines == [f"G: round 1's test fix plan committed: {_SHA} {_SUBJECT}"]
    assert (worktree / _INDEX_1).read_text(encoding="utf-8") == _NOT_FIXABLE


def test_a_review_round_flips_rg_and_leaves_g(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path)
    ledger = "# Flow progress\n\n- [ ] G.      Run gates passed\n- [ ] RG. Round gates passed\n"
    _write(worktree, _LEDGER_REL, ledger)
    task_fail = "fail harness-runs/test_run_logs/feat_x/task_round_1.log\n"
    _verdict(worktree, task_fail.rstrip("\n"))
    lane = gate_lane_dir(worktree, _STATE, _BRANCH)
    (lane / "review_2_round_1.verdict").write_text("pass\n", encoding="utf-8")
    result, lines = _run_review(main, worktree, "flip", "flip_run_gates")
    assert result == Completed("committed")
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == (
        "# Flow progress\n\n- [ ] G.      Run gates passed\n- [x] RG. Round gates passed\n"
    )
    assert _wrapper_calls(main) == [f"--repo {worktree} --artifact ledger-flip --entry RG"]
    assert lines == [f"G: ledger entry RG ticked: {_SHA} {_SUBJECT}"]
    assert (lane / "task_round_1.verdict").read_text(encoding="utf-8") == task_fail


def test_flip_rerun_on_a_ticked_g_reads_committed(tmp_path: Path) -> None:
    main, worktree, _ = _setup(tmp_path, status=3)
    ticked = "# Flow progress\n\n- [x] G.      Run gates passed\n"
    _write(worktree, _LEDGER_REL, ticked)
    _verdict(worktree, "pass")
    result, _ = _run(main, worktree, "flip", "flip_run_gates")
    assert result == Completed("committed")
    assert (worktree / _LEDGER_REL).read_text(encoding="utf-8") == ticked
    assert _wrapper_calls(main) == [f"--repo {worktree} --artifact ledger-flip --entry G"]
