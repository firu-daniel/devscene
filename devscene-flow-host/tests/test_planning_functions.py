"""The rule this file exists to enforce: `PlanningFunctions` runs the planning graph's five
functions — `commit_plan_round` one `plan-round` commit for the call's closed round, with
`--flip <args.flip>` when given, then a clear of the kept revision findings; `flip_ledger` a flip
of its `entry` argument and a `ledger-flip` commit even when nothing changed;
`commit_ui_test_plan` a `ui-test-plan --flip P2` commit; `commit_task_plan` a `task-plan --flip
P3` commit; every commit without `--push` — and `push_branch` one `push-branch.sh
--hold-workflows` run. A commit answers `Completed("committed")`, a landing its return block
contradicts `Completed("landed_wrong", <reason>)`, the wrapper's exit 4 `Failed("infra")`, and
another refusal or an unreadable record `Failed("agent", <its message>)`; a push answers by its
kind, a `failed` push adding one observation and a `refused` push raising `PushPointError`.

Every wrapper and push script is a fake planted under `tmp_path` that logs its whole argv; the
wrapper prints a full return block on exit 0, so the host reads the fields the real wrapper
writes. Every ledger is planted under `tmp_path`. Every expected value is a literal written from
the task plan's contract, never taken from the code under test.

Deliberately not covered:
- The real `commit-on-branch.sh` and `push-branch.sh`, `commit_artifact`'s exit mapping and the
  push line classification: `tests/test_commit_points.py`, `tests/test_push_points.py` and the
  scripts' own suites.
- A run over the shipped graph through `start_run`: the planning driver's suites.
"""

import asyncio
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import (
    Call,
    Completed,
    Failed,
    MilestonePassage,
    Passage,
    RoundPassage,
    load_graph_file,
)

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.planning_functions import PlanningFunctions
from devscene_flow_host.host.push_points import PushPointError

_GRAPH = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "task_plan_writing.graph.json"
)
_BRANCH = "feat_x"
_STATE_DIR = "state"
_SHA = "0123456789abcdef0123456789abcdef01234567"
_LEDGER_TEMPLATE = (
    "# Flow progress\n"
    "\n"
    "## Run mode\n"
    "- skipped: none\n"
    "\n"
    "## Planning\n"
    "- [{p1}] P1. Task plan converged\n"
    "- [{p2}] P2. UI-test plan converged\n"
    "- [{p3}] P3. Planning committed\n"
)
_REVISION_FINDINGS = "state/.flow_walker_state/revision_findings/feat_x.json"
_PUSHED = "push-branch.sh: pushed feat_x to origin\n"
_FAILED = (
    "push-branch.sh: push failed for feat_x: origin has commits this branch does not (not retried)"
)
_HOLDING = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session"
)
_GONE = (
    "push-branch.sh: origin no longer has feat_x, which this checkout tracks; not pushing it back"
)
_REFUSED = "push-branch.sh: refusing to push: could not scan the commits to send for a credential"


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))


def _plant_wrapper(tmp_path: Path, *, status: int = 0, ledger_flipped: str = "none") -> Path:
    wrapper = tmp_path / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    (wrapper.parent / "return.out").write_text(
        f"commit_sha: {_SHA}\n"
        "subject: chore: planning artifact for feat_x\n"
        "files_committed: 2\n"
        "plan_flipped: none\n"
        f"ledger_flipped: {ledger_flipped}\n"
        "pushed: not requested\n",
        encoding="utf-8",
    )
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'bash %s %s\\n\' "$0" "$*" >>"$here/calls.log"\n'
        f'if [ {status} -eq 0 ]; then cat "$here/return.out"; '
        f"elif [ {status} -eq 3 ]; then echo 'error: nothing to commit'; "
        "else echo 'error: refused'; fi\n"
        f"exit {status}\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return wrapper


def _plant_push(tmp_path: Path, stdout: str = _PUSHED) -> Path:
    script = tmp_path / "bin" / "push-branch.sh"
    script.parent.mkdir(parents=True, exist_ok=True)
    (script.parent / "push.out").write_text(stdout, encoding="utf-8")
    script.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'bash %s %s\\n\' "$0" "$*" >>"$here/calls.log"\n'
        'cat "$here/push.out"\n'
        "exit 0\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def _calls(tmp_path: Path) -> list[str]:
    log = tmp_path / "bin" / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _argv(wrapper: Path, root: Path, tail: str) -> str:
    return f"bash {wrapper} --repo {root} --artifact {tail}"


def _ledger_file(root: Path) -> Path:
    return root / "state" / "flow_progress" / "feat_x_progress.md"


def _worktree(tmp_path: Path, *, p1: str = " ", p2: str = " ", p3: str = " ") -> Path:
    root = tmp_path / "worktree"
    path = _ledger_file(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_LEDGER_TEMPLATE.format(p1=p1, p2=p2, p3=p3), encoding="utf-8")
    return root


def _functions(
    root: Path, wrapper: Path, push: Path, observations: Observations | None = None
) -> PlanningFunctions:
    return PlanningFunctions(
        load_graph_file(_GRAPH),
        repo_root=root,
        state_dir=_STATE_DIR,
        branch=_BRANCH,
        commit_wrapper=wrapper,
        push_script=push,
        observations=observations if observations is not None else _RecordingObservations(),
    )


def _call(
    node: str,
    function: str,
    *,
    args: dict[str, str] | None = None,
    passed: tuple[Passage, ...] = (),
) -> Call:
    return Call(node, function, MappingProxyType(dict(args or {})), {}, (), passed)


def _run(functions: PlanningFunctions, call: Call) -> object:
    return asyncio.run(functions.run(call))


# --- The commits --------------------------------------------------------------------------------


def test_commit_plan_round_commits_the_round_with_its_flip_and_clears_the_kept_findings(
    tmp_path: Path,
) -> None:
    root = _worktree(tmp_path)
    findings = root / _REVISION_FINDINGS
    findings.parent.mkdir(parents=True)
    findings.write_text('{"version": 1, "files": ["a.md"]}', encoding="utf-8")
    wrapper = _plant_wrapper(tmp_path, ledger_flipped="- [x] P1. Task plan converged")
    functions = _functions(root, wrapper, _plant_push(tmp_path))
    passed: tuple[Passage, ...] = (
        RoundPassage("plan_round", 1, "fail"),
        MilestonePassage("P1"),
        RoundPassage("plan_round", 2, "pass"),
    )
    call = _call("commit_round_pass", "commit_plan_round", args={"flip": "P1"}, passed=passed)

    assert _run(functions, call) == Completed("committed")
    assert _calls(tmp_path) == [_argv(wrapper, root, "plan-round --round 2 --flip P1")]
    assert functions.last_round == 2
    assert not findings.exists()


def test_commit_plan_round_without_a_flip_passes_none(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)
    passed: tuple[Passage, ...] = (RoundPassage("plan_round", 0, "fail"),)
    call = _call("commit_round_fail", "commit_plan_round", passed=passed)

    assert _run(_functions(root, wrapper, _plant_push(tmp_path)), call) == Completed("committed")
    assert _calls(tmp_path) == [_argv(wrapper, root, "plan-round --round 0")]


def test_commit_plan_round_without_a_closed_round_fails_as_the_agent(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_round_fail", "commit_plan_round"))

    assert result == Failed(
        "agent", "commit_plan_round at 'commit_round_fail' carries no closed round"
    )
    assert _calls(tmp_path) == []
    assert functions.last_round is None


def test_flip_ledger_flips_the_entry_then_commits_it(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("flip_p2_no_ui", "flip_ledger", args={"entry": "P2"}))

    assert result == Completed("committed")
    assert "- [x] P2. UI-test plan converged\n" in _ledger_file(root).read_text(encoding="utf-8")
    assert _calls(tmp_path) == [_argv(wrapper, root, "ledger-flip --entry P2")]


def test_a_second_flip_commits_again_and_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    root = _worktree(tmp_path, p2="x")
    wrapper = _plant_wrapper(tmp_path, status=3)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("flip_p2_no_ui", "flip_ledger", args={"entry": "P2"}))

    assert result == Completed("committed")
    assert _ledger_file(root).read_text(encoding="utf-8") == _LEDGER_TEMPLATE.format(
        p1=" ", p2="x", p3=" "
    )
    assert _calls(tmp_path) == [_argv(wrapper, root, "ledger-flip --entry P2")]


def test_flip_ledger_naming_no_planning_entry_fails_as_the_agent(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("flip_p0", "flip_ledger", args={"entry": "P0"}))

    assert result == Failed("agent", "flip_ledger at 'flip_p0' names no planning entry")
    assert _calls(tmp_path) == []


def test_commit_ui_test_plan_always_commits_with_the_p2_flip(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path, ledger_flipped="- [x] P2. UI-test plan converged")
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    results = [
        _run(functions, _call("commit_ui_test_plan", "commit_ui_test_plan")),
        _run(functions, _call("commit_ui_test_plan", "commit_ui_test_plan", args={"flip": "P2"})),
    ]

    assert results == [Completed("committed")] * 2
    assert _calls(tmp_path) == [_argv(wrapper, root, "ui-test-plan --flip P2")] * 2


def test_commit_task_plan_commits_with_the_p3_flip(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path, ledger_flipped="- [x] P3. Planning committed")
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_task_plan", "commit_task_plan", args={"flip": "P3"}))

    assert result == Completed("committed")
    assert _calls(tmp_path) == [_argv(wrapper, root, "task-plan --flip P3")]


def test_an_already_flipped_entry_is_committed(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(
        tmp_path,
        ledger_flipped="already-[x]: - [x] P3. Planning committed — not flipped by this call",
    )
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_task_plan", "commit_task_plan", args={"flip": "P3"}))

    assert result == Completed("committed")


def test_a_flip_outside_the_planning_entries_fails_as_the_agent(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_task_plan", "commit_task_plan", args={"flip": "P9"}))

    assert result == Failed(
        "agent", "commit_task_plan at 'commit_task_plan' flips no planning entry"
    )
    assert _calls(tmp_path) == []


def test_a_landing_that_flipped_nothing_is_landed_wrong_with_its_sha(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path, ledger_flipped="none")
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_task_plan", "commit_task_plan", args={"flip": "P3"}))

    assert result == Completed(
        "landed_wrong",
        "commit_sha: 0123456789abcdef0123456789abcdef01234567 — ledger_flipped: none, not P3",
    )


def test_a_ref_lock_fails_as_infra(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path, status=4)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_task_plan", "commit_task_plan", args={"flip": "P3"}))

    assert result == Failed("infra", "commit-on-branch.sh --artifact task-plan exited 4: refused")


def test_a_refused_commit_fails_as_the_agent_with_the_wrappers_cause(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path, status=1)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("commit_task_plan", "commit_task_plan", args={"flip": "P3"}))

    assert result == Failed("agent", "commit-on-branch.sh --artifact task-plan exited 1: refused")
    assert _calls(tmp_path) == [_argv(wrapper, root, "task-plan --flip P3")]


def test_a_missing_ledger_fails_as_the_agent_with_the_record_error(tmp_path: Path) -> None:
    root = tmp_path / "worktree"
    root.mkdir()
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper, _plant_push(tmp_path))

    result = _run(functions, _call("flip_p2_no_ui", "flip_ledger", args={"entry": "P2"}))

    assert result == Failed(
        "agent", "the ledger 'state/flow_progress/feat_x_progress.md' does not exist"
    )
    assert _calls(tmp_path) == []


# --- The push -----------------------------------------------------------------------------------


def _push(tmp_path: Path, stdout: str) -> tuple[object, list[str], _RecordingObservations]:
    root = _worktree(tmp_path)
    push = _plant_push(tmp_path, stdout)
    observations = _RecordingObservations()
    functions = _functions(root, _plant_wrapper(tmp_path), push, observations)
    result = _run(functions, _call("push_task_plan", "push_branch"))
    return result, _calls(tmp_path), observations


def test_a_pushed_push_is_pushed_and_runs_the_held_form(tmp_path: Path) -> None:
    result, calls, observations = _push(tmp_path, _PUSHED)

    assert result == Completed("pushed")
    assert calls == [
        f"bash {tmp_path / 'bin' / 'push-branch.sh'} --hold-workflows {tmp_path / 'worktree'}"
    ]
    assert observations.added == []


def test_a_failed_push_is_pushed_with_one_observation(tmp_path: Path) -> None:
    result, _, observations = _push(tmp_path, f"{_FAILED}\n")

    assert result == Completed("pushed")
    assert observations.added == [
        (
            "silent-failure",
            "A push node could not publish a landed commit",
            "push-branch.sh: push failed for feat_x: origin has commits this branch does not"
            " (not retried)",
            "the landed commit stays unpushed until the next push",
        )
    ]


def test_a_held_push_is_push_held_with_the_held_paths(tmp_path: Path) -> None:
    result, _, _ = _push(
        tmp_path,
        f"{_HOLDING}\n"
        "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
        "push-branch.sh: held workflow path: .github/workflows/release.yml\n",
    )

    assert result == Completed(
        "push_held", ".github/workflows/ci.yml\n.github/workflows/release.yml"
    )


def test_a_gone_branch_is_branch_gone_with_the_line(tmp_path: Path) -> None:
    result, _, _ = _push(tmp_path, f"{_GONE}\n")

    assert result == Completed(
        "branch_gone",
        "push-branch.sh: origin no longer has feat_x, which this checkout tracks;"
        " not pushing it back",
    )


def test_a_refused_push_raises_and_fails_the_run(tmp_path: Path) -> None:
    with pytest.raises(PushPointError) as raised:
        _push(tmp_path, f"{_REFUSED}\n")

    assert str(raised.value) == (
        "push: refused: push-branch.sh: refusing to push:"
        " could not scan the commits to send for a credential"
    )


def test_it_provides_exactly_the_five_planning_functions(tmp_path: Path) -> None:
    functions = _functions(tmp_path, _plant_wrapper(tmp_path), _plant_push(tmp_path))

    assert [
        functions.provides(name)
        for name in (
            "commit_plan_round",
            "flip_ledger",
            "commit_ui_test_plan",
            "commit_task_plan",
            "push_branch",
            "commit_convergence",
        )
    ] == [True, True, True, True, True, False]
