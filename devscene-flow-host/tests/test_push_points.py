"""The rule this file exists to enforce: `push_script_path` resolves the main checkout's
`<scriptsDir>/push-branch.sh`; `push_branch` runs it as one fixed argument vector under the
worktree, with `--hold-workflows` first unless `HARNESS_JOB_MODE` is exactly `1`, and reads its
stdout into `held` with every held workflow path, `refused` for a send-set refusal, `gone`,
`failed` for every other refusal, failure or non-zero exit, and `pushed` otherwise, each
with the line that decided it. A remote with no URL is `failed`, never `refused`: a run
with no reachable remote must not park. `push_waiting_commits` makes that call once when a commit
waits and never otherwise, and raises nothing, whatever the push answers and with no script at all.

Every script is a fake planted under `tmp_path` that logs its arguments, prints one recorded
`push-branch.sh` line shape and exits with a scripted status. Every expected value is a literal
written from the task plan's rules, never taken from the code under test.

Deliberately not covered:
- The real `push-branch.sh`: its pushes, refusals and holds are its own suites'.
- Cancellation: `push_branch` handles it as `commit_artifact` does, which
  `test_commit_points.py` → `test_a_cancelled_call_leaves_no_child` covers.
"""

import asyncio
from pathlib import Path

import pytest

from devscene_flow_host.host.push_points import (
    PushResult,
    push_branch,
    push_script_path,
    push_waiting_commits,
)
from round_fixtures import commit, git

_HOLDING = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session"
)
_SEND_REFUSAL = (
    "push-branch.sh: refusing to push: could not scan the commits to send for a credential"
)
_GONE = (
    "push-branch.sh: origin no longer has feat_x, which this checkout tracks; not pushing it back "
    "(a branch deleted on its remote stays deleted). To publish it again on purpose: "
    "git push --set-upstream origin feat_x"
)
_NO_URL = (
    "push-branch.sh: refusing to push: /main/.git/config names no URL for remote 'origin' "
    "(git would read one from .git/remotes or .git/branches, which a sandboxed command can write)"
)
_FAILED = (
    "push-branch.sh: push failed for feat_x: origin has commits this branch does not (not retried)"
)
_PUSHED = "push-branch.sh: pushed feat_x to origin"


@pytest.fixture(autouse=True)
def _outside_a_job(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


def _plant_script(tmp_path: Path, *, stdout: str = "", status: int = 0) -> Path:
    script = tmp_path / "bin" / "push-branch.sh"
    script.parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / "bin" / "stdout.txt").write_text(stdout, encoding="utf-8")
    script.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        "(IFS=$'\\t'; printf '%s\\n' \"$*\") >>\"$here/calls.log\"\n"
        'pwd -P >>"$here/cwd.log"\n'
        'cat "$here/stdout.txt"\n'
        f"exit {status}\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def _worktree(tmp_path: Path) -> Path:
    worktree = tmp_path / "worktree"
    worktree.mkdir(exist_ok=True)
    return worktree


def _push(script: Path, worktree: Path) -> PushResult:
    return asyncio.run(push_branch(script, worktree))


def test_the_script_path_is_under_the_main_checkouts_scripts_dir(tmp_path: Path) -> None:
    (tmp_path / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "tools/scripts/"}', encoding="utf-8"
    )
    assert push_script_path(tmp_path) == tmp_path / "tools" / "scripts" / "push-branch.sh"


def test_the_argv_carries_hold_workflows_first(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_PUSHED}\n")
    worktree = _worktree(tmp_path)
    _push(script, worktree)
    assert (script.parent / "calls.log").read_text(encoding="utf-8") == (
        f"--hold-workflows\t{worktree}\n"
    )
    assert (script.parent / "cwd.log").read_text(encoding="utf-8") == f"{worktree.resolve()}\n"


@pytest.mark.parametrize(("value", "flag"), [("1", ""), ("0", "--hold-workflows\t")])
def test_only_a_job_mode_of_1_drops_hold_workflows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str, flag: str
) -> None:
    monkeypatch.setenv("HARNESS_JOB_MODE", value)
    script = _plant_script(tmp_path, stdout=f"{_PUSHED}\n")
    worktree = _worktree(tmp_path)
    _push(script, worktree)
    assert (script.parent / "calls.log").read_text(encoding="utf-8") == f"{flag}{worktree}\n"


def test_a_pushed_branch_is_pushed(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_PUSHED}\n")
    assert _push(script, _worktree(tmp_path)) == PushResult("pushed", (), _PUSHED)


def test_a_hold_is_held_with_every_path(tmp_path: Path) -> None:
    script = _plant_script(
        tmp_path,
        stdout=(
            f"{_HOLDING}\n"
            "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
            "push-branch.sh: held workflow path: .github/workflows/release yml.yml\n"
        ),
    )
    assert _push(script, _worktree(tmp_path)) == PushResult(
        "held",
        (".github/workflows/ci.yml", ".github/workflows/release yml.yml"),
        _HOLDING,
    )


def test_a_send_set_refusal_is_refused(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_SEND_REFUSAL}\n")
    assert _push(script, _worktree(tmp_path)) == PushResult("refused", (), _SEND_REFUSAL)


def test_a_deleted_remote_branch_is_gone(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_GONE}\n")
    assert _push(script, _worktree(tmp_path)) == PushResult("gone", (), _GONE)


def test_a_failed_push_is_failed(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_FAILED}\n")
    assert _push(script, _worktree(tmp_path)) == PushResult("failed", (), _FAILED)


def test_a_push_that_succeeds_on_a_retry_is_pushed(tmp_path: Path) -> None:
    script = _plant_script(
        tmp_path,
        stdout=(
            "push-branch.sh: push failed for feat_x (attempt 1 of 3); retrying in 2s\n"
            "push-branch.sh: pushed feat_x to origin\n"
        ),
    )
    assert _push(script, _worktree(tmp_path)) == PushResult(
        "pushed", (), "push-branch.sh: pushed feat_x to origin"
    )


def test_a_push_that_exhausts_its_attempts_is_failed(tmp_path: Path) -> None:
    script = _plant_script(
        tmp_path,
        stdout="push-branch.sh: push failed for feat_x after 3 attempts (see output above)\n",
    )
    assert _push(script, _worktree(tmp_path)) == PushResult(
        "failed", (), "push-branch.sh: push failed for feat_x after 3 attempts (see output above)"
    )


def test_a_remote_with_no_url_is_failed_not_refused(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_NO_URL}\n")
    assert _push(script, _worktree(tmp_path)) == PushResult("failed", (), _NO_URL)


@pytest.mark.parametrize(
    "line",
    [
        "push-branch.sh: '/w' is not a git repository — nothing to push",
        "push-branch.sh: detached HEAD — refusing to push",
    ],
)
def test_every_other_refusal_line_is_failed(tmp_path: Path, line: str) -> None:
    script = _plant_script(tmp_path, stdout=f"{line}\n")
    assert _push(script, _worktree(tmp_path)) == PushResult("failed", (), line)


def test_a_non_zero_exit_is_failed(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout="", status=2)
    assert _push(script, _worktree(tmp_path)) == PushResult("failed", (), "push-branch.sh exited 2")


# --- push_waiting_commits -----------------------------------------------------------------------


def _waiting(tmp_path: Path, *, waiting: bool = True) -> Path:
    """A main checkout at `tmp_path` and a run copy, a commit past `origin/feat_x` if `waiting`."""
    (tmp_path / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "bin"}', encoding="utf-8"
    )
    worktree = _worktree(tmp_path)
    git(worktree, "init", "-q", "-b", "feat_x")
    for name in ("one", "two"):
        (worktree / name).write_text("x\n", encoding="utf-8")
        commit(worktree, [worktree / name], name)
    git(worktree, "update-ref", "refs/remotes/origin/feat_x", "HEAD~1" if waiting else "HEAD")
    return worktree


def test_with_nothing_waiting_no_push_is_made(tmp_path: Path) -> None:
    script = _plant_script(tmp_path, stdout=f"{_PUSHED}\n")
    asyncio.run(push_waiting_commits(tmp_path, _waiting(tmp_path, waiting=False)))
    assert not (script.parent / "calls.log").exists()


@pytest.mark.parametrize(
    ("stdout", "status"),
    [
        (f"{_PUSHED}\n", 0),
        (f"{_HOLDING}\npush-branch.sh: held workflow path: .github/workflows/ci.yml\n", 0),
        (f"{_SEND_REFUSAL}\n", 0),
        (f"{_GONE}\n", 0),
        (f"{_FAILED}\n", 0),
        ("", 2),
    ],
    ids=["pushed", "held", "refused", "gone", "failed", "non-zero"],
)
def test_a_waiting_commit_is_one_push_whatever_it_answers(
    tmp_path: Path, stdout: str, status: int
) -> None:
    script = _plant_script(tmp_path, stdout=stdout, status=status)
    worktree = _waiting(tmp_path)
    asyncio.run(push_waiting_commits(tmp_path, worktree))
    assert (script.parent / "calls.log").read_text(encoding="utf-8") == (
        f"--hold-workflows\t{worktree}\n"
    )


@pytest.mark.parametrize("missing", ["script", "configuration", "repository"])
def test_a_push_that_cannot_be_made_raises_nothing(tmp_path: Path, missing: str) -> None:
    worktree = _waiting(tmp_path)
    if missing == "configuration":
        (tmp_path / "devscene.config.json").unlink()
    elif missing == "repository":
        worktree = tmp_path / "absent"
    asyncio.run(push_waiting_commits(tmp_path, worktree))
