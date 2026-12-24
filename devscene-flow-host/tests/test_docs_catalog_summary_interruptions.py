"""The rule this file exists to enforce: a `devscene-run-driver --engine docs` run that ends after
its last box is ticked and before its section of the run summary is committed lands that section
exactly once on the next launch, in the same run copy and in a fresh clone of the branch.

Every case is held to one end: the answer of a finished run, no docs agent started, one
`chore: Add run summary for feat_x` commit on the branch, a summary with one section and every
earlier byte as it was, nothing left uncommitted, no question, and no ledger after any drive. One
launch more adds nothing.
- STOP, PAUSE and the kill switch found at a launch over a finished checklist call no script.
- A driver killed right after the last document's commit leaves the whole section to the next
  launch, one killed between the section's write and its commit leaves the commit, and one killed
  right after that commit leaves nothing.
- With a job's deadline in the past the drive ends with `stopped: budget` and no section.
- A section commit refused twice is made again by the next launch.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, with its fake
`run-summary.sh` and commit wrapper. Every expected value is a literal written from the task plan's
rules, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- An interruption before the last box is ticked: `tests/test_docs_catalog_index_interruptions.py`.
- An end-of-run fix of the section: `tests/test_docs_catalog_end_of_run_drive.py`.
- What a halt narrates and the pause files it writes: `tests/test_setup_run.py`.
"""

from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    REFUSED,
    SUMMARY,
    Commit,
    DocsCatalogRun,
    Drive,
    review_file,
    reviews,
)
from docs_drive_run import writes
from round_fixtures import git

_DONE: Final = (0, "consumed:\nnext: done\n", "")
_DEADLINE: Final = "HARNESS_JOB_DEADLINE_EPOCH"
_LONG_PAST: Final = "1"

_INDEX_PATH: Final = "docs/INDEX.md"
_INDEX_TEXT: Final = "# Acme Docs Index\n\n- [Search](features/search.md)\n"
_INDEX_COMMIT: Final = Commit(
    "docs: Acme Docs Index", (_INDEX_PATH, CHECKLIST, review_file("index"))
)
_SECTION_SUBJECT: Final = "chore: Add run summary for feat_x"
_SECTION_COMMIT: Final = Commit(_SECTION_SUBJECT, (SUMMARY,))

_HEADING: Final = "## Docs catalog run"
_SECTION: Final = "## Docs catalog run\n\n**Outcome:** every document written\n"
_EARLIER: Final = "# Run summary — feat_x\n\n## Task run\n\n**Outcome:** the task run's outcome\n"

_in_every_copy: Final = pytest.mark.parametrize(
    "fresh_clone", [False, True], ids=["same-copy", "fresh-clone"]
)
# The run summary `HEAD` holds before the first drive, and the one the run ends with.
_over_every_summary: Final = pytest.mark.parametrize(
    ("before", "after"),
    [
        pytest.param(None, f"# Run summary — feat_x\n\n{_SECTION}", id="no-summary"),
        pytest.param(_EARLIER, f"{_EARLIER}\n{_SECTION}", id="earlier-section"),
    ],
)


def _checklist(index: str) -> str:
    """`index` is the `INDEX`'s mark."""
    return (
        "- [x] `search` · feature · docs/features/search.md\n"
        "      title: Search\n"
        "      entry: usecases: search\n"
        f"- [{index}] `index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    )


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    *,
    index_open: bool = False,
) -> DocsCatalogRun:
    documents = {"docs/features/search.md": "# Search\n\nWritten before.\n"}
    if not index_open:
        documents[_INDEX_PATH] = _INDEX_TEXT
    if before is not None:
        documents[SUMMARY] = before
    return DocsCatalogRun(
        tmp_path,
        monkeypatch,
        checklist=_checklist(" " if index_open else "x"),
        documents=documents,
        summary_script=True,
    )


def _assert_nothing_asked(run: DocsCatalogRun) -> None:
    assert run.questions() == []
    assert not run.exists("state/flow_progress")


def _assert_no_section(run: DocsCatalogRun, before: str | None) -> None:
    """The summary is `before`, on disk and at `HEAD`, and no script was called for another."""
    if before is None:
        assert not run.exists(SUMMARY)
    else:
        assert run.committed(SUMMARY) == run.read(SUMMARY) == before
    assert run.summary_script_calls() == []
    assert run.summary_commit_calls() == []
    assert _section_commits(run) == 0
    _assert_nothing_asked(run)


def _section_commits(run: DocsCatalogRun) -> int:
    return git(run.copy, "log", "--format=%s").splitlines().count(_SECTION_SUBJECT)


def _assert_landed_once(run: DocsCatalogRun, after: str) -> None:
    committed = run.committed(SUMMARY)
    assert committed == run.read(SUMMARY) == after
    assert committed.split("\n").count(_HEADING) == 1
    assert _section_commits(run) == 1
    status = git(run.copy, "status", "--porcelain", "--untracked-files=all", "--", SUMMARY)
    assert status == ""
    assert run.read(CHECKLIST) == run.committed(CHECKLIST) == _checklist("x")
    assert run.uncommitted_documents() == []
    _assert_nothing_asked(run)


def _go_on(
    run: DocsCatalogRun,
    after: str,
    *,
    fresh_clone: bool,
    commits: tuple[Commit, ...] = (_SECTION_COMMIT,),
) -> None:
    """The launch after the interruption, which makes `commits`, and one more, which makes none."""
    if fresh_clone:
        run.clone_afresh()

    for made in (commits, ()):
        drive = run.drive()

        assert drive.answer == _DONE, run.summary_lines()
        assert drive.documents == ()
        assert drive.commits == made
        _assert_landed_once(run, after)


# --- a signal at the launch ---------------------------------------------------------------------


@_in_every_copy
@_over_every_summary
@pytest.mark.parametrize(
    ("name", "answer"),
    [("STOP", "stop"), ("PAUSE", "pause"), ("AUTONOMOUS_STOP", "kill-switch")],
)
def test_a_signal_found_at_a_launch_leaves_the_section_to_the_next_one(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    answer: str,
    before: str | None,
    after: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, before)
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    signal.parent.mkdir(exist_ok=True)
    signal.touch()

    ended = run.drive()

    assert ended == Drive((3, f"stopped: {answer}\n", ""), (), ())
    _assert_no_section(run, before)
    signal.unlink()

    _go_on(run, after, fresh_clone=fresh_clone)


# --- a killed driver ----------------------------------------------------------------------------


@_in_every_copy
@_over_every_summary
def test_a_kill_right_after_the_last_documents_commit_leaves_the_section_to_the_next_launch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    after: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, before, index_open=True)
    run.kill_at_document_commit(1, landed=True)

    ended = run.drive_until_killed(
        docs_writer=[writes(_INDEX_PATH, _INDEX_TEXT)], docs_reviewer=[reviews("index")]
    )

    assert ended.commits == (_INDEX_COMMIT,)
    _assert_no_section(run, before)

    _go_on(run, after, fresh_clone=fresh_clone)


@_in_every_copy
@_over_every_summary
def test_a_kill_between_the_sections_write_and_its_commit_lands_it_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    after: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, before)
    run.kill_at_summary_commit(1, landed=False)

    ended = run.drive_until_killed()

    assert (ended.documents, ended.commits) == ((), ())
    assert run.read(SUMMARY) == after
    assert _section_commits(run) == 0
    _assert_nothing_asked(run)

    _go_on(run, after, fresh_clone=fresh_clone)


@_in_every_copy
@_over_every_summary
def test_a_kill_right_after_the_sections_commit_leaves_nothing_to_do(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    after: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, before)
    run.kill_at_summary_commit(1, landed=True)

    ended = run.drive_until_killed()

    assert (ended.documents, ended.commits) == ((), (_SECTION_COMMIT,))
    _assert_landed_once(run, after)

    _go_on(run, after, fresh_clone=fresh_clone, commits=())
    assert len(run.summary_script_calls()) == 1
    assert len(run.summary_commit_calls()) == 1


# --- a job's time -------------------------------------------------------------------------------


@_in_every_copy
@_over_every_summary
def test_a_deadline_in_the_past_leaves_the_section_to_the_next_job(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    after: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, before)
    monkeypatch.setenv(_DEADLINE, _LONG_PAST)

    ended = run.drive()

    assert ended.answer == (3, "stopped: budget\n", "")
    assert (ended.documents, ended.commits) == ((), ())
    _assert_no_section(run, before)
    monkeypatch.delenv(_DEADLINE)

    _go_on(run, after, fresh_clone=fresh_clone)


# --- a refused commit ---------------------------------------------------------------------------


@_in_every_copy
@_over_every_summary
def test_a_section_whose_commit_was_refused_is_landed_by_the_next_launch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    before: str | None,
    after: str,
    fresh_clone: bool,
) -> None:
    run = _run(tmp_path, monkeypatch, before)
    run.refuse_summary_commits({1: REFUSED, 2: REFUSED})

    refused = run.drive()

    assert refused.answer == _DONE
    assert (refused.documents, refused.commits) == ((), ())
    assert len(run.summary_commit_calls()) == 2
    assert _section_commits(run) == 0
    _assert_nothing_asked(run)

    _go_on(run, after, fresh_clone=fresh_clone)
