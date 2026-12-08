"""Removes a review index and its findings folder that git does not track, before a reviewer's
generating dispatch, so an uncommitted index a killed or failed drive left is not read as this
drive's review.

The rule: `clear_stale_review` removes nothing on a row with no `generator`. Otherwise, with
`<index>` the rendered `row.index`, it unlinks `<index>` when it is a file and `is_tracked` is
false for it, then removes `review_findings_dir(<index>)` whole when it is a directory and
`is_tracked` is false for it. Each removal narrates `<row>: removed <path>, which git does not
track, before <generator.label>'s dispatch`, and the removed repo-relative paths are returned,
index first. A path git tracks is never touched, nor any path but these two. A `RecordError` from
the git read propagates. It lives in `host` because it writes the run copy.

Deliberately not covered:
- The meta-review files under `<review_plan_review_folder>`: each records a meta-review that ran,
  and the next free index continues past it.
- A tracked index — a committed one pending a review answer: it is kept.
- When to run it: the drive's entry calls it, once, before a generating walk starts.
"""

import shutil
from collections.abc import Callable
from pathlib import Path

from devscene_flow_host.host.entry_loop import LoopRow, loop_path, review_findings_dir
from devscene_flow_host.records.git_tracked import is_tracked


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
    removed: list[str] = []
    if (repo_root / index).is_file() and not is_tracked(repo_root, index):
        (repo_root / index).unlink()
        removed.append(index)
    if (repo_root / folder).is_dir() and not is_tracked(repo_root, folder):
        shutil.rmtree(repo_root / folder)
        removed.append(folder)
    for path in removed:
        narrate(
            f"{row.row}: removed {path}, which git does not track, "
            f"before {generator.label}'s dispatch"
        )
    return tuple(removed)
