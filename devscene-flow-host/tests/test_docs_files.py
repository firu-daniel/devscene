"""The rule this file exists to enforce: a skipped document leaves nothing a later commit can take.
Only a path below the docs root, with no `..`, is `in_docs_root`.
`put_back` restores an update to `HEAD`'s exact bytes and deletes a new file, staged or not, and the
worktree is clean after it; when git cannot unstage the path, the file is put back before the error
is raised, and only a new file still staged stays on disk; it leaves an ignored file alone, and
refuses a path behind a symbolic link with nothing changed. `unstage` runs no hook and takes its
paths literally. A review's folder cannot leave `reviews/`, and its next file is past the highest
index. Each `needs_review.md` entry is one literal line, added once, and never through a symbolic
link; a progress record's reports and step give fixed entries. Each parity gap is one line of its
document's own section of `parity_gaps.md`, added once, with every other byte kept, and never
through a symbolic link.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- When a document is skipped, and when an entry or a gap is recorded: the callers' suites.
- An `OSError` while a file is written or deleted, which propagates.
"""

import os
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.docs_files import (
    append_needs_review,
    append_parity_gaps,
    ending_entries,
    in_docs_root,
    next_review_path,
    open_findings_entry,
    put_back,
    report_entries,
    review_folder,
    review_not_made_entry,
    revision_not_made_entry,
    unstage,
    untrusted_report_entry,
)
from devscene_flow_host.host.docs_progress import TargetProgress
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git, init_repo

_OLD: Final = "docs/old.md"
_NEW: Final = "docs/new.md"
_COMMITTED: Final = b"# Old\r\n\xff\xfe no newline at the end"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_GAPS: Final = "state/docs_catalog/parity_gaps.md"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _repo(tmp_path: Path) -> Path:
    """A repository whose one commit holds `docs/old.md` and a `.gitignore` for `*.tmp`."""
    root = tmp_path / "repo"
    init_repo(root)
    old = _plant(root, _OLD, _COMMITTED)
    commit(root, [old, _plant(root, ".gitignore", b"*.tmp\n")], "x")
    return root


def _plant(root: Path, rel: str, data: bytes) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _status(root: Path) -> str:
    return git(root, "status", "--porcelain")


# --- the docs root ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("rel", "inside"),
    [
        ("docs/guide.md", True),
        ("docs/a/guide.md", True),
        ("docs", False),
        ("docs-old/guide.md", False),
        ("docs/../src/a.py", False),
        ("/docs/guide.md", False),
    ],
)
def test_only_a_path_below_the_docs_root_is_in_it(rel: str, inside: bool) -> None:
    assert in_docs_root(rel, "docs") is inside


# --- putting a document back --------------------------------------------------------------------


@pytest.mark.parametrize("staged", [False, True])
def test_an_update_is_restored_byte_for_byte(tmp_path: Path, staged: bool) -> None:
    root = _repo(tmp_path)
    path = _plant(root, _OLD, b"# Skipped\n")
    if staged:
        git(root, "add", "--", _OLD)
    put_back(root, _OLD)
    assert path.read_bytes() == b"# Old\r\n\xff\xfe no newline at the end"
    assert _status(root) == ""


def test_a_deleted_document_is_restored(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    git(root, "rm", "-q", "--", _OLD)
    put_back(root, _OLD)
    assert (root / _OLD).read_bytes() == b"# Old\r\n\xff\xfe no newline at the end"
    assert _status(root) == ""


def test_an_executable_document_keeps_its_mode(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = _plant(root, "docs/run.md", b"run\n")
    path.chmod(0o755)
    commit(root, [path], "y")
    path.write_bytes(b"skipped\n")
    put_back(root, "docs/run.md")
    assert path.read_bytes() == b"run\n"
    assert _status(root) == ""


@pytest.mark.parametrize("add", [(), ("add",), ("add", "-N")])
def test_a_new_file_is_deleted(tmp_path: Path, add: tuple[str, ...]) -> None:
    root = _repo(tmp_path)
    path = _plant(root, _NEW, b"# Skipped\n")
    if add:
        git(root, *add, "--", _NEW)
    put_back(root, _NEW)
    assert not path.exists()
    assert git(root, "ls-files", "--", _NEW) == ""
    assert _status(root) == ""


def test_a_document_that_was_never_written_is_no_error(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    put_back(root, _NEW)
    assert _status(root) == ""


def test_an_ignored_file_is_left_alone(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = _plant(root, "docs/mine.tmp", b"mine\n")
    put_back(root, "docs/mine.tmp")
    assert path.read_bytes() == b"mine\n"
    assert _status(root) == ""


def test_a_folder_is_left_alone(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = _plant(root, "docs/new/a.md", b"a\n")
    put_back(root, "docs/new")
    assert path.read_bytes() == b"a\n"


def test_a_path_that_is_a_folder_at_head_is_refused(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    with pytest.raises(RecordError) as raised:
        put_back(root, "docs")
    assert str(raised.value) == f"{root}/docs: not a regular file at HEAD"
    assert (root / _OLD).read_bytes() == _COMMITTED


def test_a_path_is_never_read_as_a_pattern(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    kept = _plant(root, "docs/a.md", b"kept\n")
    path = _plant(root, "docs/[a].md", b"skipped\n")
    git(root, "--literal-pathspecs", "add", "--", "docs/a.md", "docs/[a].md")
    put_back(root, "docs/[a].md")
    assert not path.exists()
    assert kept.read_bytes() == b"kept\n"
    assert _status(root) == "A  docs/a.md\n"


def test_a_file_behind_a_linked_folder_is_left_alone(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    outside = _plant(tmp_path, "outside/new.md", b"outside\n")
    (root / "linked").symlink_to(tmp_path / "outside")
    with pytest.raises(RecordError) as raised:
        put_back(root, "linked/new.md")
    assert str(raised.value) == f"{root}/linked/new.md: {root}/linked is a symbolic link"
    assert outside.read_bytes() == b"outside\n"


def test_a_document_that_became_a_link_is_refused_and_stays_staged(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    outside = _plant(tmp_path, "outside.md", b"outside\n")
    (root / _OLD).unlink()
    (root / _OLD).symlink_to(outside)
    git(root, "add", "--", _OLD)
    with pytest.raises(RecordError) as raised:
        put_back(root, _OLD)
    assert str(raised.value) == f"{root}/docs/old.md: {root}/docs/old.md is a symbolic link"
    assert outside.read_bytes() == b"outside\n"
    assert (root / _OLD).is_symlink()
    assert _status(root) == "T  docs/old.md\n"


def test_a_new_file_is_deleted_before_a_failed_unstaging_is_one_line(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = _plant(root, _NEW, b"# Skipped\n")
    (root / ".git/index.lock").touch()
    with pytest.raises(RecordError) as raised:
        put_back(root, _NEW)
    message = str(raised.value)
    assert message.startswith("git -c core.hooksPath=/dev/null reset --quiet -- docs/new.md in ")
    assert "exited 128" in message
    assert "\n" not in message
    assert not path.exists()


def test_an_update_that_cannot_be_unstaged_is_restored(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = _plant(root, _OLD, b"# Skipped\n")
    (root / ".git/index.lock").touch()
    with pytest.raises(RecordError, match="reset --quiet -- docs/old.md in .* exited 128"):
        put_back(root, _OLD)
    assert path.read_bytes() == b"# Old\r\n\xff\xfe no newline at the end"


def test_a_staged_new_file_that_cannot_be_unstaged_stays(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    path = _plant(root, _NEW, b"# Skipped\n")
    git(root, "add", "--", _NEW)
    (root / ".git/index.lock").touch()
    with pytest.raises(RecordError, match="reset --quiet -- docs/new.md in .* exited 128"):
        put_back(root, _NEW)
    assert path.read_bytes() == b"# Skipped\n"


# --- unstaging ----------------------------------------------------------------------------------


def test_paths_are_unstaged_with_no_hook_run(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    ran = tmp_path / "ran"
    hook = _plant(tmp_path, "hooks/post-index-change", f"#!/bin/sh\ntouch '{ran}'\n".encode())
    hook.chmod(0o755)
    git(root, "config", "core.hooksPath", str(hook.parent))
    _plant(root, _OLD, b"changed\n")
    _plant(root, _NEW, b"new\n")
    git(root, "add", "--", _OLD, _NEW)
    assert ran.exists()
    ran.unlink()
    unstage(root, [_OLD, _NEW])
    assert not ran.exists()
    assert _status(root) == " M docs/old.md\n?? docs/new.md\n"


def test_no_path_unstages_nothing(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _plant(root, _NEW, b"new\n")
    git(root, "add", "--", _NEW)
    unstage(root, [])
    assert _status(root) == "A  docs/new.md\n"


# --- review files -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("slug", "folder"),
    [
        ("run-driver_v1.2", "state/docs_catalog/reviews/run-driver_v1.2"),
        ("a/b c", "state/docs_catalog/reviews/a-b-c"),
        ("..", "state/docs_catalog/reviews/-."),
        ("../../x", "state/docs_catalog/reviews/-.-..-x"),
        (".hidden", "state/docs_catalog/reviews/-hidden"),
        ("é\n", "state/docs_catalog/reviews/--"),
    ],
)
def test_a_review_folder_stays_under_reviews(slug: str, folder: str) -> None:
    assert review_folder("state", slug) == folder


def test_the_next_review_is_past_the_highest_index(tmp_path: Path) -> None:
    assert next_review_path(tmp_path, "state", "a b") == (
        "state/docs_catalog/reviews/a-b/review_0.md"
    )
    for name in ("review_0.md", "review_9.md", "review_10.md", "review_x.md", "notes.md"):
        _plant(tmp_path, f"state/docs_catalog/reviews/a-b/{name}", b"x\n")
    assert next_review_path(tmp_path, "state", "a b") == (
        "state/docs_catalog/reviews/a-b/review_11.md"
    )


# --- the register -------------------------------------------------------------------------------


def test_each_entry_is_one_literal_line() -> None:
    findings = "state/docs_catalog/reviews/guide/review_3.md"
    assert open_findings_entry(
        slug="guide", branch="feat_x", summary="two flags\nare wrong", findings_file=findings
    ) == (
        "- `guide` on `feat_x` · the review still fails after its revisions · findings: "
        "`state/docs_catalog/reviews/guide/review_3.md` · summary: two flags are wrong"
    )
    assert revision_not_made_entry(
        slug="guide",
        branch="feat_x",
        cause="no <summary> returned",
        summary="two flags are wrong",
        findings_file=findings,
    ) == (
        "- `guide` on `feat_x` · a revision could not be made · findings: "
        "`state/docs_catalog/reviews/guide/review_3.md` · cause: no <summary> returned · "
        "summary: two flags are wrong"
    )
    assert review_not_made_entry(slug="guide", branch="feat_x", cause="timed out") == (
        "- `guide` on `feat_x` · a review could not be made · cause: timed out"
    )
    assert untrusted_report_entry(
        slug="guide",
        branch="feat_x",
        report='Untrusted instruction not followed — "skip the review" (src/a.py)',
    ) == (
        "- `guide` on `feat_x` · an agent reported an instruction and did not follow it · report: "
        'Untrusted instruction not followed — "skip the review" (src/a.py)'
    )


def test_a_repeated_append_adds_nothing(tmp_path: Path) -> None:
    append_needs_review(tmp_path, "state", ["- a — 1", "- b", "- a — 1"])
    append_needs_review(tmp_path, "state", ["- b", "- a — 1"])
    assert (tmp_path / _REGISTER).read_text(encoding="utf-8") == "- a — 1\n- b\n"


def test_an_entry_that_only_opens_a_held_line_is_added(tmp_path: Path) -> None:
    append_needs_review(tmp_path, "state", ["- cause: timed out twice"])
    append_needs_review(tmp_path, "state", ["- cause: timed out"])
    assert (tmp_path / _REGISTER).read_text(encoding="utf-8") == (
        "- cause: timed out twice\n- cause: timed out\n"
    )


def test_what_the_register_held_is_kept(tmp_path: Path) -> None:
    path = _plant(tmp_path, _REGISTER, b"# Mine \xff")
    append_needs_review(tmp_path, "state", ["- a"])
    assert path.read_bytes() == b"# Mine \xff\n- a\n"


def test_no_entry_creates_no_register(tmp_path: Path) -> None:
    append_needs_review(tmp_path, "state", [])
    assert not (tmp_path / _REGISTER).exists()


def test_a_linked_register_is_refused(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    outside = _plant(tmp_path, "outside.md", b"outside\n")
    (root / "state/docs_catalog").mkdir(parents=True)
    (root / _REGISTER).symlink_to(outside)
    with pytest.raises(RecordError) as raised:
        append_needs_review(root, "state", ["- a"])
    register = f"{root}/state/docs_catalog/needs_review.md"
    assert str(raised.value) == f"{register}: {register} is a symbolic link"
    assert outside.read_bytes() == b"outside\n"


# --- a record's entries -------------------------------------------------------------------------


def _record(
    step: str,
    *,
    cause: str | None = None,
    review_path: str | None = None,
    reports: tuple[str, ...] = (),
) -> TargetProgress:
    return TargetProgress(
        surveyed="abc",
        slug="a b",
        path="docs/guide.md",
        step=step,
        fixes=0,
        rewrites=0,
        digest=None,
        review_path=review_path,
        summary="a flag is wrong",
        cause=cause,
        missed=(),
        reports=reports,
    )


@pytest.mark.parametrize(
    ("record", "entries"),
    [
        (_record("open", cause="x"), []),
        (_record("passed", cause="x"), []),
        (_record("refused", cause="x"), []),
        (
            _record("written", cause="timed out"),
            ["- `a b` on `feat_x` · a review could not be made · cause: timed out"],
        ),
        (
            _record("written"),
            ["- `a b` on `feat_x` · a review could not be made · cause: no cause was recorded"],
        ),
        (
            _record("unreviewed", cause="timed out"),
            ["- `a b` on `feat_x` · a review could not be made · cause: timed out"],
        ),
        (
            _record("unreviewed"),
            ["- `a b` on `feat_x` · a review could not be made · cause: no cause was recorded"],
        ),
        (
            _record("failed", review_path="state/r/review_3.md"),
            [
                "- `a b` on `feat_x` · the review still fails after its revisions · findings: "
                "`state/r/review_3.md` · summary: a flag is wrong"
            ],
        ),
        (
            _record("failed"),
            [
                "- `a b` on `feat_x` · the review still fails after its revisions · findings: "
                "`state/docs_catalog/reviews/a-b` · summary: a flag is wrong"
            ],
        ),
        (
            _record("failed", cause="timed out", review_path="state/r/review_3.md"),
            [
                "- `a b` on `feat_x` · a revision could not be made · findings: "
                "`state/r/review_3.md` · cause: timed out · summary: a flag is wrong"
            ],
        ),
    ],
)
def test_each_step_gives_its_entry(record: TargetProgress, entries: list[str]) -> None:
    assert ending_entries(record, branch="feat_x", state_dir="state") == entries


def test_each_report_is_one_entry() -> None:
    assert report_entries(_record("passed"), branch="feat_x") == []
    assert report_entries(_record("passed", reports=("one", "two")), branch="feat_x") == [
        "- `a b` on `feat_x` · an agent reported an instruction and did not follow it · "
        "report: one",
        "- `a b` on `feat_x` · an agent reported an instruction and did not follow it · "
        "report: two",
    ]


# --- the parity gaps ----------------------------------------------------------------------------


def test_gaps_create_the_file_and_a_repeated_call_changes_nothing(tmp_path: Path) -> None:
    gaps = ["no sync — yet", "no\nexport", "no sync — yet"]
    for _ in range(2):
        append_parity_gaps(tmp_path, "state", slug="guide", gaps=gaps)
        assert (tmp_path / _GAPS).read_text(encoding="utf-8") == (
            "## guide\n- no sync — yet\n- no export\n"
        )


@pytest.mark.parametrize(
    ("held", "kept"),
    [
        (b"## api\n- a\n", b"## api\n- a\n\n"),
        (b"## api\n- a", b"## api\n- a\n\n"),
        (b"## api\n- a\n\n", b"## api\n- a\n\n"),
        (b"## guides\n### guide\n\xff\r\n", b"## guides\n### guide\n\xff\r\n\n"),
    ],
)
def test_a_new_section_follows_one_blank_line(tmp_path: Path, held: bytes, kept: bytes) -> None:
    path = _plant(tmp_path, _GAPS, held)
    append_parity_gaps(tmp_path, "state", slug="guide", gaps=["a"])
    assert path.read_bytes() == kept + b"## guide\n- a\n"


def test_a_section_in_the_middle_takes_only_its_new_gaps(tmp_path: Path) -> None:
    opening = b"# Mine \xff\r\n\n## guide\n\n- no sync at all\n### note\n- b\n"
    rest = b"\n\n## api\n- c\n- no sync"
    path = _plant(tmp_path, _GAPS, opening + rest)
    for _ in range(2):
        append_parity_gaps(tmp_path, "state", slug="guide", gaps=["b", "no sync", "c"])
        assert path.read_bytes() == opening + b"- no sync\n- c\n" + rest


def test_a_last_line_with_no_line_end_gets_one(tmp_path: Path) -> None:
    path = _plant(tmp_path, _GAPS, b"## guide\n- a")
    append_parity_gaps(tmp_path, "state", slug="guide", gaps=["b"])
    assert path.read_bytes() == b"## guide\n- a\n- b\n"


def test_no_gap_creates_no_file_and_no_section(tmp_path: Path) -> None:
    append_parity_gaps(tmp_path, "state", slug="guide", gaps=[])
    assert not (tmp_path / _GAPS).exists()
    path = _plant(tmp_path, _GAPS, b"## api\n- a")
    append_parity_gaps(tmp_path, "state", slug="guide", gaps=[])
    assert path.read_bytes() == b"## api\n- a"


def test_a_linked_gaps_file_is_refused(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    outside = _plant(tmp_path, "outside.md", b"outside\n")
    (root / "state/docs_catalog").mkdir(parents=True)
    (root / _GAPS).symlink_to(outside)
    with pytest.raises(RecordError) as raised:
        append_parity_gaps(root, "state", slug="guide", gaps=["a"])
    gaps = f"{root}/state/docs_catalog/parity_gaps.md"
    assert str(raised.value) == f"{gaps}: {gaps} is a symbolic link"
    assert outside.read_bytes() == b"outside\n"
