"""Returns a review index and its findings folder to what `HEAD` holds, before a reviewer's
dispatch, so nothing a killed or failed drive left is read as this drive's review.

The rule: with `<index>` the rendered `row.index` and `<folder>` its `review_findings_dir`,
`clear_stale_review` changes nothing on a row with no `generator`, and nothing, running no git, when
neither is on disk. Otherwise the two are judged together, against `HEAD`:
- `HEAD` holds neither `<index>` nor any file under `<folder>`: the index file and the whole folder
  are removed, each narrating `<row>: removed <path>, which git does not track, before
  <generator.label>'s dispatch`.
- `HEAD` holds either: every file of the two that `HEAD` does not hold is removed, and each one it
  holds that is missing or differs is rewritten from `committed_text`. When anything changed, one
  line is narrated: `<row>: restored <index> and its findings folder to their committed state,
  before <generator.label>'s dispatch`.
The changed repo-relative paths are returned, index first. No path but these two is touched. A
`RecordError` from the git read propagates. It lives in `host` because it writes the run copy.

Deliberately not covered:
- The meta-review files under `<review_plan_review_folder>`: each records a meta-review that ran,
  and the next free index continues past it.
- A committed review with neither the index nor the folder on disk: it stays absent.
- Git's staging area, file modes, and a folder left empty once its files are removed.
- An index or a findings folder that is, or is reached through, a symbolic link to a directory.
- When to run it: the drive's entry calls it, once, before a generating or answering walk starts.
"""

import shutil
from collections.abc import Callable
from pathlib import Path

from devscene_flow_host.host.entry_loop import LoopRow, loop_path, review_findings_dir
from devscene_flow_host.records.git_tracked import committed_files, committed_text


def clear_stale_review(
    row: LoopRow,
    *,
    repo_root: Path,
    state_dir: str,
    branch: str,
    narrate: Callable[[str], None],
) -> tuple[str, ...]:
    generator = row.generator
    if generator is None:
        return ()
    index = loop_path(row.index, state_dir=state_dir, branch=branch)
    folder = review_findings_dir(index)
    index_on_disk = (repo_root / index).is_file()
    folder_on_disk = (repo_root / folder).is_dir()
    if not index_on_disk and not folder_on_disk:
        return ()
    held = (*committed_files(repo_root, index), *committed_files(repo_root, folder))
    if held:
        changed = _restore(repo_root, index, folder, held)
        if changed:
            narrate(
                f"{row.row}: restored {index} and its findings folder to their committed state, "
                f"before {generator.label}'s dispatch"
            )
        return changed
    removed: list[str] = []
    if index_on_disk:
        (repo_root / index).unlink()
        removed.append(index)
    if folder_on_disk:
        shutil.rmtree(repo_root / folder)
        removed.append(folder)
    for path in removed:
        narrate(
            f"{row.row}: removed {path}, which git does not track, "
            f"before {generator.label}'s dispatch"
        )
    return tuple(removed)


def _restore(repo_root: Path, index: str, folder: str, held: tuple[str, ...]) -> tuple[str, ...]:
    changed: set[str] = set()
    # Removals first: an unheld file may sit where a held path needs a directory.
    for rel in _files_on_disk(repo_root, index, folder):
        if rel not in held:
            (repo_root / rel).unlink()
            changed.add(rel)
    for rel in held:
        text = committed_text(repo_root, rel)
        if text is None:
            continue
        path = repo_root / rel
        raw = text.encode("utf-8")
        if path.is_file() and not path.is_symlink() and path.read_bytes() == raw:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        # Unlinked, so a symbolic link is replaced rather than written through.
        path.unlink(missing_ok=True)
        path.write_bytes(raw)
        changed.add(rel)
    return tuple(sorted(changed, key=lambda rel: (rel != index, rel)))


def _files_on_disk(repo_root: Path, index: str, folder: str) -> tuple[str, ...]:
    paths = [repo_root / index, *(repo_root / folder).rglob("*")]
    return tuple(
        path.relative_to(repo_root).as_posix()
        for path in paths
        if path.is_symlink() or path.is_file()
    )
