"""Reads a branch's user-review files, and which round of them is the active one.

The rule: `active_review_round` reads `<state_dir>/user_reviews/` as `hr_run_ledger_state` does
(`cli/templates/scripts/lib/harness-run-lib.sh`): `<branch>_review.md` is round 1, and
`<branch>_review_<n>.md` with an all-digit `<n>`, read base 10, is round `n`. It returns the
highest, `None` when no file names a round of 1 or more, a missing directory included.
`review_files` is the repo-relative path of every review file of the branch, as
`cli/templates/scripts/prompt-injection-screen.sh` → `PLAN` lists them for `user_review`:
`<branch>_review.md`, then every `<branch>_review_<n>.md` ascending by `<n>`, a dangling link
included; with `through`, only those of that round or an earlier one. `has_review_round` is whether
a file of round `n`, by any spelling `active_review_round` counts, exists. `is_review_file` is
whether a repo-relative path is spelled as one of them, on disk or not. `review_path` is the
repo-relative path of round 1's file, and `round_review_path` that of round `n`'s. `round_suffix`
is the suffix a round's file names carry, as `ucl_artifact` derives it
(`cli/templates/scripts/lib/unit-commit-lib.sh`): empty for round 1, `_<n>` for round `n` above it;
a number below 1 is a `ValueError`. The module returns values and decides nothing with them.

Deliberately not covered:
- A review file's content.
- An `OSError` other than a missing directory, which propagates unchanged.
"""

import os
import re
from pathlib import Path, PurePosixPath
from typing import Final

REVIEWS_DIRECTORY: Final = "user_reviews"
_ROUND_SUFFIX: Final = re.compile(r"_([0-9]+)\.md")


def review_path(state_dir: str, branch: str) -> str:
    return f"{state_dir}/{REVIEWS_DIRECTORY}/{branch}_review.md"


def round_review_path(state_dir: str, branch: str, number: int) -> str:
    return f"{state_dir}/{REVIEWS_DIRECTORY}/{branch}_review{round_suffix(number)}.md"


def round_suffix(number: int) -> str:
    if number < 1:
        raise ValueError(f"a user-review round is 1 or more, not {number}")
    return "" if number == 1 else f"_{number}"


def active_review_round(repo_root: Path, state_dir: str, branch: str) -> int | None:
    return max(_rounds_on_disk(repo_root / review_path(state_dir, branch)), default=0) or None


def has_review_round(repo_root: Path, state_dir: str, branch: str, number: int) -> bool:
    return number in _rounds_on_disk(repo_root / review_path(state_dir, branch))


def review_files(
    repo_root: Path, state_dir: str, branch: str, *, through: int | None = None
) -> tuple[str, ...]:
    first = repo_root / review_path(state_dir, branch)
    files = [first] if os.path.lexists(first) else []
    files.extend(
        file
        for number, file in sorted(_numbered_files(first))
        if through is None or number <= through
    )
    return tuple(f"{state_dir}/{REVIEWS_DIRECTORY}/{file.name}" for file in files)


def is_review_file(state_dir: str, branch: str, rel: str) -> bool:
    stem = str(PurePosixPath(review_path(state_dir, branch)).with_suffix(""))
    if not rel.startswith(stem):
        return False
    rest = rel.removeprefix(stem)
    return rest == ".md" or _ROUND_SUFFIX.fullmatch(rest) is not None


def _rounds_on_disk(first: Path) -> list[int]:
    rounds = [number for number, file in _numbered_files(first) if file.exists()]
    if first.exists():
        rounds.append(1)
    return rounds


def _numbered_files(first: Path) -> list[tuple[int, Path]]:
    try:
        files = list(first.parent.iterdir())
    except FileNotFoundError:
        return []
    numbered: list[tuple[int, Path]] = []
    for file in files:
        if not file.name.startswith(first.stem):
            continue
        match = _ROUND_SUFFIX.fullmatch(file.name.removeprefix(first.stem))
        if match:
            numbered.append((int(match.group(1)), file))
    return numbered
