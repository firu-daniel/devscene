"""The docs phase's file work outside the target list: `in_docs_root` for which paths are the
phase's own, `put_back` and `unstage` for a skipped document, `review_folder` and
`next_review_path` for a review's findings file, `append_needs_review` with the four entries a
person must read, `report_entries` and `ending_entries` for the entries a progress record calls for,
and `append_parity_gaps` for the gaps a writer reported.

The rule:
- Nothing is written or deleted through a symbolic link, since the file behind it may be outside the
  run copy: `put_back`, `append_needs_review` and `append_parity_gaps` refuse a path with a link in
  any component, before they change anything.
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
- `opens_as_entry` is whether a line starts with the text of one of the four templates up to its
  first token after the branch, for that slug and branch.
- `append_parity_gaps` writes one line per gap under the section `## <slug>`, which ends at the next
  `## ` line. It leaves out a gap that section already holds as a whole line, keeps every other
  byte, and writes nothing when no gap is left.
- `with_needs_review` and `with_parity_gaps` give the bytes those two write over given ones, and
  write nothing.

Deliberately not covered:
- When a document is skipped, or an entry or a gap recorded: the caller's.
- Cleaning an agent's text of machine paths, and of what UTF-8 cannot encode: the caller's.
- A link in a review folder: `next_review_path` only names a file.
"""

import functools
import re
from collections.abc import Sequence
from importlib.resources import files
from pathlib import Path, PurePosixPath
from typing import Final

from devscene_flow_host.host.docs_progress import (
    FAILED_STEP,
    UNREVIEWED_STEP,
    WRITTEN_STEP,
    TargetProgress,
)
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.branch_artifacts import (
    DOCS_NEEDS_REVIEW,
    DOCS_PARITY_GAPS,
    DOCS_REVIEWS,
)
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
NO_CAUSE: Final = "no cause was recorded"
_ENTRY_TEMPLATES: Final = (
    OPEN_FINDINGS_TEMPLATE,
    REVISION_NOT_MADE_TEMPLATE,
    REVIEW_NOT_MADE_TEMPLATE,
    UNTRUSTED_REPORT_TEMPLATE,
)
# The first token of an entry's template that is neither its slug nor its branch.
_AFTER_BRANCH: Final = re.compile(r"<(?!slug>|branch>)[a-z_]+>")

_UNSAFE_IN_FOLDER: Final = re.compile(r"\A\.|[^A-Za-z0-9._-]")
_FILE_MODES: Final = (REGULAR_MODE, EXECUTABLE_MODE)
_SECTION_MARK: Final = b"## "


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
    edited = with_needs_review(existing, entries)
    if edited != existing:
        replace_file(path, edited)


def with_needs_review(existing: bytes, entries: Sequence[str]) -> bytes:
    held = set(existing.splitlines())
    # A dict drops an entry given twice and keeps the order.
    added = [line for line in dict.fromkeys(e.encode("utf-8") for e in entries) if line not in held]
    if not added:
        return existing
    gap = b"\n" if existing and not existing.endswith(b"\n") else b""
    return existing + gap + b"\n".join(added) + b"\n"


def append_parity_gaps(repo_root: Path, state_dir: str, *, slug: str, gaps: Sequence[str]) -> None:
    rel = DOCS_PARITY_GAPS.format(state_dir=state_dir)
    _refuse_link(repo_root, rel)
    path = repo_root / rel
    try:
        existing = path.read_bytes()
    except FileNotFoundError:
        existing = b""
    edited = with_parity_gaps(existing, slug=slug, gaps=gaps)
    if edited != existing:
        replace_file(path, edited)


def gap_line(gap: str) -> bytes:
    return f"- {one_line(gap)}".encode()


def with_parity_gaps(existing: bytes, *, slug: str, gaps: Sequence[str]) -> bytes:
    lines = existing.splitlines()
    heading = _SECTION_MARK + one_line(slug).encode("utf-8")
    held: set[bytes] = set()
    at = len(lines)
    opening = [heading]
    if heading in lines:
        start = lines.index(heading)
        later = range(start + 1, len(lines))
        end = next((i for i in later if lines[i].startswith(_SECTION_MARK)), len(lines))
        held = set(lines[start:end])
        at = 1 + max(i for i in range(start, end) if lines[i].strip())
        opening = []
    elif lines and lines[-1].strip():
        opening = [b"", heading]
    # A dict drops a gap given twice and keeps the order.
    wanted = dict.fromkeys(gap_line(gap) for gap in gaps)
    added = [line for line in wanted if line not in held]
    if not added:
        return existing
    before = b"".join(existing.splitlines(keepends=True)[:at])
    line_end = b"\n" if before and not before.endswith((b"\n", b"\r")) else b""
    block = line_end + b"\n".join([*opening, *added]) + b"\n"
    return before + block + existing[len(before) :]


def report_entries(record: TargetProgress, *, branch: str) -> list[str]:
    return [
        untrusted_report_entry(slug=record.slug, branch=branch, report=report)
        for report in record.reports
    ]


def ending_entries(record: TargetProgress, *, branch: str, state_dir: str) -> list[str]:
    """The entry of a document committed at the record's step with no passed review."""
    slug = record.slug
    if record.step in (WRITTEN_STEP, UNREVIEWED_STEP):
        return [review_not_made_entry(slug=slug, branch=branch, cause=record.cause or NO_CAUSE)]
    if record.step != FAILED_STEP:
        return []
    summary = record.summary or ""
    findings = record.review_path or review_folder(state_dir, slug)
    if record.cause is None:
        return [
            open_findings_entry(slug=slug, branch=branch, summary=summary, findings_file=findings)
        ]
    return [
        revision_not_made_entry(
            slug=slug,
            branch=branch,
            cause=record.cause,
            summary=summary,
            findings_file=findings,
        )
    ]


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


def opens_as_entry(line: bytes, *, slug: str, branch: str) -> bool:
    flat = {"slug": one_line(slug), "branch": one_line(branch)}
    # Cut before the values go in: a slug may itself hold a token.
    openings = (_AFTER_BRANCH.split(_template(name), maxsplit=1)[0] for name in _ENTRY_TEMPLATES)
    return any(
        line.startswith(render_loop_template(opening, flat).encode("utf-8")) for opening in openings
    )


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
