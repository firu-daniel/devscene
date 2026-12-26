"""How far the docs phase has got with the target it is on: the host's own per-branch file.

The target list says only open, written or skipped; this record says whether the document on disk is
complete, how many revisions it had and what is still to be recorded, so a stopped drive goes on
with it. Branch `b`'s file is
`<repo_root>/<stateDir>/.flow_walker_state/docs_progress/<quote(b, safe="")>.json`. It has no bash
reader. This module stores and reads; which step follows is the caller's.

The rule:
- The record is an aid, never the truth: a missing file and one that does not decode are both
  `None`, which costs at most one document written again.
- It carries the digest of the document it describes; a caller asks `document_fits` before it trusts
  a step past `open`.
- At `failed` the digest alone proves nothing, because a revision cut short changes the document
  too. `taken_back` tells a document a reset returned to `HEAD` from one a revision left half done.
- For a docs catalog entry, `surveyed` holds the entry's digest, so an entry whose text was edited
  is a new one.
- Only a docs catalog run writes `unreviewed`: `written` also describes a review that was cut short
  and must be made again.
- `write` and `clear` take `RefusalStore`'s lock themselves, so a caller never holds that lock
  around them: it is not re-entrant. `read` takes none, because `write` replaces the file whole.
- The store writes only its file and its temporary files, all inside `docs_progress/`, and the
  lock's own file.

Deliberately not covered:
- An `OSError` other than a missing file, and the `RecordError` of `taken_back` and `document_fits`
  when git cannot read `HEAD`: both propagate.
- Removing a finished branch's file, beyond the caller's `clear`.
"""

import hashlib
import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Final
from urllib.parse import quote

from devscene_flow_host.host.refusals import RefusalStore
from devscene_flow_host.host.store import STATE_DIRECTORY
from devscene_flow_host.records.atomic_file import replace_file
from devscene_flow_host.records.docs_targets import DocsTarget
from devscene_flow_host.records.git_tracked import committed_bytes

DOCS_PROGRESS_DIRECTORY: Final = "docs_progress"
OPEN_STEP: Final = "open"
WRITTEN_STEP: Final = "written"
FAILED_STEP: Final = "failed"
PASSED_STEP: Final = "passed"
REFUSED_STEP: Final = "refused"
UNREVIEWED_STEP: Final = "unreviewed"
_STEPS: Final = (
    OPEN_STEP,
    WRITTEN_STEP,
    FAILED_STEP,
    PASSED_STEP,
    REFUSED_STEP,
    UNREVIEWED_STEP,
)
_VERSION: Final = 3
_VERSION_KEY: Final = "version"


@dataclass(frozen=True)
class TargetProgress:
    """`surveyed`, `slug` and `path` say which target of which section this describes.

    `step` is `OPEN_STEP` (no complete document yet), `WRITTEN_STEP` (awaiting review),
    `FAILED_STEP` (its last review failed), `PASSED_STEP` (ready to commit), `REFUSED_STEP` (to be
    closed) or `UNREVIEWED_STEP` (its review could not be made, `cause` says why, and it is ready to
    commit). `fixes` counts the revisions made, and `rewrites` the times the document was written
    again because it no longer matched its record. `digest` is the document's when the step was
    recorded. `review_path` is the current review's findings file, repo-relative, and `summary` the
    failed review's one line. `cause` is why the last attempt at the current step failed. `missed`
    holds the slugs reviews reported as missed, `reports` the instructions an agent reported instead
    of following, and `gaps` the parity gaps the writer reported, kept until the document is
    committed. `agent_out` is true from the hand-out of an agent that writes the document until its
    answer is accepted or the document is put back.
    """

    surveyed: str
    slug: str
    path: str
    step: str
    fixes: int
    rewrites: int
    digest: str | None
    review_path: str | None
    summary: str | None
    cause: str | None
    missed: tuple[str, ...]
    reports: tuple[str, ...]
    gaps: tuple[str, ...] = ()
    agent_out: bool = False


def docs_progress_path(repo_root: Path, state_dir: str, branch: str) -> Path:
    if not branch:
        raise ValueError("a walk's branch is empty")
    return (
        repo_root
        / state_dir
        / STATE_DIRECTORY
        / DOCS_PROGRESS_DIRECTORY
        / (quote(branch, safe="") + ".json")
    )


def describes(progress: TargetProgress, *, surveyed: str, target: DocsTarget) -> bool:
    return (progress.surveyed, progress.slug, progress.path) == (
        surveyed,
        target.slug,
        target.path,
    )


def document_digest(path: Path) -> str | None:
    """The SHA-256 of the file's bytes in lowercase hex. A symbolic link is followed."""
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def taken_back(repo_root: Path, record: TargetProgress) -> bool:
    """Whether the document holds `HEAD`'s bytes and no longer the text `record` describes."""
    path = repo_root / record.path
    digest = document_digest(path)
    if digest is None or digest == record.digest:
        return False
    return path.read_bytes() == committed_bytes(repo_root, record.path)


def document_fits(repo_root: Path, record: TargetProgress) -> bool:
    """Whether the document on disk still bears out `record`, whose step is past `OPEN_STEP`."""
    digest = document_digest(repo_root / record.path)
    if digest is None:
        return False
    if record.step == FAILED_STEP:
        return not taken_back(repo_root, record)
    return digest == record.digest


class DocsProgressStore:
    """Branch `branch`'s progress record."""

    def __init__(self, repo_root: Path, state_dir: str, branch: str) -> None:
        self._path = docs_progress_path(repo_root, state_dir, branch)
        self._refusals = RefusalStore(repo_root, state_dir, branch)

    def read(self) -> TargetProgress | None:
        try:
            raw = self._path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            return _decode(raw)
        except ValueError:
            return None

    def write(self, progress: TargetProgress) -> None:
        document = {_VERSION_KEY: _VERSION, **asdict(progress)}
        data = json.dumps(document).encode("utf-8")
        with self._refusals.lock():
            replace_file(self._path, data)

    def clear(self) -> None:
        with self._refusals.lock():
            self._path.unlink(missing_ok=True)


def _decode(raw: bytes) -> TargetProgress:
    document = json.loads(raw.decode("utf-8"))
    if not isinstance(document, dict):
        raise ValueError("the document is not an object")
    if set(document) != {_VERSION_KEY, *(field.name for field in fields(TargetProgress))}:
        raise ValueError("the document's keys are not the record's")
    version = document[_VERSION_KEY]
    if type(version) is not int or version != _VERSION:
        raise ValueError(f"the version is not {_VERSION}")
    step = _string(document["step"])
    if step not in _STEPS:
        raise ValueError("the step is unknown")
    fixes = document["fixes"]
    # A JSON `true` decodes to a `bool`, which is an `int` subclass.
    if type(fixes) is not int or fixes < 0:
        raise ValueError("fixes is not a count")
    rewrites = document["rewrites"]
    if type(rewrites) is not int or rewrites < 0:
        raise ValueError("rewrites is not a count")
    agent_out = document["agent_out"]
    if not isinstance(agent_out, bool):
        raise ValueError("agent_out is not a boolean")
    return TargetProgress(
        surveyed=_string(document["surveyed"]),
        slug=_string(document["slug"]),
        path=_string(document["path"]),
        step=step,
        fixes=fixes,
        rewrites=rewrites,
        digest=_optional_string(document["digest"]),
        review_path=_optional_string(document["review_path"]),
        summary=_optional_string(document["summary"]),
        cause=_optional_string(document["cause"]),
        missed=_strings(document["missed"]),
        reports=_strings(document["reports"]),
        gaps=_strings(document["gaps"]),
        agent_out=agent_out,
    )


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("a value is not a string")
    return value


def _optional_string(value: object) -> str | None:
    return None if value is None else _string(value)


def _strings(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ValueError("a value is not a list")
    return tuple(_string(item) for item in value)
