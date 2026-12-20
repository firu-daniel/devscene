"""The docs phase's file work outside the target list: `in_docs_root` for which paths are the
phase's own, `put_back` and `unstage` for a skipped document, `review_folder` and
`next_review_path` for a review's findings file, and `append_needs_review` with the four entries a
person must read.

The rule:
- Nothing is written or deleted through a symbolic link, since the file behind it may be outside the
  run copy: `put_back` and `append_needs_review` refuse a path with a link in any component, before
  they change anything.
- `put_back` unstages the path, then writes back the bytes and the executable bit `HEAD` holds, so
  the skipped content is in no later commit. A path `HEAD` does not hold is deleted only when git
  then lists it as untracked and not ignored; git lists no staged file that way, hence the order.
  A failed unstaging is raised only after the file was put back, since only the unstaging needs
  git's index lock; a new file still staged then stays on disk.
- `unstage` runs with the repository's hooks off. No path given is no call, since a bare `git reset`
  unstages everything. Paths are literal, never patterns, because an agent chose them.
- A refusal, a git call that fails, and a path that is no regular file at `HEAD` are each a
  `RecordError` with a one-line message. Except after a failed unstaging, no file is then written
  or deleted. An `OSError` propagates.
- An entry is one line of the register, its text from `docs_documents_templates/`, package data less
  its one trailing newline, its tokens replaced in one pass. `append_needs_review` keeps the
  register's bytes as a prefix and leaves out an entry equal to a whole line it already holds.

Deliberately not covered:
- When a document is skipped or an entry recorded: the caller's.
- Cleaning an agent's text of machine paths, and of what UTF-8 cannot encode: the caller's.
- A link in a review folder: `next_review_path` only names a file.
"""

import functools
import re
from collections.abc import Sequence
from importlib.resources import files
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import DOCS_NEEDS_REVIEW, DOCS_REVIEWS
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import EXECUTABLE_MODE, REGULAR_MODE
from devscene_flow_host.records.round_files import (
    REVIEW_FILE_PREFIX,
    REVIEW_FILE_SUFFIX,
    next_review_index,
)
from devscene_flow_host.records.text import one_line
from devscene_flow_host.records.unit_commits import run_git

DOCS_DOCUMENTS_TEMPLATE_DIRECTORY: Final = "docs_documents_templates"
OPEN_FINDINGS_TEMPLATE: Final = "open_findings.md"
REVISION_NOT_MADE_TEMPLATE: Final = "revision_not_made.md"
REVIEW_NOT_MADE_TEMPLATE: Final = "review_not_made.md"
UNTRUSTED_REPORT_TEMPLATE: Final = "untrusted_report.md"

_UNSAFE_IN_FOLDER: Final = re.compile(r"\A\.|[^A-Za-z0-9._-]")
_FILE_MODES: Final = (REGULAR_MODE, EXECUTABLE_MODE)


def in_docs_root(rel: str, docs_root: str) -> bool:
    path = PurePosixPath(rel)
    return ".." not in path.parts and PurePosixPath(docs_root) in path.parents


def put_back(repo_root: Path, rel: str) -> None:
    _refuse_link(repo_root, rel)
    try:
        unstage(repo_root, [rel])
    finally:
        _restore(repo_root, rel)


def _restore(repo_root: Path, rel: str) -> None:
    path = repo_root / rel
    entry = _git(repo_root, "ls-tree", "-z", "HEAD", "--", rel)
    if not entry:
        untracked = _git(repo_root, "ls-files", "--others", "--exclude-standard", "--", rel)
        if untracked and path.is_file():
            path.unlink()
        return
    mode, _, blob = entry.partition(b"\t")[0].decode("ascii").split(" ")
    if mode not in _FILE_MODES:
        raise RecordError(one_line(f"{path}: not a regular file at HEAD"))
    replace_file(path, _git(repo_root, "cat-file", "blob", blob))
    if mode == EXECUTABLE_MODE:
        path.chmod(0o755)


def unstage(repo_root: Path, rels: Sequence[str]) -> None:
    if rels:
        _git(repo_root, "-c", "core.hooksPath=/dev/null", "reset", "--quiet", "--", *rels)


def review_folder(state_dir: str, slug: str) -> str:
    return f"{DOCS_REVIEWS.format(state_dir=state_dir)}/{_UNSAFE_IN_FOLDER.sub('-', slug)}"


def next_review_path(repo_root: Path, state_dir: str, slug: str) -> str:
    folder = review_folder(state_dir, slug)
    index = next_review_index(repo_root / folder)
    return f"{folder}/{REVIEW_FILE_PREFIX}{index}{REVIEW_FILE_SUFFIX}"


def append_needs_review(repo_root: Path, state_dir: str, entries: Sequence[str]) -> None:
    rel = DOCS_NEEDS_REVIEW.format(state_dir=state_dir)
    _refuse_link(repo_root, rel)
    path = repo_root / rel
    try:
        existing = path.read_bytes()
    except FileNotFoundError:
        existing = b""
    held = set(existing.splitlines())
    # A dict drops an entry given twice and keeps the order.
    added = [line for line in dict.fromkeys(e.encode("utf-8") for e in entries) if line not in held]
    if not added:
        return
    gap = b"\n" if existing and not existing.endswith(b"\n") else b""
    replace_file(path, existing + gap + b"\n".join(added) + b"\n")


def open_findings_entry(*, slug: str, branch: str, summary: str, findings_file: str) -> str:
    """The review still fails after its revisions."""
    return _entry(
        OPEN_FINDINGS_TEMPLATE,
        slug=slug,
        branch=branch,
        summary=summary,
        findings_file=findings_file,
    )


def revision_not_made_entry(
    *, slug: str, branch: str, cause: str, summary: str, findings_file: str
) -> str:
    return _entry(
        REVISION_NOT_MADE_TEMPLATE,
        slug=slug,
        branch=branch,
        cause=cause,
        summary=summary,
        findings_file=findings_file,
    )


def review_not_made_entry(*, slug: str, branch: str, cause: str) -> str:
    return _entry(REVIEW_NOT_MADE_TEMPLATE, slug=slug, branch=branch, cause=cause)


def untrusted_report_entry(*, slug: str, branch: str, report: str) -> str:
    """An instruction an agent reported instead of following."""
    return _entry(UNTRUSTED_REPORT_TEMPLATE, slug=slug, branch=branch, report=report)


def _entry(template: str, **values: str) -> str:
    flat = {token: one_line(value) for token, value in values.items()}
    return render_loop_template(_template(template), flat)


@functools.cache
def _template(name: str) -> str:
    resource = files("devscene_flow_host.host") / DOCS_DOCUMENTS_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def _refuse_link(repo_root: Path, rel: str) -> None:
    path = repo_root
    for part in Path(rel).parts:
        path = path / part
        if path.is_symlink():
            raise RecordError(one_line(f"{repo_root / rel}: {path} is a symbolic link"))


def _git(repo_root: Path, *args: str) -> bytes:
    result = run_git(repo_root, "--literal-pathspecs", *args)
    if result.returncode != 0:
        lines = result.stderr.decode("utf-8", errors="replace").splitlines()
        raise RecordError(
            one_line(
                f"git {' '.join(args)} in {repo_root} exited {result.returncode} "
                f"({lines[0] if lines else 'no message'})"
            )
        )
    return result.stdout
