"""The rule this file exists to enforce: `check_task_prompt` has no effect, and answers
`Completed("present")` only for a regular file at `TASK_PROMPT`'s rendered path, and
`Completed("missing", <that path relative to the repository root>)` otherwise; `write_ledger`
answers `present` over an existing ledger without hashing, touching only an open interactive-test
entry, which it marks skipped for either engine, whatever remote-skipped ids it is given, on a
ledger found or freshly written alike, and leaves open with `skips_interactive_tests` false; it
refuses an empty
`graph_files` as `Failed("agent")`, and otherwise writes the ledger with the worktree's phases, the
given remote-skipped ids and the graph files' digest, answering `written`; `commit_ledger` makes
one `--artifact ledger` commit without `--push`, exit 3 being `committed`, a contradicting return
block `landed_wrong` and exit 4 `Failed("infra")`; `check_review_file` is `present` for any round's
review file, else `missing` with round 1's path; `check_docs_checklist` is `present` only for a
regular file at the branch's checklist path, else `missing` with that path; `write_ledger` for the
`user_review` engine writes
the round's ledger or replaces an older one as `written`, leaves this round's alone as `present`,
and is `Failed("agent")` with no graph files or no review file; with `fixing_round` it leaves the
ledger alone as `present` over a newer review file, and is `Failed("agent")` naming that round's own
review file when it is missing; `check_tree` is `modified`, naming
each modified tracked file but the branch's run reports record, its observations file, unless
`observations_edited` returns `True`, which is asked only when that file is modified, and every path
equal to or under one of `interrupted_paths`, `WHOLE_TREE` covering them all, else `unmodified`,
and `Failed("agent")` where git fails; `SETUP_FUNCTIONS` is `check_task_prompt`,
`check_review_file`, `check_docs_checklist`, `write_ledger`, `commit_ledger`, `check_tree` and the
seven screen functions, and `SetupFunctions` provides exactly those, delegates each screen
function to its `ScreenFunctions` — over the `main_repo` it is given — and raises `LookupError` for
any other function.

Every prompt, configuration, graph file and ledger is planted under `tmp_path`; the screen script
is `drive_scripts.py`'s fake, and the commit wrapper a fake planted here recording its whole argv.
The expected digest is `drive_scripts.py` → `run_digest`'s. Every expected value is a literal
written from the task plan's contract, never taken from the code under test.

Deliberately not covered:
- The park or fault a `missing` leads to: `tests/test_setup_run.py`.
- Each screen function's outcomes: `tests/test_screen_functions.py`.
- Every way a round's ledger is refused: `tests/test_ledger_creation.py`.
- Each form of the run-mode lines a skip rewrites: `tests/test_ledger_skips.py`.
- Which files count as modified: `tests/test_git_tracked.py`.
"""

import asyncio
import json
import os
import shlex
from collections.abc import Callable, Sequence
from pathlib import Path
from types import MappingProxyType

import pytest
from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.screen_functions import ScreenState, ScreenTarget
from devscene_flow_host.host.setup_functions import SETUP_FUNCTIONS, WHOLE_TREE, SetupFunctions
from devscene_flow_host.records.errors import RecordError
from drive_scripts import plant_screen_script, run_digest, screen_record
from round_fixtures import commit, git

_PROMPT = "state/task_prompts/feat_x_task_prompt.md"
_LEDGER = "state/flow_progress/feat_x_progress.md"
_REVIEW = "state/user_reviews/feat_x_review.md"
_REVIEW_2 = "state/user_reviews/feat_x_review_2.md"
_CHECKLIST = "state/docs_catalog/feat_x_docs.md"
_OBSERVATIONS = "state/improvement_observations/feat_x.md"
_RUN_REPORTS = "state/run_summaries/feat_x_reports.json"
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
    return SetupFunctions(
        repo_root=root,
        main_repo=root,
        state_dir="state",
        branch="feat_x",
        latch=HeldPushLatch(),
    )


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


def test_the_table_is_the_checks_the_ledger_and_the_seven_screen_functions() -> None:
    assert dict(SETUP_FUNCTIONS) == {
        "check_task_prompt": "present",
        "check_review_file": "present",
        "check_docs_checklist": "present",
        "write_ledger": "written",
        "commit_ledger": "committed",
        "check_tree": "unmodified",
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
    assert host.provides("check_review_file")
    assert host.provides("check_docs_checklist")
    assert host.provides("write_ledger")
    assert host.provides("commit_ledger")
    assert host.provides("check_tree")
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
        latch=HeldPushLatch(),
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
    engine: str = "task",
    *,
    skips_interactive_tests: bool = True,
    fixing_round: int | None = None,
) -> SetupFunctions:
    return SetupFunctions(
        repo_root=tmp_path / "worktree",
        main_repo=tmp_path / "main",
        state_dir="state",
        branch="feat_x",
        latch=HeldPushLatch(),
        engine=engine,
        graph_files=graph_files,
        remote_skipped=remote_skipped,
        skips_interactive_tests=skips_interactive_tests,
        fixing_round=fixing_round,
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
    assert lines[4].startswith("- remote-skipped: qa   (")
    assert lines[5] == f"- graph-hash: {run_digest(tmp_path / 'flows', _GRAPH_FLOWS)}"
    assert lines[3].startswith("- phases: parity=false, qa=true, docs=false   (")
    assert any(line.startswith("- [-] A1.5g.") for line in lines)
    assert any(line.startswith("- [-] E.") for line in lines)
    assert any(line.startswith("- [ ] P2.") for line in lines)


def test_a_new_ledger_keeps_its_interactive_test_entry_open_without_the_skip(
    tmp_path: Path,
) -> None:
    _plant_worktree(tmp_path / "worktree", {"parity": False, "qa": True})
    host = _ledger_host(tmp_path, _plant_graphs(tmp_path / "flows"), skips_interactive_tests=False)

    assert _run(host, "write_ledger") == Completed("written")
    lines = _ledger_lines(tmp_path)
    assert lines[4].startswith("- remote-skipped: none   (")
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


_TASK_LEDGER = (
    "# Flow progress — feat_x   (engine: task)\n\n## Run mode\n"
    "- phases: parity=false, qa=true, docs=false   (from the configuration)\n"
    "- remote-skipped: {skipped}   (`none` for a terminal session)\n\n"
    "## Planning\n- [ ] P2. UI-test plan converged\n- [{mark}] E.      QA passed\n"
)
_ROUND_LEDGER = (
    "# Flow progress — feat_x   (engine: user_review, round 1)\n\n## Run mode\n"
    "- phases: parity=false, qa=true, docs=false   (from the configuration)\n"
    "- remote-skipped: {skipped}   (`none` for a terminal session)\n\n"
    "## Fixing\n- [ ] RU. UI-test plan updated\n- [{mark}] R4. QA passed\n"
)


@pytest.mark.parametrize(
    ("engine", "template"), [("task", _TASK_LEDGER), ("user_review", _ROUND_LEDGER)]
)
def test_an_open_interactive_test_entry_of_a_present_ledger_is_skipped_once(
    tmp_path: Path, engine: str, template: str
) -> None:
    worktree = tmp_path / "worktree"
    _plant_worktree(worktree, {"parity": False, "qa": True})
    _plant(worktree, _REVIEW, "1. An observation\n")
    ledger = _plant(worktree, _LEDGER, template.format(skipped="none", mark=" "))
    host = _ledger_host(tmp_path, _plant_graphs(tmp_path / "flows"), engine=engine)
    expected = template.format(skipped="qa", mark="-")

    assert _run(host, "write_ledger") == Completed("present")
    assert ledger.read_text(encoding="utf-8") == expected
    written = ledger.stat()

    assert _run(host, "write_ledger") == Completed("present")
    assert ledger.read_text(encoding="utf-8") == expected
    assert (ledger.stat().st_ino, ledger.stat().st_mtime_ns) == (
        written.st_ino,
        written.st_mtime_ns,
    )


@pytest.mark.parametrize("mark", ["x", "-"])
@pytest.mark.parametrize(
    ("engine", "template"), [("task", _TASK_LEDGER), ("user_review", _ROUND_LEDGER)]
)
def test_a_resolved_interactive_test_entry_leaves_the_ledger_byte_identical(
    tmp_path: Path, engine: str, template: str, mark: str
) -> None:
    worktree = tmp_path / "worktree"
    _plant_worktree(worktree, {"parity": False, "qa": True})
    _plant(worktree, _REVIEW, "1. An observation\n")
    text = template.format(skipped="none", mark=mark)
    ledger = _plant(worktree, _LEDGER, text)
    host = _ledger_host(tmp_path, _plant_graphs(tmp_path / "flows"), engine=engine)

    assert _run(host, "write_ledger") == Completed("present")
    assert ledger.read_bytes() == text.encode("utf-8")


@pytest.mark.parametrize("skips", [True, False])
def test_an_entry_a_headless_run_skipped_stays_skipped(tmp_path: Path, skips: bool) -> None:
    worktree = tmp_path / "worktree"
    _plant_worktree(worktree, {"parity": False, "qa": True})
    text = _TASK_LEDGER.format(skipped="qa", mark="-")
    ledger = _plant(worktree, _LEDGER, text)
    host = _ledger_host(tmp_path, _plant_graphs(tmp_path / "flows"), skips_interactive_tests=skips)

    assert _run(host, "write_ledger") == Completed("present")
    assert ledger.read_bytes() == text.encode("utf-8")


def test_a_present_ledger_that_is_not_utf_8_is_an_agent_failure(tmp_path: Path) -> None:
    ledger = tmp_path / "worktree" / _LEDGER
    ledger.parent.mkdir(parents=True)
    ledger.write_bytes(b"- [ ] E. \xff\n")

    assert _run(_ledger_host(tmp_path, ()), "write_ledger") == Failed(
        "agent", f"{ledger}: not UTF-8 text"
    )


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


def _plant(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("name", ["feat_x_review.md", "feat_x_review_2.md"])
def test_a_review_file_of_any_round_is_present(tmp_path: Path, name: str) -> None:
    _plant(tmp_path, f"state/user_reviews/{name}", "1. An observation\n")

    assert _run(_host(tmp_path), "check_review_file") == Completed("present")


def test_an_absent_review_file_is_missing_with_its_repo_relative_path(tmp_path: Path) -> None:
    assert _run(_host(tmp_path), "check_review_file") == Completed(
        "missing", "state/user_reviews/feat_x_review.md"
    )
    assert not (tmp_path / "state").exists()


def test_a_planted_checklist_is_present(tmp_path: Path) -> None:
    _plant(tmp_path, _CHECKLIST, "- [ ] A document\n")

    assert _run(_host(tmp_path), "check_docs_checklist") == Completed("present")


def test_an_absent_checklist_is_missing_with_its_repo_relative_path(tmp_path: Path) -> None:
    assert _run(_host(tmp_path), "check_docs_checklist") == Completed(
        "missing", "state/docs_catalog/feat_x_docs.md"
    )
    assert not (tmp_path / "state").exists()


def test_a_directory_at_the_checklist_path_is_missing(tmp_path: Path) -> None:
    (tmp_path / _CHECKLIST).mkdir(parents=True)

    assert _run(_host(tmp_path), "check_docs_checklist") == Completed(
        "missing", "state/docs_catalog/feat_x_docs.md"
    )


def _write_round_ledger(
    tmp_path: Path, *, with_graphs: bool = True, remote_skipped: Sequence[str] = ()
) -> NodeResult:
    _plant_worktree(tmp_path / "worktree", {"parity": False, "qa": True})
    graphs = _plant_graphs(tmp_path / "flows") if with_graphs else []
    return _run(_ledger_host(tmp_path, graphs, remote_skipped, "user_review"), "write_ledger")


def test_a_rounds_absent_ledger_is_written(tmp_path: Path) -> None:
    _plant(tmp_path / "worktree", _REVIEW, "1. An observation\n")

    result = _write_round_ledger(tmp_path, remote_skipped=("qa",))

    assert result == Completed("written")
    lines = _ledger_lines(tmp_path)
    assert lines[0] == "# Flow progress — feat_x   (engine: user_review, round 1)"
    assert lines[3].startswith("- phases: parity=false, qa=true, docs=false   (")
    assert lines[4].startswith("- remote-skipped: qa   (")
    assert lines[5] == f"- graph-hash: {run_digest(tmp_path / 'flows', _GRAPH_FLOWS)}"


def test_a_freshly_written_rounds_open_r4_is_skipped_and_ru_stays_open(tmp_path: Path) -> None:
    _plant(tmp_path / "worktree", _REVIEW, "1. An observation\n")

    assert _write_round_ledger(tmp_path) == Completed("written")
    lines = _ledger_lines(tmp_path)
    assert lines[4].startswith("- remote-skipped: qa   (")
    assert any(line.startswith("- [-] R4.") for line in lines)
    assert any(line.startswith("- [ ] RU.") for line in lines)


def test_a_round_replaces_a_task_ledger_keeping_its_screened_line(tmp_path: Path) -> None:
    worktree = tmp_path / "worktree"
    _plant(worktree, _REVIEW, "1. An observation\n")
    screened = f"  - screened: {_PROMPT} sha256={_SHA}"
    _plant(
        worktree,
        _LEDGER,
        f"# Flow progress — feat_x   (engine: task)\n- [x] P0. Screened\n{screened}\n",
    )

    result = _write_round_ledger(tmp_path)

    assert result == Completed("written")
    lines = _ledger_lines(tmp_path)
    assert lines[0] == "# Flow progress — feat_x   (engine: user_review, round 1)"
    assert screened in lines
    assert "- [x] P0. Screened" not in lines


def test_this_rounds_ledger_is_present_and_untouched(tmp_path: Path) -> None:
    worktree = tmp_path / "worktree"
    _plant(worktree, _REVIEW, "1. An observation\n")
    text = "# Flow progress — feat_x   (engine: user_review, round 1)\n- [x] R0. Screened\n"
    ledger = _plant(worktree, _LEDGER, text)

    result = _write_round_ledger(tmp_path)

    assert result == Completed("present")
    assert ledger.read_text(encoding="utf-8") == text


def test_a_rounds_ledger_with_no_graph_files_is_an_agent_failure(tmp_path: Path) -> None:
    _plant(tmp_path / "worktree", _REVIEW, "1. An observation\n")

    result = _write_round_ledger(tmp_path, with_graphs=False)

    assert result == Failed("agent", "no graph files to hash for the ledger's graph-hash line")
    assert not (tmp_path / "worktree" / _LEDGER).exists()


def test_a_rounds_ledger_with_no_review_file_is_an_agent_failure(tmp_path: Path) -> None:
    assert _write_round_ledger(tmp_path) == Failed(
        "agent", "no user-review file exists for branch 'feat_x'"
    )


def _fixing_host(tmp_path: Path, fixing_round: int | None) -> SetupFunctions:
    _plant_worktree(tmp_path / "worktree", {"parity": False, "qa": True})
    return _ledger_host(
        tmp_path,
        _plant_graphs(tmp_path / "flows"),
        engine="user_review",
        skips_interactive_tests=False,
        fixing_round=fixing_round,
    )


def test_the_round_being_fixed_keeps_its_ledger_over_a_newer_review_file(tmp_path: Path) -> None:
    worktree = tmp_path / "worktree"
    _plant(worktree, _REVIEW, "1. An observation\n")
    _plant(worktree, _REVIEW_2, "1. Another\n")
    text = _ROUND_LEDGER.format(skipped="none", mark=" ")
    ledger = _plant(worktree, _LEDGER, text)

    assert _run(_fixing_host(tmp_path, 1), "write_ledger") == Completed("present")
    assert ledger.read_bytes() == text.encode("utf-8")

    assert _run(_fixing_host(tmp_path, None), "write_ledger") == Completed("written")
    header = "# Flow progress — feat_x   (engine: user_review, round 2)"
    assert _ledger_lines(tmp_path)[0] == header


def test_the_round_being_fixed_with_its_review_file_missing_is_an_agent_failure(
    tmp_path: Path,
) -> None:
    worktree = tmp_path / "worktree"
    _plant(worktree, _REVIEW_2, "1. Another\n")
    text = _ROUND_LEDGER.format(skipped="none", mark=" ")
    ledger = _plant(worktree, _LEDGER, text)

    assert _run(_fixing_host(tmp_path, 1), "write_ledger") == Failed(
        "agent", "the review file state/user_reviews/feat_x_review.md is missing"
    )
    assert ledger.read_bytes() == text.encode("utf-8")


def _plant_repository(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    git(root, "init", "-q", "-b", "feat_x")
    tracked = ("src/app.py", "src/other.py", _OBSERVATIONS, _RUN_REPORTS)
    commit(root, [_plant(root, rel, "committed\n") for rel in tracked], "one")


def test_a_clean_tree_is_unmodified(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _plant_repository(tmp_path, monkeypatch)

    assert _run(_host(tmp_path), "check_tree") == Completed("unmodified")


@pytest.mark.parametrize(
    "rel",
    ["state/clarifications/note.md", _OBSERVATIONS, _RUN_REPORTS],
    ids=["untracked", "observations", "run-reports"],
)
def test_a_change_the_check_leaves_out_is_unmodified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rel: str
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    _plant(tmp_path, rel, "changed\n")

    assert _run(_host(tmp_path), "check_tree") == Completed("unmodified")


def test_modified_files_are_named_one_per_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    for rel in ("src/app.py", "src/other.py", _OBSERVATIONS):
        _plant(tmp_path, rel, "changed\n")

    assert _run(_host(tmp_path), "check_tree") == Completed("modified", "src/app.py\nsrc/other.py")


def _host_asking(root: Path, edited: Callable[[], bool], *interrupted: str) -> SetupFunctions:
    return SetupFunctions(
        repo_root=root,
        main_repo=root,
        state_dir="state",
        branch="feat_x",
        latch=HeldPushLatch(),
        interrupted_paths=interrupted,
        observations_edited=edited,
    )


@pytest.mark.parametrize(
    ("edited", "named"),
    [(True, f"src/app.py\n{_OBSERVATIONS}"), (False, "src/app.py")],
    ids=["the-users", "the-runs"],
)
def test_modified_observations_are_named_only_when_the_user_edited_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, edited: bool, named: str
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    for rel in ("src/app.py", _OBSERVATIONS, _RUN_REPORTS):
        _plant(tmp_path, rel, "changed\n")
    host = _host_asking(tmp_path, lambda: edited)

    assert _run(host, "check_tree") == Completed("modified", named)


def test_the_users_observations_under_an_interrupted_path_are_left_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    _plant(tmp_path, _OBSERVATIONS, "changed\n")
    host = _host_asking(tmp_path, lambda: True, WHOLE_TREE)

    assert _run(host, "check_tree") == Completed("unmodified")


def test_whose_the_observations_are_is_asked_only_when_they_are_modified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant_repository(tmp_path, monkeypatch)

    def unreadable() -> bool:
        raise RecordError("HEAD cannot be read")

    host = _host_asking(tmp_path, unreadable)
    assert _run(host, "check_tree") == Completed("unmodified")

    _plant(tmp_path, _OBSERVATIONS, "changed\n")
    assert _run(host, "check_tree") == Failed("agent", "HEAD cannot be read")


def test_another_branchs_observations_file_is_modified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    other = "state/improvement_observations/feat_y.md"
    commit(tmp_path, [_plant(tmp_path, other, "committed\n")], "two")
    _plant(tmp_path, other, "changed\n")

    assert _run(_host(tmp_path), "check_tree") == Completed("modified", other)


def test_what_an_interrupted_drive_left_is_not_modified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    left = ("state/lessons.md", "state/plan/a.md", "state/plan/deep/b.md")
    others = ("state/lessons.md.old", "state/plan.md", "state/planned/c.md")
    commit(tmp_path, [_plant(tmp_path, rel, "committed\n") for rel in left + others], "two")
    for rel in left:
        _plant(tmp_path, rel, "changed\n")
    host = SetupFunctions(
        repo_root=tmp_path,
        main_repo=tmp_path,
        state_dir="state",
        branch="feat_x",
        latch=HeldPushLatch(),
        interrupted_paths=("state/lessons.md", "state/plan/"),
    )

    assert _run(host, "check_tree") == Completed("unmodified")

    for rel in others:
        _plant(tmp_path, rel, "changed\n")
    assert _run(host, "check_tree") == Completed(
        "modified", "state/lessons.md.old\nstate/plan.md\nstate/planned/c.md"
    )


def test_the_whole_tree_leaves_out_every_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant_repository(tmp_path, monkeypatch)
    commit(tmp_path, [_plant(tmp_path, "top.txt", "committed\n")], "two")
    for rel in ("top.txt", "src/app.py"):
        _plant(tmp_path, rel, "changed\n")
    host = SetupFunctions(
        repo_root=tmp_path,
        main_repo=tmp_path,
        state_dir="state",
        branch="feat_x",
        latch=HeldPushLatch(),
        interrupted_paths=(WHOLE_TREE,),
    )

    assert _run(host, "check_tree") == Completed("unmodified")


def test_check_tree_where_git_fails_is_an_agent_failure(tmp_path: Path) -> None:
    result = _run(_host(tmp_path / "absent"), "check_tree")

    assert isinstance(result, Failed)
    assert result.failure == "agent"
