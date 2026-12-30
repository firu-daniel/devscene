"""Reads which layer reviews in a unit's findings folder are uncommitted, and which of them failed.

The rule: `uncommitted_reviews` is the number of each `review_<n>.md` file in `folder`, a
repo-relative path with or without a closing `/`, that `HEAD` does not hold, ascending. A committed
file is an earlier round's, because an open unit's files are committed only with the unit.
`failed_layer_reviews` is the number and repo-relative path of each of those that has a line
`## Must Fix`, less those whose first line opens `# <other> review — ` for another layer of
`layers`. A failed file whose first line names no layer of `layers` is therefore every layer's, so a
badly titled file never lowers a count. A missing folder is `()`. No bash reader of these files
exists: the title is the one `plugin/agents/layer-reviewer.md` → `### 3. At least one Must Fix`
gives. A git failure is `committed_files`' `RecordError`.

Deliberately not checked:
- How many failures are too many, and which an answer has settled: `host/layer_reviews.py`'s.
- The title's heading and iteration.
"""

from collections.abc import Sequence
from pathlib import Path

from devscene_flow_host.records.git_tracked import committed_files
from devscene_flow_host.records.round_files import must_fix_count, review_numbers


def uncommitted_reviews(repo_root: Path, folder: str) -> tuple[int, ...]:
    return tuple(number for number, _ in _uncommitted(repo_root, folder))


def failed_layer_reviews(
    repo_root: Path, folder: str, layer: str, layers: Sequence[str]
) -> tuple[tuple[int, str], ...]:
    others = tuple(f"# {name} review — ".encode() for name in layers if name != layer)
    return tuple(
        (number, rel)
        for number, rel in _uncommitted(repo_root, folder)
        if must_fix_count((repo_root / rel,))
        and not (repo_root / rel).read_bytes().startswith(others)
    )


def _uncommitted(repo_root: Path, folder: str) -> list[tuple[int, str]]:
    base = folder.rstrip("/")
    directory = repo_root / base
    if not directory.is_dir():
        return []
    committed = frozenset(committed_files(repo_root, base))
    return sorted(
        (number, rel)
        for path in directory.iterdir()
        for number in review_numbers((path,))
        if (rel := f"{base}/{path.name}") not in committed and path.is_file()
    )
