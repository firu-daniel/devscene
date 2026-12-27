"""The rule this file exists to enforce: `docs_phase_changes` names each uncommitted file the docs
phase would put back or commit and that the run did not make, under the answer it belongs to, and
names nothing the run left on disk, nothing the phase does not touch, and nothing that is only
staged. `runs_docs_changes` names exactly the uncommitted files the phase looks at that the run
left, so no file is named by both.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. What a headless run leaves is made by the real `DocsDocumentCommits`, whose
commit call is replaced by one that refuses. Every expected value is a literal written from the task
plan's rules.

Deliberately not covered:
- Which texts of the list are the run's: `test_docs_list_changes.py`'s.
- The edits the module's docstring says cannot be told apart, the staged ones excepted.
"""

import asyncio
import json
import os
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host.docs_document_commits import DocsDocumentCommits
from devscene_flow_host.host.docs_phase_changes import (
    DocsPhaseChanges,
    docs_phase_changes,
    runs_docs_changes,
)
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch
from devscene_flow_host.records.errors import RecordError
from round_fixtures import commit, git

_LIST: Final = "state/docs_catalog/feat_x_doc_targets.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_REVIEWS: Final = "state/docs_catalog/reviews"
_GUIDE: Final = "docs/guide.md"
_OLD: Final = "docs/old.md"
_INDEX: Final = "docs/INDEX.md"
_REVIEW: Final = f"{_REVIEWS}/guide/review_0.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_ABC: Final = "abc"
_ABC_SHA: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_NOTHING: Final = DocsPhaseChanges((), (), ())
_AT_OPEN: Final = TargetProgress(
    surveyed="0123abc",
    slug="guide",
    path=_GUIDE,
    step="open",
    fixes=0,
    rewrites=0,
    digest=None,
    review_path=None,
    summary=None,
    cause=None,
    missed=(),
    reports=(),
    agent_out=True,
)
_PASSED: Final = replace(_AT_OPEN, step="passed", digest=_ABC_SHA, agent_out=False)


def _entry(mark: str, slug: str, path: str) -> str:
    cause = "  - cause: blocked\n" if mark == "-" else ""
    return f"- [{mark}] `{slug}` · update · {path}\n  - reason: a new flag\n  - hints:\n{cause}"


def _list(entries: str, run: str = "task") -> str:
    return (
        f"# Documentation targets — feat_x\n\n## Survey — {run}\n"
        f"- surveyed: 0123abc\n- result: targets\n{entries}"
    )


_OLD_OPEN: Final = _entry(" ", "old", _OLD)
_OPEN: Final = _list(_entry(" ", "guide", _GUIDE) + _OLD_OPEN)
_TICKED: Final = _list(_entry("x", "guide", _GUIDE) + _OLD_OPEN)
_SKIPPED: Final = _list(_entry("-", "guide", _GUIDE) + _OLD_OPEN)
_EMPTY: Final = (
    "# Documentation targets — feat_x\n\n## Survey — task\n"
    "- surveyed: 0123abc\n- result: none\n- reason: no changes\n"
)


@pytest.fixture(autouse=True)
def _isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Copy:
    """A run copy on `feat_x` whose `HEAD` holds the list, `docs/old.md` and `committed`."""

    def __init__(self, tmp_path: Path, committed: dict[str, str] | None = None) -> None:
        self.root = tmp_path / "copy"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "feat_x")
        config = {
            "defaultBranch": "main",
            "stateDir": "state",
            "scriptsDir": "bin",
            "docs": {"root": "docs"},
        }
        texts = {
            "devscene.config.json": json.dumps(config),
            ".gitignore": "state/.flow_walker_state/\n",
            _LIST: _OPEN,
            _OLD: "# Old\n",
            **(committed or {}),
        }
        for rel, text in texts.items():
            self.write(rel, text)
        commit(self.root, [self.root / rel for rel in texts], "chore: Plant")
        self.progress = DocsProgressStore(self.root, "state", "feat_x")

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def changes(self, run: str = "task") -> DocsPhaseChanges:
        return docs_phase_changes(self.root, "state", "feat_x", run=run)

    def runs(self, run: str = "task") -> tuple[str, ...]:
        return runs_docs_changes(self.root, "state", "feat_x", run=run)

    def changed(self) -> list[str]:
        """What git itself sees as changed, so an empty answer is not for want of a change."""
        lines = git(self.root, "status", "--porcelain", "--untracked-files=all").splitlines()
        return sorted(line[3:] for line in lines)


# --- the target list ----------------------------------------------------------------------------


def test_a_clean_copy_has_no_change(tmp_path: Path) -> None:
    assert _Copy(tmp_path).changes() == _NOTHING


def test_an_edited_list_is_named(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    copy.write(_LIST, _OPEN.replace("a new flag", "my reason", 1))
    assert copy.changes() == DocsPhaseChanges(target_list=(_LIST,))


@pytest.mark.parametrize("left", ["deleted", "not-utf-8", "not-a-list", "a-link"])
def test_a_list_with_no_section_on_disk_is_named_alone(tmp_path: Path, left: str) -> None:
    copy = _Copy(tmp_path)
    path = copy.root / _LIST
    path.unlink()
    if left == "not-utf-8":
        path.write_bytes(b"\xff")
    elif left == "not-a-list":
        path.write_text("mine\n", encoding="utf-8")
    elif left == "a-link":
        copy.write("state/mine.md", _OPEN)
        path.symlink_to(copy.root / "state/mine.md")
    copy.write(_OLD, "# Mine\n")
    copy.write(_REGISTER, "- mine\n")
    assert copy.changes() == DocsPhaseChanges(target_list=(_LIST,))


def test_a_box_ticked_by_hand_names_the_list(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    copy.write(_LIST, _TICKED)
    copy.progress.write(_AT_OPEN)
    assert copy.changes() == DocsPhaseChanges(target_list=(_LIST,))


@pytest.mark.parametrize(
    "head", [_EMPTY, _OPEN.replace("- result: targets", "- result: some")], ids=["empty", "broken"]
)
def test_a_head_the_phase_ends_at_names_nothing(tmp_path: Path, head: str) -> None:
    copy = _Copy(tmp_path, {_LIST: head})
    copy.write(_LIST, _OPEN)
    copy.write(_OLD, "# Mine\n")
    copy.write(_REGISTER, "- mine\n")
    copy.write(_GUIDE, _ABC)
    copy.progress.write(_PASSED)
    assert copy.changed() == [_GUIDE, _OLD, _LIST, _REGISTER]
    assert copy.changes() == _NOTHING
    assert copy.runs() == ()


def test_a_head_list_that_is_not_utf_8_names_nothing(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    (copy.root / _LIST).write_bytes(b"\xff\n")
    commit(copy.root, [copy.root / _LIST], "chore: Break")
    copy.write(_LIST, _OPEN)
    copy.write(_OLD, "# Mine\n")
    assert copy.changes() == _NOTHING
    assert copy.runs() == ()


def test_a_head_git_cannot_read_is_an_error_and_not_an_empty_answer(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    (copy.root / ".git/HEAD").unlink()
    with pytest.raises(RecordError):
        copy.changes()
    with pytest.raises(RecordError):
        copy.runs()


def test_a_survey_not_yet_committed_is_the_runs_and_its_documents_are_looked_at(
    tmp_path: Path,
) -> None:
    copy = _Copy(tmp_path)
    git(copy.root, "rm", "-q", "--cached", "--", _LIST)
    git(copy.root, "commit", "-q", "-m", "chore: No list")
    copy.write(_OLD, "# Mine\n")
    assert copy.changed() == [_OLD, _LIST]
    assert copy.changes() == DocsPhaseChanges(documents=(_OLD,))


# --- the documents ------------------------------------------------------------------------------


@pytest.mark.parametrize("rel", [_GUIDE, _OLD], ids=["untracked", "tracked"])
def test_a_draft_at_an_open_targets_path_is_named(tmp_path: Path, rel: str) -> None:
    copy = _Copy(tmp_path)
    copy.write(rel, "# My draft\n")
    assert copy.changes() == DocsPhaseChanges(documents=(rel,))


def test_a_deleted_document_of_an_open_target_is_named(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    (copy.root / _OLD).unlink()
    assert copy.changes() == DocsPhaseChanges(documents=(_OLD,))


def test_the_records_document_is_the_runs_until_it_is_edited(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    copy.write(_GUIDE, _ABC)
    copy.progress.write(_PASSED)
    assert copy.changed() == [_GUIDE]
    assert copy.changes() == _NOTHING
    copy.write(_GUIDE, "abc, and my edit\n")
    assert copy.changes() == DocsPhaseChanges(documents=(_GUIDE,))


def test_a_document_edited_between_its_tick_and_its_commit_is_named(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    copy.write(_LIST, _TICKED)
    copy.write(_GUIDE, "abc, and my edit\n")
    copy.progress.write(_PASSED)
    assert copy.changes() == DocsPhaseChanges(documents=(_GUIDE,))


@pytest.mark.parametrize("step", ["open", "failed"])
def test_a_half_written_document_is_the_runs(tmp_path: Path, step: str) -> None:
    copy = _Copy(tmp_path)
    copy.write(_GUIDE, "# Half a gui")
    copy.progress.write(replace(_AT_OPEN, step=step))
    assert copy.changed() == [_GUIDE]
    assert copy.changes() == _NOTHING
    copy.write(_OLD, "# Mine\n")
    assert copy.changes() == DocsPhaseChanges(documents=(_OLD,))


def test_an_index_edited_before_any_document_is_written_is_named(tmp_path: Path) -> None:
    copy = _Copy(tmp_path, {_INDEX: "# Index\n"})
    copy.write(_INDEX, "# My index\n")
    assert copy.changes() == DocsPhaseChanges(documents=(_INDEX,))


def test_an_index_that_is_gone_or_already_written_is_not_looked_at(tmp_path: Path) -> None:
    copy = _Copy(tmp_path, {_INDEX: "# Index\n"})
    (copy.root / _INDEX).unlink()
    assert copy.changes() == _NOTHING
    written = _list(_entry("x", "index", _INDEX))
    copy.write(_INDEX, "# Index\n")
    copy.write(_LIST, written)
    commit(copy.root, [copy.root / _LIST], "docs: Index")
    copy.write(_INDEX, "# My index\n")
    assert copy.changed() == [_INDEX]
    assert copy.changes() == _NOTHING


def test_a_line_ending_git_converts_is_no_change(tmp_path: Path) -> None:
    copy = _Copy(tmp_path, {".gitattributes": "*.md text\n"})
    copy.write(_OLD, "# Old\r\n")
    assert copy.changes() == _NOTHING
    copy.write(_OLD, "# Mine\r\n")
    assert copy.changes() == DocsPhaseChanges(documents=(_OLD,))


# --- the register -------------------------------------------------------------------------------

_RUNS_LINES: Final = (
    f"- `guide` on `feat_x` · the review still fails after its revisions · findings: `{_REVIEW}` · "
    "summary: two errors\n",
    f"- `guide` on `feat_x` · a revision could not be made · findings: `{_REVIEW}` · "
    "cause: timed out · summary: two errors\n",
    "- `old` on `feat_x` · a review could not be made · cause: timed out\n",
    "- `old` on `feat_x` · an agent reported an instruction and did not follow it · report: x\n",
)


@pytest.mark.parametrize("head", [None, "- kept\n", "- kept"])
def test_the_lines_the_run_left_in_the_register_are_the_runs(
    tmp_path: Path, head: str | None
) -> None:
    copy = _Copy(tmp_path, None if head is None else {_REGISTER: head})
    before = "" if head is None else "- kept\n"
    for count in range(1, 5):
        copy.write(_REGISTER, before + "".join(_RUNS_LINES[:count]))
        assert copy.changed() == [_REGISTER]
        assert copy.changes() == _NOTHING


@pytest.mark.parametrize(
    "text",
    [
        "- kept\n- mine\n",
        "- mine\n",
        "- kept\n\n",
        f"- kept\n{_RUNS_LINES[2]}- mine\n",
        f"- kept\n- mine\n{_RUNS_LINES[2]}",
        f"{_RUNS_LINES[2]}- kept\n",
        "- kept\n" + _RUNS_LINES[2].removesuffix("\n"),
        "- kept\n" + _RUNS_LINES[2].replace("`old`", "`another`"),
        "- kept\n" + _RUNS_LINES[2].replace("feat_x", "feat_y"),
        "- kept\n- `old` on `feat_x` · my note\n",
    ],
)
def test_any_other_edit_of_the_register_is_named(tmp_path: Path, text: str) -> None:
    copy = _Copy(tmp_path, {_REGISTER: "- kept\n"})
    copy.write(_REGISTER, text)
    assert copy.changes() == DocsPhaseChanges(records=(_REGISTER,))


def test_a_deleted_register_is_named(tmp_path: Path) -> None:
    copy = _Copy(tmp_path, {_REGISTER: "- kept\n"})
    (copy.root / _REGISTER).unlink()
    assert copy.changes() == DocsPhaseChanges(records=(_REGISTER,))


# --- the review folders -------------------------------------------------------------------------


def test_a_file_in_an_open_targets_review_folder_is_named_unless_the_record_names_the_target(
    tmp_path: Path,
) -> None:
    copy = _Copy(tmp_path)
    note = f"{_REVIEWS}/guide/note.md"
    copy.write(note, "mine\n")
    copy.write(_REVIEW, "verdict: PASS\n")
    assert copy.changes() == DocsPhaseChanges(records=(note, _REVIEW))
    copy.progress.write(replace(_AT_OPEN, slug="old", path=_OLD))
    assert copy.changes() == DocsPhaseChanges(records=(note, _REVIEW))
    copy.progress.write(_AT_OPEN)
    assert copy.changes() == _NOTHING


@pytest.mark.parametrize("closed", [_TICKED, _SKIPPED], ids=["written", "skipped"])
def test_only_a_new_review_file_of_a_closed_target_is_the_runs(tmp_path: Path, closed: str) -> None:
    copy = _Copy(tmp_path, {_LIST: closed, _REVIEW: "verdict: FAIL\n"})
    copy.write(f"{_REVIEWS}/guide/review_1.md", "verdict: PASS\n")
    assert copy.changed() == [f"{_REVIEWS}/guide/review_1.md"]
    assert copy.changes() == _NOTHING
    mine = (f"{_REVIEWS}/guide/a/review_1.md", f"{_REVIEWS}/guide/note.md", _REVIEW)
    for rel in mine:
        copy.write(rel, "mine\n")
    assert copy.changes() == DocsPhaseChanges(records=mine)


# --- which function names a change --------------------------------------------------------------

_REVIEW_1: Final = f"{_REVIEWS}/guide/review_1.md"
_NOTE: Final = f"{_REVIEWS}/guide/note.md"
_AT_INDEX: Final = replace(_PASSED, slug="index", path=_INDEX)


@pytest.mark.parametrize(
    ("rel", "text", "record", "users"),
    [
        pytest.param(
            _LIST,
            _OPEN.replace("a new flag", "my reason", 1),
            None,
            DocsPhaseChanges(target_list=(_LIST,)),
            id="users-list",
        ),
        pytest.param(_LIST, _SKIPPED, None, None, id="runs-list"),
        pytest.param(
            _GUIDE, "# Mine\n", _PASSED, DocsPhaseChanges(documents=(_GUIDE,)), id="users-document"
        ),
        pytest.param(_GUIDE, _ABC, _PASSED, None, id="runs-document"),
        pytest.param(_GUIDE, "# Half a gui", _AT_OPEN, None, id="document-of-a-cut-writer"),
        pytest.param(
            _INDEX, "# Mine\n", _AT_INDEX, DocsPhaseChanges(documents=(_INDEX,)), id="users-index"
        ),
        pytest.param(_INDEX, _ABC, _AT_INDEX, None, id="runs-index"),
        pytest.param(
            _REGISTER,
            "- kept\n- mine\n",
            None,
            DocsPhaseChanges(records=(_REGISTER,)),
            id="users-register",
        ),
        pytest.param(_REGISTER, f"- kept\n{_RUNS_LINES[2]}", None, None, id="runs-register"),
        pytest.param(
            _NOTE, "mine\n", None, DocsPhaseChanges(records=(_NOTE,)), id="users-review-file"
        ),
        pytest.param(_REVIEW, "verdict: PASS\n", _AT_OPEN, None, id="review-of-the-records-target"),
    ],
)
def test_a_change_is_named_by_one_function_alone(
    tmp_path: Path,
    rel: str,
    text: str,
    record: TargetProgress | None,
    users: DocsPhaseChanges | None,
) -> None:
    copy = _Copy(tmp_path, {_INDEX: "# Index\n", _REGISTER: "- kept\n"})
    copy.write(rel, text)
    if record is not None:
        copy.progress.write(record)
    assert copy.changed() == [rel]
    assert copy.changes() == (_NOTHING if users is None else users)
    assert copy.runs() == ((rel,) if users is None else ())


def test_the_users_and_the_runs_changes_are_told_apart_side_by_side(tmp_path: Path) -> None:
    copy = _Copy(tmp_path, {_LIST: _TICKED, _INDEX: "# Index\n"})
    copy.write(_OLD, "# Half an ol")
    copy.write(_REVIEW_1, "verdict: PASS\n")
    copy.write(_REGISTER, _RUNS_LINES[2])
    copy.write(_INDEX, "# My index\n")
    copy.write(_NOTE, "mine\n")
    copy.write("docs/other.md", "whoever's\n")
    copy.progress.write(replace(_AT_OPEN, slug="old", path=_OLD))
    assert copy.changes() == DocsPhaseChanges(documents=(_INDEX,), records=(_NOTE,))
    assert copy.runs() == (_OLD, _REGISTER, _REVIEW_1)


def test_without_a_section_of_targets_on_disk_only_the_list_is_the_runs(tmp_path: Path) -> None:
    copy = _Copy(tmp_path)
    git(copy.root, "rm", "-q", "--cached", "--", _LIST)
    git(copy.root, "commit", "-q", "-m", "chore: No list")
    copy.write(_LIST, _EMPTY)
    copy.write(_GUIDE, _ABC)
    copy.write(_REGISTER, _RUNS_LINES[2])
    copy.write(_REVIEW, "verdict: PASS\n")
    copy.progress.write(_PASSED)
    assert copy.changes() == _NOTHING
    assert copy.runs() == (_LIST,)


def test_a_file_git_stores_as_head_holds_it_is_named_by_neither(tmp_path: Path) -> None:
    copy = _Copy(tmp_path, {".gitattributes": "*.md text\n"})
    copy.write(_OLD, "# Old\r\n")
    copy.progress.write(replace(_AT_OPEN, slug="old", path=_OLD))
    assert copy.changes() == _NOTHING
    assert copy.runs() == ()
    copy.write(_OLD, "# Half\r\n")
    assert copy.runs() == (_OLD,)


def test_a_file_looked_at_twice_is_the_users_when_one_look_says_so(tmp_path: Path) -> None:
    config = {
        "defaultBranch": "main",
        "stateDir": "state",
        "scriptsDir": "bin",
        "docs": {"root": "state"},
    }
    held = {
        "devscene.config.json": json.dumps(config),
        _LIST: _list(_entry(" ", "register", _REGISTER)),
    }
    copy = _Copy(tmp_path, held)
    copy.write(_REGISTER, "- mine\n")
    # As a document it is the cut writer's, as the register it is not the run's.
    copy.progress.write(replace(_AT_OPEN, slug="register", path=_REGISTER))
    assert copy.changes() == DocsPhaseChanges(records=(_REGISTER,))
    assert copy.runs() == ()


# --- what is named nowhere ----------------------------------------------------------------------


def test_a_file_the_phase_does_not_touch_is_named_nowhere(tmp_path: Path) -> None:
    entries = (
        _entry("x", "guide", _GUIDE)
        + _entry("-", "gone", "docs/gone.md")
        + _entry(" ", "a", "src/a.py")
    )
    mine = [
        _GUIDE,
        "docs/gone.md",
        "docs/other.md",
        "src/a.py",
        "state/docs_catalog/parity_gaps.md",
        f"{_REVIEWS}/other/note.md",
        "state/run_summaries/feat_x.md",
    ]
    copy = _Copy(tmp_path, {_LIST: _list(entries), "src/a.py": "a\n"})
    for rel in mine:
        copy.write(rel, "mine\n")
    assert copy.changed() == sorted(mine)
    assert copy.changes() == _NOTHING
    assert copy.runs() == ()


def test_a_round_looks_at_its_own_section_alone(tmp_path: Path) -> None:
    section = "\n## Survey — user_review round 1\n- surveyed: 0123abc\n- result: targets\n"
    earlier = _list(_entry("-", "guide", _GUIDE))
    copy = _Copy(tmp_path, {_LIST: earlier + section + _OLD_OPEN})
    note = f"{_REVIEWS}/guide/note.md"
    for rel in (_GUIDE, _OLD, note):
        copy.write(rel, "mine\n")
    assert copy.changes("user_review round 1") == DocsPhaseChanges(documents=(_OLD,))
    assert copy.changes("task") == DocsPhaseChanges(records=(note,))


@pytest.mark.parametrize("rel", [_LIST, _OLD, _INDEX, _REGISTER, _REVIEW])
def test_a_version_that_is_only_staged_is_not_seen(tmp_path: Path, rel: str) -> None:
    held = {_INDEX: "# Index\n", _REGISTER: "- kept\n", _REVIEW: "verdict: FAIL\n"}
    copy = _Copy(tmp_path, held)
    before = (copy.root / rel).read_bytes()
    copy.write(rel, "mine\n")
    git(copy.root, "add", "--", rel)
    (copy.root / rel).write_bytes(before)
    assert git(copy.root, "diff", "--cached", "--name-only") == f"{rel}\n"
    assert copy.changes() == _NOTHING


@pytest.mark.parametrize("rel", [_GUIDE, _REVIEW])
def test_a_new_file_staged_and_then_deleted_is_not_seen(tmp_path: Path, rel: str) -> None:
    copy = _Copy(tmp_path)
    copy.write(rel, "mine\n")
    git(copy.root, "add", "--", rel)
    (copy.root / rel).unlink()
    assert git(copy.root, "diff", "--cached", "--name-only") == f"{rel}\n"
    assert copy.changes() == _NOTHING


# --- what a headless run leaves -----------------------------------------------------------------


def _commits(
    copy: _Copy, main: Path, monkeypatch: pytest.MonkeyPatch, seen: Callable[[], None]
) -> DocsDocumentCommits:
    """The real commits, whose every commit call runs `seen` and is then refused."""

    async def refuse(*args: object, **named: object) -> None:
        seen()
        raise RuntimeError("the commit was refused twice")

    module = "devscene_flow_host.host.docs_document_commits"
    monkeypatch.setattr(f"{module}.commit_artifact_twice", refuse)
    main.mkdir()
    (main / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "bin"}', encoding="utf-8"
    )
    return DocsDocumentCommits(
        repo_root=copy.root,
        main_repo=main,
        state_dir="state",
        branch="feat_x",
        home=None,
        progress=copy.progress,
        narrate=lambda _line: None,
        observations=Observations(),
        latch=HeldPushLatch(),
    )


def test_a_save_and_a_close_whose_commits_were_refused_leave_nothing_of_the_users(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    copy = _Copy(tmp_path)
    copy.write(_GUIDE, _ABC)
    copy.write(_REVIEW, "verdict: FAIL\n")
    copy.progress.write(
        replace(_PASSED, step="failed", summary="two errors", missed=("gone",), reports=("x",))
    )
    seen: list[tuple[list[str], DocsPhaseChanges]] = []
    commits = _commits(
        copy, tmp_path / "main", monkeypatch, lambda: seen.append((copy.changed(), copy.changes()))
    )
    assert asyncio.run(commits.save()).outcome == "refused"
    # Seen after the list was written and before the commit.
    assert seen == [([_GUIDE, _LIST, _REGISTER, _REVIEW], _NOTHING)]
    assert copy.changes() == _NOTHING

    assert asyncio.run(commits.close()).outcome == "closed"
    assert len(seen) == 2
    assert copy.progress.read() is None
    assert copy.changed() == [_LIST, _REGISTER, _REVIEW]
    assert copy.changes() == _NOTHING
    assert copy.runs() == (_LIST, _REGISTER, _REVIEW)
