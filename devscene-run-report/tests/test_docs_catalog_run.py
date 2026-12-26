"""The rule this file exists to enforce: `require_finished_checklist` refuses a docs catalog run
that is not finished, with one exact cause per reason and in a fixed order; and
`read_docs_catalog_run` reads only what the run itself did, each field from its own sources, so one
unreadable source makes only its own field `Unreadable`.

Every repository is planted under `tmp_path` through `repo_fixtures`, with the machine's `git`
configuration shut out; every expected value is a literal written from the task plan's rules, never
taken from the output of the code under test.

Deliberately not covered:
- Which commits are the run's own, and which lines they added: `test_docs_catalog_scope.py`'s.
- The words git ends a failed `rev-list` with, which differ between its versions.
"""

import os
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
from devscene_flow_host.records.config import HarnessConfig
from devscene_flow_host.records.errors import RecordError

from devscene_run_report.records.docs_catalog_run import (
    CatalogDocuments,
    DocsCatalogRun,
    RegisterEntries,
    read_docs_catalog_run,
    require_finished_checklist,
)
from devscene_run_report.records.phase_ledger import NotEnabled, Unreadable
from devscene_run_report.records.task_run_review import Delivery, DispatchAdditions
from repo_fixtures import git

_BRANCH: Final = "feat_x"
_CHECKLIST: Final = "state/docs_catalog/feat_x_docs.md"
_REGISTER: Final = "state/docs_catalog/needs_review.md"
_GAPS: Final = "state/docs_catalog/parity_gaps.md"
_ADDITIONS: Final = "state/dispatch_additions/feat_x.md"

# The run of `_full`: two documents over two launches, each launch recording something.
_FULL: Final = DocsCatalogRun(
    documents=CatalogDocuments(written=2, total=2, already=0),
    needs_review=RegisterEntries(
        entries=("a: open findings", "b: no review"), gone=0, path=_REGISTER
    ),
    parity_gaps=RegisterEntries(entries=("no export", "no import"), gone=0, path=_GAPS),
    dispatch_additions=DispatchAdditions(count=1, path=_ADDITIONS),
    delivery=Delivery(ahead=4, base="dev", unpushed=None),
)


@pytest.fixture(autouse=True)
def _isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _config(*, docs: bool | None = True, parity: bool | None = True) -> HarnessConfig:
    return HarnessConfig(
        state_dir="state",
        scripts_dir="scripts",
        default_branch="dev",
        phases=MappingProxyType({"parity": parity, "qa": False, "docs": docs}),
    )


def _entry(slug: str, *, ticked: bool) -> str:
    box = "x" if ticked else " "
    return f"- [{box}] `{slug}` · feature · docs/{slug}.md\n  title: {slug}\n  entry: {slug}\n"


def _checklist(**ticks: bool) -> str:
    return "# Docs\n\n" + "".join(_entry(slug, ticked=ticked) for slug, ticked in ticks.items())


def _commit(root: Path, message: str, files: Mapping[str, str | bytes]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    git(root, "add", "--", *files)
    git(root, "commit", "-q", "-m", message)


def _repo(root: Path, files: Mapping[str, str | bytes] | None = None) -> None:
    git(root, "init", "-q", "-b", "dev")
    _commit(root, "feat: base", {"base.md": "base\n", **(files or {})})
    git(root, "checkout", "-q", "-b", _BRANCH)


def _full(root: Path) -> None:
    _repo(root, {_REGISTER: "- old entry\n", _GAPS: "## old\n- old gap\n"})
    _commit(root, "chore: checklist", {_CHECKLIST: _checklist(a=False, b=False)})
    _commit(
        root,
        "docs: a",
        {
            _CHECKLIST: _checklist(a=True, b=False),
            "docs/a.md": "a\n",
            _REGISTER: "- old entry\n- a: open findings\n",
            _GAPS: "## old\n- old gap\n\n## a\n- no export\n",
        },
    )
    _commit(
        root,
        "docs: b",
        {
            _CHECKLIST: _checklist(a=True, b=True),
            "docs/b.md": "b\n",
            _REGISTER: "- old entry\n- a: open findings\n- b: no review\n",
            _GAPS: "## old\n- old gap\n\n## a\n- no export\n\n## b\nProse.\n* no import\n",
        },
    )
    _commit(
        root,
        "chore: Log dispatch additions for feat_x",
        {_ADDITIONS: "## [docs · a · write] → docs-writer (iter 0)\n- **added:** x\n"},
    )


def _read(root: Path, *, parity: bool | None = True) -> DocsCatalogRun:
    return read_docs_catalog_run(root, _config(parity=parity), _BRANCH)


def _refusal(root: Path, *, docs: bool | None = True) -> str:
    with pytest.raises(RecordError) as caught:
        require_finished_checklist(root, _config(docs=docs), _BRANCH)
    return str(caught.value)


@pytest.mark.parametrize("docs", [False, None])
def test_the_docs_phase_not_on_is_refused_first(tmp_path: Path, docs: bool | None) -> None:
    _repo(tmp_path)
    assert _refusal(tmp_path, docs=docs) == "`phases.docs` is not `true` in devscene.config.json"


def test_a_checklist_that_is_not_committed_is_refused(tmp_path: Path) -> None:
    _repo(tmp_path)
    path = tmp_path / _CHECKLIST
    path.parent.mkdir(parents=True)
    path.write_text(_checklist(a=True), encoding="utf-8")
    git(tmp_path, "add", "--", _CHECKLIST)
    assert _refusal(tmp_path) == "state/docs_catalog/feat_x_docs.md: not committed at HEAD"


def test_a_checklist_with_no_entry_is_refused(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: "# Docs\n"})
    (tmp_path / _CHECKLIST).write_text(_checklist(a=False), encoding="utf-8")
    assert _refusal(tmp_path) == "state/docs_catalog/feat_x_docs.md: holds no entry at HEAD"


def test_the_first_entry_open_at_head_is_named_before_one_open_on_disk(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: _checklist(a=True, b=False, c=False)})
    (tmp_path / _CHECKLIST).write_text(_checklist(a=False, b=True, c=True), encoding="utf-8")
    assert _refusal(tmp_path) == (
        "state/docs_catalog/feat_x_docs.md: the entry 'b · docs/b.md' is open at HEAD"
    )


def test_an_entry_open_on_disk_alone_is_refused(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: _checklist(a=True, b=True)})
    (tmp_path / _CHECKLIST).write_text(_checklist(a=True, b=False), encoding="utf-8")
    assert _refusal(tmp_path) == (
        "state/docs_catalog/feat_x_docs.md: the entry 'b · docs/b.md' is open on disk"
    )


def test_a_malformed_open_entry_is_named_by_its_line(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: "- [ ] write the guide\n"})
    assert _refusal(tmp_path) == (
        "state/docs_catalog/feat_x_docs.md: the entry 'write the guide' is open at HEAD"
    )


def test_a_finished_checklist_is_accepted_on_disk_or_missing_there(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: _checklist(a=True, b=True)})
    require_finished_checklist(tmp_path, _config(), _BRANCH)
    (tmp_path / _CHECKLIST).unlink()
    require_finished_checklist(tmp_path, _config(), _BRANCH)


def test_a_run_over_several_launches(tmp_path: Path) -> None:
    _full(tmp_path)
    assert _read(tmp_path) == _FULL


def test_an_entry_ticked_before_the_run_is_already(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: _checklist(a=True, b=False)})
    _commit(tmp_path, "docs: b", {_CHECKLIST: _checklist(a=True, b=True), "docs/b.md": "b\n"})
    assert _read(tmp_path).documents == CatalogDocuments(written=1, total=2, already=1)


def test_a_first_commit_adding_the_checklist_counts_only_the_document_it_names(
    tmp_path: Path,
) -> None:
    _repo(tmp_path)
    _commit(
        tmp_path,
        "docs: b",
        {_CHECKLIST: _checklist(a=True, b=True, c=False), "docs/b.md": "b\n"},
    )
    _commit(
        tmp_path, "docs: c", {_CHECKLIST: _checklist(a=True, b=True, c=True), "docs/c.md": "c\n"}
    )
    assert _read(tmp_path).documents == CatalogDocuments(written=2, total=3, already=1)


@pytest.mark.parametrize("parity", [False, None])
def test_parity_not_on_is_not_enabled_though_the_register_holds_gaps(
    tmp_path: Path, parity: bool | None
) -> None:
    _full(tmp_path)
    assert _read(tmp_path, parity=parity) == replace(_FULL, parity_gaps=NotEnabled("parity"))


def test_a_run_that_recorded_nothing(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: _checklist(a=False), _GAPS: "## old\n- old gap\n"})
    _commit(tmp_path, "docs: a", {_CHECKLIST: _checklist(a=True), "docs/a.md": "a\n"})
    assert _read(tmp_path) == DocsCatalogRun(
        documents=CatalogDocuments(written=1, total=1, already=0),
        needs_review=RegisterEntries(entries=(), gone=0, path=_REGISTER),
        parity_gaps=RegisterEntries(entries=(), gone=0, path=_GAPS),
        dispatch_additions=DispatchAdditions(count=0, path=None),
        delivery=Delivery(ahead=1, base="dev", unpushed=None),
    )


def test_a_line_that_is_no_gap_is_not_counted_as_gone(tmp_path: Path) -> None:
    _full(tmp_path)
    _commit(
        tmp_path, "chore: resolved", {_REGISTER: "- b: no review\n", _GAPS: "## a\n- no export\n"}
    )
    run = _read(tmp_path)
    assert run.needs_review == RegisterEntries(entries=("b: no review",), gone=1, path=_REGISTER)
    assert run.parity_gaps == RegisterEntries(entries=("no export",), gone=1, path=_GAPS)


def test_a_task_runs_dispatch_additions_are_left_out(tmp_path: Path) -> None:
    _full(tmp_path)
    task_block = "## [A · Task 1 · cli · iter 0] → layer-implementer\n- **added:** x\n"
    _commit(
        tmp_path,
        "chore: additions",
        {_ADDITIONS: task_block + "\n## [docs · a · write] → docs-writer (iter 0)\n"},
    )
    assert _read(tmp_path).dispatch_additions == DispatchAdditions(count=1, path=_ADDITIONS)

    _commit(tmp_path, "chore: additions", {_ADDITIONS: task_block})
    assert _read(tmp_path).dispatch_additions == DispatchAdditions(count=0, path=None)


def test_a_checklist_deleted_after_the_run_blanks_only_the_documents(tmp_path: Path) -> None:
    _full(tmp_path)
    git(tmp_path, "rm", "-q", "--", _CHECKLIST)
    git(tmp_path, "commit", "-q", "-m", "chore: delete")
    cause = "state/docs_catalog/feat_x_docs.md: not committed at HEAD"
    assert _read(tmp_path) == replace(
        _FULL, documents=Unreadable(cause), delivery=Delivery(ahead=5, base="dev", unpushed=None)
    )


def _broken_register(root: Path, rel: str) -> Unreadable:
    """Commits bytes that are no text to `rel` after the run, and gives the cause that follows."""
    _full(root)
    _commit(root, "chore: broken", {rel: b"- \xff\n"})
    return Unreadable(f"{root / rel} at HEAD: not UTF-8 text")


def test_an_unreadable_needs_review_file_blanks_only_its_field(tmp_path: Path) -> None:
    broken = _broken_register(tmp_path, _REGISTER)
    assert _read(tmp_path) == replace(
        _FULL, needs_review=broken, delivery=Delivery(ahead=5, base="dev", unpushed=None)
    )


def test_an_unreadable_parity_gaps_file_blanks_only_its_field(tmp_path: Path) -> None:
    broken = _broken_register(tmp_path, _GAPS)
    assert _read(tmp_path) == replace(
        _FULL, parity_gaps=broken, delivery=Delivery(ahead=5, base="dev", unpushed=None)
    )


def test_an_unreadable_dispatch_additions_file_blanks_only_its_field(tmp_path: Path) -> None:
    _full(tmp_path)
    _commit(tmp_path, "chore: broken", {_ADDITIONS: b"\xff\n"})
    assert _read(tmp_path) == replace(
        _FULL,
        dispatch_additions=Unreadable(f"{tmp_path / _ADDITIONS}: not UTF-8 text"),
        delivery=Delivery(ahead=5, base="dev", unpushed=None),
    )


def test_an_unreadable_remote_branch_blanks_only_the_delivery(tmp_path: Path) -> None:
    _full(tmp_path)
    ref = tmp_path / ".git/refs/remotes/origin/feat_x"
    ref.parent.mkdir(parents=True)
    ref.write_text(f"{'1' * 40}\n", encoding="utf-8")
    run = _read(tmp_path)
    assert isinstance(run.delivery, Unreadable)
    assert run.delivery.cause.startswith(
        f"git rev-list --count origin/feat_x..HEAD -- in {tmp_path} exited 128 ("
    )
    assert run == replace(_FULL, delivery=run.delivery)


def test_a_branch_with_no_checklist_commit_blanks_what_the_run_did(tmp_path: Path) -> None:
    _repo(tmp_path, {_CHECKLIST: _checklist(a=True), _REGISTER: "- old\n", _GAPS: "- old\n"})
    _commit(tmp_path, "chore: other", {"other.md": "x\n"})
    broken = Unreadable("no commit in dev..HEAD changes 'state/docs_catalog/feat_x_docs.md'")
    assert _read(tmp_path) == DocsCatalogRun(
        documents=broken,
        needs_review=broken,
        parity_gaps=broken,
        dispatch_additions=DispatchAdditions(count=0, path=None),
        delivery=Delivery(ahead=1, base="dev", unpushed=None),
    )
