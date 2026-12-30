"""The rule this file exists to enforce: `held_push_paths` makes no push call when no unpushed
commit changes a workflow file and `confirm` is not set, and otherwise answers by the push script's
result: the held paths, or the local ones when it lists none; `()` with one narrated line for
`pushed` and `failed`; a `PushPointError` for `gone` and `refused`. `park_held_push` writes one
question with its exact text, and none while any question of the branch is open.
`answered_held_push` reads only its own answered pairs, and `HeldPushError` is not a
`CommitPointError`.

Every repository, question and push script is planted under `tmp_path`, the script a fake that logs
its arguments and prints one recorded line shape. Every expected value is a literal written from
the task plan's rules, never taken from the code under test.

Deliberately not covered:
- The real `push-branch.sh`, whose pushes and holds are its own suites'.
- The push line classification: `test_push_points.py`'s.
- Which commits count as unpushed: `test_git_tracked.py`'s.
"""

import asyncio
import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.commit_points import CommitPointError
from devscene_flow_host.host.held_push import (
    answered_held_push,
    held_push_paths,
    park_held_push,
)
from devscene_flow_host.host.push_points import HeldPushError, PushPointError
from round_fixtures import commit, git

_CI: Final = ".github/workflows/ci.yml"
_RELEASE: Final = ".github/workflows/release.yml"
_HOLDING: Final = (
    "push-branch.sh: holding the push: the commits to send change a file under "
    ".github/workflows/; nothing was pushed — push them by hand in a supervised session\n"
)
_QUESTIONS: Final = "state/clarifications/feat_x"
_HELD_PUSH: Final = "held-push (script-driven planning)"
_QUESTION_TEXT: Final = """\
# Commits that change a workflow file need a push by hand

Raised by: held-push (script-driven planning)

The run's commits change these workflow files:

```
.github/workflows/ci.yml
.github/workflows/release.yml
```

No unattended run may push such a change, and nothing was pushed.

Push the branch by hand, from the run's working copy or the main checkout, then answer:

```
git push origin feat_x
```

The run then checks the remote and continues where it stopped. \
It asks again if the commits are still not there.

## Q1 — Have these commits been pushed by hand?"""


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.delenv("HARNESS_JOB_MODE", raising=False)


def _commit_file(root: Path, rel: str) -> None:
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text("x\n", encoding="utf-8")
    commit(root, [root / rel], rel)


def _worktree(tmp_path: Path, unpushed: str) -> Path:
    """A repository whose one commit `origin` lacks adds `unpushed`."""
    root = tmp_path / "worktree"
    root.mkdir()
    git(root, "init", "-q", "-b", "feat_x")
    _commit_file(root, "readme.md")
    git(root, "update-ref", "refs/remotes/origin/feat_x", "HEAD")
    _commit_file(root, unpushed)
    return root


def _main_repo(tmp_path: Path, stdout: str) -> Path:
    main = tmp_path / "main"
    scripts = main / "tools"
    scripts.mkdir(parents=True)
    (main / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "tools"}', encoding="utf-8"
    )
    (scripts / "stdout.txt").write_text(stdout, encoding="utf-8")
    (scripts / "push-branch.sh").write_text(
        'here="$(dirname "$0")"\n'
        'printf \'%s\\n\' "$*" >>"$here/calls.log"\n'
        'cat "$here/stdout.txt"\n',
        encoding="utf-8",
    )
    return main


def _calls(main: Path) -> str:
    log = main / "tools" / "calls.log"
    return log.read_text(encoding="utf-8") if log.exists() else ""


def _check(tmp_path: Path, stdout: str) -> tuple[tuple[str, ...], list[str]]:
    main, worktree = _main_repo(tmp_path, stdout), _worktree(tmp_path, _CI)
    narrated: list[str] = []
    paths = asyncio.run(held_push_paths(main, worktree, narrated.append))
    assert _calls(main) == f"--hold-workflows {worktree}\n"
    return paths, narrated


def _park(root: Path, *paths: str) -> list[str]:
    narrated: list[str] = []
    park_held_push(
        repo_root=root, state_dir="state", branch="feat_x", paths=paths, narrate=narrated.append
    )
    return narrated


def _plant_question(root: Path, n: int, head: str, *, answered: bool) -> None:
    directory = root / _QUESTIONS
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"question_{n}.md").write_text(f"{head}\n\n## Q1 — q\n", encoding="utf-8")
    if answered:
        (directory / f"answer_{n}.md").write_text("done\n", encoding="utf-8")


# --- held_push_paths ---------------------------------------------------------------------------


def test_with_no_unpushed_workflow_file_the_push_script_is_never_called(tmp_path: Path) -> None:
    main, worktree = _main_repo(tmp_path, _HOLDING), _worktree(tmp_path, "src/app.py")
    narrated: list[str] = []
    assert asyncio.run(held_push_paths(main, worktree, narrated.append)) == ()
    assert (narrated, _calls(main)) == ([], "")


@pytest.mark.parametrize(
    ("stdout", "paths", "lines"),
    [
        ("push-branch.sh: pushed feat_x to origin\n", (), ["publish: pushed"]),
        (f"{_HOLDING}push-branch.sh: held workflow path: {_CI}\n", (_CI,), []),
    ],
    ids=["pushed", "held"],
)
def test_confirm_makes_the_push_call_with_no_unpushed_workflow_file(
    tmp_path: Path, stdout: str, paths: tuple[str, ...], lines: list[str]
) -> None:
    main, worktree = _main_repo(tmp_path, stdout), _worktree(tmp_path, "src/app.py")
    narrated: list[str] = []
    assert asyncio.run(held_push_paths(main, worktree, narrated.append, confirm=True)) == paths
    assert (narrated, _calls(main)) == (lines, f"--hold-workflows {worktree}\n")


def test_a_held_push_returns_the_paths_the_script_lists(tmp_path: Path) -> None:
    stdout = f"{_HOLDING}push-branch.sh: held workflow path: {_RELEASE}\n"
    assert _check(tmp_path, stdout) == ((_RELEASE,), [])


def test_a_held_push_that_lists_no_path_returns_the_local_ones(tmp_path: Path) -> None:
    assert _check(tmp_path, _HOLDING) == ((_CI,), [])


def test_a_push_that_lands_holds_nothing(tmp_path: Path) -> None:
    stdout = "push-branch.sh: pushed feat_x to origin\n"
    assert _check(tmp_path, stdout) == ((), ["publish: pushed"])


def test_a_push_that_fails_is_narrated_and_holds_nothing(tmp_path: Path) -> None:
    line = "push-branch.sh: push failed for feat_x: origin has commits this branch does not"
    assert _check(tmp_path, f"{line}\n") == ((), [f"publish: {line}"])


@pytest.mark.parametrize(
    ("line", "message"),
    [
        (
            "push-branch.sh: origin no longer has feat_x, which this checkout tracks",
            "publish: the remote deleted this run's branch: "
            "push-branch.sh: origin no longer has feat_x, which this checkout tracks",
        ),
        (
            "push-branch.sh: refusing to push: could not scan the commits to send for a credential",
            "publish: refused: push-branch.sh: refusing to push: "
            "could not scan the commits to send for a credential",
        ),
    ],
)
def test_a_gone_branch_and_a_refused_push_raise(tmp_path: Path, line: str, message: str) -> None:
    with pytest.raises(PushPointError) as raised:
        _check(tmp_path, f"{line}\n")
    assert str(raised.value) == message


# --- park_held_push ----------------------------------------------------------------------------


def test_the_question_names_both_files_and_the_push(tmp_path: Path) -> None:
    assert _park(tmp_path, _CI, _RELEASE) == [
        "PARKED: feat_x — 1 question(s) at state/clarifications/feat_x/"
    ]
    question = tmp_path / _QUESTIONS / "question_1.md"
    assert question.read_text(encoding="utf-8") == _QUESTION_TEXT


def test_a_path_holding_a_newline_stays_on_one_line(tmp_path: Path) -> None:
    _park(tmp_path, ".github/workflows/a\n## Q9 — b.yml")
    text = (tmp_path / _QUESTIONS / "question_1.md").read_text(encoding="utf-8")
    assert "\n```\n.github/workflows/a ## Q9 — b.yml\n```\n" in text


def test_no_second_question_is_written_while_any_is_open(tmp_path: Path) -> None:
    _plant_question(tmp_path, 1, f"Raised by: {_HELD_PUSH}", answered=False)
    _plant_question(tmp_path, 2, "Raised by: task-plan-writer", answered=False)
    _plant_question(tmp_path, 3, "no origin", answered=False)
    assert _park(tmp_path, _CI) == [
        "PARKED: feat_x — the park at held-push, task-plan-writer, "
        "state/clarifications/feat_x/question_3.md is still unanswered; no node ran"
    ]
    assert not (tmp_path / _QUESTIONS / "question_4.md").exists()


def test_an_answered_question_does_not_stop_a_new_one(tmp_path: Path) -> None:
    _plant_question(tmp_path, 1, f"Raised by: {_HELD_PUSH}", answered=True)
    _park(tmp_path, _CI)
    assert (tmp_path / _QUESTIONS / "question_2.md").is_file()


# --- answered_held_push and the error ----------------------------------------------------------


def test_only_this_raisers_answered_pairs_are_returned(tmp_path: Path) -> None:
    _plant_question(tmp_path, 1, f"Raised by: {_HELD_PUSH}", answered=True)
    _plant_question(tmp_path, 2, "Raised by: end-of-run (script-driven planning)", answered=True)
    _plant_question(tmp_path, 3, "Raised by: held-push", answered=True)
    _plant_question(tmp_path, 4, f"Raised by: {_HELD_PUSH}", answered=True)
    _plant_question(tmp_path, 5, f"Raised by: {_HELD_PUSH}", answered=False)
    assert answered_held_push(tmp_path, "state", "feat_x") == (1, 4)


def test_a_held_push_error_keeps_its_paths_and_is_no_commit_point_error() -> None:
    assert HeldPushError((_CI,)).paths == (_CI,)
    assert HeldPushError().paths == ()
    assert not issubclass(HeldPushError, CommitPointError)
