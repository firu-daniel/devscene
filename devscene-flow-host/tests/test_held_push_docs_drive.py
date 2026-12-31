"""The rule this file exists to enforce: a docs catalog run of `devscene-run-driver` whose unpushed
commits change a workflow file parks with one question naming the files and nothing pushed or
refused, and once those commits are on the remote it goes on from the committed checklist, no
document written, reviewed or committed twice.
- It parks at the commit of a document, with no later entry started, at the `INDEX`'s, at the run
  summary section's, and with every box ticked and the section committed.
- An answer given before the push asks again, runs no agent and pushes nothing. STOP asks nothing.
  In a GitHub job the push is refused and recorded, and the drive is a fault.
- Only a commit made while a workflow change is unpushed is told to hold its push.

Each case runs over the run `docs_catalog_drive_run.py` plants under `tmp_path`, with its fake
`run-summary.sh`, real commits and `held_push_remote.py`'s bare remote. Every expected value is a
literal written from the task plan's rules, never taken from the code under test.

Deliberately not covered:
- The real `push-branch.sh` and `commit-on-branch.sh`, and the watcher: the `cli` suite's. Here an
  answered question stays where it was written.
- The kill switch and PAUSE: `tests/test_held_push_drive.py`.
- A push that becomes held during the end-of-run step: `tests/test_run_driver_held_push.py`.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

from docs_catalog_drive_run import (
    CHECKLIST,
    DOCS_REVIEWER,
    DOCS_WRITER,
    SUMMARY,
    DocsCatalogRun,
    Drive,
    reviews,
)
from docs_drive_run import writes
from held_push_remote import WORKFLOW_SUBJECT, HeldPushRemote
from round_fixtures import git

_FILES: Final = (".github/workflows/ci.yml", ".github/workflows/release.yml")
_PARKS: Final = (3, "stopped: park\n", "")

_DOCUMENT: Final = "docs-catalog-document"
_SECTION: Final = "run-summary"
_SEARCH_SUBJECT: Final = "docs: Search"
_SYNC_SUBJECT: Final = "docs: Sync"
_INDEX_SUBJECT: Final = "docs: Acme Docs Index"
_SECTION_SUBJECT: Final = "chore: Add run summary for feat_x"

_DOCUMENTS: Final = {
    "search": ("docs/features/search.md", "# Search\n\nFinds a note.\n"),
    "sync": ("docs/concepts/sync.md", "# Sync\n\nKeeps two devices alike.\n"),
    "index": ("docs/INDEX.md", "# Acme Docs Index\n\n- [Search](features/search.md)\n"),
}
_SUBJECTS: Final = {"search": _SEARCH_SUBJECT, "sync": _SYNC_SUBJECT, "index": _INDEX_SUBJECT}
_ENTRIES: Final = {
    "search": (
        "`search` · feature · docs/features/search.md\n"
        "      title: Search\n"
        "      entry: usecases: search\n"
    ),
    "sync": (
        "`sync` · concept · docs/concepts/sync.md\n      title: Sync\n      entry: usecases: sync\n"
    ),
    "index": (
        "`index` · concept · docs/INDEX.md\n"
        "      title: Docs Index\n"
        "      entry: every document above\n"
    ),
}
_SUMMARY_WITH_SECTION: Final = (
    "# Run summary — feat_x\n\n## Docs catalog run\n\n**Outcome:** every document written\n"
)


def _checklist(*open_slugs: str) -> str:
    return "".join(
        f"- [{' ' if slug in open_slugs else 'x'}] {text}" for slug, text in _ENTRIES.items()
    )


@dataclass(frozen=True)
class _HeldDocs:
    run: DocsCatalogRun
    remote: HeldPushRemote
    base: str

    def drive(self, *slugs: str) -> Drive:
        """`slugs` is each entry the drive may write, in order: another session fails the case."""
        return self.run.drive(
            docs_writer=[writes(*_DOCUMENTS[slug]) for slug in slugs],
            docs_reviewer=[reviews(slug) for slug in slugs],
        )

    def subjects(self) -> list[str]:
        """The subjects of the commits made since the run was planted, oldest first."""
        listed = git(self.run.copy, "log", "--reverse", "--format=%s", f"{self.base}..HEAD")
        return listed.splitlines()

    def head(self) -> str:
        return git(self.run.copy, "rev-parse", "HEAD").strip()

    def before_the_workflow_commit(self) -> str:
        return git(self.run.copy, "rev-parse", f"HEAD^{{/^{WORKFLOW_SUBJECT}}}^").strip()

    def assert_asks_for_the_push(self, n: int) -> None:
        question = self.run.read(f"state/clarifications/feat_x/question_{n}.md")
        assert "\nRaised by: held-push (script-driven planning)\n" in question
        assert "\n" + "\n".join(_FILES) + "\n" in question


def _held_docs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *open_slugs: str, section: bool = False
) -> _HeldDocs:
    """`section` is whether the branch already holds the run's section of the run summary."""
    documents = {path: text for slug, (path, text) in _DOCUMENTS.items() if slug not in open_slugs}
    if section:
        documents[SUMMARY] = _SUMMARY_WITH_SECTION
    run = DocsCatalogRun(
        tmp_path,
        monkeypatch,
        checklist=_checklist(*open_slugs),
        documents=documents,
        summary_script=True,
    )
    remote = HeldPushRemote(tmp_path, run.copy, run.main_repo / "bin", branch="feat_x")
    return _HeldDocs(run, remote, remote.remote_tip())


def _sessions(drive: Drive) -> list[tuple[str, str]]:
    """The agent and the entry of each docs session, in order."""
    return [
        (session.agent, slug)
        for session in drive.documents
        for slug, (path, _) in _DOCUMENTS.items()
        if f"/{path}\n" in session.prompt
    ]


def _written_and_reviewed(*slugs: str) -> list[tuple[str, str]]:
    return [(agent, slug) for slug in slugs for agent in (DOCS_WRITER, DOCS_REVIEWER)]


# --- a run with no workflow commit --------------------------------------------------------------


def test_with_no_workflow_commit_the_run_finishes_and_no_commit_holds_its_push(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_docs(tmp_path, monkeypatch, "search", "sync", "index")

    drive = held.drive("search", "sync", "index")

    assert drive.answer == (0, "consumed:\nnext: done\n", "")
    assert held.subjects() == [_SEARCH_SUBJECT, _SYNC_SUBJECT, _INDEX_SUBJECT, _SECTION_SUBJECT]
    assert _sessions(drive) == _written_and_reviewed("search", "sync", "index")
    assert held.remote.remote_tip() == held.head()
    assert held.remote.holding_commits() == []
    assert held.remote.refusals() == []
    assert held.run.questions() == []


# --- each park and its resume -------------------------------------------------------------------


@dataclass(frozen=True)
class _Park:
    """Where a drive meets the held push: at the commit of `at`, or at its start with none. The
    workflow commit is there before the drive, or follows the first commit of `left_by`. `written`
    is the entries of `open_slugs` the parked drive writes: the next one writes the others.
    `parked` is what the parked drive commits, `resumed` what the next one does."""

    at: str | None
    open_slugs: tuple[str, ...]
    written: tuple[str, ...]
    parked: list[str]
    resumed: list[str]
    left_by: str | None = None
    section: bool = False


@pytest.mark.parametrize(
    "park",
    [
        pytest.param(
            _Park(
                _DOCUMENT,
                ("search", "sync"),
                ("search",),
                [WORKFLOW_SUBJECT, _SEARCH_SUBJECT],
                [_SYNC_SUBJECT, _SECTION_SUBJECT],
            ),
            id="first-of-two-entries",
        ),
        pytest.param(
            _Park(
                _DOCUMENT,
                ("index",),
                ("index",),
                [WORKFLOW_SUBJECT, _INDEX_SUBJECT],
                [_SECTION_SUBJECT],
            ),
            id="index",
        ),
        pytest.param(
            _Park(
                _SECTION,
                ("index",),
                ("index",),
                [_INDEX_SUBJECT, WORKFLOW_SUBJECT, _SECTION_SUBJECT],
                [],
                left_by=_DOCUMENT,
            ),
            id="run-summary-section",
        ),
        pytest.param(
            _Park(None, (), (), [WORKFLOW_SUBJECT], [], section=True), id="everything-committed"
        ),
    ],
)
def test_a_held_push_parks_and_the_run_finishes_after_a_push_by_hand(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, park: _Park
) -> None:
    held = _held_docs(tmp_path, monkeypatch, *park.open_slugs, section=park.section)
    if park.left_by is None:
        held.remote.commit_workflow(_FILES)
    else:
        held.remote.commit_workflow_after(park.left_by, _FILES)
    if park.at is not None:
        held.remote.checks_fail_until(park.at)
    unwritten = tuple(slug for slug in park.open_slugs if slug not in park.written)

    # Every open entry is scripted, so an entry started too early shows in the sessions.
    parked = held.drive(*park.open_slugs)

    assert parked.answer == _PARKS
    assert held.subjects() == park.parked
    assert _sessions(parked) == _written_and_reviewed(*park.written)
    assert held.run.committed(CHECKLIST) == _checklist(*unwritten)
    assert not any(held.run.exists(_DOCUMENTS[slug][0]) for slug in unwritten)
    assert held.run.questions() == ["question_1.md"]
    held.assert_asks_for_the_push(1)
    assert held.remote.refusals() == []
    assert held.remote.remote_tip() == held.before_the_workflow_commit()
    assert held.remote.holding_commits() == ([] if park.at is None else [park.at])

    held.remote.push_by_hand()
    held.run.answer(1, "Pushed.\n")
    resumed = held.drive(*unwritten)

    assert resumed.answer == (0, "consumed: 1\nnext: done\n", "")
    assert held.subjects() == [*park.parked, *park.resumed]
    assert _sessions(resumed) == _written_and_reviewed(*unwritten)
    assert held.run.committed(CHECKLIST) == _checklist()
    assert held.run.committed(SUMMARY) == _SUMMARY_WITH_SECTION
    assert held.run.questions() == ["question_1.md"]
    assert held.remote.remote_tip() == held.head()
    assert held.remote.refusals() == []


# --- an answer given before the push ------------------------------------------------------------


def test_an_answer_with_no_push_asks_again_and_runs_and_pushes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_docs(tmp_path, monkeypatch, "sync")
    held.remote.commit_workflow(_FILES)
    assert held.drive().answer == _PARKS
    held.run.answer(1, "Go on.\n")

    again = held.drive()

    assert again.answer == (3, "stopped: park\nconsumed: 1\n", "")
    assert held.run.questions() == ["question_1.md", "question_2.md"]
    held.assert_asks_for_the_push(2)
    assert (again.prompts, again.documents, again.commits) == ((), (), ())
    assert held.remote.remote_tip() == held.base
    assert held.remote.refusals() == []


# --- STOP, and a GitHub job ---------------------------------------------------------------------


def test_stop_with_a_held_push_stops_the_drive_and_asks_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_docs(tmp_path, monkeypatch, "sync")
    held.remote.commit_workflow(_FILES)
    held.run.write("state/STOP", "")

    drive = held.drive()

    assert drive.answer == (3, "stopped: stop\n", "")
    assert held.run.questions() == []
    assert (drive.prompts, drive.documents, drive.commits) == ((), (), ())
    assert held.remote.remote_tip() == held.base
    assert held.remote.refusals() == []


def test_in_a_github_job_the_push_is_refused_and_recorded_and_the_drive_is_a_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = _held_docs(tmp_path, monkeypatch, "sync")
    held.remote.commit_workflow(_FILES)
    monkeypatch.setenv("HARNESS_JOB_MODE", "1")

    drive = held.drive()

    status, stdout, stderr = drive.answer
    assert (status, stdout) == (2, "")
    assert stderr.startswith("run-driver: publish: refused: ")
    assert held.run.questions() == []
    assert (drive.prompts, drive.documents, drive.commits) == ((), (), ())
    assert held.remote.holding_commits() == []
    refusals = held.remote.refusals()
    assert refusals
    assert all(line.endswith(f"changed: {', '.join(_FILES)}") for line in refusals)
    assert held.remote.remote_tip() == held.base
