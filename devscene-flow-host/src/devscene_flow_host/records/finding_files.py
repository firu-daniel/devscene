"""Resolves a finding's pointer, in the index that lists the finding, to the finding's file.

The rule: this module is the one owner of how a pointer resolves to its file.
- `pointer_target` answers the target of a line that is `→ [<label>](<target>)`, `None` for any
  other line.
- `pointed_file` tries a target from the parent of the index's folder, so that it starts with the
  folder's own name, then from the folder, then from the repository root. The first that is a file
  inside the folder counts, and is answered repo-relative; `None` when there is none. The folder is
  the one holding the index, a `qa_review_<n>.md`.
- `read_finding_file` reads the lines after the first one opening `### <finding>. `, up to the next
  opening `## ` or `### `. It takes the first path there that
  `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_detail_file` finds for such an index: what
  follows the folder, written from the repository root or from the folder's own name, when
  `is_readable_path` holds for it. The commit wrapper reads the finding's cause from that file, so
  the two must agree. With no such path it takes the `pointer_target` of the first line that is not
  blank. Unlike the bash reader it never guesses `finding_<K>.md`.
- `is_readable_path` is whether `ucl_detail_file` reads a path below the folder back whole: only
  `A-Za-z0-9._/-`, no `..`, no leading `/`, and the ending `.md`.
- In `read_finding_file` an absent index, text that is not UTF-8, no heading, no pointer and a
  pointer to no file inside the folder are each a `RecordError` naming the index and the finding.

Deliberately not checked:
- The content of a finding's file, and whether the finding has a readiness entry.
- An `OSError` other than a missing file: it propagates.
"""

import re
from pathlib import Path
from typing import Final

from devscene_flow_host.records.errors import RecordError

_POINTER: Final = re.compile(r"→ \[[^\]]*\]\((?P<target>.+)\)\s*")
_PATH_CHARACTERS: Final = re.compile(r"[A-Za-z0-9._/-]*")


def pointer_target(line: str) -> str | None:
    match = _POINTER.fullmatch(line)
    return None if match is None else match["target"]


def is_readable_path(below: str) -> bool:
    return (
        _PATH_CHARACTERS.fullmatch(below) is not None
        and ".." not in below
        and not below.startswith("/")
        and below.endswith(".md")
    )


def pointed_file(repo_root: Path, index: str, target: str) -> str | None:
    folder = (repo_root / index).parent.resolve()
    for base in (folder.parent, folder, repo_root):
        file = (base / target).resolve()
        if file.is_relative_to(folder) and file.is_file():
            return (Path(index).parent / file.relative_to(folder)).as_posix()
    return None


def read_finding_file(repo_root: Path, index: str, finding: str) -> str:
    path = repo_root / index
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the index '{path}' of Finding {finding} does not exist") from None
    try:
        lines = raw.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text, so Finding {finding} has no file") from None
    section = _section(lines, finding)
    if section is None:
        raise RecordError(f"{path}: Finding {finding} has no heading")
    target = _path_after_folder(section, Path(index).parent)
    if target is None:
        target = pointer_target(next((line for line in section if line.strip()), ""))
    if target is None:
        raise RecordError(f"{path}: Finding {finding} has no pointer under its heading")
    file = pointed_file(repo_root, index, target)
    if file is None:
        raise RecordError(
            f"{path}: Finding {finding} points to '{target}', no file in the index's folder"
        )
    return file


def _section(lines: list[str], finding: str) -> list[str] | None:
    heading = f"### {finding}. "
    start = next((at for at, line in enumerate(lines) if line.startswith(heading)), None)
    if start is None:
        return None
    section: list[str] = []
    for line in lines[start + 1 :]:
        if line.startswith(("## ", "### ")):
            break
        section.append(line)
    return section


def _path_after_folder(section: list[str], folder: Path) -> str | None:
    for line in section:
        for prefix in (f"{folder.as_posix()}/", f"{folder.name}/"):
            _, found, rest = line.partition(prefix)
            if not found:
                continue
            match = _PATH_CHARACTERS.match(rest)
            below = "" if match is None else match[0]
            if is_readable_path(below):
                return prefix + below
    return None
