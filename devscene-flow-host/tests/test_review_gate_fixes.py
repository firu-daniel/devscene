"""The rule this file exists to enforce: a drive of a user-review round's test fixes starts as the
round's fixes do.
- An answered park at a node but `limit` and `advance` publishes alone, notes no restore and
  answers `False`, even with an unfinished fix.
- An answered park at `limit` or `advance`, or no park and an unfinished fix, publishes, restores
  the run copy, returns the state directory's modified tracked files to `HEAD` and answers `True`.
- No park and no unfinished fix publishes alone and answers `False`.
- An untracked review file under the state directory survives every start.
- `HARNESS_JOB_MODE=1` asks the restore script for the job's checkout with `--job`.

The worktree is a git repository and the main checkout a directory, both planted under
`tmp_path`; the push and restore scripts are fakes in the main checkout's `scriptsDir`, each
appending its name and argv to one shared log. Every expected value is a literal written from the
task plan's rules, never taken from the code under test.

Deliberately not covered:
- The publish's and the restore's own answers: `test_drive_start.py`'s.
- Which files `restore_fix_files` keeps: `test_fix_item_entry.py`'s.
"""

import asyncio
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.review_gate_fixes import start_round_fixes
from round_fixtures import commit, init_repo

_BRANCH: Final = "feat_x"
_INDEX: Final = "state/user_reviews/feat_x_test_fix_plan.md"
_REVIEW: Final = "state/test_fix_point_reviews/feat_x_test_fix_plan/finding_1/review_1.md"
_PUSHED: Final = "push-branch.sh: pushed feat_x to origin\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _RecordingObservations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.restores: list[str | None] = []

    def note_restore(self, line: str | None) -> None:
        self.restores.append(line)
        super().note_restore(line)


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _plant_script(scripts: Path, name: str, stdout: str) -> None:
    stem = name.removesuffix(".sh")
    (scripts / f"{stem}.out").write_text(stdout, encoding="utf-8")
    script = scripts / name
    script.write_text(
        "#!/usr/bin/env bash\n"
        'here="$(cd "$(dirname "$0")" && pwd -P)"\n'
        f"(IFS=$'\\t'; printf '%s\\t%s\\n' {name} \"$*\") >>\"$here/calls.log\"\n"
        f'cat "$here/{stem}.out"\n',
        encoding="utf-8",
    )
    script.chmod(0o755)


def _main_repo(tmp_path: Path) -> Path:
    main = tmp_path / "main"
    _write(main, "devscene.config.json", '{"defaultBranch": "main", "scriptsDir": "scripts"}')
    scripts = main / "scripts"
    scripts.mkdir()
    _plant_script(scripts, "push-branch.sh", _PUSHED)
    _plant_script(scripts, "restore-run-copy.sh", "restored: none\n")
    return main


def _worktree(tmp_path: Path) -> Path:
    root = tmp_path / "worktree"
    init_repo(root)
    commit(root, [_write(root, _INDEX, "committed\n")], "one")
    _write(root, _INDEX, "edited by an interrupted fix\n")
    _write(root, _REVIEW, "verdict: PASS\n")
    return root


def _calls(main: Path) -> str:
    log = main / "scripts" / "calls.log"
    return log.read_text(encoding="utf-8") if log.exists() else ""


def _start(
    tmp_path: Path,
    *,
    parked_node: str | None,
    fix_unfinished: bool,
    environ: Mapping[str, str] | None = None,
) -> tuple[bool, Path, Path, list[str], _RecordingObservations]:
    main = _main_repo(tmp_path)
    worktree = _worktree(tmp_path)
    narrated: list[str] = []
    observations = _RecordingObservations()
    restored = asyncio.run(
        start_round_fixes(
            parked_node=parked_node,
            fix_unfinished=fix_unfinished,
            worktree=worktree,
            main_repo=main,
            state_dir="state",
            branch=_BRANCH,
            environ={} if environ is None else environ,
            narrate=narrated.append,
            observations=observations,
        )
    )
    return restored, main, worktree, narrated, observations


@pytest.mark.parametrize("fix_unfinished", [False, True])
def test_an_answered_park_that_reruns_part_of_a_fix_only_publishes(
    tmp_path: Path, fix_unfinished: bool
) -> None:
    restored, main, worktree, narrated, observations = _start(
        tmp_path, parked_node="commit", fix_unfinished=fix_unfinished
    )
    assert restored is False
    assert _calls(main) == f"push-branch.sh\t--hold-workflows\t{worktree}\n"
    assert narrated == ["publish: pushed"]
    assert observations.restores == [None]
    assert (worktree / _INDEX).read_text(encoding="utf-8") == "edited by an interrupted fix\n"
    assert (worktree / _REVIEW).read_text(encoding="utf-8") == "verdict: PASS\n"


@pytest.mark.parametrize(
    ("parked_node", "fix_unfinished"),
    [("limit", False), ("advance", False), (None, True)],
)
def test_a_fix_run_again_whole_or_interrupted_restores(
    tmp_path: Path, parked_node: str | None, fix_unfinished: bool
) -> None:
    restored, main, worktree, narrated, observations = _start(
        tmp_path, parked_node=parked_node, fix_unfinished=fix_unfinished
    )
    assert restored is True
    assert _calls(main) == (
        f"push-branch.sh\t--hold-workflows\t{worktree}\nrestore-run-copy.sh\t{worktree}\n"
    )
    assert narrated == [
        "publish: pushed",
        "restored 1 file(s) an interrupted fix left under state",
    ]
    assert observations.restores == [None]
    assert (worktree / _INDEX).read_text(encoding="utf-8") == "committed\n"
    assert (worktree / _REVIEW).read_text(encoding="utf-8") == "verdict: PASS\n"


def test_no_park_and_no_unfinished_fix_only_publishes(tmp_path: Path) -> None:
    restored, main, worktree, narrated, observations = _start(
        tmp_path, parked_node=None, fix_unfinished=False
    )
    assert restored is False
    assert _calls(main) == f"push-branch.sh\t--hold-workflows\t{worktree}\n"
    assert narrated == ["publish: pushed"]
    assert observations.restores == [None]
    assert (worktree / _INDEX).read_text(encoding="utf-8") == "edited by an interrupted fix\n"
    assert (worktree / _REVIEW).read_text(encoding="utf-8") == "verdict: PASS\n"


def test_a_job_asks_the_restore_for_its_own_checkout(tmp_path: Path) -> None:
    _, main, worktree, _, _ = _start(
        tmp_path, parked_node=None, fix_unfinished=True, environ={"HARNESS_JOB_MODE": "1"}
    )
    assert _calls(main) == (
        f"push-branch.sh\t--hold-workflows\t{worktree}\nrestore-run-copy.sh\t--job\t{worktree}\n"
    )
