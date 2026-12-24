"""The rule this file exists to enforce: a planning drive opens by publishing through
`push-branch.sh`, then restoring through `restore-run-copy.sh` unless the saved walk is kept.
`restored: none` and `restored: not a run copy` keep the walk, `restored: <t> tracked,
<u> untracked` discards it, and exits 1 and 3 raise `RestoreError`. `gone` and `refused` raise
`PushPointError`, and `held` raises `HeldPushError` with its paths, before any restore; `failed`
continues to it; `keep_walk=True` never runs the restore script, and neither does `publish_landed`,
the publish alone. `--job` precedes the worktree only with `job_checkout=True`. Only the first start
of a drive can record its restore as redone work.

Both scripts are fakes planted under `tmp_path`, each appending its name and argv to one shared
log, so the order of the calls is read from it. Every expected value is a literal written from
the task plan's rules, never taken from the code under test.

Deliberately not covered:
- The real scripts: their restores, pushes and refusals are their own suites'.
- The push line classification: `test_push_points.py`'s.
- Cancellation: `restore_run_copy` handles it as `commit_artifact` does, which
  `test_commit_points.py` → `test_a_cancelled_call_leaves_no_child` covers.
"""

import asyncio
from pathlib import Path

import pytest

from devscene_flow_host.host.drive_start import (
    DriveStart,
    RestoreError,
    RestoreResult,
    prepare_drive,
    publish_landed,
    restore_run_copy,
    restore_script_path,
)
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushError, PushPointError

_PUSHED = "push-branch.sh: pushed feat_x to origin\n"
_FAILED = (
    "push-branch.sh: push failed for feat_x: origin has commits this branch does not (not retried)"
)
_HOLDING = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
    "push-branch.sh: held workflow path: .github/workflows/ci.yml\n"
)
_GONE = (
    "push-branch.sh: origin no longer has feat_x, which this checkout tracks; not pushing it back"
)
_REFUSED = "push-branch.sh: refusing to push: could not scan the commits to send for a credential"


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []
        self.kept: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        self.added.append((category, problem, evidence, cost))

    def put(self, key: str, category: str, problem: str, evidence: str, cost: str) -> None:
        self.kept.append((category, problem, evidence, cost))


def _plant(
    tmp_path: Path, name: str, *, stdout: str = "", stderr: str = "", status: int = 0
) -> Path:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    stem = name.removesuffix(".sh")
    (bin_dir / f"{stem}.out").write_text(stdout, encoding="utf-8")
    (bin_dir / f"{stem}.err").write_text(stderr, encoding="utf-8")
    script = bin_dir / name
    script.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        f"(IFS=$'\\t'; printf '%s\\t%s\\n' {name} \"$*\") >>\"$here/calls.log\"\n"
        f'cat "$here/{stem}.out"\n'
        f'cat "$here/{stem}.err" >&2\n'
        f"exit {status}\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return script


def _worktree(tmp_path: Path) -> Path:
    worktree = tmp_path / "worktree"
    worktree.mkdir(exist_ok=True)
    return worktree


def _calls(tmp_path: Path) -> str:
    log = tmp_path / "bin" / "calls.log"
    return log.read_text(encoding="utf-8") if log.exists() else ""


def _drive(
    tmp_path: Path,
    *,
    push_stdout: str,
    restore_stdout: str = "restored: none\n",
    keep: bool,
    observations: _RecordingObservations | None = None,
) -> tuple[DriveStart, list[str], _RecordingObservations]:
    push = _plant(tmp_path, "push-branch.sh", stdout=push_stdout)
    restore = _plant(tmp_path, "restore-run-copy.sh", stdout=restore_stdout)
    narrated: list[str] = []
    observations = observations or _RecordingObservations()
    start = asyncio.run(
        prepare_drive(
            push_script=push,
            restore_script=restore,
            worktree=_worktree(tmp_path),
            keep_walk=keep,
            narrate=narrated.append,
            observations=observations,
        )
    )
    return start, narrated, observations


def test_the_script_path_is_under_the_main_checkouts_scripts_dir(tmp_path: Path) -> None:
    (tmp_path / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "tools/scripts/"}', encoding="utf-8"
    )
    assert restore_script_path(tmp_path) == tmp_path / "tools" / "scripts" / "restore-run-copy.sh"


def test_the_publish_runs_before_the_restore(tmp_path: Path) -> None:
    start, narrated, _ = _drive(
        tmp_path,
        push_stdout=_PUSHED,
        restore_stdout="restored: 2 tracked, 1 untracked\n",
        keep=False,
    )
    worktree = tmp_path / "worktree"
    assert _calls(tmp_path) == (
        f"push-branch.sh\t--hold-workflows\t{worktree}\nrestore-run-copy.sh\t{worktree}\n"
    )
    assert start == DriveStart(discard_walk=True)
    assert narrated == ["publish: pushed", "restored: 2 tracked, 1 untracked"]


def test_keep_walk_never_runs_the_restore(tmp_path: Path) -> None:
    start, narrated, _ = _drive(
        tmp_path,
        push_stdout=_PUSHED,
        restore_stdout="restored: 2 tracked, 1 untracked\n",
        keep=True,
    )
    assert _calls(tmp_path) == f"push-branch.sh\t--hold-workflows\t{tmp_path / 'worktree'}\n"
    assert start == DriveStart(discard_walk=False)
    assert narrated == ["publish: pushed", "restore: kept for an answered function-node park"]


@pytest.mark.parametrize(("job_checkout", "flag"), [(False, ""), (True, "--job\t")])
def test_only_a_job_checkout_is_asked_for_with_the_job_flag(
    tmp_path: Path, job_checkout: bool, flag: str
) -> None:
    push = _plant(tmp_path, "push-branch.sh", stdout=_PUSHED)
    restore = _plant(tmp_path, "restore-run-copy.sh", stdout="restored: none\n")
    worktree = _worktree(tmp_path)
    narrated: list[str] = []
    asyncio.run(restore_run_copy(restore, worktree, job_checkout=job_checkout))
    asyncio.run(
        prepare_drive(
            push_script=push,
            restore_script=restore,
            worktree=worktree,
            keep_walk=False,
            narrate=narrated.append,
            observations=_RecordingObservations(),
            job_checkout=job_checkout,
        )
    )
    assert _calls(tmp_path) == (
        f"restore-run-copy.sh\t{flag}{worktree}\n"
        f"push-branch.sh\t--hold-workflows\t{worktree}\n"
        f"restore-run-copy.sh\t{flag}{worktree}\n"
    )


@pytest.mark.parametrize("line", ["restored: none", "restored: not a run copy"])
def test_an_unchanged_restore_keeps_the_walk(tmp_path: Path, line: str) -> None:
    script = _plant(tmp_path, "restore-run-copy.sh", stdout=f"{line}\n")
    assert asyncio.run(restore_run_copy(script, _worktree(tmp_path))) == RestoreResult(False, line)
    start, narrated, _ = _drive(
        tmp_path, push_stdout=_PUSHED, restore_stdout=f"{line}\n", keep=False
    )
    assert start == DriveStart(discard_walk=False)
    assert narrated == ["publish: pushed"]


def test_a_changed_restore_is_changed(tmp_path: Path) -> None:
    script = _plant(tmp_path, "restore-run-copy.sh", stdout="restored: 0 tracked, 3 untracked\n")
    assert asyncio.run(restore_run_copy(script, _worktree(tmp_path))) == RestoreResult(
        True, "restored: 0 tracked, 3 untracked"
    )


@pytest.mark.parametrize(
    ("status", "line"),
    [
        (1, "restore-run-copy.sh: refusing to restore: a clone with no branch tip"),
        (3, "restore-run-copy.sh: restore failed: git checkout-index failed"),
    ],
)
def test_a_failed_restore_raises(tmp_path: Path, status: int, line: str) -> None:
    script = _plant(
        tmp_path,
        "restore-run-copy.sh",
        stderr=f"restore-run-copy.sh: left the embedded repository 'vendor/x'\n{line}\n",
        status=status,
    )
    with pytest.raises(RestoreError) as raised:
        asyncio.run(restore_run_copy(script, _worktree(tmp_path)))
    assert str(raised.value) == f"restore-run-copy.sh exited {status}: {line}"


def test_an_unstated_result_line_raises(tmp_path: Path) -> None:
    script = _plant(tmp_path, "restore-run-copy.sh", stdout="restored: some\n")
    with pytest.raises(RestoreError) as raised:
        asyncio.run(restore_run_copy(script, _worktree(tmp_path)))
    assert str(raised.value) == (
        "restore-run-copy.sh exited 0 with no result line it states: no restore-run-copy.sh: line"
    )


def test_a_gone_branch_raises_before_any_restore(tmp_path: Path) -> None:
    with pytest.raises(PushPointError) as raised:
        _drive(tmp_path, push_stdout=f"{_GONE}\n", keep=False)
    assert str(raised.value) == f"publish: the remote deleted this run's branch: {_GONE}"
    assert "restore-run-copy.sh" not in _calls(tmp_path)


def test_a_refused_push_raises_before_any_restore(tmp_path: Path) -> None:
    with pytest.raises(PushPointError) as raised:
        _drive(tmp_path, push_stdout=f"{_REFUSED}\n", keep=False)
    assert str(raised.value) == f"publish: refused: {_REFUSED}"
    assert "restore-run-copy.sh" not in _calls(tmp_path)


@pytest.mark.parametrize("keep", [False, True])
def test_a_held_push_raises_its_paths_before_any_restore(tmp_path: Path, keep: bool) -> None:
    with pytest.raises(HeldPushError) as raised:
        _drive(tmp_path, push_stdout=_HOLDING, keep=keep)
    assert raised.value.paths == (".github/workflows/ci.yml",)
    assert "restore-run-copy.sh" not in _calls(tmp_path)


def test_a_failed_push_is_observed_and_continues(tmp_path: Path) -> None:
    start, narrated, observations = _drive(tmp_path, push_stdout=f"{_FAILED}\n", keep=False)
    assert _calls(tmp_path).splitlines()[1] == f"restore-run-copy.sh\t{tmp_path / 'worktree'}"
    assert start == DriveStart(discard_walk=False)
    assert narrated == [f"publish: {_FAILED}"]
    assert observations.added == [
        (
            "silent-failure",
            "The drive start could not publish a landed commit",
            _FAILED,
            "the landed commit stays unpushed until the walk's next push",
        )
    ]


def _publish(tmp_path: Path, stdout: str) -> tuple[list[str], _RecordingObservations]:
    push = _plant(tmp_path, "push-branch.sh", stdout=stdout)
    _plant(tmp_path, "restore-run-copy.sh", stdout="restored: none\n")
    narrated: list[str] = []
    observations = _RecordingObservations()
    asyncio.run(publish_landed(push, _worktree(tmp_path), narrated.append, observations))
    return narrated, observations


@pytest.mark.parametrize(
    ("stdout", "line", "observed"),
    [
        (_PUSHED, "publish: pushed", 0),
        (f"{_FAILED}\n", f"publish: {_FAILED}", 1),
    ],
)
def test_the_publish_alone_narrates_and_restores_nothing(
    tmp_path: Path, stdout: str, line: str, observed: int
) -> None:
    narrated, observations = _publish(tmp_path, stdout)
    assert narrated == [line]
    assert len(observations.added) == observed
    assert _calls(tmp_path) == f"push-branch.sh\t--hold-workflows\t{tmp_path / 'worktree'}\n"


@pytest.mark.parametrize(
    ("stdout", "message"),
    [
        (_GONE, f"publish: the remote deleted this run's branch: {_GONE}"),
        (_REFUSED, f"publish: refused: {_REFUSED}"),
    ],
)
def test_the_publish_alone_raises_on_a_gone_branch_and_a_refusal(
    tmp_path: Path, stdout: str, message: str
) -> None:
    with pytest.raises(PushPointError) as raised:
        _publish(tmp_path, f"{stdout}\n")
    assert str(raised.value) == message


def test_the_publish_alone_narrates_a_held_push_and_raises_its_paths(tmp_path: Path) -> None:
    push = _plant(tmp_path, "push-branch.sh", stdout=_HOLDING)
    narrated: list[str] = []
    observations = _RecordingObservations()
    with pytest.raises(HeldPushError) as raised:
        asyncio.run(publish_landed(push, _worktree(tmp_path), narrated.append, observations))
    assert raised.value.paths == (".github/workflows/ci.yml",)
    assert narrated == ["publish: push held — .github/workflows/ci.yml"]
    assert observations.added == []


_CHANGED = "restored: 2 tracked, 1 untracked\n"


def _starts(tmp_path: Path, *starts: tuple[str, bool]) -> list[tuple[str, str, str, str]]:
    observations = _RecordingObservations()
    for restore_stdout, keep in starts:
        _drive(
            tmp_path,
            push_stdout=_PUSHED,
            restore_stdout=restore_stdout,
            keep=keep,
            observations=observations,
        )
    return observations.kept


def test_only_the_first_changed_restore_of_a_drive_is_recorded(tmp_path: Path) -> None:
    assert _starts(tmp_path, (_CHANGED, False), ("restored: 5 tracked, 0 untracked\n", False)) == [
        (
            "flow-efficiency",
            "Work was redone after a resume",
            "restored: 2 tracked, 1 untracked",
            "the uncommitted work is done again",
        )
    ]


@pytest.mark.parametrize("first", [("restored: none\n", False), (_CHANGED, True)])
def test_a_changed_restore_after_a_first_start_that_restored_nothing_is_not_recorded(
    tmp_path: Path, first: tuple[str, bool]
) -> None:
    assert _starts(tmp_path, first, (_CHANGED, False)) == []
