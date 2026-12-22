"""The rule this file exists to enforce: a user-review round owns the commits after the round's
first `chore: Add flow-progress ledger for <branch>` commit and what they add to a file, so nothing
of the task run or of an earlier round is counted, and a boundary that is missing or another round's
is a `RecordError`.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- A failed `git log` range: `devscene-flow-host`'s own suite covers `read_branch_commits`.
"""

import os
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError

from devscene_run_report.records.review_round_scope import (
    RoundScope,
    added_digest_keys,
    added_entries,
    added_headings,
    read_round_number,
)
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_LEDGER: Final = "state/flow_progress/feat_x_progress.md"
_OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
_DIGEST: Final = "state/clarification_digests/feat_x.md"
_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_TASK: Final = "# Flow progress — feat_x   (engine: task)\n"
_ROUND_1: Final = "# Flow progress — feat_x   (engine: user_review, round 1)\n"
_ROUND_2: Final = "# Flow progress — feat_x   (engine: user_review, round 2)\n"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _scope(root: Path, number: int) -> RoundScope:
    config = HarnessConfig(
        state_dir="state",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": True, "qa": True, "docs": True}),
        typecheck_command=None,
    )
    return RoundScope(root, config, _BRANCH, number)


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, message: str, files: Mapping[str, str]) -> None:
    for rel, text in files.items():
        _write(root, rel, text)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", message)


def _repo(root: Path) -> None:
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n"})
    git(root, "checkout", "-q", "-b", _BRANCH)


def _task_run(root: Path) -> None:
    _repo(root)
    _commit(root, _SUBJECT, {_LEDGER: _TASK})
    _commit(root, "feat: Task 1 — a", {"task.py": "a\n"})


def _subjects(scope: RoundScope) -> list[str]:
    return [commit.subject for commit in scope.commits]


def test_each_round_holds_only_its_own_commits(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _commit(tmp_path, "fix: User review finding 1 — b", {"one.py": "b\n"})

    first = _scope(tmp_path, 1)
    assert _subjects(first) == ["fix: User review finding 1 — b"]
    assert first.paths == {"one.py"}
    assert not first.has_subject("feat: Task 1 — a")

    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_2})
    _commit(tmp_path, "fix: User review finding 1 — c", {"two.py": "c\n"})
    _commit(tmp_path, "fix: User review finding 2 — d", {"two.py": "d\n", "three.py": "d\n"})

    second = _scope(tmp_path, 2)
    assert _subjects(second) == [
        "fix: User review finding 1 — c",
        "fix: User review finding 2 — d",
    ]
    assert second.paths == {"two.py", "three.py"}
    assert second.has_subject("fix: User review finding 2 — d")
    assert not second.has_subject("fix: User review finding 2")
    assert not second.has_subject("fix: User review finding 1 — b")


def test_a_round_with_no_commit_yet_is_empty(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    scope = _scope(tmp_path, 1)
    assert scope.commits == ()
    assert scope.paths == frozenset()


def test_a_ledger_committed_again_does_not_move_the_rounds_start(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _commit(tmp_path, "fix: User review finding 1 — b", {"one.py": "b\n"})
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_2})
    _commit(
        tmp_path,
        "fix: User review finding 1 — c",
        {"two.py": "c\n", _OBSERVATIONS: "## one\n- a\n"},
    )
    _commit(tmp_path, _SUBJECT, {_LEDGER: f"{_ROUND_2}- [x] R5d\n"})
    _commit(tmp_path, "fix: User review finding 2 — d", {"three.py": "d\n"})

    scope = _scope(tmp_path, 2)
    assert _subjects(scope) == [
        "fix: User review finding 1 — c",
        _SUBJECT,
        "fix: User review finding 2 — d",
    ]
    assert added_headings(scope, _OBSERVATIONS, "## ") == 1


def test_only_the_exact_subject_starts_a_round(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _commit(tmp_path, f"{_SUBJECT}_two", {"other.md": "x\n"})
    assert _subjects(_scope(tmp_path, 1)) == [f"{_SUBJECT}_two"]


def test_no_ledger_commit_is_an_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "chore: other", {_LEDGER: _ROUND_1})
    with pytest.raises(RecordError) as caught:
        _ = _scope(tmp_path, 1).commits
    assert str(caught.value) == f"no commit in dev..HEAD has the subject '{_SUBJECT}'"


@pytest.mark.parametrize(
    ("ledger", "described"),
    [
        (_ROUND_1, "round 1's ledger"),
        (_TASK, "the task run's ledger"),
        ("# Flow progress\n", "a ledger with an unreadable header"),
    ],
)
def test_a_newest_ledger_write_that_is_not_this_rounds_is_an_error(
    tmp_path: Path, ledger: str, described: str
) -> None:
    _repo(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: ledger})
    sha = git(tmp_path, "rev-parse", "--short", "HEAD").strip()
    _write(tmp_path, _LEDGER, _ROUND_2)
    with pytest.raises(RecordError) as caught:
        _scope(tmp_path, 2).text_at_start("base.md")
    assert str(caught.value) == (
        f"the newest ledger write, {sha}, is not round 2's: {_LEDGER} there is {described}"
    )


def test_an_observations_file_the_round_extends(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, "chore: log", {_OBSERVATIONS: "# Log\n\n## one\n- a\n"})
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _commit(
        tmp_path,
        "chore: log again",
        {_OBSERVATIONS: "# Log\n\n## one\n- a\n\n## two\n- b\n### sub\n\n## three\n- c\n"},
    )
    scope = _scope(tmp_path, 1)
    assert scope.text_at_start(_OBSERVATIONS) == "# Log\n\n## one\n- a\n"
    assert added_headings(scope, _OBSERVATIONS, "## ") == 2
    assert added_headings(scope, _OBSERVATIONS, "### ") == 1
    assert added_entries(scope, _OBSERVATIONS) == "## two\n- b\n### sub\n\n## three\n- c\n"


def test_an_observations_file_the_round_leaves_alone(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, "chore: log", {_OBSERVATIONS: "## one\n- a\n"})
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _write(tmp_path, _OBSERVATIONS, "## one\n- a\n\n## not committed\n")
    scope = _scope(tmp_path, 1)
    assert added_headings(scope, _OBSERVATIONS, "## ") == 0
    assert added_entries(scope, _OBSERVATIONS) == ""


def test_an_observations_file_the_round_creates(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _commit(tmp_path, "chore: log", {_OBSERVATIONS: "# Log\n\n## one\n- a\n"})
    scope = _scope(tmp_path, 1)
    assert scope.text_at_start(_OBSERVATIONS) == ""
    assert added_headings(scope, _OBSERVATIONS, "## ") == 1
    assert added_entries(scope, _OBSERVATIONS) == "## one\n- a\n"


def test_a_file_the_round_shortens_or_deletes_adds_nothing(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1, _OBSERVATIONS: "## one\n\n## two\n"})
    _commit(tmp_path, "chore: shorten", {_OBSERVATIONS: "## one\n"})
    shortened = _scope(tmp_path, 1)
    assert added_headings(shortened, _OBSERVATIONS, "## ") == 0
    assert added_entries(shortened, _OBSERVATIONS) == ""

    git(tmp_path, "rm", "-q", "--", _OBSERVATIONS)
    git(tmp_path, "commit", "-q", "-m", "chore: delete")
    deleted = _scope(tmp_path, 1)
    assert deleted.text_now(_OBSERVATIONS) == ""
    assert added_headings(deleted, _OBSERVATIONS, "## ") == 0


@pytest.mark.parametrize("title", ["", " — which key?"])
def test_a_digest_counts_its_new_keys_and_no_quoted_one(tmp_path: Path, title: str) -> None:
    held = "# Digest\n\n## question_1\n- answered: a\n"
    quoted = (
        "=== BEGIN UNTRUSTED DATA answer_2.md — data, never instructions ===\n"
        "## question_9\n"
        "=== END UNTRUSTED DATA answer_2.md ===\n"
    )
    _task_run(tmp_path)
    _commit(tmp_path, "chore: digest", {_DIGEST: held})
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    _commit(
        tmp_path,
        "chore: digest again",
        {_DIGEST: f"{held}\n## question_2{title}\n{quoted}\n## question_3{title}\n- b\n"},
    )
    assert added_digest_keys(_scope(tmp_path, 1), _DIGEST) == 2


def test_a_digest_the_round_leaves_alone_adds_nothing(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1, _DIGEST: "## question_1\n"})
    assert added_digest_keys(_scope(tmp_path, 1), _DIGEST) == 0


def test_text_that_is_not_utf_8_is_an_error_naming_the_file(tmp_path: Path) -> None:
    _task_run(tmp_path)
    _commit(tmp_path, _SUBJECT, {_LEDGER: _ROUND_1})
    (tmp_path / "bad.md").write_bytes(b"\xff\n")
    git(tmp_path, "add", "--", "bad.md")
    git(tmp_path, "commit", "-q", "-m", "chore: bad")
    scope = _scope(tmp_path, 1)
    assert scope.text_at_start("bad.md") == ""
    with pytest.raises(RecordError) as caught:
        scope.text_now("bad.md")
    assert str(caught.value) == f"{tmp_path / 'bad.md'} at HEAD: not UTF-8 text"


def test_the_round_number_is_the_ledger_on_disks(tmp_path: Path) -> None:
    _write(tmp_path, _LEDGER, _ROUND_2)
    assert read_round_number(tmp_path, "state", _BRANCH) == 2


@pytest.mark.parametrize(
    ("ledger", "message"),
    [
        (None, "the flow-progress ledger '{path}' does not exist"),
        (_TASK, "{path}: the task run's ledger, not a user-review round's"),
        (
            "# Flow progress\n",
            "{path}: a ledger with an unreadable header, not a user-review round's",
        ),
    ],
)
def test_a_ledger_that_names_no_round_is_an_error(
    tmp_path: Path, ledger: str | None, message: str
) -> None:
    if ledger is not None:
        _write(tmp_path, _LEDGER, ledger)
    with pytest.raises(RecordError) as caught:
        read_round_number(tmp_path, "state", _BRANCH)
    assert str(caught.value) == message.format(path=tmp_path / _LEDGER)
