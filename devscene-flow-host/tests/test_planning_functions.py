"""The rule this file exists to enforce: `PlanningFunctions` runs the planning graph's four
functions as the planning hooks made their wrapper calls — `commit_plan_round` one `plan-round`
commit for the call's closed round, then a clear of the kept revision findings; `flip_ledger` a
flip of its `entry` argument and a `ledger-flip` commit even when nothing changed;
`commit_ui_test_plan` a `ui-test-plan` commit only with `P2` `x` and the index on disk;
`commit_task_plan` a `task-plan` commit — and answers a completed function `Completed("done")`,
committed or not, and a refused commit or an unreadable record `Failed("agent", <its message>)`.

Every wrapper is a fake planted under `tmp_path` that logs its whole argv and exits by the status
the case sets; every ledger is planted under `tmp_path`. Every expected value is a literal written
from the task plan's contract, never taken from the code under test.

Deliberately not covered:
- The real `commit-on-branch.sh`, and `commit_artifact`'s own exit mapping:
  `tests/test_commit_points.py` and the wrapper's own suites.
- A run over the shipped graph through `start_run`: the planning driver's suites.
"""

import asyncio
from pathlib import Path
from types import MappingProxyType

from graphscene import (
    Call,
    Completed,
    Failed,
    LedgerPassage,
    Passage,
    RoundPassage,
    load_graph_file,
)

from devscene_flow_host.host.planning_functions import PlanningFunctions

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
_UI_TEST_INDEX = "state/ui_test_plans/feat_x_ui_test_plan.md"
_REVISION_FINDINGS = "state/.flow_walker_state/revision_findings/feat_x.json"


def _plant_wrapper(tmp_path: Path, *, status: int = 0) -> Path:
    wrapper = tmp_path / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        'printf \'bash %s %s\\n\' "$0" "$*" >>"$here/calls.log"\n'
        f"if [ {status} -ne 0 ] && [ {status} -ne 3 ]; then echo 'error: refused'; fi\n"
        f"exit {status}\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return wrapper


def _calls(wrapper: Path) -> list[str]:
    log = wrapper.parent / "calls.log"
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _argv(wrapper: Path, root: Path, tail: str) -> str:
    return f"bash {wrapper} --repo {root} --artifact {tail} --push"


def _ledger_file(root: Path) -> Path:
    return root / "state" / "flow_progress" / "feat_x_progress.md"


def _worktree(tmp_path: Path, *, p1: str = " ", p2: str = " ", p3: str = " ") -> Path:
    root = tmp_path / "worktree"
    path = _ledger_file(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_LEDGER_TEMPLATE.format(p1=p1, p2=p2, p3=p3), encoding="utf-8")
    return root


def _functions(root: Path, wrapper: Path) -> PlanningFunctions:
    return PlanningFunctions(
        load_graph_file(_GRAPH),
        repo_root=root,
        state_dir=_STATE_DIR,
        branch=_BRANCH,
        commit_wrapper=wrapper,
    )


def _call(
    node: str,
    function: str,
    *,
    args: dict[str, str] | None = None,
    passed: tuple[Passage, ...] = (),
) -> Call:
    return Call(node, function, MappingProxyType(dict(args or {})), {}, (), passed)


def test_commit_plan_round_commits_the_round_and_clears_the_kept_findings(
    tmp_path: Path,
) -> None:
    root = _worktree(tmp_path)
    findings = root / _REVISION_FINDINGS
    findings.parent.mkdir(parents=True)
    findings.write_text('{"version": 1, "files": ["a.md"]}', encoding="utf-8")
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper)
    passed: tuple[Passage, ...] = (
        RoundPassage("plan_round", 1, "fail"),
        LedgerPassage("P1"),
        RoundPassage("plan_round", 2, "pass"),
    )

    result = asyncio.run(
        functions.run(_call("commit_round_pass", "commit_plan_round", passed=passed))
    )

    assert result == Completed("done")
    assert _calls(wrapper) == [_argv(wrapper, root, "plan-round --round 2")]
    assert functions.last_round == 2
    assert not findings.exists()


def test_commit_plan_round_without_a_closed_round_fails_as_the_agent(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)
    functions = _functions(root, wrapper)

    result = asyncio.run(functions.run(_call("commit_round_fail", "commit_plan_round")))

    assert result == Failed(
        "agent", "commit_plan_round at 'commit_round_fail' carries no closed round"
    )
    assert _calls(wrapper) == []
    assert functions.last_round is None


def test_flip_ledger_flips_the_entry_then_commits_it(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)

    result = asyncio.run(
        _functions(root, wrapper).run(_call("flip_p1", "flip_ledger", args={"entry": "P1"}))
    )

    assert result == Completed("done")
    assert "- [x] P1. Task plan converged\n" in _ledger_file(root).read_text(encoding="utf-8")
    assert _calls(wrapper) == [_argv(wrapper, root, "ledger-flip --entry P1")]


def test_a_second_flip_commits_again_and_nothing_to_commit_is_done(tmp_path: Path) -> None:
    root = _worktree(tmp_path, p1="x")
    wrapper = _plant_wrapper(tmp_path, status=3)

    result = asyncio.run(
        _functions(root, wrapper).run(_call("flip_p1", "flip_ledger", args={"entry": "P1"}))
    )

    assert result == Completed("done")
    assert _ledger_file(root).read_text(encoding="utf-8") == _LEDGER_TEMPLATE.format(
        p1="x", p2=" ", p3=" "
    )
    assert _calls(wrapper) == [_argv(wrapper, root, "ledger-flip --entry P1")]


def test_flip_ledger_naming_no_planning_entry_fails_as_the_agent(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)

    result = asyncio.run(
        _functions(root, wrapper).run(_call("flip_p0", "flip_ledger", args={"entry": "P0"}))
    )

    assert result == Failed("agent", "flip_ledger at 'flip_p0' names no planning entry")
    assert _calls(wrapper) == []


def test_commit_ui_test_plan_commits_only_with_p2_done_and_the_index_on_disk(
    tmp_path: Path,
) -> None:
    open_root = _worktree(tmp_path / "open")
    (open_root / _UI_TEST_INDEX).parent.mkdir(parents=True)
    (open_root / _UI_TEST_INDEX).write_text("# UI-test plan\n", encoding="utf-8")
    no_index_root = _worktree(tmp_path / "no_index", p1="x", p2="x")
    written_root = _worktree(tmp_path / "written", p1="x", p2="x")
    (written_root / _UI_TEST_INDEX).parent.mkdir(parents=True)
    (written_root / _UI_TEST_INDEX).write_text("# UI-test plan\n", encoding="utf-8")
    wrapper = _plant_wrapper(tmp_path)
    call = _call("commit_ui_test_plan", "commit_ui_test_plan")

    results = [
        asyncio.run(_functions(root, wrapper).run(call))
        for root in (open_root, no_index_root, written_root)
    ]

    assert results == [Completed("done")] * 3
    assert _calls(wrapper) == [_argv(wrapper, written_root, "ui-test-plan")]


def test_commit_task_plan_commits_the_task_plan(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path)

    result = asyncio.run(
        _functions(root, wrapper).run(_call("commit_task_plan", "commit_task_plan"))
    )

    assert result == Completed("done")
    assert _calls(wrapper) == [_argv(wrapper, root, "task-plan")]


def test_a_refused_commit_fails_as_the_agent_with_the_wrappers_cause(tmp_path: Path) -> None:
    root = _worktree(tmp_path)
    wrapper = _plant_wrapper(tmp_path, status=1)

    result = asyncio.run(
        _functions(root, wrapper).run(_call("commit_task_plan", "commit_task_plan"))
    )

    assert result == Failed("agent", "commit-on-branch.sh --artifact task-plan exited 1: refused")
    assert _calls(wrapper) == [_argv(wrapper, root, "task-plan")]


def test_a_missing_ledger_fails_as_the_agent_with_the_record_error(tmp_path: Path) -> None:
    root = tmp_path / "worktree"
    root.mkdir()
    wrapper = _plant_wrapper(tmp_path)

    result = asyncio.run(
        _functions(root, wrapper).run(_call("flip_p1", "flip_ledger", args={"entry": "P1"}))
    )

    assert result == Failed(
        "agent", "the ledger 'state/flow_progress/feat_x_progress.md' does not exist"
    )
    assert _calls(wrapper) == []


def test_it_provides_exactly_the_four_planning_functions(tmp_path: Path) -> None:
    functions = _functions(tmp_path, _plant_wrapper(tmp_path))

    assert [
        functions.provides(name)
        for name in (
            "commit_plan_round",
            "flip_ledger",
            "commit_ui_test_plan",
            "commit_task_plan",
            "commit_convergence",
        )
    ] == [True, True, True, True, False]
