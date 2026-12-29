"""The rule this file exists to enforce: `commit_wrapper_path` resolves the main checkout's
`<scriptsDir>/commit-on-branch.sh`; `commit_artifact` runs the commit wrapper as one fixed
argument vector under the worktree, passing `--iteration` right after `--round` when given,
`--flip` when given, one `--path` per given path in order before `--push` and none when no path is
given, and `--push` only when asked, with `--hold-workflows` after it only outside a GitHub job and
only when an unpushed commit changes a workflow file;
reads exit `0` and exit `3` into a `CommitResult` from the return block's prefixed lines in any
order; maps exit `4` to a `CommitRefLockError` and any other exit to a `CommitPointError` naming
the last stdout `error: ` line's cause or `no message`; and leaves no child behind when cancelled;
`commit_artifact_retrying` retries a ref lock alone, up to three calls, and raises the last one;
`commit_artifact_twice` makes the same call a second time after any refusal, never a third, unless
the caller's check finds the commit landed, which is `None`, and raises the second refusal;
`landed_wrong_reason` names each way a commit can land other than asked, and nothing for a clean
landing or an exit-`3` result; `commit_unit` runs the wrapper's `--unit` form with `--findings`
only when given, then `--prefix` only when given, then `--leave-out` only when given, for a `task`
and a `review_item` alike, `--require-work` last and only when asked, and never `--push`, maps
its exits as `commit_artifact` does and exit `5` to a `CommitNoWorkError`,
reads `staged:` and `index_sync:`, and refuses an unknown unit before any child runs;
`write_leave_out` writes each path NUL-terminated and returns the list's repo-relative path;
`unit_landed_wrong_reason` names a missing `commit_sha:` and an untick, and nothing for a ticked or
already-ticked entry;
`commit_review_file` runs the wrapper's `--unit review_plan_file` form with `--plan`, then
`--leave-out` only when given, then `--extra` only when given, then `--flip` only when given, never
`--push` or `--id`, and maps exits
`0`, `3`, `4` and `5` as `commit_unit` does; `commit_test_pass` runs the wrapper's
`--unit ui_test_pass` form with `--plan`, `--id` and `--extra` and never `--push`, and maps its
exits the same way; `flip_ledger_entry` flips only an open entry's first
line, a loop row's `A`, a review entry, each skeptic review entry, the code-review entry `C`, the
interactive tests' entry `E`, the docs entry `Dd`, the branch-statistics entry `Ds`, the
improvement-observations entry `Do`, the clarification-digest entry `Dc`, the run-complete entry
`D`, the fix-implementation entry `R3`, the UI-test plan entry `RU`, the user-review Run gates
entry `RG`, the round's docs entry `R5d` — leaving `R5s` and `R5` open — the round's statistics
entry `R5s` — leaving `R5` open — the round's improvement-observations entry `R5o` — leaving `R5c`
and `R5` open — the round's clarification-digest entry `R5c` — leaving `R5` open — and the
round-complete entry `R5` — leaving `R5c` untouched — as well as a planning entry, leaves a
resolved one byte-identical, and refuses an unknown entry, the round's QA entry `R4` included, a
missing ledger and a missing line with their exact messages.

Every wrapper is a fake planted under `tmp_path` that logs its arguments, prints a scripted
stdout and exits with a scripted status; every ledger is planted under `tmp_path`. Every expected
value is a literal written from the task plan's rules, never taken from the code under test. No
case asserts a duration: the only clocks are the bounded waits for a pid file to appear and for a
pid to disappear.

Deliberately not covered:
- The real `commit-on-branch.sh`: its subjects, path sets, re-sync and push are its own suites'.
"""

import asyncio
import os
import stat
import time
from pathlib import Path

import pytest

from devscene_flow_host.host.commit_points import (
    CommitNoWorkError,
    CommitPointError,
    CommitRefLockError,
    CommitResult,
    commit_artifact,
    commit_artifact_retrying,
    commit_artifact_twice,
    commit_review_file,
    commit_test_pass,
    commit_unit,
    commit_wrapper_path,
    flip_ledger_entry,
    landed_wrong_reason,
    unit_landed_wrong_reason,
    write_leave_out,
)
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git

_BOUNDED_WAIT_SECONDS = 20.0
_POLL_SECONDS = 0.05
_STATE_DIR = "devscene"
_BRANCH = "feat_x"
_LEDGER_REL = "devscene/flow_progress/feat_x_progress.md"


@pytest.fixture(autouse=True)
def _outside_a_job(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _plant_wrapper(tmp_path: Path, *, stdout: str = "", status: int = 0, body: str = "") -> Path:
    wrapper = tmp_path / "bin" / "commit-on-branch.sh"
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / "bin" / "stdout.txt").write_text(stdout, encoding="utf-8")
    wrapper.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        "(IFS=$'\\t'; printf '%s\\n' \"$*\") >>\"$here/calls.log\"\n"
        'pwd -P >>"$here/cwd.log"\n'
        f"{body}"
        'cat "$here/stdout.txt"\n'
        f"exit {status}\n",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    return wrapper


def _worktree(tmp_path: Path) -> Path:
    worktree = tmp_path / "worktree"
    worktree.mkdir(exist_ok=True)
    return worktree


def _calls(wrapper: Path) -> list[str]:
    return (wrapper.parent / "calls.log").read_text(encoding="utf-8").splitlines()


def _commit(
    wrapper: Path,
    worktree: Path,
    kind: str,
    *,
    round_number: int | None = None,
    iteration: int | None = None,
    entry: str | None = None,
    flip: str | None = None,
    paths: tuple[str, ...] = (),
    push: bool = True,
) -> CommitResult:
    return asyncio.run(
        commit_artifact(
            wrapper,
            worktree,
            kind,
            round_number=round_number,
            iteration=iteration,
            entry=entry,
            flip=flip,
            paths=paths,
            push=push,
        )
    )


def test_the_wrapper_path_is_under_the_main_checkouts_scripts_dir(tmp_path: Path) -> None:
    (tmp_path / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "tools/scripts/"}', encoding="utf-8"
    )
    assert commit_wrapper_path(tmp_path) == tmp_path / "tools" / "scripts" / "commit-on-branch.sh"


def test_the_wrapper_path_takes_the_default_scripts_dir(tmp_path: Path) -> None:
    (tmp_path / "devscene.config.json").write_text('{"defaultBranch": "main"}', encoding="utf-8")
    assert commit_wrapper_path(tmp_path) == tmp_path / "devscene-scripts" / "commit-on-branch.sh"


def test_a_plan_round_call_passes_its_round(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "plan-round", round_number=2)
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tplan-round\t--round\t2\t--push"]
    assert (wrapper.parent / "cwd.log").read_text(encoding="utf-8") == f"{worktree.resolve()}\n"


@pytest.mark.parametrize("iteration", [0, 3])
def test_a_fix_plan_round_call_passes_its_iteration_right_after_its_round(
    tmp_path: Path, iteration: int
) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "fix-plan-round", round_number=2, iteration=iteration, flip="R1")
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--artifact\tfix-plan-round\t--round\t2\t--iteration\t{iteration}"
        "\t--flip\tR1\t--push"
    ]


def test_a_ledger_flip_call_passes_its_entry(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "ledger-flip", entry="P1")
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tledger-flip\t--entry\tP1\t--push"]


def test_a_task_plan_call_passes_neither_round_nor_entry(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "task-plan")
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\ttask-plan\t--push"]


def test_a_flip_without_a_push_passes_flip_and_omits_push(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "story-plan", flip="P1", push=False)
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tstory-plan\t--flip\tP1"]


def test_each_path_passes_its_own_path_flag_in_order_before_push(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "rescreened-input", paths=("a", "b"), push=True)
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--artifact\trescreened-input\t--path\ta\t--path\tb\t--push"
    ]


def test_no_paths_passes_no_path_flag(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "rescreened-input", paths=())
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\trescreened-input\t--push"]


def _repository(tmp_path: Path, rel: str) -> Path:
    """A repository on `feat_x` whose one commit `origin` lacks changes `rel`."""
    root = _worktree(tmp_path)
    git(root, "init", "-q", "-b", _BRANCH)
    for name in ("README.md", rel):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x\n", encoding="utf-8")
    commit(root, [root / "README.md"], "one")
    git(root, "update-ref", f"refs/remotes/origin/{_BRANCH}", "HEAD")
    commit(root, [root / rel], "two")
    return root


@pytest.mark.parametrize(
    ("rel", "job_mode", "push", "ending"),
    [
        (".github/workflows/ci.yml", "", True, "\t--push\t--hold-workflows"),
        ("src/app.py", "", True, "\t--push"),
        (".github/workflows/ci.yml", "1", True, "\t--push"),
        (".github/workflows/ci.yml", "", False, ""),
    ],
)
def test_hold_workflows_is_passed_only_for_a_local_push_of_a_workflow_commit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    rel: str,
    job_mode: str,
    push: bool,
    ending: str,
) -> None:
    monkeypatch.setenv("HARNESS_JOB_MODE", job_mode)
    wrapper = _plant_wrapper(tmp_path)
    worktree = _repository(tmp_path, rel)
    _commit(wrapper, worktree, "task-plan", push=push)
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\ttask-plan{ending}"]


def test_a_directory_that_is_no_repository_passes_no_hold_workflows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _commit(wrapper, worktree, "task-plan")
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\ttask-plan\t--push"]


@pytest.mark.parametrize(
    ("stdout", "status", "committed"),
    [
        ("commit_sha: abc\npushed: held\n", 0, True),
        ("error: nothing to commit\npushed: held\n", 3, False),
    ],
)
def test_a_held_push_is_read_on_exit_0_and_on_exit_3(
    tmp_path: Path, stdout: str, status: int, committed: bool
) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout=stdout, status=status)
    result = _commit(wrapper, _worktree(tmp_path), "task-plan")
    assert (result.committed, result.pushed) == (committed, "held")


def test_exit_0_is_committed(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="commit_sha: abc\n", status=0)
    assert _commit(wrapper, _worktree(tmp_path), "task-plan").committed is True


def test_exit_3_is_nothing_to_commit(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: nothing to commit\npushed: yes\n", status=3)
    assert _commit(wrapper, _worktree(tmp_path), "task-plan") == CommitResult(
        committed=False,
        commit_sha=None,
        subject=None,
        files_committed=None,
        plan_flipped=None,
        ledger_flipped=None,
        pushed="yes",
        staged=None,
        index_sync=None,
    )


def test_the_return_block_is_read_by_prefix_in_any_order(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(
        tmp_path,
        stdout=(
            "pushed: no\n"
            "ledger_flipped: - [x] P1. Story plan written\n"
            "files_committed: 2\n"
            "staged: x\n"
            "commit_sha: 0123abc\n"
            "plan_flipped: none\n"
            "subject: docs: story plan for feat_x\n"
        ),
        status=0,
    )
    assert _commit(wrapper, _worktree(tmp_path), "story-plan", flip="P1") == CommitResult(
        committed=True,
        commit_sha="0123abc",
        subject="docs: story plan for feat_x",
        files_committed=2,
        plan_flipped="none",
        ledger_flipped="- [x] P1. Story plan written",
        pushed="no",
        staged="x",
        index_sync=None,
    )


def test_exit_4_raises_a_ref_lock_error(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: ref lock held\n", status=4)
    with pytest.raises(CommitRefLockError) as caught:
        _commit(wrapper, _worktree(tmp_path), "task-plan")
    assert str(caught.value) == "commit-on-branch.sh --artifact task-plan exited 4: ref lock held"


def test_exit_1_raises_with_the_last_error_line(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(
        tmp_path, stdout="staged: x\nerror: earlier\nerror: refused\ndone\n", status=1
    )
    with pytest.raises(CommitPointError) as caught:
        _commit(wrapper, _worktree(tmp_path), "task-plan")
    assert type(caught.value) is CommitPointError
    assert str(caught.value) == "commit-on-branch.sh --artifact task-plan exited 1: refused"


def test_exit_2_without_an_error_line_raises_with_no_message(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="something else\n", status=2)
    with pytest.raises(CommitPointError) as caught:
        _commit(wrapper, _worktree(tmp_path), "plan-round", round_number=1)
    assert str(caught.value) == "commit-on-branch.sh --artifact plan-round exited 2: no message"


_LOCKED_ONCE = (
    'if [ "$(wc -l <"$here/calls.log")" -eq 1 ]; then\n'
    "  echo 'error: ref lock held'\n"
    "  exit 4\n"
    "fi\n"
)
_STATISTICS_CALL = "--repo\t{worktree}\t--artifact\tstatistics\t--flip\tDs\t--push"


def test_a_ref_lock_that_clears_on_the_second_call_returns_the_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    wrapper = _plant_wrapper(tmp_path, stdout="commit_sha: abc\n", body=_LOCKED_ONCE)
    worktree = _worktree(tmp_path)
    result = asyncio.run(commit_artifact_retrying(wrapper, worktree, "statistics", flip="Ds"))
    assert result.committed is True
    assert result.commit_sha == "abc"
    assert _calls(wrapper) == [_STATISTICS_CALL.format(worktree=worktree)] * 2


def test_a_ref_lock_that_never_clears_raises_after_three_calls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    wrapper = _plant_wrapper(tmp_path, stdout="error: ref lock held\n", status=4)
    worktree = _worktree(tmp_path)
    with pytest.raises(CommitRefLockError) as caught:
        asyncio.run(commit_artifact_retrying(wrapper, worktree, "graph-hash", push=False))
    assert str(caught.value) == "commit-on-branch.sh --artifact graph-hash exited 4: ref lock held"
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--artifact\tgraph-hash"] * 3


def test_another_refusal_is_not_retried(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    wrapper = _plant_wrapper(tmp_path, stdout="error: refused\n", status=1)
    with pytest.raises(CommitPointError) as caught:
        asyncio.run(commit_artifact_retrying(wrapper, _worktree(tmp_path), "statistics"))
    assert type(caught.value) is CommitPointError
    assert str(caught.value) == "commit-on-branch.sh --artifact statistics exited 1: refused"
    assert len(_calls(wrapper)) == 1


_LANDED = "commit_sha: abc\nfiles_committed: 2\n"
_LOCKED = "  echo 'error: ref lock held'\n  exit 4\n"
_REFUSED = "  echo 'error: no'\n  exit 1\n"
_LANDED_WRONG = "  printf 'commit_sha: abc\\nfiles_committed: 0\\n'\n  exit 0\n"
_REFUSALS = [
    (_LOCKED, "commit-on-branch.sh --artifact docs-targets exited 4: ref lock held"),
    (_REFUSED, "commit-on-branch.sh --artifact docs-targets exited 1: no"),
    (_LANDED_WRONG, "commit_sha: abc — files_committed: 0"),
]


def _twice(wrapper: Path, worktree: Path, *answers: bool) -> tuple[CommitResult | None, int]:
    """The result, and how often `landed` was asked. Asking past `answers` is an error."""
    remaining = list(answers)

    async def landed() -> bool:
        return remaining.pop(0)

    result = asyncio.run(
        commit_artifact_twice(
            wrapper, worktree, "docs-targets", landed=landed, paths=("a", "b"), push=True
        )
    )
    return result, len(answers) - len(remaining)


def _twice_call(worktree: Path) -> str:
    return f"--repo\t{worktree}\t--artifact\tdocs-targets\t--path\ta\t--path\tb\t--push"


def _first_call_only(refusal: str) -> str:
    return f'if [ "$(wc -l <"$here/calls.log")" -eq 1 ]; then\n{refusal}fi\n'


def test_a_first_call_that_lands_is_the_only_one(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout=_LANDED)
    worktree = _worktree(tmp_path)
    result, asked = _twice(wrapper, worktree)
    assert result is not None
    assert result.commit_sha == "abc"
    assert asked == 0
    assert _calls(wrapper) == [_twice_call(worktree)]


@pytest.mark.parametrize("refusal", [refusal for refusal, _ in _REFUSALS])
def test_any_first_refusal_is_followed_by_the_same_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, refusal: str
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    wrapper = _plant_wrapper(tmp_path, stdout=_LANDED, body=_first_call_only(refusal))
    worktree = _worktree(tmp_path)
    result, asked = _twice(wrapper, worktree, False)
    assert result is not None
    assert result.files_committed == 2
    assert asked == 1
    assert _calls(wrapper) == [_twice_call(worktree)] * 2


@pytest.mark.parametrize(("refusal", "message"), _REFUSALS)
def test_a_second_refusal_is_raised_with_no_third_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, refusal: str, message: str
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    wrapper = _plant_wrapper(tmp_path, body=refusal)
    worktree = _worktree(tmp_path)
    with pytest.raises(CommitPointError) as caught:
        _twice(wrapper, worktree, False, False)
    assert type(caught.value) is CommitPointError
    assert str(caught.value) == message
    assert _calls(wrapper) == [_twice_call(worktree)] * 2


@pytest.mark.parametrize("answers", [(True,), (False, True)])
def test_a_refused_call_whose_commit_is_at_head_is_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answers: tuple[bool, ...]
) -> None:
    monkeypatch.setenv("PD_BACKOFF_SECS", "0")
    wrapper = _plant_wrapper(tmp_path, body=_REFUSED)
    worktree = _worktree(tmp_path)
    assert _twice(wrapper, worktree, *answers) == (None, len(answers))
    assert _calls(wrapper) == [_twice_call(worktree)] * len(answers)


def _result(
    *,
    committed: bool = True,
    commit_sha: str | None = "0123abc",
    files_committed: int | None = 2,
    ledger_flipped: str | None = "none",
) -> CommitResult:
    return CommitResult(
        committed=committed,
        commit_sha=commit_sha,
        subject="docs: x",
        files_committed=files_committed,
        plan_flipped="none",
        ledger_flipped=ledger_flipped,
        pushed="no",
        staged=None,
        index_sync=None,
    )


def test_a_clean_landing_has_no_reason() -> None:
    assert landed_wrong_reason(_result(), flip=None) is None


@pytest.mark.parametrize(
    "ledger_flipped",
    ["- [x] P2. Task plans — round 3", "already-[x]: - [x] P2. x — not flipped by this call"],
)
def test_a_clean_flip_landing_has_no_reason(ledger_flipped: str) -> None:
    assert landed_wrong_reason(_result(ledger_flipped=ledger_flipped), flip="P2") is None


def test_an_exit_3_result_has_no_reason() -> None:
    result = _result(committed=False, commit_sha=None, files_committed=None, ledger_flipped=None)
    assert landed_wrong_reason(result, flip="P1") is None


def test_zero_files_committed_is_landed_wrong() -> None:
    assert landed_wrong_reason(_result(files_committed=0), flip=None) == (
        "commit_sha: 0123abc — files_committed: 0"
    )


def test_unreported_files_committed_is_landed_wrong() -> None:
    assert landed_wrong_reason(_result(files_committed=None), flip=None) == (
        "commit_sha: 0123abc — files_committed: not reported"
    )


@pytest.mark.parametrize(
    ("ledger_flipped", "expected"),
    [
        ("none", "commit_sha: 0123abc — ledger_flipped: none, not P1"),
        ("- [x] P10. other", "commit_sha: 0123abc — ledger_flipped: - [x] P10. other, not P1"),
        (None, "commit_sha: 0123abc — ledger_flipped: not reported, not P1"),
    ],
)
def test_a_flip_that_did_not_land_is_landed_wrong(
    ledger_flipped: str | None, expected: str
) -> None:
    assert landed_wrong_reason(_result(ledger_flipped=ledger_flipped), flip="P1") == expected


def test_a_landing_with_no_flip_and_no_ledger_flipped_line_has_no_reason() -> None:
    assert landed_wrong_reason(_result(ledger_flipped=None), flip=None) is None


def test_a_missing_commit_sha_is_landed_wrong() -> None:
    assert landed_wrong_reason(_result(commit_sha=None), flip=None) == (
        "commit_sha: not reported — no commit_sha: line"
    )


_PLAN = "devscene/task_plans/feat_x/feat_x_story_plan.md"


def _unit(
    wrapper: Path,
    worktree: Path,
    unit: str,
    *,
    unit_id: str = "3",
    findings: str | None = None,
    prefix: str | None = None,
    require_work: bool = False,
    leave_out: str | None = None,
) -> CommitResult:
    return asyncio.run(
        commit_unit(
            wrapper,
            worktree,
            unit,
            plan=_PLAN,
            unit_id=unit_id,
            findings=findings,
            prefix=prefix,
            require_work=require_work,
            leave_out=leave_out,
        )
    )


def test_a_task_unit_call_passes_unit_plan_and_id_and_no_push(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(wrapper, worktree, "task")
    assert _calls(wrapper) == [f"--repo\t{worktree}\t--unit\ttask\t--plan\t{_PLAN}\t--id\t3"]
    assert (wrapper.parent / "cwd.log").read_text(encoding="utf-8") == f"{worktree.resolve()}\n"


def test_a_review_item_call_with_findings_ends_with_findings(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(wrapper, worktree, "review_item", unit_id="2", findings="devscene/reviews/item_2")
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_item\t--plan\t{_PLAN}\t--id\t2"
        "\t--findings\tdevscene/reviews/item_2"
    ]


def test_require_work_is_passed_last_after_findings(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(wrapper, worktree, "review_item", unit_id="2", findings="r/item_2", require_work=True)
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_item\t--plan\t{_PLAN}\t--id\t2"
        "\t--findings\tr/item_2\t--require-work"
    ]


def test_a_prefix_is_passed_after_findings_and_before_require_work(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(
        wrapper,
        worktree,
        "review_item",
        unit_id="2",
        findings="r/item_2",
        prefix="refactor",
        require_work=True,
    )
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_item\t--plan\t{_PLAN}\t--id\t2"
        "\t--findings\tr/item_2\t--prefix\trefactor\t--require-work"
    ]


def test_require_work_is_passed_without_findings(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(wrapper, worktree, "task", require_work=True)
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\ttask\t--plan\t{_PLAN}\t--id\t3\t--require-work"
    ]


def test_a_leave_out_list_is_passed_before_require_work(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(wrapper, worktree, "task", require_work=True, leave_out="devscene/left")
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\ttask\t--plan\t{_PLAN}\t--id\t3"
        "\t--leave-out\tdevscene/left\t--require-work"
    ]


@pytest.mark.parametrize(
    ("leave_out", "flag"), [(None, ""), ("devscene/left", "\t--leave-out\tdevscene/left")]
)
def test_a_review_item_passes_a_leave_out_list_only_when_given(
    tmp_path: Path, leave_out: str | None, flag: str
) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _unit(
        wrapper,
        worktree,
        "review_item",
        unit_id="2",
        findings="r/item_2",
        prefix="chore",
        require_work=True,
        leave_out=leave_out,
    )
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_item\t--plan\t{_PLAN}\t--id\t2"
        f"\t--findings\tr/item_2\t--prefix\tchore{flag}\t--require-work"
    ]


def test_a_leave_out_list_is_written_nul_terminated(tmp_path: Path) -> None:
    path = tmp_path / "devscene" / "lists" / "feat_x.leave-out"
    assert write_leave_out(tmp_path, path, ["a b.txt", "docs/é.md"]) == (
        "devscene/lists/feat_x.leave-out"
    )
    assert path.read_bytes() == b"a b.txt\0docs/\xc3\xa9.md\0"


def test_a_unit_exit_5_raises_a_no_work_error(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(
        tmp_path,
        stdout=(
            "error: --require-work: no work file in the stage set — "
            "devscene/task_plans/feat_x/feat_x_story_plan.md was the whole diff\n"
        ),
        status=5,
    )
    with pytest.raises(CommitNoWorkError) as caught:
        _unit(wrapper, _worktree(tmp_path), "task", require_work=True)
    assert str(caught.value) == (
        "commit-on-branch.sh --unit task exited 5: --require-work: no work file in the stage set"
        " — devscene/task_plans/feat_x/feat_x_story_plan.md was the whole diff"
    )


def test_a_unit_exit_3_is_nothing_to_commit(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: nothing to commit\npushed: no\n", status=3)
    assert _unit(wrapper, _worktree(tmp_path), "task") == CommitResult(
        committed=False,
        commit_sha=None,
        subject=None,
        files_committed=None,
        plan_flipped=None,
        ledger_flipped=None,
        pushed="no",
        staged=None,
        index_sync=None,
    )


def test_a_unit_exit_4_raises_a_ref_lock_error(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: ref lock held\n", status=4)
    with pytest.raises(CommitRefLockError) as caught:
        _unit(wrapper, _worktree(tmp_path), "task")
    assert str(caught.value) == "commit-on-branch.sh --unit task exited 4: ref lock held"


def test_a_unit_exit_1_raises_a_commit_point_error(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: refused\n", status=1)
    with pytest.raises(CommitPointError) as caught:
        _unit(wrapper, _worktree(tmp_path), "review_item")
    assert type(caught.value) is CommitPointError
    assert str(caught.value) == "commit-on-branch.sh --unit review_item exited 1: refused"


def test_a_unit_return_reads_staged_and_index_sync(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(
        tmp_path,
        stdout=(
            "commit_sha: 0123abc\n"
            "subject: feat: Task 3 — x\n"
            "files_committed: 1\n"
            "plan_flipped: - [x] **Task 3** — x _(layer: cli)_\n"
            "ledger_flipped: none\n"
            "pushed: no\n"
            "staged: index-only — p was the whole diff; no work file was staged\n"
            "index_sync: failed — exit 1, boom\n"
        ),
        status=0,
    )
    assert _unit(wrapper, _worktree(tmp_path), "task") == CommitResult(
        committed=True,
        commit_sha="0123abc",
        subject="feat: Task 3 — x",
        files_committed=1,
        plan_flipped="- [x] **Task 3** — x _(layer: cli)_",
        ledger_flipped="none",
        pushed="no",
        staged="index-only — p was the whole diff; no work file was staged",
        index_sync="failed — exit 1, boom",
    )


def test_an_unknown_unit_raises_before_the_wrapper_runs(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    with pytest.raises(ValueError) as caught:
        _unit(wrapper, _worktree(tmp_path), "ui_test_pass")
    assert str(caught.value) == "commit_unit takes task or review_item, not 'ui_test_pass'"
    assert not (wrapper.parent / "calls.log").exists()


def _unit_result(
    *, committed: bool = True, commit_sha: str | None = "0123abc", plan_flipped: str | None
) -> CommitResult:
    return CommitResult(
        committed=committed,
        commit_sha=commit_sha,
        subject="feat: x",
        files_committed=1,
        plan_flipped=plan_flipped,
        ledger_flipped="none",
        pushed="no",
        staged=None,
        index_sync=None,
    )


@pytest.mark.parametrize(
    "plan_flipped",
    [
        "- [x] **Task 3** — Add x _(layer: cli)_",
        "already-[x]: - [x] **Task 3** — Add x — not flipped by this call",
    ],
)
def test_a_ticked_unit_has_no_reason(plan_flipped: str) -> None:
    result = _unit_result(plan_flipped=plan_flipped)
    assert unit_landed_wrong_reason(result, word="Task", unit_id="3") is None


@pytest.mark.parametrize(
    "plan_flipped",
    [
        "3. [x] **Test 3** — Log in",
        "already-[x]: 3. [x] **Test 3** — Log in — not flipped by this call",
    ],
)
def test_a_ticked_test_has_no_reason(plan_flipped: str) -> None:
    result = _unit_result(plan_flipped=plan_flipped)
    assert unit_landed_wrong_reason(result, word="Test", unit_id="3") is None


def test_a_unit_exit_3_result_has_no_reason() -> None:
    result = _unit_result(committed=False, commit_sha=None, plan_flipped=None)
    assert unit_landed_wrong_reason(result, word="Task", unit_id="3") is None


@pytest.mark.parametrize(
    ("plan_flipped", "expected"),
    [
        ("none", "commit_sha: 0123abc — plan_flipped: none, not Task 3"),
        (
            "- [x] **Task 30** — other",
            "commit_sha: 0123abc — plan_flipped: - [x] **Task 30** — other, not Task 3",
        ),
        (None, "commit_sha: 0123abc — plan_flipped: not reported, not Task 3"),
    ],
)
def test_an_unticked_unit_is_landed_wrong(plan_flipped: str | None, expected: str) -> None:
    result = _unit_result(plan_flipped=plan_flipped)
    assert unit_landed_wrong_reason(result, word="Task", unit_id="3") == expected


def test_a_unit_with_no_commit_sha_is_landed_wrong() -> None:
    result = _unit_result(commit_sha=None, plan_flipped="- [x] **Task 3** — x")
    assert unit_landed_wrong_reason(result, word="Task", unit_id="3") == (
        "commit_sha: not reported — no commit_sha: line"
    )


def _wait_for_pid(pid_file: Path) -> int:
    deadline = time.monotonic() + _BOUNDED_WAIT_SECONDS
    while time.monotonic() < deadline:
        text = pid_file.read_text(encoding="utf-8") if pid_file.exists() else ""
        if text.endswith("\n"):
            return int(text)
        time.sleep(_POLL_SECONDS)
    raise AssertionError(f"{pid_file} never appeared")


def _assert_gone(pid: int) -> None:
    deadline = time.monotonic() + _BOUNDED_WAIT_SECONDS
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        time.sleep(_POLL_SECONDS)
    raise AssertionError(f"process {pid} outlived the cancelled commit_artifact")


def test_a_cancelled_call_leaves_no_child(tmp_path: Path) -> None:
    pid_file = tmp_path / "wrapper.pid"
    wrapper = _plant_wrapper(tmp_path, body=f"echo $$ >'{pid_file}'\nexec sleep 300\n")
    worktree = _worktree(tmp_path)

    async def scenario() -> int:
        task = asyncio.create_task(commit_artifact(wrapper, worktree, "task-plan"))
        pid = await asyncio.to_thread(_wait_for_pid, pid_file)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        return pid

    _assert_gone(asyncio.run(scenario()))


def _plant_ledger(tmp_path: Path, text: str) -> Path:
    ledger = tmp_path / _LEDGER_REL
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_bytes(text.encode("utf-8"))
    return ledger


def test_an_open_entry_is_flipped_with_the_rest_of_its_line_kept(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path,
        "# Progress\n\n- [x] P1. Story plan written\n- [ ] P2. Task plans — round 3\n"
        "- [ ] P3. Plan review\n- [ ] P2. a later duplicate\n",
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "P2") is True
    assert ledger.read_bytes() == (
        b"# Progress\n\n- [x] P1. Story plan written\n- [x] P2. Task plans \xe2\x80\x94 round 3\n"
        b"- [ ] P3. Plan review\n- [ ] P2. a later duplicate\n"
    )
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o644
    assert sorted(entry.name for entry in ledger.parent.iterdir()) == ["feat_x_progress.md"]


@pytest.mark.parametrize("mark", ["- [x] ", "- [-] "])
def test_a_resolved_entry_is_left_byte_identical(tmp_path: Path, mark: str) -> None:
    text = f"# Progress\n{mark}P1. done already\n- [ ] P1. a later open line\n"
    ledger = _plant_ledger(tmp_path, text)
    ledger.chmod(0o600)
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "P1") is False
    assert ledger.read_bytes() == text.encode("utf-8")
    assert stat.S_IMODE(ledger.stat().st_mode) == 0o600


def test_a_ledger_with_no_line_for_the_entry_is_refused(tmp_path: Path) -> None:
    _plant_ledger(tmp_path, "# Progress\n- [ ] P1. a\n- [ ] P10. not P1\n")
    with pytest.raises(RecordError) as caught:
        flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "P3")
    assert str(caught.value) == (
        "the ledger 'devscene/flow_progress/feat_x_progress.md' carries no P3 line"
    )


def test_a_missing_ledger_is_refused(tmp_path: Path) -> None:
    with pytest.raises(RecordError) as caught:
        flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "P1")
    assert str(caught.value) == (
        "the ledger 'devscene/flow_progress/feat_x_progress.md' does not exist"
    )


def test_an_unknown_entry_is_refused(tmp_path: Path) -> None:
    _plant_ledger(tmp_path, "- [ ] P4. x\n")
    with pytest.raises(ValueError) as caught:
        flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "P4")
    assert str(caught.value) == (
        "flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g, A2f, Bg, Bm, C2g, C2m, C2f,"
        " C, E, G, Dd, Ds, Do, Dc, D, R3, RU, RG, R5d, R5s, R5o, R5c or R5, not 'P4'"
    )


def test_an_unknown_review_entry_is_refused(tmp_path: Path) -> None:
    _plant_ledger(tmp_path, "- [ ] B. x\n")
    with pytest.raises(ValueError) as caught:
        flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "B")
    assert str(caught.value) == (
        "flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g, A2f, Bg, Bm, C2g, C2m, C2f,"
        " C, E, G, Dd, Ds, Do, Dc, D, R3, RU, RG, R5d, R5s, R5o, R5c or R5, not 'B'"
    )


def test_a_review_entry_is_flipped_with_the_rest_of_its_line_kept(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, "- [x] A. done\n- [ ] A2g. Architecture review — generate\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "A2g") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] A. done\n- [x] A2g. Architecture review — generate\n"
    )


def test_a_skipped_review_entry_is_left_untouched(tmp_path: Path) -> None:
    text = "- [-] A1.5g. Parity review — generate\n"
    ledger = _plant_ledger(tmp_path, text)
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "A1.5g") is False
    assert ledger.read_bytes() == text.encode("utf-8")


@pytest.mark.parametrize("entry", ["Bm", "C"])
def test_the_branch_review_meta_and_code_review_entries_are_flipped(
    tmp_path: Path, entry: str
) -> None:
    ledger = _plant_ledger(
        tmp_path,
        "- [x] Bg. Branch review generated & committed\n"
        "- [ ] Bm. Review-plan meta-review PASS (B.2)\n"
        "- [ ] C. Code-review findings fixed\n",
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, entry) is True
    expected = {
        "Bm": "- [x] Bg. Branch review generated & committed\n"
        "- [x] Bm. Review-plan meta-review PASS (B.2)\n"
        "- [ ] C. Code-review findings fixed\n",
        "C": "- [x] Bg. Branch review generated & committed\n"
        "- [ ] Bm. Review-plan meta-review PASS (B.2)\n"
        "- [x] C. Code-review findings fixed\n",
    }[entry]
    assert ledger.read_text(encoding="utf-8") == expected


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        (
            "C2g",
            "- [x] C2g. Skeptic review resolved\n- [ ] C2m. m\n- [ ] C2f. f\n",
        ),
        (
            "C2m",
            "- [ ] C2g. Skeptic review resolved\n- [x] C2m. m\n- [ ] C2f. f\n",
        ),
        (
            "C2f",
            "- [ ] C2g. Skeptic review resolved\n- [ ] C2m. m\n- [x] C2f. f\n",
        ),
    ],
)
def test_each_skeptic_review_entry_is_flipped(tmp_path: Path, entry: str, expected: str) -> None:
    ledger = _plant_ledger(
        tmp_path, "- [ ] C2g. Skeptic review resolved\n- [ ] C2m. m\n- [ ] C2f. f\n"
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, entry) is True
    assert ledger.read_text(encoding="utf-8") == expected


def test_a_loop_rows_entry_is_flipped(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, "- [ ] A. x\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "A") is True
    assert ledger.read_text(encoding="utf-8") == "- [x] A. x\n"


def test_the_docs_entry_is_flipped_and_its_neighbours_left_open(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, "- [ ] G. g\n- [ ] Dd.     Docs resolved\n- [ ] Ds. s\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "Dd") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [ ] G. g\n- [x] Dd.     Docs resolved\n- [ ] Ds. s\n"
    )


def test_the_statistics_entry_is_flipped_and_the_closing_entry_left_open(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path, "- [x] G. g\n- [ ] Ds. Branch statistics resolved\n- [ ] D. Run complete\n"
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "Ds") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] G. g\n- [x] Ds. Branch statistics resolved\n- [ ] D. Run complete\n"
    )


def test_the_observations_entry_is_flipped_and_its_neighbours_left_open(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path,
        "- [ ] Ds. s\n- [ ] Do.     Improvement observations resolved\n- [ ] Dc. c\n- [ ] D. d\n",
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "Do") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [ ] Ds. s\n- [x] Do.     Improvement observations resolved\n- [ ] Dc. c\n- [ ] D. d\n"
    )


@pytest.mark.parametrize("mark", ["- [x] ", "- [-] "])
def test_a_resolved_observations_entry_is_left_byte_identical(tmp_path: Path, mark: str) -> None:
    text = f"- [x] Ds. s\n{mark}Do. Improvement observations resolved\n- [ ] D. d\n"
    ledger = _plant_ledger(tmp_path, text)
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "Do") is False
    assert ledger.read_bytes() == text.encode("utf-8")


def test_the_digest_entry_is_flipped_and_its_neighbours_left_open(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path,
        "- [ ] Do. o\n- [ ] Dc.     Clarification digest resolved\n- [ ] D. d\n",
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "Dc") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [ ] Do. o\n- [x] Dc.     Clarification digest resolved\n- [ ] D. d\n"
    )


@pytest.mark.parametrize("mark", ["- [x] ", "- [-] "])
def test_a_resolved_digest_entry_is_left_byte_identical(tmp_path: Path, mark: str) -> None:
    text = f"- [x] Do. o\n{mark}Dc. Clarification digest resolved\n- [ ] D. d\n"
    ledger = _plant_ledger(tmp_path, text)
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "Dc") is False
    assert ledger.read_bytes() == text.encode("utf-8")


def test_the_closing_entry_is_flipped(tmp_path: Path) -> None:
    ledger = _plant_ledger(
        tmp_path, "- [x] Dc. Clarification digest resolved\n- [ ] D. Run complete\n"
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "D") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] Dc. Clarification digest resolved\n- [x] D. Run complete\n"
    )


def test_the_fix_implementation_entry_is_flipped_and_its_neighbours_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(tmp_path, "- [x] R2. r\n- [ ] R3. All implemented\n- [ ] RU. u\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R3") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] R2. r\n- [x] R3. All implemented\n- [ ] RU. u\n"
    )


def test_the_ui_test_plan_entry_is_flipped_and_its_neighbours_left_open(tmp_path: Path) -> None:
    ledger = _plant_ledger(tmp_path, "- [ ] R3. r\n- [ ] RU. UI-test plan updated\n- [ ] R4. q\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "RU") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [ ] R3. r\n- [x] RU. UI-test plan updated\n- [ ] R4. q\n"
    )


def test_the_review_run_gates_entry_is_flipped_and_its_neighbours_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(tmp_path, "- [x] RU. u\n- [ ] RG. Run gates passed\n- [ ] D. d\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "RG") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] RU. u\n- [x] RG. Run gates passed\n- [ ] D. d\n"
    )


def test_the_review_docs_entry_is_flipped_and_the_statistics_and_round_entries_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(
        tmp_path, "- [x] RG. g\n- [ ] R5d. Docs phase resolved\n- [ ] R5s. s\n- [ ] R5. r\n"
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R5d") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] RG. g\n- [x] R5d. Docs phase resolved\n- [ ] R5s. s\n- [ ] R5. r\n"
    )


def test_the_review_statistics_entry_is_flipped_and_the_round_complete_entry_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(
        tmp_path, "- [x] R5d. d\n- [ ] R5s. Post-user-review statistics resolved\n- [ ] R5. r\n"
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R5s") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] R5d. d\n- [x] R5s. Post-user-review statistics resolved\n- [ ] R5. r\n"
    )


def test_the_review_observations_entry_is_flipped_and_the_digest_and_round_entries_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(
        tmp_path,
        "- [x] R5s. s\n- [ ] R5o. Improvement observations resolved\n- [ ] R5c. c\n- [ ] R5. r\n",
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R5o") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] R5s. s\n- [x] R5o. Improvement observations resolved\n- [ ] R5c. c\n- [ ] R5. r\n"
    )


def test_the_review_digest_entry_is_flipped_and_the_round_complete_entry_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(
        tmp_path, "- [x] R5o. o\n- [ ] R5c. Clarification digest resolved\n- [ ] R5. r\n"
    )
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R5c") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [x] R5o. o\n- [x] R5c. Clarification digest resolved\n- [ ] R5. r\n"
    )


def test_the_round_complete_entry_is_flipped_and_the_digest_entry_left_untouched(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(tmp_path, "- [x] R5c. c\n- [ ] R5. Round complete\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R5") is True
    assert ledger.read_text(encoding="utf-8") == "- [x] R5c. c\n- [x] R5. Round complete\n"


@pytest.mark.parametrize("mark", ["- [x] ", "- [-] "])
def test_a_resolved_review_run_gates_entry_is_left_byte_identical(
    tmp_path: Path, mark: str
) -> None:
    text = f"- [x] RU. u\n{mark}RG. Run gates passed\n- [ ] D. d\n"
    ledger = _plant_ledger(tmp_path, text)
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "RG") is False
    assert ledger.read_bytes() == text.encode("utf-8")


def test_the_interactive_tests_entry_is_flipped_and_its_neighbours_left_open(
    tmp_path: Path,
) -> None:
    ledger = _plant_ledger(tmp_path, "- [ ] C2f. f\n- [ ] E. QA resolved\n- [ ] G. g\n")
    assert flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "E") is True
    assert ledger.read_text(encoding="utf-8") == (
        "- [ ] C2f. f\n- [x] E. QA resolved\n- [ ] G. g\n"
    )


def test_the_rounds_qa_entry_is_still_refused(tmp_path: Path) -> None:
    text = "- [ ] R4. QA resolved\n- [ ] R5. Round complete\n"
    ledger = _plant_ledger(tmp_path, text)
    with pytest.raises(ValueError) as caught:
        flip_ledger_entry(tmp_path, _STATE_DIR, _BRANCH, "R4")
    assert str(caught.value) == (
        "flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g, A2f, Bg, Bm, C2g, C2m, C2f,"
        " C, E, G, Dd, Ds, Do, Dc, D, R3, RU, RG, R5d, R5s, R5o, R5c or R5, not 'R4'"
    )
    assert ledger.read_bytes() == text.encode("utf-8")


_REVIEW_INDEX = "devscene/code_reviews/feat_x_review.md"


def _review(wrapper: Path, worktree: Path, *, flip: str = "A2g") -> CommitResult:
    return asyncio.run(commit_review_file(wrapper, worktree, plan=_REVIEW_INDEX, flip=flip))


def test_a_review_file_call_passes_plan_and_flip_and_no_push_or_id(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _review(wrapper, worktree, flip="A1.5g")
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_plan_file\t--plan\t{_REVIEW_INDEX}\t--flip\tA1.5g"
    ]
    assert (wrapper.parent / "cwd.log").read_text(encoding="utf-8") == f"{worktree.resolve()}\n"


_META_FOLDER = "devscene/code_reviews/feat_x_review_plan_reviews"


def test_a_review_file_call_with_extra_and_no_flip_passes_no_flip(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    asyncio.run(
        commit_review_file(wrapper, worktree, plan=_REVIEW_INDEX, flip=None, extra=_META_FOLDER)
    )
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_plan_file\t--plan\t{_REVIEW_INDEX}"
        f"\t--extra\t{_META_FOLDER}"
    ]


def test_a_review_file_call_with_extra_and_flip_passes_extra_before_flip(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    asyncio.run(
        commit_review_file(wrapper, worktree, plan=_REVIEW_INDEX, flip="Bg", extra=_META_FOLDER)
    )
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_plan_file\t--plan\t{_REVIEW_INDEX}"
        f"\t--extra\t{_META_FOLDER}\t--flip\tBg"
    ]


@pytest.mark.parametrize(
    ("leave_out", "flag"), [(None, ""), ("devscene/left", "\t--leave-out\tdevscene/left")]
)
def test_a_review_file_call_passes_a_leave_out_list_only_when_given(
    tmp_path: Path, leave_out: str | None, flag: str
) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    asyncio.run(
        commit_review_file(
            wrapper,
            worktree,
            plan=_REVIEW_INDEX,
            flip="Bg",
            extra=_META_FOLDER,
            leave_out=leave_out,
        )
    )
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\treview_plan_file\t--plan\t{_REVIEW_INDEX}{flag}"
        f"\t--extra\t{_META_FOLDER}\t--flip\tBg"
    ]


def test_a_review_file_exit_0_is_committed(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(
        tmp_path,
        stdout=(
            "commit_sha: 0123abc\n"
            "subject: docs: architecture review for feat_x\n"
            "files_committed: 2\n"
            "plan_flipped: none\n"
            "ledger_flipped: - [x] A2g. Architecture review — generate\n"
            "pushed: no\n"
        ),
        status=0,
    )
    assert _review(wrapper, _worktree(tmp_path)) == CommitResult(
        committed=True,
        commit_sha="0123abc",
        subject="docs: architecture review for feat_x",
        files_committed=2,
        plan_flipped="none",
        ledger_flipped="- [x] A2g. Architecture review — generate",
        pushed="no",
        staged=None,
        index_sync=None,
    )


def test_a_review_file_exit_3_is_nothing_to_commit(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: nothing to commit\npushed: no\n", status=3)
    assert _review(wrapper, _worktree(tmp_path)) == CommitResult(
        committed=False,
        commit_sha=None,
        subject=None,
        files_committed=None,
        plan_flipped=None,
        ledger_flipped=None,
        pushed="no",
        staged=None,
        index_sync=None,
    )


def test_a_review_file_exit_4_raises_a_ref_lock_error(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: ref lock held\n", status=4)
    with pytest.raises(CommitRefLockError) as caught:
        _review(wrapper, _worktree(tmp_path))
    assert str(caught.value) == (
        "commit-on-branch.sh --unit review_plan_file exited 4: ref lock held"
    )


def test_a_review_file_exit_5_raises_a_no_work_error(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: no work\n", status=5)
    with pytest.raises(CommitNoWorkError) as caught:
        _review(wrapper, _worktree(tmp_path))
    assert str(caught.value) == "commit-on-branch.sh --unit review_plan_file exited 5: no work"


_UI_TEST_INDEX = "devscene/ui_test_plans/feat_x_ui_test_plan.md"
_TEST_FINDINGS = "devscene/qa_reviews/feat_x/round_0/test_3.md"


def _test_pass(wrapper: Path, worktree: Path) -> CommitResult:
    return asyncio.run(
        commit_test_pass(
            wrapper, worktree, plan=_UI_TEST_INDEX, test=3, findings_file=_TEST_FINDINGS
        )
    )


def test_a_test_pass_call_passes_plan_id_and_extra_and_no_push(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path)
    worktree = _worktree(tmp_path)
    _test_pass(wrapper, worktree)
    assert _calls(wrapper) == [
        f"--repo\t{worktree}\t--unit\tui_test_pass"
        "\t--plan\tdevscene/ui_test_plans/feat_x_ui_test_plan.md\t--id\t3"
        "\t--extra\tdevscene/qa_reviews/feat_x/round_0/test_3.md"
    ]
    assert (wrapper.parent / "cwd.log").read_text(encoding="utf-8") == f"{worktree.resolve()}\n"


def test_a_test_pass_exit_0_is_committed(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(
        tmp_path,
        stdout=(
            "commit_sha: 0123abc\n"
            "subject: chore: Mark UI test 3 passing for feat_x\n"
            "files_committed: 2\n"
            "plan_flipped: 3. [x] **Test 3** — Log in\n"
            "ledger_flipped: none\n"
            "pushed: no\n"
        ),
        status=0,
    )
    assert _test_pass(wrapper, _worktree(tmp_path)) == CommitResult(
        committed=True,
        commit_sha="0123abc",
        subject="chore: Mark UI test 3 passing for feat_x",
        files_committed=2,
        plan_flipped="3. [x] **Test 3** — Log in",
        ledger_flipped="none",
        pushed="no",
        staged=None,
        index_sync=None,
    )


def test_a_test_pass_exit_3_is_nothing_to_commit(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: nothing to commit\npushed: no\n", status=3)
    assert _test_pass(wrapper, _worktree(tmp_path)) == CommitResult(
        committed=False,
        commit_sha=None,
        subject=None,
        files_committed=None,
        plan_flipped=None,
        ledger_flipped=None,
        pushed="no",
        staged=None,
        index_sync=None,
    )


def test_a_test_pass_refusal_names_the_unit_and_the_cause(tmp_path: Path) -> None:
    wrapper = _plant_wrapper(tmp_path, stdout="error: refused\n", status=1)
    with pytest.raises(CommitPointError) as caught:
        _test_pass(wrapper, _worktree(tmp_path))
    assert type(caught.value) is CommitPointError
    assert str(caught.value) == "commit-on-branch.sh --unit ui_test_pass exited 1: refused"
