"""Which uncommitted files of a docs catalog run typed in a terminal are the user's own,
`users_changes`; with `ChecklistEditLatch` and `ChecklistEdited`, how that run learns that its
checklist changed after it was screened; and `USERS_CHANGES_CAUSE` and `NOT_CHECKED_CAUSE`, the
words of a refusal over such files, which the docs phase of a typed run uses too.

The rule:
- `users_changes` looks only at the paths the documents row would put back or commit: the document
  of every open entry, the `INDEX`'s when its entry is open, `needs_review.md` and `parity_gaps.md`
  while an entry is open, the review folder of the first open entry, and the branch's run summary
  until `HEAD` holds the run's section. Any other changed file is neither named nor touched.
- A changed path is the user's unless the docs progress record and `HEAD` show it to be the run's:
  - the record's document while `agent_out` is set, and otherwise while its digest is the record's;
  - the record's review folder;
  - a register that is `HEAD`'s with only lines the record's own save adds, in the place it adds
    them;
  - a run summary that is `HEAD`'s with only the `DOCS_CATALOG_HEADING` section after it, or a title
    line and that section when `HEAD` has no summary.
  Nothing held in memory counts, so the answer also holds after a headless run stopped halfway.
- A function node reports an edited checklist by `ChecklistEditLatch.note` and a `Failed`, as
  `host/push_points.py` → `HeldPushLatch` does for a held push. The row's runner raises
  `ChecklistEdited` once the walk has ended. `edited` never goes back to false.

What cannot be told apart, and counts as the run's:
- A user's edit of the very document an agent is writing at that moment.
- A user's edit of a document an interrupted writer left half done.
- A user's edit inside the run summary's uncommitted docs section.

Deliberately not covered:
- A change that is staged only, with `HEAD`'s bytes on disk.
- A file git ignores: the row neither deletes nor commits it.
- Asking the user, and screening the checklist again: the caller's.
"""

from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.catalog_index import is_index
from devscene_flow_host.host.docs_files import (
    ending_entries,
    gap_line,
    in_docs_root,
    report_entries,
    review_folder,
    with_needs_review,
    with_parity_gaps,
)
from devscene_flow_host.host.docs_progress import (
    DocsProgressStore,
    TargetProgress,
    document_digest,
)
from devscene_flow_host.host.docs_target_edits import INDEX_SLUG, index_path
from devscene_flow_host.records.branch_artifacts import (
    DOCS_CHECKLIST,
    DOCS_NEEDS_REVIEW,
    DOCS_PARITY_GAPS,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_checklist import checklist_entries, checklist_text
from devscene_flow_host.records.git_tracked import (
    committed_file,
    committed_text,
    stored_as_committed,
    uncommitted_changes,
)
from devscene_flow_host.records.run_reports import (
    DOCS_CATALOG_HEADING,
    holds_section,
    run_summary_path,
)

USERS_CHANGES_CAUSE: Final = (
    "you have uncommitted changes in files this run would put back or commit: {paths}. "
    "Commit them or move them away, then answer."
)
NOT_CHECKED_CAUSE: Final = "your uncommitted changes could not be checked: {cause}"
_TITLE_MARK: Final = b"# "
_SECTION_MARK: Final = b"## "


class ChecklistEdited(Exception):
    """The checklist on disk is not the one the run may commit; it must be screened again."""


class ChecklistEditLatch:
    def __init__(self) -> None:
        self._edited = False

    @property
    def edited(self) -> bool:
        return self._edited

    def note(self) -> None:
        self._edited = True


def users_changes(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    record = DocsProgressStore(repo_root, state_dir, branch).read()
    documents, folder = _open_work(repo_root, state_dir, branch)
    needs_review = plain_path(DOCS_NEEDS_REVIEW.format(state_dir=state_dir))
    parity_gaps = plain_path(DOCS_PARITY_GAPS.format(state_dir=state_dir))
    summary = run_summary_path(repo_root, state_dir, branch).relative_to(repo_root).as_posix()

    def is_users(rel: str) -> bool:
        if rel in documents:
            return record is None or not is_records_document(repo_root, record, rel)
        if rel in (needs_review, parity_gaps) and not documents:
            return False
        if rel == needs_review:
            return not _is_saved_needs_review(repo_root, record, rel, state_dir, branch)
        if rel == parity_gaps:
            return not _is_saved_parity_gaps(repo_root, record, rel)
        if rel == summary:
            return not _section_at_head(repo_root, rel) and not is_written_summary(
                repo_root, rel, DOCS_CATALOG_HEADING
            )
        if folder is None or not PurePosixPath(rel).is_relative_to(folder):
            return False
        return record is None or folder != plain_path(review_folder(state_dir, record.slug))

    found = [rel for rel in uncommitted_changes(repo_root) if is_users(rel)]
    unchanged = stored_as_committed(repo_root, found)
    return tuple(rel for rel in found if rel not in unchanged)


def _open_work(repo_root: Path, state_dir: str, branch: str) -> tuple[frozenset[str], str | None]:
    """The open entries' documents, and the first open entry's review folder."""
    text = checklist_text(repo_root / DOCS_CHECKLIST.format(state_dir=state_dir, branch=branch))
    docs_root = read_config(repo_root).docs_root
    if text is None or docs_root is None:
        return frozenset(), None
    entries = checklist_entries(text)
    documents: list[str] = []
    slugs: list[str | None] = []
    for entry in entries:
        if entry.ticked:
            continue
        slug = None
        if entry is entries[-1] and is_index(entry, docs_root):
            slug = INDEX_SLUG
            documents.append(str(index_path(docs_root)))
        elif len(entry.key) == 2 and in_docs_root(entry.key[1], docs_root):
            slug = entry.key[0]
            documents.append(plain_path(entry.key[1]))
        slugs.append(slug)
    first = slugs[0] if slugs else None
    folder = None if first is None else plain_path(review_folder(state_dir, first))
    return frozenset(documents), folder


def is_records_document(repo_root: Path, record: TargetProgress, rel: str) -> bool:
    if rel != plain_path(record.path):
        return False
    if record.agent_out:
        return True
    return record.digest is not None and document_digest(repo_root / rel) == record.digest


def _is_saved_needs_review(
    repo_root: Path, record: TargetProgress | None, rel: str, state_dir: str, branch: str
) -> bool:
    on_disk = regular_bytes(repo_root / rel)
    if record is None or on_disk is None:
        return False
    lines = on_disk.splitlines()
    entries = [
        *report_entries(record, branch=branch),
        *ending_entries(record, branch=branch, state_dir=state_dir),
    ]
    added = [entry for entry in entries if entry.encode("utf-8") in lines]
    return on_disk == with_needs_review(bytes_at_head(repo_root, rel) or b"", added)


def _is_saved_parity_gaps(repo_root: Path, record: TargetProgress | None, rel: str) -> bool:
    on_disk = regular_bytes(repo_root / rel)
    if record is None or on_disk is None:
        return False
    lines = on_disk.splitlines()
    added = [gap for gap in record.gaps if gap_line(gap) in lines]
    head = bytes_at_head(repo_root, rel) or b""
    return on_disk == with_parity_gaps(head, slug=record.slug, gaps=added)


def _section_at_head(repo_root: Path, rel: str) -> bool:
    text = committed_text(repo_root, rel)
    return text is not None and holds_section(text, DOCS_CATALOG_HEADING)


def is_written_summary(repo_root: Path, rel: str, heading: str) -> bool:
    """Whether the file is `HEAD`'s text, or a title line, and then only `heading`'s section."""
    return added_headings(repo_root, rel) == (heading,)


def added_headings(repo_root: Path, rel: str) -> tuple[str, ...] | None:
    """The first line after `HEAD`'s text, or after a title line when `HEAD` has no such file, and
    every section heading below it; `None` when the file does not start so. The first line may be no
    heading, so a caller compares the whole answer with the headings it accepts."""
    on_disk = regular_bytes(repo_root / rel)
    if on_disk is None:
        return None
    head = bytes_at_head(repo_root, rel)
    if head is None:
        title, _, added = on_disk.partition(b"\n\n")
        if not title.startswith(_TITLE_MARK) or b"\n" in title:
            return None
    else:
        before = head + (b"\n" if head.endswith(b"\n") else b"\n\n")
        if not on_disk.startswith(before):
            return None
        added = on_disk[len(before) :]
    first, *others = added.split(b"\n")
    headings = (first, *(line for line in others if line.startswith(_SECTION_MARK)))
    return tuple(line.decode("utf-8", errors="surrogateescape") for line in headings)


def regular_bytes(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() and not path.is_symlink() else None


def bytes_at_head(repo_root: Path, rel: str) -> bytes | None:
    committed = committed_file(repo_root, rel)
    return None if committed is None else committed.data


def plain_path(rel: str) -> str:
    return str(PurePosixPath(rel))
