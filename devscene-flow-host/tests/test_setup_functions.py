"""The rule this file exists to enforce: `check_task_prompt` has no effect, and answers
`Completed("present")` only for a regular file at `PROMPT_PATH_TEMPLATE`'s rendered path, and
`Completed("missing", <that path relative to the repository root>)` otherwise; `write_ledger`
answers `present` over an existing ledger without touching it or hashing, refuses an empty
`graph_files` as `Failed("agent")`, and otherwise writes the ledger with the worktree's phases, the
given remote-skipped ids and the graph files' digest, answering `written`; `commit_ledger` makes
one `--artifact ledger` commit without `--push`, exit 3 being `committed`, a contradicting return
block `landed_wrong` and exit 4 `Failed("infra")`; `SETUP_FUNCTIONS` is `check_task_prompt`,
`write_ledger`, `commit_ledger` and the seven screen functions, and `SetupFunctions` provides
exactly those, delegates each screen function to its `ScreenFunctions` — over the `main_repo` it
is given — and raises `LookupError` for any other function.

Every prompt, configuration, graph file and ledger is planted under `tmp_path`; the screen script
is `drive_scripts.py`'s fake, and the commit wrapper a fake planted here recording its whole argv.
The expected digest is `drive_scripts.py` → `run_digest`'s. Every expected value is a literal
written from the task plan's contract, never taken from the code under test.

Deliberately not covered:
- The park a `missing` leads to: `tests/test_setup_run.py`.
- Each screen function's outcomes: `tests/test_screen_functions.py`.
"""

import asyncio
import json
import shlex
from collections.abc import Sequence
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.screen_functions import ScreenState, ScreenTarget
from devscene_flow_host.host.setup_functions import SETUP_FUNCTIONS, SetupFunctions
from drive_scripts import plant_screen_script, run_digest, screen_record

_PROMPT = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER = "state/flow_progress/feat_x_progress.md"
_SHA = "a" * 64
_COMMIT_SHA = "0123456789abcdef0123456789abcdef01234567"
_GRAPH_FLOWS = ("task_setup", "task_plan_writing")
_SCREEN_FUNCTIONS = (
    "screen_plan",
    "screen_park",
    "screen_verdict",
    "record_screened",
    "commit_screened",
    "commit_rescreened",
    "mark_screened",
)


def _host(root: Path) -> SetupFunctions:
    return SetupFunctions(repo_root=root, main_repo=root, state_dir="state", branch="feat_x")


def _call(function: str) -> Call:
    return Call("check_task_prompt", function, MappingProxyType({}), {}, (), ())


def _plant_config(root: Path, scripts_dir: str) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": "state", "scriptsDir": scripts_dir}),
        encoding="utf-8",
    )


def test_a_planted_prompt_is_present(tmp_path: Path) -> None:
    prompt = tmp_path / _PROMPT
    prompt.parent.mkdir(parents=True)
    prompt.write_text("# Task\n")

    result = asyncio.run(_host(tmp_path).run(_call("check_task_prompt")))

    assert result == Completed("present")


def test_an_absent_prompt_is_missing_with_its_repo_relative_path(tmp_path: Path) -> None:
    result = asyncio.run(_host(tmp_path).run(_call("check_task_prompt")))

    assert result == Completed("missing", "state/task_prompts/feat_x_task_prompt.md")
    assert not (tmp_path / "state").exists()


def test_a_directory_at_the_prompt_path_is_missing(tmp_path: Path) -> None:
    (tmp_path / _PROMPT).mkdir(parents=True)

    result = asyncio.run(_host(tmp_path).run(_call("check_task_prompt")))

    assert result == Completed("missing", "state/task_prompts/feat_x_task_prompt.md")


def test_the_table_is_check_task_prompt_the_ledger_and_the_seven_screen_functions() -> None:
    assert dict(SETUP_FUNCTIONS) == {
        "check_task_prompt": "present",
        "write_ledger": "written",
        "commit_ledger": "committed",
        "screen_plan": "clear",
        "screen_park": "parked",
        "screen_verdict": "safe",
        "record_screened": "recorded",
        "commit_screened": "committed",
        "commit_rescreened": "clean",
        "mark_screened": "marked",
    }


def test_exactly_the_table_is_provided(tmp_path: Path) -> None:
    host = _host(tmp_path)

    assert host.provides("check_task_prompt")
    assert host.provides("write_ledger")
    assert host.provides("commit_ledger")
    for function in _SCREEN_FUNCTIONS:
        assert host.provides(function)
    assert not host.provides("commit_plan_round")
    assert not host.provides("")


def test_an_unknown_function_raises_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError):
        asyncio.run(_host(tmp_path).run(_call("commit_plan_round")))


def test_the_given_main_repo_engine_and_screen_state_reach_the_screen(tmp_path: Path) -> None:
    root = tmp_path / "root"
    root.mkdir()
    main = tmp_path / "main"
    _plant_config(main, "tools")
    plant_screen_script(
        main / "tools", tmp_path / "records", plan=f"screen {_PROMPT} {_SHA}\nplan: screen 1"
    )
    state = ScreenState()
    host = SetupFunctions(
        repo_root=root,
        state_dir="state",
        branch="feat_x",
        main_repo=main,
        engine="user_review",
        screen_state=state,
    )

    result = asyncio.run(host.run(_call("screen_plan")))

    assert result == Completed("screen")
    assert state.target == ScreenTarget(_PROMPT, _SHA)
    assert screen_record(tmp_path / "records") == [
        "prompt-injection-screen.sh plan --branch feat_x --engine user_review"
    ]


def _plant_worktree(root: Path, phases: dict[str, bool]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "devscene.config.json").write_text(
        json.dumps({"defaultBranch": "main", "stateDir": "state", "phases": phases}),
        encoding="utf-8",
    )


def _plant_graphs(flows: Path) -> list[tuple[str, Path]]:
    flows.mkdir(parents=True, exist_ok=True)
    graphs: list[tuple[str, Path]] = []
    for index, flow in enumerate(_GRAPH_FLOWS):
        path = flows / f"{flow}.graph.json"
        path.write_text(json.dumps({"flow": flow, "nodes": [index]}, indent=2), encoding="utf-8")
        graphs.append((flow, path))
    return graphs


def _ledger_host(
    tmp_path: Path,
    graph_files: Sequence[tuple[str, Path]],
    remote_skipped: Sequence[str] = (),
) -> SetupFunctions:
    return SetupFunctions(
        repo_root=tmp_path / "worktree",
        main_repo=tmp_path / "main",
        state_dir="state",
        branch="feat_x",
        graph_files=graph_files,
        remote_skipped=remote_skipped,
    )


def _run(host: SetupFunctions, function: str) -> NodeResult:
    return asyncio.run(host.run(_call(function)))


def _ledger_lines(tmp_path: Path) -> list[str]:
    return (tmp_path / "worktree" / _LEDGER).read_text(encoding="utf-8").split("\n")


def test_write_ledger_over_an_absent_ledger_writes_it(tmp_path: Path) -> None:
    _plant_worktree(tmp_path / "worktree", {"parity": False, "qa": True})
    graphs = _plant_graphs(tmp_path / "flows")

    result = _run(_ledger_host(tmp_path, graphs), "write_ledger")

    assert result == Completed("written")
    lines = _ledger_lines(tmp_path)
    assert lines[0] == "# Flow progress — feat_x   (engine: task)"
    assert lines[4].startswith("- remote-skipped: none   (")
    assert lines[5] == f"- graph-hash: {run_digest(tmp_path / 'flows', _GRAPH_FLOWS)}"
    assert lines[3].startswith("- phases: parity=false, qa=true, docs=false   (")
    assert any(line.startswith("- [-] A1.5g.") for line in lines)
    assert any(line.startswith("- [ ] E.") for line in lines)


def test_write_ledger_over_a_present_ledger_is_present_and_untouched(tmp_path: Path) -> None:
    ledger = tmp_path / "worktree" / _LEDGER
    ledger.parent.mkdir(parents=True)
    ledger.write_bytes(b"# Flow progress\n- [ ] P1. Task plan converged\n")

    result = _run(
        _ledger_host(tmp_path, [("task_setup", tmp_path / "absent.json")]), "write_ledger"
    )

    assert result == Completed("present")
    assert ledger.read_bytes() == b"# Flow progress\n- [ ] P1. Task plan converged\n"


def test_write_ledger_with_no_graph_files_is_an_agent_failure(tmp_path: Path) -> None:
    _plant_worktree(tmp_path / "worktree", {"qa": True})

    result = _run(_ledger_host(tmp_path, ()), "write_ledger")

    assert result == Failed("agent", "no graph files to hash for the ledger's graph-hash line")
    assert not (tmp_path / "worktree" / _LEDGER).exists()


def test_a_remote_skipped_qa_seeds_e_only(tmp_path: Path) -> None:
    _plant_worktree(tmp_path / "worktree", {"parity": True, "qa": True, "docs": True})
    graphs = _plant_graphs(tmp_path / "flows")

    result = _run(_ledger_host(tmp_path, graphs, ("qa",)), "write_ledger")

    assert result == Completed("written")
    lines = _ledger_lines(tmp_path)
    assert lines[4].startswith("- remote-skipped: qa   (")
    assert [line.split(".")[0] for line in lines if line.startswith("- [-] ")] == ["- [-] E"]
    assert any(line.startswith("- [ ] P2.") for line in lines)


def _plant_wrapper(tmp_path: Path, *, status: int, files_committed: int = 1) -> None:
    _plant_config(tmp_path / "main", "tools")
    wrapper = tmp_path / "main" / "tools" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    record = shlex.quote(str(tmp_path / "wrapper.log"))
    body = f'printf "%s\\n" "$*" >>{record}\n'
    if status == 0:
        body += (
            f"printf 'commit_sha: %s\\n' {_COMMIT_SHA}\n"
            f"printf 'files_committed: {files_committed}\\n'\n"
        )
    else:
        body += "echo 'error: the ref lock is held'\n"
    wrapper.write_text(f"#!/usr/bin/env bash\n{body}exit {status}\n", encoding="utf-8")
    wrapper.chmod(0o755)


def _wrapper_record(tmp_path: Path) -> list[str]:
    return (tmp_path / "wrapper.log").read_text(encoding="utf-8").splitlines()


def test_commit_ledger_commits_the_ledger_artifact_without_a_push(tmp_path: Path) -> None:
    (tmp_path / "worktree").mkdir()
    _plant_wrapper(tmp_path, status=0)

    result = _run(_ledger_host(tmp_path, ()), "commit_ledger")

    assert result == Completed("committed")
    assert _wrapper_record(tmp_path) == [f"--repo {tmp_path / 'worktree'} --artifact ledger"]


def test_commit_ledger_with_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    (tmp_path / "worktree").mkdir()
    _plant_wrapper(tmp_path, status=3)

    assert _run(_ledger_host(tmp_path, ()), "commit_ledger") == Completed("committed")


def test_commit_ledger_contradicted_by_its_return_block_landed_wrong(tmp_path: Path) -> None:
    (tmp_path / "worktree").mkdir()
    _plant_wrapper(tmp_path, status=0, files_committed=0)

    assert _run(_ledger_host(tmp_path, ()), "commit_ledger") == Completed(
        "landed_wrong", f"commit_sha: {_COMMIT_SHA} — files_committed: 0"
    )


def test_a_ref_lock_under_commit_ledger_is_an_infra_failure(tmp_path: Path) -> None:
    (tmp_path / "worktree").mkdir()
    _plant_wrapper(tmp_path, status=4)

    assert _run(_ledger_host(tmp_path, ()), "commit_ledger") == Failed(
        "infra", "commit-on-branch.sh --artifact ledger exited 4: the ref lock is held"
    )
