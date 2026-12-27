"""`docs_phase_changes`: which uncommitted files the docs phase of a task run or a user-review round
would put back or commit although the run did not make them; and `runs_docs_changes`: which of the
uncommitted files it looks at are the run's.

The rule: only the disk is compared with `HEAD`, and nothing held in memory counts, so the answer
also holds after a headless run stopped halfway. Any other changed file is named nowhere.
- Both functions take their answer from one classification, `_classified`. Each changed path it
  looks at is in exactly one of them; a file git would store as `HEAD` holds it is in neither.
- All answers are empty when `HEAD`'s list does not parse or holds an empty survey of `run`:
  the phase then touches none of these files. A `HEAD` git cannot read is a `RecordError`.
- `target_list` is the list, unless `host/docs_list_changes.py` → `run_made_list` holds. A list that
  is deleted, or no regular file of UTF-8 text, is the user's change.
- Without a section of targets for `run` on disk, an empty survey included, `documents` and
  `records` are empty, and nothing but the list can be shown to be the run's.
- A document no target of the section names, the `INDEX` excepted, is in neither answer, whoever
  changed it: a writer's stray edit cannot be told from the user's.
- `documents` looks at the document of each target that is open on disk, or ticked there and not at
  `HEAD`, where its path is under `docs.root`, and at the `INDEX` while it is a file the section has
  no entry for. One is the run's by `host/users_changes.py` → `is_records_document`.
- `records` looks at `needs_review.md` and the review folders of the section's targets:
  - the register is the run's when it is `HEAD`'s bytes and then only lines `opens_as_entry` holds
    for, with this branch and a slug of the section;
  - a file in a review folder is the run's when the progress record names the folder's target, or
    when that target is no longer open, `HEAD` does not hold the file and it is a `review_<n>.md`.

What cannot be told apart, and what happens to it when the phase goes on. `runs_docs_changes` names
each file below whose disk differs from `HEAD`, so a caller that puts those back discards the edit:
- An edit of the run's own section before its first commit: it is committed as the run's survey.
- An entry set to `[-]` by hand with a cause: it is committed as skipped, its document not written.
- An entry added by hand exactly as the run adds the index or a missed document: it is taken as the
  run's own target.
- A tick set by hand on the target whose record is past `open`: at `written` the document is
  committed without the review still owed, at `failed` without the revision still owed, a revision
  cut short included, at `passed` as it would have been, and at `refused` the target is closed as
  skipped as it would have been.
- A version of the target list, a target's document, the `INDEX`, `needs_review.md` or a file in a
  target's review folder that is only staged, while the disk is as at `HEAD`, both lacking the file
  included, or holds the run's own text. The run unstages a document or the `INDEX` when it starts
  on it. It replaces the staged version of the list, the register or a review file with what the
  disk holds at its next commit that names the file, or unstages it when that commit is refused or
  the list is put back.
- An edit of a document while its writer is out: it is taken as the writer's text. One after an
  interrupted writer left the document half done: it is put back with it, or revised with it.
- A line added to `needs_review.md` in the run's own form: it is committed.
- A file named `review_<n>.md` added to the folder of a target that is done, and any edit in the
  folder of the target being worked on: it is committed with the review files.

Deliberately not covered:
- A file git ignores: `uncommitted_changes` does not list it.
- At which step an answer stops the run, and asking the user: the caller's.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from devscene_flow_host.host.docs_files import in_docs_root, opens_as_entry, review_folder
from devscene_flow_host.host.docs_list_changes import run_made_list
from devscene_flow_host.host.docs_progress import DocsProgressStore, TargetProgress
from devscene_flow_host.host.docs_target_edits import index_path
from devscene_flow_host.host.users_changes import (
    bytes_at_head,
    is_records_document,
    plain_path,
    regular_bytes,
)
from devscene_flow_host.records.branch_artifacts import DOCS_NEEDS_REVIEW, DOCS_TARGETS
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_targets import (
    OPEN_MARK,
    WRITTEN_MARK,
    DocsSection,
    DocsTarget,
    NothingToDocument,
    earlier_sections,
    parse_docs_section,
    parse_docs_targets,
)
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import stored_as_committed, uncommitted_changes
from devscene_flow_host.records.round_files import review_numbers


@dataclass(frozen=True)
class DocsPhaseChanges:
    """Repo-relative paths, each tuple sorted."""

    target_list: tuple[str, ...] = ()
    documents: tuple[str, ...] = ()
    records: tuple[str, ...] = ()


def docs_phase_changes(
    repo_root: Path, state_dir: str, branch: str, *, run: str
) -> DocsPhaseChanges:
    return _classified(repo_root, state_dir, branch, run)[0]


def runs_docs_changes(repo_root: Path, state_dir: str, branch: str, *, run: str) -> tuple[str, ...]:
    return _classified(repo_root, state_dir, branch, run)[1]


def _classified(
    repo_root: Path, state_dir: str, branch: str, run: str
) -> tuple[DocsPhaseChanges, tuple[str, ...]]:
    """The user's changes, and the run's, sorted."""
    list_rel = plain_path(DOCS_TARGETS.format(state_dir=state_dir, branch=branch))
    list_path = repo_root / list_rel
    committed = bytes_at_head(repo_root, list_rel)
    try:
        head = None if committed is None else committed.decode("utf-8")
        if head is not None:
            if isinstance(parse_docs_targets(head, list_path, run=run), NothingToDocument):
                return DocsPhaseChanges(), ()
            # Only to refuse a malformed section before the run's own.
            earlier_sections(head, list_path, run=run)
    except (RecordError, UnicodeDecodeError):
        return DocsPhaseChanges(), ()
    disk = _text(list_path)
    section = _section(disk, list_path, run)
    docs_root = read_config(repo_root).docs_root
    record = DocsProgressStore(repo_root, state_dir, branch).read()
    changes = tuple(uncommitted_changes(repo_root))

    looked_at: set[str] = set()
    target_list: list[str] = []
    documents: list[str] = []
    records: list[str] = []
    if list_rel in changes:
        looked_at.add(list_rel)
        if disk is None or not run_made_list(
            head, disk, branch=branch, docs_root=docs_root, run=run, record=record
        ):
            target_list.append(list_rel)
    if section is not None:
        of_targets = _documents(repo_root, section, _section(head, list_path, run), docs_root)
        register = plain_path(DOCS_NEEDS_REVIEW.format(state_dir=state_dir))
        for rel in changes:
            if rel in of_targets:
                looked_at.add(rel)
                if record is None or not is_records_document(repo_root, record, rel):
                    documents.append(rel)
            if rel == register:
                looked_at.add(rel)
                if not _is_runs_register(repo_root, rel, section, branch):
                    records.append(rel)
            elif owners := _review_owners(rel, section, state_dir):
                looked_at.add(rel)
                if not _is_runs_review_file(repo_root, rel, owners, state_dir, record):
                    records.append(rel)
    unchanged = stored_as_committed(repo_root, sorted(looked_at))
    users = DocsPhaseChanges(
        *(
            tuple(rel for rel in found if rel not in unchanged)
            for found in (target_list, documents, records)
        )
    )
    # A path looked at twice is the user's when either look says so.
    not_the_runs = unchanged.union(target_list, documents, records)
    return users, tuple(sorted(looked_at - not_the_runs))


def _text(path: Path) -> str | None:
    data = regular_bytes(path)
    try:
        return None if data is None else data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _section(text: str | None, path: Path, run: str) -> DocsSection | None:
    try:
        return None if text is None else parse_docs_section(text, path, run=run)
    except RecordError:
        return None


def _documents(
    repo_root: Path, section: DocsSection, at_head: DocsSection | None, docs_root: str | None
) -> frozenset[str]:
    if docs_root is None:
        return frozenset()
    ticked = {
        (target.slug, target.path)
        for target in (() if at_head is None else at_head.targets)
        if target.mark == WRITTEN_MARK
    }
    found = {
        plain_path(target.path)
        for target in section.targets
        if in_docs_root(target.path, docs_root)
        and (
            target.mark == OPEN_MARK
            or (target.mark == WRITTEN_MARK and (target.slug, target.path) not in ticked)
        )
    }
    index = str(index_path(docs_root))
    listed = {plain_path(target.path) for target in section.targets}
    if index not in listed and (repo_root / index).is_file():
        found.add(index)
    return frozenset(found)


def _is_runs_register(repo_root: Path, rel: str, section: DocsSection, branch: str) -> bool:
    on_disk = regular_bytes(repo_root / rel)
    head = bytes_at_head(repo_root, rel) or b""
    # `with_needs_review` ends an unended last line before it adds one.
    before = head if not head or head.endswith(b"\n") else head + b"\n"
    if on_disk is None or not on_disk.startswith(before):
        return False
    *lines, rest = on_disk[len(before) :].split(b"\n")
    slugs = {target.slug for target in section.targets}
    return (
        bool(lines)
        and not rest
        and all(
            any(opens_as_entry(line, slug=slug, branch=branch) for slug in slugs) for line in lines
        )
    )


def _review_owners(rel: str, section: DocsSection, state_dir: str) -> list[DocsTarget]:
    # Two slugs may share a folder: `review_folder` replaces characters.
    path = PurePosixPath(rel)
    return [
        target
        for target in section.targets
        if path.is_relative_to(review_folder(state_dir, target.slug))
    ]


def _is_runs_review_file(
    repo_root: Path,
    rel: str,
    owners: Sequence[DocsTarget],
    state_dir: str,
    record: TargetProgress | None,
) -> bool:
    if record is not None and (record.slug, record.path) in {(o.slug, o.path) for o in owners}:
        return True
    folder = PurePosixPath(rel).parent
    return (
        any(
            target.mark != OPEN_MARK
            and folder == PurePosixPath(review_folder(state_dir, target.slug))
            for target in owners
        )
        and bool(review_numbers([Path(rel)]))
        and bytes_at_head(repo_root, rel) is None
    )
