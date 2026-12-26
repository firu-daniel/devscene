"""The rule this file exists to enforce: `NextDocsTarget` chooses the docs phase's next step from
the list, `HEAD`, the documents and the progress record on disk, answers the same when asked again
with nothing changed, puts back whatever an interrupted writer left before it asks for a document
again, closes a target whose document keeps changing, gives each target the changes it is to be
written from, and ends the phase, never the run, on an error. A docs phase found off is answered as
off, after a commit cut short and before any document is asked for, with the target kept open. Told
a user-review round, it reads and changes that round's section alone.

Every repository is planted under `tmp_path` through `round_fixtures`, with the machine's `git`
configuration shut out. Every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test. A commit id is read back from the planted repository.

Deliberately not covered:
- Which paths `put_back` refuses: `test_docs_files.py`'s. One stands for all here.
- What follows an answer: the graph's, and the suites of the nodes it leads to.
"""

import asyncio
import json
import os
from dataclasses import replace
from pathlib import Path
from typing import Final

import pytest
from graphscene import Completed

from devscene_flow_host.host.docs_documents_dispatch import DocsDocumentsState
from devscene_flow_host.host.docs_next_target import NextDocsTarget
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.records.survey_range import SurveyRange
from round_fixtures import commit, git

_LIST_REL: Final = "state/docs_catalog/feat_x_doc_targets.md"
_REVIEW: Final = "state/docs_catalog/reviews/guide/review_0.md"
# The SHA-256 test vector FIPS 180-2 publishes for `abc`.
_TEXT: Final = b"abc"
_DIGEST: Final = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_OLD: Final = b"# Old at HEAD\r\n"
_INDEX: Final = b"# Index at HEAD\n"
_EXCLUDED: Final = "-- ':(top,exclude)state/*feat_x*' ':(top,exclude)state/docs_catalog/reviews/*'"


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


def _entry(
    mark: str, slug: str, path: str, reason: str = "a new flag", cause: str = "refused"
) -> str:
    skipped = f"  - cause: {cause}\n" if mark == "-" else ""
    return f"- [{mark}] `{slug}` · update · {path}\n  - reason: {reason}\n  - hints:\n{skipped}"


_GUIDE: Final = _entry(" ", "guide", "docs/guide.md")
_GUIDE_DONE: Final = _entry("x", "guide", "docs/guide.md")
_OLD_OPEN: Final = _entry(" ", "old", "docs/old.md")
_INDEX_STEP: Final = _entry(" ", "index", "docs/INDEX.md", "documents written in this section")
_OLD_DONE: Final = _entry("x", "old", "docs/old.md")
_GUIDE_MOVED: Final = _entry("-", "guide", "docs/guide.md", cause="moved to task")
_API_MISSED: Final = _entry(" ", "api", "docs/api.md", "reported as missed by the review of guide")


class _Run:
    """`feat_x`, cut from a `dev` that holds `docs/old.md` and, with `index`, `docs/INDEX.md`. Its
    first commit is the surveyed one, its second holds the list with `entries`. Each of `earlier` is
    the entries of a section before the run's own, with a surveyed commit of its own before those
    two: the first section's changes `src/early_1.py`, the second's `src/early_2.py`.
    The run's own section is the task's, after rounds'; with `survey` it is that round's, and the
    first of `earlier` is the task's."""

    def __init__(
        self,
        tmp_path: Path,
        entries: str,
        *,
        index: bool = False,
        earlier: tuple[str, ...] = (),
        survey: str | None = None,
    ) -> None:
        self.survey = survey
        # Empty, the step is told no run and takes its default.
        self.told: dict[str, str] = {} if survey is None else {"run": survey}
        self.root = tmp_path / "copy"
        self.root.mkdir()
        git(self.root, "init", "-q", "-b", "dev")
        planted = [self.configure(docs=True), self.plant("docs/old.md", _OLD)]
        if index:
            planted.append(self.plant("docs/INDEX.md", _INDEX))
        commit(self.root, planted, "chore: Plant")
        git(self.root, "checkout", "-q", "-b", "feat_x")
        self.earlier = earlier
        self.earlier_surveyed: list[str] = []
        for number in range(1, len(earlier) + 1):
            commit(self.root, [self.plant(f"src/early_{number}.py", b"a\n")], "feat: Earlier")
            self.earlier_surveyed.append(git(self.root, "rev-parse", "HEAD").strip())
        commit(self.root, [self.plant("src/a.py", b"a\n")], "feat: Change")
        self.surveyed = git(self.root, "rev-parse", "HEAD").strip()
        self.list = self.write_list(entries)
        commit(self.root, [self.list], "chore: List")
        self.lines: list[str] = []
        self.observations = _Observations()
        self.progress = DocsProgressStore(self.root, "state", "feat_x")
        self.state = DocsDocumentsState()

    def plant(self, rel: str, data: bytes) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def configure(self, *, docs: object, section: bool = True) -> Path:
        """`docs` is `phases.docs`; `section` keeps the `docs` section."""
        config: dict[str, object] = {
            "defaultBranch": "dev",
            "stateDir": "state",
            "phases": {"docs": docs},
        }
        if section:
            config["docs"] = {"root": "docs"}
        return self.plant("devscene.config.json", json.dumps(config).encode())

    def list_text(self, entries: str) -> str:
        names = [f"user_review round {number}" for number in range(1, len(self.earlier) + 1)]
        if self.survey is not None:
            names = ["task", *names][: len(self.earlier)]
        before = "".join(
            f"## Survey — {name}\n- surveyed: {surveyed}\n- result: targets\n{held}\n"
            for name, surveyed, held in zip(names, self.earlier_surveyed, self.earlier, strict=True)
        )
        return (
            f"# Documentation targets — feat_x\n\n{before}## Survey — {self.survey or 'task'}\n"
            f"- surveyed: {self.surveyed}\n- result: targets\n{entries}"
        )

    def write_list(self, entries: str) -> Path:
        return self.plant(_LIST_REL, self.list_text(entries).encode("utf-8"))

    def record(self, step: str, slug: str = "guide", path: str = "docs/guide.md") -> TargetProgress:
        """A record of `slug` as its step leaves it, for a document that holds `_TEXT`."""
        reviewed = step in ("written", "failed")
        return TargetProgress(
            surveyed=self.surveyed,
            slug=slug,
            path=path,
            step=step,
            fixes=0,
            rewrites=0,
            digest=None if step in ("open", "refused") else _DIGEST,
            review_path=_REVIEW if reviewed else None,
            summary="two errors" if step == "failed" else None,
            cause=None,
            missed=(),
            reports=(),
        )

    def once(self) -> str:
        """One call, its state and its step objects new, as in a drive of its own."""
        self.state = DocsDocumentsState()
        step = NextDocsTarget(
            repo_root=self.root,
            state_dir="state",
            branch="feat_x",
            state=self.state,
            progress=self.progress,
            narrate=self.lines.append,
            observations=self.observations,
            **self.told,
        )
        result = asyncio.run(step.run())
        assert isinstance(result, Completed)
        return result.outcome

    def answer(self) -> str:
        """Two calls with nothing changed between them, which must agree."""
        first = self.once()
        held = (self.state, self.progress.read(), self.list.read_bytes())
        assert self.once() == first
        assert (self.state, self.progress.read(), self.list.read_bytes()) == held
        return first

    def whole_branch(self, *names: str) -> SurveyRange:
        """The whole branch up to the surveyed commit, which changed `names`."""
        commits = f"dev...{self.surveyed}"
        return SurveyRange(
            surveyed=self.surveyed,
            names=names,
            names_command=f"git diff --name-only --no-renames {commits} {_EXCLUDED}",
            diff_command=f"git diff {commits} {_EXCLUDED}",
        )

    def later_commits(self, since: str) -> SurveyRange:
        """The commits after `since` up to the surveyed one, which changed `src/a.py`."""
        commits = f"{since}..{self.surveyed} --not dev"
        return SurveyRange(
            surveyed=self.surveyed,
            names=("src/a.py",),
            names_command=f"git log -c --name-only --no-renames --format= {commits} {_EXCLUDED}",
            diff_command=f"git log -c -p --format=%h {commits} {_EXCLUDED}",
        )

    def quiet(self) -> bool:
        return self.lines == [] and self.observations.added == []

    @property
    def target(self) -> str | None:
        return None if self.state.target is None else self.state.target.slug


# --- an entry ticked on disk and not at HEAD ----------------------------------------------------


@pytest.mark.parametrize("step", ["written", "failed", "passed"])
def test_a_save_cut_short_is_saved_again_with_its_record_kept(tmp_path: Path, step: str) -> None:
    run = _Run(tmp_path, _OLD_OPEN + _GUIDE)
    run.plant("docs/guide.md", _TEXT)
    run.write_list(_OLD_OPEN + _GUIDE_DONE)
    record = replace(run.record(step), fixes=2)
    run.progress.write(record)
    assert run.answer() == "save"
    assert run.target == "guide"
    assert run.progress.read() == record
    assert run.quiet()


def test_a_refused_save_is_closed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.plant("docs/guide.md", _TEXT)
    run.write_list(_GUIDE_DONE)
    record = replace(run.record("refused"), cause="commit refused — no")
    run.progress.write(record)
    assert run.answer() == "close"
    assert run.progress.read() == record


@pytest.mark.parametrize("held", [None, "open"])
def test_a_terminal_sessions_uncommitted_tick_is_saved_as_passed(
    tmp_path: Path, held: str | None
) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.plant("docs/guide.md", _TEXT)
    run.write_list(_GUIDE_DONE)
    if held is not None:
        run.progress.write(run.record(held))
    assert run.answer() == "save"
    assert run.progress.read() == run.record("passed")


def test_an_uncommitted_tick_with_no_document_is_closed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.write_list(_GUIDE_DONE)
    # The passed record's document is gone as well, so the record does not count.
    run.progress.write(run.record("passed"))
    assert run.answer() == "close"
    assert run.progress.read() == replace(
        run.record("refused"),
        cause="the list marks it written, but its document is not on disk",
    )


# --- an open entry with a usable record ---------------------------------------------------------


@pytest.mark.parametrize(
    ("step", "fixes", "outcome"),
    [
        ("written", 0, "review"),
        ("written", 3, "review"),
        ("failed", 0, "revise"),
        ("failed", 2, "revise"),
        ("failed", 3, "save"),
        ("passed", 0, "save"),
        ("refused", 0, "close"),
    ],
)
def test_an_open_entry_goes_on_at_its_records_step(
    tmp_path: Path, step: str, fixes: int, outcome: str
) -> None:
    run = _Run(tmp_path, _GUIDE + _OLD_OPEN)
    document = run.plant("docs/guide.md", _TEXT)
    record = replace(run.record(step), fixes=fixes)
    run.progress.write(record)
    assert run.answer() == outcome
    assert run.target == "guide"
    assert run.progress.read() == record
    assert document.read_bytes() == _TEXT
    assert run.quiet()


def test_a_revision_cut_short_is_made_again_over_what_it_left(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    document = run.plant("docs/guide.md", b"half revised")
    run.progress.write(run.record("failed"))
    assert run.answer() == "revise"
    assert document.read_bytes() == b"half revised"


# --- an open entry with nothing complete on disk ------------------------------------------------


def test_a_new_document_is_written_over_the_surveys_range(tmp_path: Path) -> None:
    run = _Run(tmp_path, _entry("x", "old", "docs/old.md") + _GUIDE)
    assert run.answer() == "write"
    assert run.target == "guide"
    assert run.progress.read() == run.record("open")
    assert [target.slug for target in run.state.written] == ["old"]
    assert run.state.range is not None
    # The list's own commit is past the surveyed one.
    assert run.state.range.surveyed == run.surveyed
    assert run.state.range.names == ("src/a.py",)
    assert run.quiet()


@pytest.mark.parametrize("held", [None, "open"])
def test_a_half_written_update_is_put_back_before_it_is_written(
    tmp_path: Path, held: str | None
) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    document = run.plant("docs/old.md", b"# Half")
    if held is not None:
        run.progress.write(run.record(held, "old", "docs/old.md"))
    assert run.answer() == "write"
    assert document.read_bytes() == _OLD
    assert run.progress.read() == run.record("open", "old", "docs/old.md")


@pytest.mark.parametrize("fixes", [0, 3])
def test_a_failed_update_a_reset_took_back_is_written_again(tmp_path: Path, fixes: int) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    run.progress.write(
        replace(
            run.record("failed", "old", "docs/old.md"),
            fixes=fixes,
            missed=("api",),
            reports=("Untrusted — x",),
        )
    )
    assert run.answer() == "write"
    assert (run.root / "docs/old.md").read_bytes() == _OLD
    assert run.progress.read() == replace(
        run.record("open", "old", "docs/old.md"),
        rewrites=1,
        missed=("api",),
        reports=("Untrusted — x",),
    )


@pytest.mark.parametrize("step", ["written", "passed"])
def test_a_document_changed_after_its_record_is_written_again(tmp_path: Path, step: str) -> None:
    run = _Run(tmp_path, _GUIDE)
    document = run.plant("docs/guide.md", b"changed")
    run.progress.write(
        replace(run.record(step), fixes=2, missed=("api",), reports=("Untrusted — x",))
    )
    assert run.answer() == "write"
    assert not document.exists()
    assert run.progress.read() == replace(
        run.record("open"), rewrites=1, missed=("api",), reports=("Untrusted — x",)
    )


@pytest.mark.parametrize("step", ["written", "passed"])
def test_a_document_changed_after_its_third_rewrite_is_closed(tmp_path: Path, step: str) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.plant("docs/guide.md", b"changed")
    run.progress.write(replace(run.record(step), rewrites=3, reports=("Untrusted — x",)))
    assert run.answer() == "close"
    assert run.target == "guide"
    assert run.progress.read() == replace(
        run.record("refused"),
        rewrites=3,
        cause="its document kept changing after it was written",
        reports=("Untrusted — x",),
    )


@pytest.mark.parametrize("rewrites", [2, 3])
def test_a_rewrite_cut_short_keeps_its_count(tmp_path: Path, rewrites: int) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.plant("docs/guide.md", b"# Half")
    record = replace(run.record("open"), rewrites=rewrites)
    run.progress.write(record)
    assert run.answer() == "write"
    assert run.progress.read() == record


@pytest.mark.parametrize("step", ["written", "failed", "passed"])
def test_a_document_that_is_gone_is_written_again(tmp_path: Path, step: str) -> None:
    run = _Run(tmp_path, _GUIDE)
    # With no digest either, an absent document must still not look like the recorded one.
    run.progress.write(replace(run.record(step), digest=None))
    assert run.answer() == "write"
    assert run.progress.read() == replace(run.record("open"), rewrites=1)


@pytest.mark.parametrize(
    "other", [{"surveyed": "0123"}, {"slug": "other"}, {"path": "docs/other.md"}]
)
def test_a_record_of_another_target_or_survey_is_ignored(
    tmp_path: Path, other: dict[str, str]
) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.plant("docs/guide.md", _TEXT)
    record = run.record("passed")
    run.progress.write(
        replace(
            record,
            surveyed=other.get("surveyed", record.surveyed),
            slug=other.get("slug", record.slug),
            path=other.get("path", record.path),
            reports=("another's",),
        )
    )
    assert run.answer() == "write"
    assert run.progress.read() == run.record("open")


def test_a_list_a_terminal_session_half_finished_goes_on_at_its_first_open_entry(
    tmp_path: Path,
) -> None:
    run = _Run(
        tmp_path,
        _entry("x", "old", "docs/old.md") + _entry("-", "gone", "none") + _GUIDE + _INDEX_STEP,
        index=True,
    )
    assert run.answer() == "write"
    assert run.target == "guide"


@pytest.mark.parametrize(
    "path", ["/etc/guide.md", "docs/../src/a.py", "src/a.py", "docs", "docs-old/a.md"]
)
def test_a_path_outside_the_docs_root_is_closed_untouched(tmp_path: Path, path: str) -> None:
    run = _Run(tmp_path, _entry(" ", "guide", path))
    source = run.plant("src/a.py", b"edited\n")
    assert run.answer() == "close"
    assert run.progress.read() == replace(
        run.record("refused", path=path), cause="its path is not under 'docs'"
    )
    assert source.read_bytes() == b"edited\n"


def test_a_document_that_cannot_be_put_back_is_closed(tmp_path: Path) -> None:
    run = _Run(tmp_path, _entry(" ", "guide", "docs/linked/guide.md"))
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "guide.md").write_bytes(b"outside\n")
    (run.root / "docs/linked").symlink_to(outside)
    assert run.answer() == "close"
    assert run.progress.read() == replace(
        run.record("refused", path="docs/linked/guide.md"),
        cause=(
            "its document could not be put back: "
            "docs/linked/guide.md: docs/linked is a symbolic link"
        ),
    )
    assert (outside / "guide.md").read_bytes() == b"outside\n"


# --- the index ----------------------------------------------------------------------------------


def test_the_index_joins_the_list_after_the_last_document(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE, index=True)
    index = run.plant("docs/INDEX.md", b"# Half")
    assert run.answer() == "index"
    assert run.target == "index"
    assert [target.slug for target in run.state.written] == ["guide"]
    assert run.list.read_text(encoding="utf-8") == run.list_text(_GUIDE_DONE + _INDEX_STEP)
    assert index.read_bytes() == _INDEX
    assert run.progress.read() == run.record("open", "index", "docs/INDEX.md")
    assert run.quiet()


def test_a_finished_index_is_saved_without_a_review(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE, index=True)
    run.write_list(_GUIDE_DONE + _INDEX_STEP)
    run.plant("docs/INDEX.md", _TEXT)
    run.progress.write(run.record("passed", "index", "docs/INDEX.md"))
    assert run.answer() == "save"


def test_the_surveys_own_index_entry_is_written_as_a_document(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE + _entry(" ", "index", "docs/INDEX.md"), index=True)
    assert run.answer() == "write"


@pytest.mark.parametrize(
    ("entries", "index"),
    [
        (_GUIDE_DONE + _INDEX_STEP.replace("[ ]", "[x]"), True),
        (_GUIDE_DONE + _entry("-", "index", "docs/INDEX.md"), True),
        (_entry("-", "guide", "docs/guide.md"), True),
        (_GUIDE_DONE, False),
    ],
    ids=["written", "skipped", "nothing-written", "no-index"],
)
def test_a_finished_list_is_done_and_clears_the_record(
    tmp_path: Path, entries: str, index: bool
) -> None:
    run = _Run(tmp_path, entries, index=index)
    run.progress.write(run.record("passed"))
    assert run.answer() == "done"
    assert run.progress.read() is None
    assert run.list.read_text(encoding="utf-8") == run.list_text(entries)
    assert run.quiet()


# --- a section that follows another run's -------------------------------------------------------


def test_a_target_of_this_survey_gets_the_commits_after_the_earlier_one(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_OLD_DONE,))
    assert run.answer() == "write"
    assert run.state.range == run.later_commits(run.earlier_surveyed[0])
    assert run.quiet()


@pytest.mark.parametrize(
    ("entries", "slug"),
    [(_GUIDE, "guide"), (_GUIDE_DONE + _API_MISSED, "api")],
    ids=["moved", "missed-by-its-review"],
)
def test_a_target_taken_over_gets_the_whole_branch(tmp_path: Path, entries: str, slug: str) -> None:
    run = _Run(tmp_path, entries, earlier=(_GUIDE_MOVED,))
    assert run.answer() == "write"
    assert run.target == slug
    assert run.state.range == run.whole_branch("src/a.py", "src/early_1.py")
    assert run.quiet()


def test_a_missed_document_of_a_target_not_taken_over_gets_the_later_commits(
    tmp_path: Path,
) -> None:
    old_moved = _entry("-", "old", "docs/old.md", cause="moved to task")
    run = _Run(tmp_path, _OLD_DONE + _GUIDE_DONE + _API_MISSED, earlier=(old_moved,))
    assert run.answer() == "write"
    assert run.target == "api"
    assert run.state.range == run.later_commits(run.earlier_surveyed[0])


@pytest.mark.parametrize(("step", "outcome"), [("written", "review"), ("failed", "revise")])
@pytest.mark.parametrize("moved", [False, True])
def test_a_resumed_review_and_revision_read_the_range_of_the_write(
    tmp_path: Path, step: str, outcome: str, moved: bool
) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_GUIDE_MOVED if moved else _OLD_DONE,))
    run.plant("docs/guide.md", _TEXT)
    run.progress.write(run.record(step))
    assert run.answer() == outcome
    assert run.state.range == (
        run.whole_branch("src/a.py", "src/early_1.py")
        if moved
        else run.later_commits(run.earlier_surveyed[0])
    )


@pytest.mark.parametrize("known", [False, True])
def test_an_earlier_commit_outside_the_branchs_history_gives_the_whole_branch(
    tmp_path: Path, known: bool
) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_OLD_DONE,))
    # A commit on no branch, as a rebase leaves the one an earlier survey ended at.
    replaced = git(run.root, "commit-tree", "HEAD^{tree}", "-m", "feat: Replaced").strip()
    run.earlier_surveyed = [replaced if known else "0" * 40]
    commit(run.root, [run.write_list(_GUIDE)], "chore: List again")
    assert run.answer() == "write"
    assert run.state.range == run.whole_branch("src/a.py", "src/early_1.py")
    assert run.quiet()


def test_the_nearer_of_two_earlier_sections_is_the_start(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_OLD_DONE, _OLD_DONE))
    assert run.answer() == "write"
    assert run.state.range == run.later_commits(run.earlier_surveyed[1])


def test_an_index_taken_over_alone_is_written_and_reviewed_as_a_document(tmp_path: Path) -> None:
    reason = "documents written in this section"
    moved = _entry("-", "index", "docs/INDEX.md", reason, cause="moved to task")
    run = _Run(tmp_path, _INDEX_STEP, index=True, earlier=(moved,))
    whole = run.whole_branch("src/a.py", "src/early_1.py")
    assert run.answer() == "write"
    assert run.target == "index"
    assert run.state.range == whole
    run.plant("docs/INDEX.md", _TEXT)
    run.progress.write(run.record("written", "index", "docs/INDEX.md"))
    assert run.answer() == "review"
    assert run.state.range == whole


def test_the_index_this_run_adds_gets_the_later_commits(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE, index=True, earlier=(_GUIDE_MOVED,))
    assert run.answer() == "index"
    assert run.target == "index"
    assert run.state.range == run.later_commits(run.earlier_surveyed[0])


def test_an_earlier_section_broken_on_disk_is_put_back(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_OLD_DONE,))
    whole = run.list_text(_GUIDE)
    run.list.write_text(whole.replace("- result: targets\n", "", 1), encoding="utf-8")
    assert run.answer() == "write"
    assert run.list.read_text(encoding="utf-8") == whole
    assert run.state.range == run.later_commits(run.earlier_surveyed[0])
    assert run.lines == [
        f"D: the docs target list on disk is put back: {run.list}: "
        "no '- result:' line under '## Survey — user_review round 1'"
    ]
    assert run.observations.added == []


# --- a user-review round's section, after the task's --------------------------------------------


_ROUND: Final = "user_review round 1"


def test_a_rounds_target_gets_the_commits_after_the_tasks_survey(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_OLD_OPEN,), survey=_ROUND)
    assert run.answer() == "write"
    assert run.target == "guide"
    assert run.progress.read() == run.record("open")
    assert run.state.range == run.later_commits(run.earlier_surveyed[0])
    assert run.quiet()


def test_a_target_a_round_took_over_gets_the_whole_branch(tmp_path: Path) -> None:
    moved = _entry("-", "guide", "docs/guide.md", cause="moved to user_review round 1")
    run = _Run(tmp_path, _GUIDE, earlier=(moved,), survey=_ROUND)
    assert run.answer() == "write"
    assert run.target == "guide"
    assert run.state.range == run.whole_branch("src/a.py", "src/early_1.py")
    assert run.quiet()


def test_the_index_step_joins_the_rounds_section(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE_DONE, index=True, earlier=(_OLD_DONE,), survey=_ROUND)
    assert run.answer() == "index"
    assert run.target == "index"
    assert [target.slug for target in run.state.written] == ["guide"]
    assert run.list.read_text(encoding="utf-8") == run.list_text(_GUIDE_DONE + _INDEX_STEP)
    assert run.state.range == run.later_commits(run.earlier_surveyed[0])


def test_a_tick_the_task_committed_does_not_stand_for_the_rounds(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE, earlier=(_GUIDE_DONE,), survey=_ROUND)
    run.plant("docs/guide.md", _TEXT)
    run.write_list(_GUIDE_DONE)
    run.progress.write(run.record("passed"))
    assert run.answer() == "save"
    assert run.target == "guide"


# --- the docs phase off -------------------------------------------------------------------------


_PHASE_OFF: Final = "D: the docs phase was found off before its next document"
_off = pytest.mark.parametrize("docs", [False, "off"], ids=["false", "not-a-boolean"])


@_off
def test_a_phase_off_puts_the_open_document_back_and_keeps_it_open(
    tmp_path: Path, docs: object
) -> None:
    run = _Run(tmp_path, _OLD_OPEN)
    run.configure(docs=docs)
    document = run.plant("docs/old.md", _TEXT)
    run.progress.write(run.record("written", "old", "docs/old.md"))
    assert run.answer() == "phase_off"
    assert document.read_bytes() == _OLD
    assert run.list.read_text(encoding="utf-8") == run.list_text(_OLD_OPEN)
    assert run.progress.read() == run.record("open", "old", "docs/old.md")
    assert run.lines == [_PHASE_OFF] * 2
    assert run.observations.added == []


@_off
def test_a_phase_off_with_no_open_entry_adds_no_index(tmp_path: Path, docs: object) -> None:
    run = _Run(tmp_path, _GUIDE_DONE, index=True)
    run.configure(docs=docs)
    assert run.answer() == "phase_off"
    assert run.list.read_text(encoding="utf-8") == run.list_text(_GUIDE_DONE)


@_off
def test_a_save_cut_short_is_saved_before_the_phase_is_found_off(
    tmp_path: Path, docs: object
) -> None:
    run = _Run(tmp_path, _GUIDE + _OLD_OPEN)
    run.configure(docs=docs)
    run.plant("docs/guide.md", _TEXT)
    run.write_list(_GUIDE_DONE + _OLD_OPEN)
    run.progress.write(run.record("passed"))
    assert run.answer() == "save"
    assert run.target == "guide"
    assert run.quiet()


def test_a_phase_off_with_no_docs_section_is_found_before_the_missing_root(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.configure(docs=False, section=False)
    assert run.once() == "phase_off"
    assert run.list.read_text(encoding="utf-8") == run.list_text(_GUIDE)
    assert run.lines == [_PHASE_OFF]
    assert run.observations.added == []


# --- what cannot be read ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "cause"),
    [
        (None, "no such file"),
        (b"\xff", "not UTF-8 text"),
        (b"# Documentation targets\n", "no targets for this run"),
        (
            b"## Survey \xe2\x80\x94 task\n- result: targets\n",
            "no entry under '- result: targets'",
        ),
        (b"## Survey \xe2\x80\x94 task\n", "no '- result:' line under '## Survey — task'"),
    ],
)
def test_a_list_lost_on_disk_is_put_back(tmp_path: Path, data: bytes | None, cause: str) -> None:
    run = _Run(tmp_path, _GUIDE)
    if data is None:
        run.list.unlink()
    else:
        run.list.write_bytes(data)
    assert run.once() == "write"
    assert run.list.read_text(encoding="utf-8") == run.list_text(_GUIDE)
    assert run.lines == [f"D: the docs target list on disk is put back: {run.list}: {cause}"]
    assert run.observations.added == []


def test_a_surveyed_commit_git_does_not_know_gives_the_range_up_to_head(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.surveyed = "0" * 40
    commit(run.root, [run.write_list(_GUIDE)], "chore: List again")
    assert run.once() == "write"
    assert run.state.range is not None
    assert run.state.range.surveyed == git(run.root, "rev-parse", "HEAD").strip()
    assert run.lines == [
        "D: the docs phase reads the branch up to HEAD: git knows no commit "
        f"'{'0' * 40}' in {run.root}"
    ]
    assert run.progress.read() == run.record("open")


def _stopped(cause: str) -> tuple[str, str, str, str]:
    return (
        "silent-failure",
        "The docs phase stopped before its last document",
        cause,
        "the targets still open in the list are not documented",
    )


def test_an_error_ends_the_phase_with_its_cause_and_the_targets_open(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    (run.root / "devscene.config.json").unlink()
    assert run.once() == "done"
    cause = f"no devscene.config.json at {run.root}"
    assert run.lines == [f"D: the docs phase stopped: {cause}"]
    assert run.observations.added == [_stopped(cause)]
    assert run.list.read_text(encoding="utf-8") == run.list_text(_GUIDE)


def test_a_missing_docs_root_with_the_phase_on_ends_the_phase(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    run.configure(docs=True, section=False)
    assert run.once() == "done"
    assert run.lines == ["D: the docs phase stopped: docs.root is not set"]


def test_a_list_head_does_not_hold_either_ends_the_phase(tmp_path: Path) -> None:
    run = _Run(tmp_path, _GUIDE)
    git(run.root, "rm", "-q", "--", _LIST_REL)
    git(run.root, "commit", "-q", "-m", "chore: Drop the list")
    assert run.once() == "done"
    assert run.lines == [
        f"D: the docs target list on disk is put back: {run.list}: no such file",
        f"D: the docs phase stopped: {run.list}: no such file",
    ]
    assert run.observations.added == [_stopped(f"{run.list}: no such file")]


def test_an_error_with_no_message_is_named_by_its_type(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Run(tmp_path, _GUIDE)

    def refuse(_record: TargetProgress) -> None:
        raise OSError

    monkeypatch.setattr(run.progress, "write", refuse)
    assert run.once() == "done"
    assert run.lines == ["D: the docs phase stopped: OSError"]
