"""The rule this file exists to enforce: `ScreenFunctions` runs the setup graph's seven screen
functions, one effect each, checked before it acts — `screen_plan` answers the plan's summary and
keeps the first `screen` line as the target; `screen_park` answers `parked` with no verb run while
a question is open, `clear` for a plan that is not `unsafe`, else `parked` with the last parked
path or `discarded`; `screen_verdict` answers `absent` with no target or no verdict file, else the
verdict's kind; `record_screened` answers `absent` with no SAFE pair, else writes the ledger line
once and answers `recorded`, committing nothing; `commit_screened` makes the engine's `ledger-flip
--entry <id>` commit from what is on disk, with no `ScreenState`; `commit_rescreened` answers
`changed`, `clean`, or a `rescreened-input` commit with a `--path` per modified tracked path and
`--push`; for the `docs` engine, which has no ledger, `record_screened` keeps the pair in
`ScreenState` instead, and `screen_plan` and `commit_rescreened` take a `screen` line for a kept
pair as passed and any other as still to screen; `mark_screened` flips the engine's screen entry
to `[x]` with no `ScreenState` and answers `marked`. A commit contradicted by its return block is
`landed_wrong`; exit 3 is `committed`; wrapper exit 4 is `Failed("infra")`; another wrapper
failure, a screen script failure or an unreadable record is `Failed("agent", <message>)`, and
nothing propagates out of `run`. A `commit_rescreened` commit that did not land wrong and whose push
was held sets the row's `HeldPushLatch` and is `committed`.

The screen script and the commit wrapper are the fakes `drive_scripts.py` plants under a fake main
checkout in `tmp_path`, each recording its argv; the worktree and its ledger are planted under
`tmp_path`. Every expected value is a literal written from the task plan's contract, never taken
from the code under test.

Deliberately not covered:
- The real `prompt-injection-screen.sh` and `commit-on-branch.sh`, and how their output is read:
  `tests/test_screen_calls.py`, `tests/test_commit_points.py` and the scripts' own suites.
- A drive over the shipped graph: `tests/test_setup_run.py`.
"""

import asyncio
import json
import os
import shlex
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from graphscene import Call, Completed, Failed, NodeResult

from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.host.screen_functions import (
    SCREEN_FUNCTIONS,
    ScreenFunctions,
    ScreenState,
    ScreenTarget,
)
from devscene_flow_host.host.screen_record import append_screened_line
from drive_scripts import drive_record, plant_screen_script, return_block, screen_record
from round_fixtures import commit, git

_BRANCH: Final = "feat_x"
_STATE_DIR: Final = "devscene"
_PROMPT: Final = "devscene/task_prompts/feat_x_task_prompt.md"
_ANSWER: Final = "devscene/clarifications/feat_x/answer_1.md"
_QUESTION: Final = "devscene/clarifications/feat_x/question_1.md"
_QUESTION_2: Final = "devscene/clarifications/feat_x/question_2.md"
_VERDICT_FILE: Final = "devscene/scratch/prompt-injection-screen-feat_x/verdict.md"
_LEDGER: Final = "devscene/flow_progress/feat_x_progress.md"
_SHA_A: Final = "a" * 64
_SHA_B: Final = "b" * 64
_SHA_C: Final = "ab" * 32
_COMMIT_SHA: Final = "0123456789abcdef0123456789abcdef01234567"
_LEDGER_TEXT: Final = "# Flow progress\n\n## Planning\n- [ ] P1. Task plan converged\n"
_PLAN_ARGV: Final = "prompt-injection-screen.sh plan --branch feat_x --engine task"
_PARK_ARGV: Final = "prompt-injection-screen.sh park --branch feat_x --engine task"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _main(tmp_path: Path) -> Path:
    return tmp_path / "main"


def _worktree(tmp_path: Path) -> Path:
    return tmp_path / "worktree"


def _records(tmp_path: Path) -> Path:
    return tmp_path / "records"


def _plant(tmp_path: Path, *, ledger: bool = True) -> None:
    config = json.dumps({"defaultBranch": "main", "stateDir": "devscene", "scriptsDir": "scripts"})
    main = _main(tmp_path)
    main.mkdir()
    (main / "devscene.config.json").write_text(config, encoding="utf-8")
    worktree = _worktree(tmp_path)
    (worktree / "devscene" / "task_prompts").mkdir(parents=True)
    (worktree / "devscene.config.json").write_text(config, encoding="utf-8")
    (worktree / _PROMPT).write_text("# Task\n", encoding="utf-8")
    if ledger:
        (worktree / _LEDGER).parent.mkdir(parents=True)
        (worktree / _LEDGER).write_text(_LEDGER_TEXT, encoding="utf-8")
    plant_screen_script(main / "scripts", _records(tmp_path))
    _plant_wrapper(tmp_path)


def _plant_screen(tmp_path: Path, **outputs: str | int) -> None:
    plan = str(outputs.get("plan", "plan: clear"))
    park = str(outputs.get("park", "discarded: " + _ANSWER))
    verdict = str(outputs.get("verdict", "verdict: SAFE {path} sha256 " + _SHA_C))
    plant_screen_script(
        _main(tmp_path) / "scripts",
        _records(tmp_path),
        plan=plan,
        plan_exit=int(outputs.get("plan_exit", 0)),
        park=park,
        verdict=verdict,
        verdict_exit=int(outputs.get("verdict_exit", 0)),
    )


def _plant_wrapper(
    tmp_path: Path, *, status: int = 0, files_committed: int = 1, pushed: str = "yes"
) -> None:
    wrapper = _main(tmp_path) / "scripts" / "commit-on-branch.sh"
    if status == 0 and files_committed == 1 and pushed == "yes":
        body = return_block(_LEDGER, _records(tmp_path))
    elif status == 0:
        body = (
            f"printf 'commit_sha: %s\\n' {_COMMIT_SHA}\n"
            f"printf 'files_committed: {files_committed}\\npushed: {pushed}\\n'\n"
        )
    elif status == 3:
        body = "echo 'error: nothing to commit'\n"
    else:
        body = f"echo {shlex.quote('error: the remote refused the push')}\n"
    wrapper.write_text(f"#!/usr/bin/env bash\n{body}exit {status}\n", encoding="utf-8")
    wrapper.chmod(0o755)


def _functions(
    tmp_path: Path,
    state: ScreenState,
    *,
    engine: str = "task",
    latch: HeldPushLatch | None = None,
) -> ScreenFunctions:
    return ScreenFunctions(
        repo_root=_worktree(tmp_path),
        main_repo=_main(tmp_path),
        state_dir=_STATE_DIR,
        branch=_BRANCH,
        engine=engine,
        state=state,
        latch=latch or HeldPushLatch(),
    )


def _run(
    tmp_path: Path,
    function: str,
    state: ScreenState,
    *,
    engine: str = "task",
    latch: HeldPushLatch | None = None,
) -> NodeResult:
    call = Call(function, function, MappingProxyType({}), {}, (), ())
    return asyncio.run(_functions(tmp_path, state, engine=engine, latch=latch).run(call))


def _git_worktree(tmp_path: Path) -> None:
    worktree = _worktree(tmp_path)
    git(worktree, "init", "-q", "-b", _BRANCH)
    commit(worktree, [worktree / _PROMPT], "prompt")


def test_the_step_mode_table_names_each_function_and_its_outcome() -> None:
    assert dict(SCREEN_FUNCTIONS) == {
        "screen_plan": "clear",
        "screen_park": "parked",
        "screen_verdict": "safe",
        "record_screened": "recorded",
        "commit_screened": "committed",
        "commit_rescreened": "clean",
        "mark_screened": "marked",
    }


def test_an_unknown_function_raises_lookup_error(tmp_path: Path) -> None:
    _plant(tmp_path)
    assert not _functions(tmp_path, ScreenState()).provides("check_task_prompt")
    with pytest.raises(LookupError):
        _run(tmp_path, "check_task_prompt", ScreenState())


def test_screen_plan_clear_clears_the_target_and_the_safe_pair(tmp_path: Path) -> None:
    _plant(tmp_path)
    state = ScreenState()
    state.target = ScreenTarget("old", _SHA_A)
    state.safe = ScreenTarget("old", _SHA_A)

    assert _run(tmp_path, "screen_plan", state) == Completed("clear")
    assert state.target is None
    assert state.safe is None
    assert screen_record(_records(tmp_path)) == [_PLAN_ARGV]


def test_screen_plan_screen_keeps_the_first_screen_line(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(
        tmp_path,
        plan=f"safe {_ANSWER} {_SHA_C}\nscreen {_PROMPT} {_SHA_A}\n"
        f"screen {_ANSWER} {_SHA_B}\nplan: screen 2",
    )
    state = ScreenState()
    state.safe = ScreenTarget("old", _SHA_A)

    assert _run(tmp_path, "screen_plan", state) == Completed("screen")
    assert state.target == ScreenTarget(_PROMPT, _SHA_A)
    assert state.safe is None


def test_screen_plan_unsafe_sets_no_target(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(tmp_path, plan=f"unsafe {_PROMPT} {_SHA_A} prescan\nplan: unsafe 1", plan_exit=1)
    state = ScreenState()

    assert _run(tmp_path, "screen_plan", state) == Completed("unsafe")
    assert state.target is None


def test_screen_park_with_an_open_question_writes_nothing_and_calls_no_verb(
    tmp_path: Path,
) -> None:
    _plant(tmp_path)
    question = _worktree(tmp_path) / _QUESTION
    question.parent.mkdir(parents=True)
    question.write_text("# Question\n", encoding="utf-8")

    assert _run(tmp_path, "screen_park", ScreenState()) == Completed("parked")
    assert screen_record(_records(tmp_path)) == []
    assert sorted(path.name for path in question.parent.iterdir()) == ["question_1.md"]


def test_screen_park_over_a_plan_that_is_not_unsafe_is_clear(tmp_path: Path) -> None:
    _plant(tmp_path)

    assert _run(tmp_path, "screen_park", ScreenState()) == Completed("clear")
    assert screen_record(_records(tmp_path)) == [_PLAN_ARGV]


def test_screen_park_answers_the_last_parked_path(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(
        tmp_path,
        plan=f"unsafe {_PROMPT} {_SHA_A} prescan\nplan: unsafe 1",
        plan_exit=1,
        park=f"discarded: {_ANSWER}\nparked: {_QUESTION}\nparked: {_QUESTION_2}",
    )

    assert _run(tmp_path, "screen_park", ScreenState()) == Completed("parked", _QUESTION_2)
    assert screen_record(_records(tmp_path)) == [_PLAN_ARGV, _PARK_ARGV]


def test_screen_park_with_only_discarded_paths_is_discarded(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(
        tmp_path,
        plan=f"unsafe {_ANSWER} {_SHA_A} prescan\nplan: unsafe 1",
        plan_exit=1,
        park=f"discarded: {_ANSWER}",
    )

    assert _run(tmp_path, "screen_park", ScreenState()) == Completed("discarded")
    assert screen_record(_records(tmp_path)) == [_PLAN_ARGV, _PARK_ARGV]


def test_screen_verdict_with_no_target_is_absent_and_calls_nothing(tmp_path: Path) -> None:
    _plant(tmp_path)
    verdict = _worktree(tmp_path) / _VERDICT_FILE
    verdict.parent.mkdir(parents=True)
    verdict.write_text('{"outcome":"SAFE"}\n', encoding="utf-8")

    assert _run(tmp_path, "screen_verdict", ScreenState()) == Completed("absent")
    assert screen_record(_records(tmp_path)) == []


def test_screen_verdict_with_no_verdict_file_is_absent_and_calls_nothing(tmp_path: Path) -> None:
    _plant(tmp_path)
    state = ScreenState()
    state.target = ScreenTarget(_PROMPT, _SHA_A)

    assert _run(tmp_path, "screen_verdict", state) == Completed("absent")
    assert screen_record(_records(tmp_path)) == []
    assert state.target == ScreenTarget(_PROMPT, _SHA_A)


def _with_verdict_file(tmp_path: Path) -> ScreenState:
    verdict = _worktree(tmp_path) / _VERDICT_FILE
    verdict.parent.mkdir(parents=True)
    verdict.write_text('{"outcome":"SAFE"}\n', encoding="utf-8")
    state = ScreenState()
    state.target = ScreenTarget(_PROMPT, _SHA_A)
    return state


_VERDICT_ARGV: Final = (
    "prompt-injection-screen.sh verdict --branch feat_x --engine task "
    f"--path {_PROMPT} --verdict-file {_VERDICT_FILE}"
)


def test_a_safe_verdict_moves_the_target_to_the_safe_pair(tmp_path: Path) -> None:
    _plant(tmp_path)
    state = _with_verdict_file(tmp_path)

    assert _run(tmp_path, "screen_verdict", state) == Completed("safe")
    assert state.safe == ScreenTarget(_PROMPT, _SHA_C)
    assert state.target is None
    assert screen_record(_records(tmp_path)) == [_VERDICT_ARGV]
    assert not (_worktree(tmp_path) / _VERDICT_FILE).exists()


def test_a_parked_verdict_carries_the_question(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(tmp_path, verdict=f"verdict: UNSAFE\nparked: {_QUESTION}", verdict_exit=1)
    state = _with_verdict_file(tmp_path)

    assert _run(tmp_path, "screen_verdict", state) == Completed("parked", _QUESTION)
    assert state.safe is None
    assert screen_record(_records(tmp_path)) == [_VERDICT_ARGV]


def test_a_discarded_verdict_is_discarded(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(tmp_path, verdict=f"verdict: UNSAFE\ndiscarded: {_ANSWER}", verdict_exit=1)
    state = _with_verdict_file(tmp_path)

    assert _run(tmp_path, "screen_verdict", state) == Completed("discarded")
    assert state.safe is None
    assert screen_record(_records(tmp_path)) == [_VERDICT_ARGV]


def test_record_screened_with_no_safe_pair_is_absent(tmp_path: Path) -> None:
    _plant(tmp_path)

    assert _run(tmp_path, "record_screened", ScreenState()) == Completed("absent")
    assert (_worktree(tmp_path) / _LEDGER).read_text(encoding="utf-8") == _LEDGER_TEXT


def test_record_screened_twice_writes_the_line_once_and_commits_nothing(tmp_path: Path) -> None:
    _plant(tmp_path)
    first = ScreenState()
    first.safe = ScreenTarget(_PROMPT, _SHA_A)
    second = ScreenState()
    second.safe = ScreenTarget(_PROMPT, _SHA_A)

    assert _run(tmp_path, "record_screened", first) == Completed("recorded")
    assert _run(tmp_path, "record_screened", second) == Completed("recorded")
    assert first.safe is None
    assert second.safe is None
    assert (_worktree(tmp_path) / _LEDGER).read_text(encoding="utf-8") == (
        "# Flow progress\n\n## Planning\n"
        "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        f"  - screened: {_PROMPT} sha256={_SHA_A}\n"
        "- [ ] P1. Task plan converged\n"
    )
    assert drive_record(_records(tmp_path)) == []


def test_record_screened_for_the_docs_engine_writes_nothing(tmp_path: Path) -> None:
    _plant(tmp_path)
    state = ScreenState()
    state.safe = ScreenTarget(_PROMPT, _SHA_A)

    assert _run(tmp_path, "record_screened", state, engine="docs") == Completed("recorded")
    assert (_worktree(tmp_path) / _LEDGER).read_text(encoding="utf-8") == _LEDGER_TEXT


def _passed(tmp_path: Path, *, engine: str) -> ScreenState:
    state = ScreenState()
    state.safe = ScreenTarget(_PROMPT, _SHA_A)
    assert _run(tmp_path, "record_screened", state, engine=engine) == Completed("recorded")
    return state


def test_a_pair_passed_for_the_docs_engine_makes_the_next_plan_clear(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = _passed(tmp_path, engine="docs")
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1")

    assert _run(tmp_path, "screen_plan", state, engine="docs") == Completed("clear")
    assert state.target is None


def test_a_passed_path_with_another_sha_is_targeted_again(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = _passed(tmp_path, engine="docs")
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_B}\nplan: screen 1")

    assert _run(tmp_path, "screen_plan", state, engine="docs") == Completed("screen")
    assert state.target == ScreenTarget(_PROMPT, _SHA_B)


def test_screen_plan_targets_the_first_line_not_passed(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = _passed(tmp_path, engine="docs")
    _plant_screen(
        tmp_path,
        plan=f"screen {_PROMPT} {_SHA_A}\nscreen {_ANSWER} {_SHA_B}\nplan: screen 2",
    )

    assert _run(tmp_path, "screen_plan", state, engine="docs") == Completed("screen")
    assert state.target == ScreenTarget(_ANSWER, _SHA_B)


def test_a_task_plan_still_screens_a_pair_its_ledger_does_not_hold(tmp_path: Path) -> None:
    _plant(tmp_path)
    state = _passed(tmp_path, engine="task")
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1")

    assert _run(tmp_path, "screen_plan", state) == Completed("screen")
    assert state.target == ScreenTarget(_PROMPT, _SHA_A)


def test_record_screened_over_a_missing_ledger_is_an_agent_failure(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = ScreenState()
    state.safe = ScreenTarget(_PROMPT, _SHA_A)

    assert _run(tmp_path, "record_screened", state) == Failed(
        "agent", "the ledger 'devscene/flow_progress/feat_x_progress.md' does not exist"
    )


def test_mark_screened_over_a_fresh_state_flips_p0(tmp_path: Path) -> None:
    _plant(tmp_path)
    (_worktree(tmp_path) / _LEDGER).write_text(
        "# Flow progress\n\n## Planning\n"
        "- [ ] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        "- [ ] P1. Task plan converged\n",
        encoding="utf-8",
    )

    assert _run(tmp_path, "mark_screened", ScreenState()) == Completed("marked")
    assert (_worktree(tmp_path) / _LEDGER).read_text(encoding="utf-8") == (
        "# Flow progress\n\n## Planning\n"
        "- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)\n"
        "- [ ] P1. Task plan converged\n"
    )
    assert drive_record(_records(tmp_path)) == []


def test_mark_screened_over_a_ledger_lacking_planning_is_an_agent_failure(
    tmp_path: Path,
) -> None:
    _plant(tmp_path)
    (_worktree(tmp_path) / _LEDGER).write_text("# Flow progress\n", encoding="utf-8")

    assert _run(tmp_path, "mark_screened", ScreenState()) == Failed(
        "agent",
        "the ledger 'devscene/flow_progress/feat_x_progress.md' carries no '## Planning' heading",
    )


def test_commit_screened_over_a_fresh_state_commits_the_ledger_flip(tmp_path: Path) -> None:
    _plant(tmp_path)
    append_screened_line(_worktree(tmp_path), _STATE_DIR, _BRANCH, "task", path=_PROMPT, sha=_SHA_A)

    assert _run(tmp_path, "commit_screened", ScreenState()) == Completed("committed")
    assert drive_record(_records(tmp_path)) == [
        "commit-on-branch.sh --artifact ledger-flip --entry P0"
    ]


def test_commit_screened_with_nothing_to_commit_is_committed(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_wrapper(tmp_path, status=3)

    assert _run(tmp_path, "commit_screened", ScreenState()) == Completed("committed")


def test_commit_screened_for_the_docs_engine_calls_nothing(tmp_path: Path) -> None:
    _plant(tmp_path)

    assert _run(tmp_path, "commit_screened", ScreenState(), engine="docs") == Completed("committed")
    assert drive_record(_records(tmp_path)) == []


def test_commit_screened_contradicted_by_its_return_block_landed_wrong(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_wrapper(tmp_path, files_committed=0)

    assert _run(tmp_path, "commit_screened", ScreenState()) == Completed(
        "landed_wrong", f"commit_sha: {_COMMIT_SHA} — files_committed: 0"
    )


def test_commit_rescreened_over_a_plan_that_is_not_clear_is_changed(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1")

    assert _run(tmp_path, "commit_rescreened", ScreenState()) == Completed("changed")
    assert drive_record(_records(tmp_path)) == []


def test_commit_rescreened_with_no_modified_safe_path_is_clean(tmp_path: Path) -> None:
    _plant(tmp_path)
    _git_worktree(tmp_path)
    _plant_screen(tmp_path, plan=f"safe {_PROMPT} {_SHA_A}\nplan: clear")

    assert _run(tmp_path, "commit_rescreened", ScreenState()) == Completed("clean")
    assert drive_record(_records(tmp_path)) == []


def _modified_prompt(tmp_path: Path) -> None:
    _git_worktree(tmp_path)
    (_worktree(tmp_path) / _PROMPT).write_text("# Task, edited\n", encoding="utf-8")
    _plant_screen(tmp_path, plan=f"safe {_PROMPT} {_SHA_A}\nplan: clear")


def test_commit_rescreened_commits_each_modified_path_and_pushes(tmp_path: Path) -> None:
    _plant(tmp_path)
    _modified_prompt(tmp_path)

    assert _run(tmp_path, "commit_rescreened", ScreenState()) == Completed("committed")
    assert drive_record(_records(tmp_path)) == [
        f"commit-on-branch.sh --artifact rescreened-input --path {_PROMPT} --push"
    ]
    assert screen_record(_records(tmp_path)) == [_PLAN_ARGV]


def test_commit_rescreened_for_docs_over_a_sha_not_passed_is_changed(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = _passed(tmp_path, engine="docs")
    _modified_prompt(tmp_path)
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_B}\nplan: screen 1")

    assert _run(tmp_path, "commit_rescreened", state, engine="docs") == Completed("changed")
    assert drive_record(_records(tmp_path)) == []


def test_commit_rescreened_for_docs_commits_a_passed_edit_by_its_path(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = _passed(tmp_path, engine="docs")
    _modified_prompt(tmp_path)
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1")

    assert _run(tmp_path, "commit_rescreened", state, engine="docs") == Completed("committed")
    assert drive_record(_records(tmp_path)) == [
        f"commit-on-branch.sh --artifact rescreened-input --path {_PROMPT} --push"
    ]


def test_commit_rescreened_for_docs_over_an_unmodified_file_is_clean(tmp_path: Path) -> None:
    _plant(tmp_path, ledger=False)
    state = _passed(tmp_path, engine="docs")
    _git_worktree(tmp_path)
    _plant_screen(tmp_path, plan=f"screen {_PROMPT} {_SHA_A}\nplan: screen 1")

    assert _run(tmp_path, "commit_rescreened", state, engine="docs") == Completed("clean")
    assert drive_record(_records(tmp_path)) == []


def test_commit_rescreened_contradicted_by_its_return_block_landed_wrong(tmp_path: Path) -> None:
    _plant(tmp_path)
    _modified_prompt(tmp_path)
    _plant_wrapper(tmp_path, files_committed=0)

    assert _run(tmp_path, "commit_rescreened", ScreenState()) == Completed(
        "landed_wrong", f"commit_sha: {_COMMIT_SHA} — files_committed: 0"
    )


@pytest.mark.parametrize(("pushed", "held"), [("held", True), ("yes", False)])
def test_commit_rescreened_is_committed_and_sets_the_latch_for_a_held_push_alone(
    tmp_path: Path, pushed: str, held: bool
) -> None:
    _plant(tmp_path)
    _modified_prompt(tmp_path)
    _plant_wrapper(tmp_path, pushed=pushed)
    latch = HeldPushLatch()

    result = _run(tmp_path, "commit_rescreened", ScreenState(), latch=latch)

    assert result == Completed("committed")
    assert latch.held is held


def test_a_held_commit_rescreened_that_landed_wrong_is_landed_wrong(tmp_path: Path) -> None:
    _plant(tmp_path)
    _modified_prompt(tmp_path)
    _plant_wrapper(tmp_path, files_committed=0, pushed="held")
    latch = HeldPushLatch()

    assert _run(tmp_path, "commit_rescreened", ScreenState(), latch=latch) == Completed(
        "landed_wrong", f"commit_sha: {_COMMIT_SHA} — files_committed: 0"
    )
    assert latch.held is False


def test_a_screen_script_failure_is_an_agent_failure(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_screen(tmp_path, plan="", plan_exit=2)

    assert _run(tmp_path, "screen_plan", ScreenState()) == Failed(
        "agent", "prompt-injection-screen.sh plan exited 2: no message"
    )


def test_a_wrapper_failure_under_commit_screened_is_an_agent_failure(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_wrapper(tmp_path, status=1)

    assert _run(tmp_path, "commit_screened", ScreenState()) == Failed(
        "agent", "commit-on-branch.sh --artifact ledger-flip exited 1: the remote refused the push"
    )


def test_a_wrapper_failure_under_commit_rescreened_is_an_agent_failure(tmp_path: Path) -> None:
    _plant(tmp_path)
    _modified_prompt(tmp_path)
    _plant_wrapper(tmp_path, status=1)

    assert _run(tmp_path, "commit_rescreened", ScreenState()) == Failed(
        "agent",
        "commit-on-branch.sh --artifact rescreened-input exited 1: the remote refused the push",
    )


def test_a_wrapper_ref_lock_is_an_infra_failure(tmp_path: Path) -> None:
    _plant(tmp_path)
    _plant_wrapper(tmp_path, status=4)

    assert _run(tmp_path, "commit_screened", ScreenState()) == Failed(
        "infra", "commit-on-branch.sh --artifact ledger-flip exited 4: the remote refused the push"
    )
