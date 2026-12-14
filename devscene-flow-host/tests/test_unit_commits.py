"""The rule this file exists to enforce: `read_unit_commits` returns the branch's unit commits
beyond its default branch, oldest first, each with its label, its body record and its changed files.
Only the labels a task run's driver makes are kept, a record's first word matches in any case and
the rest exactly, and `origin/<default>` is read before the local `<default>`. Both ranges unknown
to git, and output that is not UTF-8, raise `RecordError` with a one-line message.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules and
`unit-commit-lib.sh`'s forms, never taken from the output of the code under test. A short sha is
read back from the planted repository through `git rev-parse --short`.

Deliberately not covered:
- An `OSError` launching `git`, which propagates unchanged: no portable way to remove `git` from a
  test's `PATH` while the fixtures still need it.
"""

import os
from pathlib import Path

import pytest

from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.unit_commits import UnitCommit, read_unit_commits
from round_fixtures import commit, git


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # Git's own error line is part of an asserted message.
    monkeypatch.setenv("LC_ALL", "C")


def _repo(root: Path) -> None:
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "base.md", "feat: Task 99 — On the default branch")
    git(root, "checkout", "-q", "-b", "feat_x")


def _commit(root: Path, name: str, message: str) -> str:
    """Commits one new file and returns the commit's short sha."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(message, encoding="utf-8")
    commit(root, [path], message)
    return git(root, "rev-parse", "--short", "HEAD").strip()


def _only(root: Path) -> UnitCommit:
    (found,) = read_unit_commits(root, "dev")
    return found


def test_each_label_a_driver_makes_is_kept_oldest_first(tmp_path: Path) -> None:
    _repo(tmp_path)
    subjects = (
        "feat: Task 3 — Add x",
        "fix: Parity review finding 1 — Fix a",
        "fix: Architecture review finding 2 — Fix b",
        "fix: Code review finding 2.1 — Fix c",
        "fix: Skeptic review finding 4 — Fix d",
        "fix: Test fix 5b — Fix e",
    )
    shas = [_commit(tmp_path, f"f{n}.md", subject) for n, subject in enumerate(subjects)]
    assert read_unit_commits(tmp_path, "dev") == (
        UnitCommit(shas[0], "Task 3", None, None, ("f0.md",)),
        UnitCommit(shas[1], "Parity review finding 1", None, None, ("f1.md",)),
        UnitCommit(shas[2], "Architecture review finding 2", None, None, ("f2.md",)),
        UnitCommit(shas[3], "Code review finding 2.1", None, None, ("f3.md",)),
        UnitCommit(shas[4], "Skeptic review finding 4", None, None, ("f4.md",)),
        UnitCommit(shas[5], "Test fix 5b", None, None, ("f5.md",)),
    )


@pytest.mark.parametrize(
    "subject",
    [
        "fix: User review finding 1 — Fix a",
        "fix: QA finding 1 — Fix a",
        "chore: Mark UI test 1 passing for feat_x",
        "chore: Flow progress A for feat_x",
        "feat: Task 3 and more",
        "feat: Tasks 3 — Add x",
        "Task 3 — Add x",
    ],
)
def test_a_commit_without_a_kept_label_is_left_out(tmp_path: Path, subject: str) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "a.md", subject)
    assert read_unit_commits(tmp_path, "dev") == ()


@pytest.mark.parametrize(
    ("subject", "record", "disposition", "index_only"),
    [
        (
            "feat: Task 3 — Add x",
            "record disposition of Task 3 — the guard refused the write",
            "the guard refused the write",
            None,
        ),
        (
            "feat: Task 3 — Add x",
            "Record disposition of Task 3 — refused — twice",
            "refused — twice",
            None,
        ),
        (
            "fix: Test fix 2 — Fix y",
            "mark Finding 2 already passing — already passing after an earlier fix",
            "already passing after an earlier fix",
            None,
        ),
        (
            "fix: Test fix 2 — Fix y",
            "Mark Finding 2 already passing — fixed by finding 1",
            "fixed by finding 1",
            None,
        ),
        (
            "fix: Code review finding 2 — Fix y",
            "mark Finding 2 done — runs/index.md, runs/finding_2.md",
            None,
            "runs/index.md, runs/finding_2.md",
        ),
        (
            "feat: Task 3 — Add x",
            "Mark Task 3 done — runs/index.md",
            None,
            "runs/index.md",
        ),
    ],
)
def test_each_record_form_is_read_in_both_cases_of_its_first_word(
    tmp_path: Path, subject: str, record: str, disposition: str | None, index_only: str | None
) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "a.md", f"{subject}\n\n{record}")
    found = _only(tmp_path)
    assert (found.disposition, found.index_only) == (disposition, index_only)


@pytest.mark.parametrize(
    "body",
    [
        "mark Task 3 Done — runs/index.md",
        "record Disposition of Task 3 — refused",
        "mark Task 4 done — runs/index.md",
        "mark Finding 3 done — runs/index.md",
        "mark Task 3 done - runs/index.md",
        "Then mark Task 3 done — runs/index.md",
    ],
)
def test_a_line_that_is_not_the_units_exact_record_is_no_record(tmp_path: Path, body: str) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "a.md", f"feat: Task 3 — Add x\n\n{body}")
    found = _only(tmp_path)
    assert (found.disposition, found.index_only) == (None, None)


def test_a_record_is_found_among_other_body_lines(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path, "a.md", "feat: Task 3 — Add x\n\nSome text.\n\nmark Task 3 done — i.md\n\nMore."
    )
    assert _only(tmp_path).index_only == "i.md"


@pytest.mark.parametrize(
    "subject",
    [
        "feat: Task 12 — Record work redone after a resume, and reword the",
        "feat: Task 12",
        "feat: Task 12 — Read the index — and its findings",
    ],
)
def test_the_label_is_read_whatever_the_title_is(tmp_path: Path, subject: str) -> None:
    _repo(tmp_path)
    sha = _commit(tmp_path, "a.md", subject)
    assert read_unit_commits(tmp_path, "dev") == (
        UnitCommit(sha, "Task 12", None, None, ("a.md",)),
    )


def test_the_paths_are_every_changed_file_under_its_own_name(tmp_path: Path) -> None:
    _repo(tmp_path)
    (tmp_path / "docs").mkdir()
    git(tmp_path, "mv", "base.md", "docs/é one.md")
    (tmp_path / "new.md").write_text("new\n", encoding="utf-8")
    commit(tmp_path, [tmp_path / "new.md"], "feat: Task 1 — Move it")
    assert _only(tmp_path).paths == ("base.md", "docs/é one.md", "new.md")


def test_a_commit_with_no_file_does_not_shift_the_next_one(tmp_path: Path) -> None:
    _repo(tmp_path)
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "feat: Task 1 — Nothing")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "chore: nothing again")
    _commit(tmp_path, "a.md", "feat: Task 2 — Add x")
    assert [(found.label, found.paths) for found in read_unit_commits(tmp_path, "dev")] == [
        ("Task 1", ()),
        ("Task 2", ("a.md",)),
    ]


def test_the_remote_default_branch_is_read_before_the_local_one(tmp_path: Path) -> None:
    _repo(tmp_path)
    _commit(tmp_path, "a.md", "feat: Task 1 — Add x")
    _commit(tmp_path, "b.md", "feat: Task 2 — Add y")
    assert [found.label for found in read_unit_commits(tmp_path, "dev")] == ["Task 1", "Task 2"]
    git(tmp_path, "update-ref", "refs/remotes/origin/dev", "HEAD~1")
    assert [found.label for found in read_unit_commits(tmp_path, "dev")] == ["Task 2"]


def test_a_branch_with_no_commit_of_its_own_has_none(tmp_path: Path) -> None:
    _repo(tmp_path)
    assert read_unit_commits(tmp_path, "dev") == ()


def test_a_default_branch_git_does_not_know_is_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    with pytest.raises(RecordError) as raised:
        read_unit_commits(tmp_path, "main")
    assert str(raised.value) == (
        f"git log in {tmp_path} read neither origin/main..HEAD nor main..HEAD "
        "(fatal: bad revision 'main..HEAD')"
    )


def test_a_message_that_is_not_utf8_is_a_record_error(tmp_path: Path) -> None:
    _repo(tmp_path)
    message = tmp_path / "message"
    message.write_bytes(b"feat: Task 1 \xff\n")
    # Git re-encodes an invalid byte at commit time unless the message declares another encoding. A
    # message in an encoding git cannot convert from is printed as it was stored.
    unknown = "i18n.commitEncoding=x-unknown"
    git(tmp_path, "-c", unknown, "commit", "-q", "--allow-empty", "-F", str(message))
    with pytest.raises(RecordError) as raised:
        read_unit_commits(tmp_path, "dev")
    assert str(raised.value) == f"git log dev..HEAD in {tmp_path}: not UTF-8 text"
