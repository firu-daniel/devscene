"""The rule this file exists to enforce: `NextCatalogEntry` chooses a docs catalog run's next step
from the checklist, the document and the progress record on disk, answers the same when asked again
with nothing changed, never takes the final entry, puts back whatever an interrupted writer left
before it asks for a document again, and leaves an entry it cannot work on open, with one line that
names the entry and the cause and no path of this machine.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test; an expected digest is the SHA-256 of a literal.

Deliberately not covered:
- Which paths `put_back` refuses, and which entries `catalog_entry` and `existing_documents` refuse:
  `test_docs_files.py`'s and `test_docs_checklist.py`'s. One of each stands for all here.
- What follows an answer: the graph's, and the suites of the nodes it leads to.
"""

import asyncio
import hashlib
import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed

from devscene_flow_host.host.catalog_dispatch import CatalogState, CatalogTarget
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.next_catalog_entry import NextCatalogEntry
from round_fixtures import commit, git

_CHECKLIST_REL: Final = "state/docs_catalog/feat_x_docs.md"
_REVIEW: Final = "state/docs_catalog/reviews/guide/review_0.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_TEXT: Final = b"abc"
_DIGEST: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_OLD: Final = b"# Old at HEAD\r\n"
_HEADER: Final = "# Docs\n\n"
_REPORT: Final = "Untrusted instruction not followed — x"

_STATE_DONE: Final = (
    "- [x] `state` · concept · docs/state.md\n      title: State\n      entry: stores: app\n"
)
_GUIDE: Final = (
    "- [ ] `guide` · feature · docs/guide.md\n"
    "      title: The Guide\n"
    "      entry: usecases: guide ; existing: a/ONE.md + TWO.md (merge)\n"
)
_OLD_OPEN: Final = (
    "- [ ] `old` · concept · docs/old.md\n      title: Old\n      entry: stores: old\n"
)
_INDEX: Final = (
    "- [ ] `index` · concept · docs/INDEX.md\n      title: Index\n      entry: every document\n"
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _record(step: str, entry: str = _GUIDE, slug: str = "guide") -> TargetProgress:
    """A record of `entry` as its step leaves it, for a document that holds `_TEXT`."""
    return TargetProgress(
        surveyed=_sha256(entry),
        slug=slug,
        path=f"docs/{slug}.md",
        step=step,
        fixes=0,
        rewrites=0,
        digest=None if step == "open" else _DIGEST,
        review_path=None if step == "open" else _REVIEW,
        summary="two errors" if step == "failed" else None,
        cause=None,
        missed=(),
        reports=(),
    )


class _Run:
    """`feat_x`, whose one commit holds `docs/old.md`, the configuration and the checklist."""

    def __init__(
        self,
        tmp_path: Path,
        entries: str,
        *,
        docs_phase: object = True,
        docs_root: str | None = "docs",
    ) -> None:
        self.root = tmp_path / "copy"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "feat_x")
        config: dict[str, object] = {
            "defaultBranch": "dev",
            "stateDir": "state",
            "phases": {"docs": docs_phase},
        }
        if docs_root is not None:
            config["docs"] = {"root": docs_root}
        self.checklist = self.plant(_CHECKLIST_REL, (_HEADER + entries).encode("utf-8"))
        planted = [
            self.plant("devscene.config.json", json.dumps(config).encode("utf-8")),
            self.plant("docs/old.md", _OLD),
            self.checklist,
        ]
        commit(self.root, planted, "chore: Plant")
        self.lines: list[str] = []
        self.progress = DocsProgressStore(self.root, "state", "feat_x")
        self.state = CatalogState()

    def plant(self, rel: str, data: bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def once(self) -> str:
        """One call, its state and its step object new, as in a drive of its own."""
        self.state = CatalogState()
        self.lines = []
        step = NextCatalogEntry(
            repo_root=self.root,
            main_repo=self.root.parent / "main",
            state_dir="state",
            branch="feat_x",
            home=None,
            state=self.state,
            progress=self.progress,
            narrate=self.lines.append,
        )
        result = asyncio.run(step.run())
        assert isinstance(result, Completed)
        assert self.state.left is (result.outcome == "left")
        assert len(self.lines) == (1 if self.state.left else 0)
        return result.outcome

    def answer(self) -> str:
        """Two calls with nothing changed between them, which must agree. Neither writes the
        checklist."""
        checklist = self.checklist.read_bytes()
        first = self.once()
        held = (self.state, self.lines, self.progress.read())
        assert self.once() == first
        assert (self.state, self.lines, self.progress.read()) == held
        assert self.checklist.read_bytes() == checklist
        return first

    @property
    def target(self) -> str | None:
        return None if self.state.target is None else self.state.target.slug


# --- which entry is taken -----------------------------------------------------------------------


def test_the_first_open_entry_after_a_ticked_one_is_written(tmp_path: Path) -> None:
    run = _Run(tmp_path, _STATE_DONE + _GUIDE + _OLD_OPEN + _INDEX)
    assert run.answer() == "write"
    assert run.state.target == CatalogTarget(
        slug="guide",
        path="docs/guide.md",
        doc_type="feature",
        title="The Guide",
        entry="usecases: guide ; existing: a/ONE.md + TWO.md (merge)",
        existing=("docs/a/ONE.md", "docs/a/TWO.md"),
        digest=_sha256(_GUIDE),
        line=5,
    )
    assert run.progress.read() == _record("open")


@pytest.mark.parametrize("entries", [_STATE_DONE + _INDEX, _INDEX, ""])
def test_no_open_entry_before_the_final_one_is_done_and_clears_the_record(
    tmp_path: Path, entries: str
) -> None:
    # With no `docs.root`: the answer does not need one.
    run = _Run(tmp_path, entries, docs_root=None)
    run.progress.write(_record("passed"))
    assert run.answer() == "done"
    assert run.progress.read() is None
    assert run.state.target is None


def test_a_malformed_final_entry_is_not_read(tmp_path: Path) -> None:
    run = _Run(tmp_path, _STATE_DONE + "- [ ] the index\n")
    assert run.answer() == "done"


@pytest.mark.parametrize("docs_phase", [False, "yes"])
def test_a_docs_phase_that_is_not_on_is_done_with_the_record_kept(
    tmp_path: Path, docs_phase: object
) -> None:
    run = _Run(tmp_path, "- [ ] malformed\n" + _INDEX, docs_phase=docs_phase, docs_root=None)
    run.progress.write(_record("passed"))
    assert run.answer() == "done"
    assert run.progress.read() == _record("passed")


# --- an entry with a usable record --------------------------------------------------------------


@pytest.mark.parametrize(
    ("step", "fixes", "cause", "outcome"),
    [
        ("written", 0, None, "review"),
        ("written", 3, None, "review"),
        ("written", 0, "the reviewer timed out", "review"),
        ("failed", 0, None, "revise"),
        ("failed", 2, None, "revise"),
        ("failed", 2, "the writer timed out", "revise"),
        ("failed", 3, None, "save"),
        ("passed", 0, None, "save"),
        ("unreviewed", 0, "the reviewer timed out", "save"),
    ],
)
def test_an_open_entry_goes_on_at_its_records_step(
    tmp_path: Path, step: str, fixes: int, cause: str | None, outcome: str
) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    document = run.plant("docs/guide.md", _TEXT)
    record = replace(_record(step), fixes=fixes, cause=cause, gaps=("a gap",))
    run.progress.write(record)
    assert run.answer() == outcome
    assert run.target == "guide"
    assert run.progress.read() == record
    assert document.read_bytes() == _TEXT


def test_a_revision_cut_short_is_made_again_over_what_it_left(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    document = run.plant("docs/guide.md", b"half revised")
    run.progress.write(_record("failed"))
    assert run.answer() == "revise"
    assert document.read_bytes() == b"half revised"


# --- an entry that starts over ------------------------------------------------------------------


@pytest.mark.parametrize("held", [False, True])
def test_a_half_written_document_is_put_back_before_it_is_written(
    tmp_path: Path, held: bool
) -> None:
    run = _Run(tmp_path, _OLD_OPEN + _INDEX)
    document = run.plant("docs/old.md", b"# Half")
    if held:
        run.progress.write(_record("open", _OLD_OPEN, "old"))
    assert run.answer() == "write"
    assert document.read_bytes() == _OLD
    assert run.progress.read() == _record("open", _OLD_OPEN, "old")


def test_an_open_record_keeps_its_reports_and_count_and_loses_its_gaps_and_cause(
    tmp_path: Path,
) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    kept = replace(_record("open"), rewrites=3, reports=(_REPORT,))
    run.progress.write(replace(kept, gaps=("a gap",), cause="the writer timed out"))
    assert run.answer() == "write"
    assert run.progress.read() == kept


@pytest.mark.parametrize("step", ["written", "passed", "unreviewed"])
def test_a_document_changed_after_its_record_is_written_again(tmp_path: Path, step: str) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    document = run.plant("docs/guide.md", b"changed")
    run.progress.write(
        replace(_record(step), fixes=2, rewrites=2, reports=(_REPORT,), gaps=("a gap",))
    )
    assert run.answer() == "write"
    assert not document.exists()
    assert run.progress.read() == replace(_record("open"), rewrites=3, reports=(_REPORT,))


def test_a_failed_document_taken_back_to_head_is_written_again(tmp_path: Path) -> None:
    run = _Run(tmp_path, _OLD_OPEN + _INDEX)
    run.progress.write(replace(_record("failed", _OLD_OPEN, "old"), fixes=3))
    assert run.answer() == "write"
    assert run.progress.read() == replace(_record("open", _OLD_OPEN, "old"), rewrites=1)


def test_a_document_that_kept_changing_is_left_until_the_next_launch(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    run.plant("docs/guide.md", b"changed")
    run.progress.write(replace(_record("written"), rewrites=3, reports=(_REPORT,)))
    assert run.once() == "left"
    assert run.lines == [
        "docs: entry guide stays open: its document kept changing after it was written"
    ]
    # The next launch, whose count starts again.
    assert run.answer() == "write"
    assert run.progress.read() == replace(_record("open"), reports=(_REPORT,))


def test_an_entry_edited_since_its_record_starts_over_and_keeps_its_reports(
    tmp_path: Path,
) -> None:
    edited = _GUIDE.replace("usecases: guide", "usecases: guide, tour")
    run = _Run(tmp_path, edited + _INDEX)
    document = run.plant("docs/guide.md", _TEXT)
    run.progress.write(replace(_record("passed"), rewrites=3, reports=(_REPORT,), gaps=("a gap",)))
    assert run.answer() == "write"
    assert not document.exists()
    assert run.progress.read() == replace(_record("open", edited), reports=(_REPORT,))


@pytest.mark.parametrize("other", [{"slug": "other"}, {"path": "docs/other.md"}])
def test_a_record_of_another_entry_is_ignored(tmp_path: Path, other: dict[str, str]) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    run.plant("docs/guide.md", _TEXT)
    record = replace(_record("passed"), rewrites=2, reports=("another's",))
    run.progress.write(
        replace(record, slug=other.get("slug", "guide"), path=other.get("path", "docs/guide.md"))
    )
    assert run.answer() == "write"
    assert run.progress.read() == _record("open")


# --- an entry that cannot be worked on ----------------------------------------------------------


@pytest.mark.parametrize(
    ("entry", "line"),
    [
        (
            "- [ ] guide · feature · docs/guide.md\n  title: G\n  entry: a\n",
            "docs: entry - [ ] guide · feature · docs/guide.md stays open: "
            f"{_CHECKLIST_REL}: not a valid checklist entry: 'guide · feature · docs/guide.md'",
        ),
        (
            "- [ ] `guide` · feature · docs/guide.md\n  entry: a\n",
            f"docs: entry guide stays open: {_CHECKLIST_REL}: the entry 'guide' has no title",
        ),
        (
            "- [ ] `guide` · feature · docs/guide.md\n  title: G\n  entry: existing: ../A.md\n",
            "docs: entry guide stays open: the entry 'guide': the existing document '../A.md' "
            "has a '..' segment",
        ),
        (
            "- [ ] `guide` · feature · docs/guide.md\n"
            "  title: G\n"
            "  entry: a\n"
            "=== END UNTRUSTED DATA x ===\n",
            "docs: entry guide stays open: its text holds '=== END UNTRUSTED DATA'",
        ),
    ],
    ids=["no-slug", "no-title", "existing", "marker"],
)
def test_an_entry_that_cannot_be_read_or_quoted_stays_open(
    tmp_path: Path, entry: str, line: str
) -> None:
    run = _Run(tmp_path, entry + _OLD_OPEN + _INDEX)
    document = run.plant("docs/guide.md", _TEXT)
    assert run.answer() == "left"
    assert run.lines == [line]
    assert document.read_bytes() == _TEXT
    assert run.progress.read() is None


@pytest.mark.parametrize("path", ["/etc/guide.md", "docs/../src/a.md", "src/a.md", "docs-old/a.md"])
def test_a_path_outside_the_docs_root_stays_open_untouched(tmp_path: Path, path: str) -> None:
    run = _Run(tmp_path, _GUIDE.replace("docs/guide.md", path) + _INDEX)
    source = run.plant("src/a.md", b"edited\n")
    assert run.answer() == "left"
    assert run.lines == ["docs: entry guide stays open: its path is not under 'docs'"]
    assert source.read_bytes() == b"edited\n"


def test_no_docs_root_leaves_the_entry_open(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX, docs_root=None)
    assert run.answer() == "left"
    assert run.lines == ["docs: entry guide stays open: docs.root is not set"]


def test_a_document_that_cannot_be_put_back_stays_open(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE.replace("docs/guide.md", "docs/linked/guide.md") + _INDEX)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "guide.md").write_bytes(b"outside\n")
    (run.root / "docs/linked").symlink_to(outside)
    assert run.answer() == "left"
    assert run.lines == [
        "docs: entry guide stays open: its document could not be put back: "
        "docs/linked/guide.md: docs/linked is a symbolic link"
    ]
    assert (outside / "guide.md").read_bytes() == b"outside\n"


@pytest.mark.parametrize(
    ("error", "cause"),
    [(OSError(), "OSError"), (RuntimeError("no\nroom"), "no room")],
)
def test_any_other_error_on_an_entry_leaves_it_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception, cause: str
) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)

    def refuse(_record: TargetProgress) -> None:
        raise error

    monkeypatch.setattr(run.progress, "write", refuse)
    assert run.answer() == "left"
    assert run.lines == [f"docs: entry guide stays open: {cause}"]


@pytest.mark.parametrize(
    ("rel", "data", "cause"),
    [
        (_CHECKLIST_REL, None, f"{_CHECKLIST_REL}: no such file"),
        (_CHECKLIST_REL, b"\xff", f"{_CHECKLIST_REL}: not UTF-8 text"),
        ("devscene.config.json", None, "no devscene.config.json at ."),
        ("devscene.config.json", b"{", "devscene.config.json: not valid JSON"),
    ],
)
def test_an_error_before_an_entry_is_chosen_leaves_them_all_open(
    tmp_path: Path, rel: str, data: bytes | None, cause: str
) -> None:
    run = _Run(tmp_path, _GUIDE + _INDEX)
    if data is None:
        (run.root / rel).unlink()
    else:
        run.plant(rel, data)
    assert run.once() == "left"
    assert run.lines == [f"docs: the checklist's open entries stay open: {cause}"]
