"""`unfinished_docs_paths`: the files an unfinished docs step of a user-review round may have left
modified, and `put_back_docs_step`, which returns them to `HEAD`.

The rule:
- Whether the step is unfinished is read from `HEAD`, never from the disk: the ledger `HEAD` holds
  has `USER_REVIEW_RUN_GATES_ENTRY` resolved and `REVIEW_DOCS_ENTRY` open. Otherwise, a `HEAD` with
  no ledger included, there are no paths and nothing is put back.
- The paths are the branch's target list, the needs-review register, the reviews folder and the
  documents, a folder ending in `/`. The documents are the folder `docs.root` names, and nothing
  when it is unset. A `docs.root` that is the repository root would cover the code too, so the
  documents are then `INDEX.md` and every target's path in the list on disk and the list at `HEAD`;
  a list that is missing or does not parse adds none.
- `put_back_docs_step` takes the `modified_tracked_files` those paths cover, less `keep`. With
  `only`, a path outside it is neither put back nor unstaged. A path `HEAD` holds goes through
  `host/docs_files.py` → `put_back`; a staged file it does not hold is only unstaged, so no new
  document is deleted. A path that fails is one line of `failures` and never stops the next.
- A `RecordError` or an `OSError` met before the first path is put back propagates.

**What cannot be told apart:** without `only`, in that window a person's uncommitted edit of these
files cannot be told from the step's own, so it does not park the launch and is put back too; that
cost is accepted.

Deliberately not covered:
- An untracked file, and any other `modified_tracked_files` leaves out, such as a staged change
  whose file on disk is as `HEAD` holds it.
- The working-tree check that parks on other edits: `host/engine_run.py`'s.
- When the files are put back, and the log lines about it: the caller's.
"""

import posixpath
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.docs_files import put_back, unstage
from devscene_flow_host.host.docs_target_list import INDEX_FILENAME
from devscene_flow_host.records.branch_artifacts import (
    DOCS_NEEDS_REVIEW,
    DOCS_REVIEWS,
    DOCS_TARGETS,
)
from devscene_flow_host.records.config import read_config
from devscene_flow_host.records.docs_targets import NO_PATH, docs_list_text, earlier_sections
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import (
    committed_bytes,
    committed_file,
    modified_tracked_files,
)
from devscene_flow_host.records.ledger import (
    OPEN_VALUE,
    RESOLVED_VALUES,
    REVIEW_DOCS_ENTRY,
    USER_REVIEW_RUN_GATES_ENTRY,
    read_committed_ledger_entries,
)
from devscene_flow_host.records.text import encodable_line

_REPOSITORY_ROOT: Final = "."
# No heading names an empty run, so `earlier_sections` gives every section of the list.
_NO_RUN: Final = ""


@dataclass(frozen=True)
class DocsPutBack:
    """`paths` were returned to `HEAD`, or only unstaged where `HEAD` holds no such file;
    `failures` has one `<path>: <cause>` line for each path that was not."""

    paths: tuple[str, ...]
    failures: tuple[str, ...]


def unfinished_docs_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]:
    marks = {e.id: e.mark for e in read_committed_ledger_entries(repo_root, state_dir, branch)}
    if (
        marks.get(USER_REVIEW_RUN_GATES_ENTRY) not in RESOLVED_VALUES
        or marks.get(REVIEW_DOCS_ENTRY) != OPEN_VALUE
    ):
        return ()
    targets = DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
    return (
        targets,
        DOCS_NEEDS_REVIEW.format(state_dir=state_dir),
        f"{DOCS_REVIEWS.format(state_dir=state_dir)}/",
        *_documents(repo_root, targets),
    )


def put_back_docs_step(
    repo_root: Path,
    state_dir: str,
    branch: str,
    *,
    keep: Sequence[str] = (),
    only: Collection[str] | None = None,
) -> DocsPutBack:
    unfinished = unfinished_docs_paths(repo_root, state_dir, branch)
    if not unfinished:
        return DocsPutBack(paths=(), failures=())
    returned: list[str] = []
    failures: list[str] = []
    for rel in modified_tracked_files(repo_root):
        if rel in keep or not _covered(rel, unfinished):
            continue
        if only is not None and rel not in only:
            continue
        try:
            if committed_file(repo_root, rel) is None:
                unstage(repo_root, [rel])
            else:
                put_back(repo_root, rel)
        except (RecordError, OSError) as error:
            failures.append(encodable_line(f"{rel}: {error}"))
        else:
            returned.append(rel)
    return DocsPutBack(paths=tuple(returned), failures=tuple(failures))


def _covered(rel: str, paths: Sequence[str]) -> bool:
    return any(rel.startswith(path) if path.endswith("/") else rel == path for path in paths)


def _documents(repo_root: Path, targets: str) -> tuple[str, ...]:
    docs_root = read_config(repo_root).docs_root
    if docs_root is None:
        return ()
    folder = posixpath.normpath(docs_root)
    if folder != _REPOSITORY_ROOT:
        return (f"{folder}/",)
    path = repo_root / targets
    listed = (*_listed_on_disk(path), *_listed_at_head(repo_root, targets))
    return tuple(dict.fromkeys((INDEX_FILENAME, *listed)))


def _listed_on_disk(path: Path) -> tuple[str, ...]:
    try:
        text = docs_list_text(path)
    except RecordError:
        return ()
    return () if text is None else _target_paths(text, path)


def _listed_at_head(repo_root: Path, targets: str) -> tuple[str, ...]:
    # Not `committed_text`: its `RecordError` does not tell text that is not UTF-8, which adds
    # nothing, from a failed git call, which propagates.
    raw = committed_bytes(repo_root, targets)
    if raw is None:
        return ()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return ()
    return _target_paths(text, repo_root / targets)


def _target_paths(text: str, path: Path) -> tuple[str, ...]:
    try:
        sections = earlier_sections(text, path, run=_NO_RUN)
    except RecordError:
        return ()
    # As git spells a path, and with no trailing `/`, which would cover a whole folder.
    return tuple(
        str(PurePosixPath(target.path))
        for section in sections
        for target in section.targets
        if target.path != NO_PATH
    )
