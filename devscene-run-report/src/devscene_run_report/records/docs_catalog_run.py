"""Reads the facts a docs catalog run's section of the run summary reports, and refuses a run that
is not finished.

The rule: `require_finished_checklist` raises a `RecordError` with a one-line cause for the first of
these that holds: `phases.docs` is not `true`; the branch's checklist is not committed at `HEAD`;
`HEAD`'s holds no entry; an entry is open in `HEAD`'s text, then in the copy on disk. A checklist
missing on disk is judged by `HEAD`'s alone.

`read_docs_catalog_run` fills each `DocsCatalogRun` field from its own sources only, through
`phase_ledger.guarded`, so one bad source never blanks another field. What the run itself did is
read through `records/docs_catalog_scope.py` alone. Each line form read, and its writer:
- a checklist entry is `devscene_flow_host.records.docs_checklist` → `checklist_entries`'s.
  `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Checklist entry format
  (parse contract)` gives its shape; the driver's document commit, or `## Per-entry loop` step 5
  there for the session of a flow typed in a terminal, ticks it.
- a needs-review entry is one line of `DOCS_NEEDS_REVIEW`, which `devscene_flow_host`'s
  `host/docs_files.py` → `append_needs_review` writes for the driver, and `## Per-entry loop` steps
  1 to 3 and `## Final entry — INDEX` for a terminal session.
- a parity gap is a `- ` or `* ` line under a `## <slug>` heading of `DOCS_PARITY_GAPS`, which
  `host/docs_files.py` → `append_parity_gaps` writes for the driver, and `## Per-entry loop` step 4
  for a terminal session.
- a dispatch addition is a heading of `<state_dir>/dispatch_additions/<branch>.md` opening with the
  docs loop's heartbeat, `[docs · `, which a terminal session writes by
  `plugin/instructions/dispatch_discipline_instructions.md` → `## The entry format`. A task run's
  and a round's blocks in the same file open otherwise.
The checklist's box form has a bash reader, `cli/templates/scripts/lib/harness-run-lib.sh` →
`hr_run_ledger_state`; no bash reader of the others exists. It reads values and decides no wording.

Deliberately not covered:
- Two checklist entries with one key: they are written, or not, together.
- A needs-review entry a terminal session wrapped over several lines: each line is an entry.
- An entry ticked in a commit that neither held it open before nor names its document, which counts
  as ticked before the run.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import (
    DOCS_CHECKLIST,
    DOCS_NEEDS_REVIEW,
    DOCS_PARITY_GAPS,
)
from devscene_flow_host.records.config import CONFIG_FILENAME, HarnessConfig
from devscene_flow_host.records.docs_checklist import checklist_entries, checklist_text
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text
from devscene_flow_host.records.text import one_line

from devscene_run_report.records.docs_catalog_scope import CatalogScope, added_lines
from devscene_run_report.records.phase_ledger import NotEnabled, Unreadable, guarded
from devscene_run_report.records.task_run_review import (
    DISPATCH_ADDITIONS_DIRECTORY,
    Delivery,
    DispatchAdditions,
    read_delivery,
)

DOCS_PHASE: Final = "docs"
PARITY_PHASE: Final = "parity"
DOCS_BLOCK_HEADING: Final = "## [docs · "
_ITEM_MARKER: Final = "- "
_GAP_MARKERS: Final = (_ITEM_MARKER, "* ")


@dataclass(frozen=True)
class CatalogDocuments:
    """`total` is the entries of `HEAD`'s checklist, `written` those this run ticked, and `already`
    the rest."""

    written: int
    total: int
    already: int


@dataclass(frozen=True)
class RegisterEntries:
    """`entries` is what this run recorded and `HEAD`'s file still holds, each without its list
    marker; `gone` is how many more it recorded; `path` is the repo-relative file."""

    entries: tuple[str, ...]
    gone: int
    path: str


@dataclass(frozen=True)
class DocsCatalogRun:
    documents: CatalogDocuments | Unreadable
    needs_review: RegisterEntries | Unreadable
    parity_gaps: RegisterEntries | NotEnabled | Unreadable
    dispatch_additions: DispatchAdditions | Unreadable
    delivery: Delivery | Unreadable


def require_finished_checklist(repo_root: Path, config: HarnessConfig, branch: str) -> None:
    if config.phases[DOCS_PHASE] is not True:
        raise RecordError(f"`phases.{DOCS_PHASE}` is not `true` in {CONFIG_FILENAME}")
    rel = DOCS_CHECKLIST.format(state_dir=config.state_dir, branch=branch)
    committed = _committed_checklist(repo_root, rel)
    if not checklist_entries(committed):
        raise RecordError(f"{rel}: holds no entry at HEAD")
    _refuse_open_entry(rel, committed, "at HEAD")
    on_disk = checklist_text(repo_root / rel)
    if on_disk is not None:
        _refuse_open_entry(rel, on_disk, "on disk")


def read_docs_catalog_run(repo_root: Path, config: HarnessConfig, branch: str) -> DocsCatalogRun:
    scope = CatalogScope(repo_root, config, branch)
    return DocsCatalogRun(
        documents=guarded(lambda: _documents(scope, config.state_dir)),
        needs_review=guarded(lambda: _needs_review(scope, config.state_dir)),
        parity_gaps=guarded(lambda: _parity_gaps(scope, config)),
        dispatch_additions=guarded(
            lambda: _dispatch_additions(repo_root, config.state_dir, branch)
        ),
        delivery=guarded(lambda: read_delivery(repo_root, config.default_branch, branch)),
    )


def _committed_checklist(repo_root: Path, rel: str) -> str:
    text = committed_text(repo_root, rel)
    if text is None:
        raise RecordError(f"{rel}: not committed at HEAD")
    return text


def _refuse_open_entry(rel: str, text: str, where: str) -> None:
    for entry in checklist_entries(text):
        if not entry.ticked:
            named = one_line(" · ".join(entry.key))
            raise RecordError(f"{rel}: the entry '{named}' is open {where}")


def _documents(scope: CatalogScope, state_dir: str) -> CatalogDocuments:
    rel = DOCS_CHECKLIST.format(state_dir=state_dir, branch=scope.branch)
    ticked_here: set[tuple[str, ...]] = set()
    for commit in scope.commits:
        before = _ticks(scope.text_before(commit, rel))
        for key, ticked in _ticks(scope.text_after(commit, rel)).items():
            # A malformed entry's key names no document.
            added = key not in before and len(key) > 1 and key[1] in commit.paths
            if ticked and (added or before.get(key) is False):
                ticked_here.add(key)
    entries = checklist_entries(_committed_checklist(scope.repo_root, rel))
    written = sum(1 for entry in entries if entry.key in ticked_here)
    return CatalogDocuments(written=written, total=len(entries), already=len(entries) - written)


def _ticks(text: str) -> Mapping[tuple[str, ...], bool]:
    return {entry.key: entry.ticked for entry in checklist_entries(text)}


def _needs_review(scope: CatalogScope, state_dir: str) -> RegisterEntries:
    rel = DOCS_NEEDS_REVIEW.format(state_dir=state_dir)
    lines = added_lines(scope, rel)
    entries = tuple(line.removeprefix(_ITEM_MARKER) for line in lines.held)
    return RegisterEntries(entries=entries, gone=lines.gone, path=rel)


def _parity_gaps(scope: CatalogScope, config: HarnessConfig) -> RegisterEntries | NotEnabled:
    if config.phases[PARITY_PHASE] is not True:
        return NotEnabled(PARITY_PHASE)
    rel = DOCS_PARITY_GAPS.format(state_dir=config.state_dir)
    lines = added_lines(scope, rel, sectioned=True, starting=_GAP_MARKERS)
    entries = tuple(line[len(_ITEM_MARKER) :] for line in lines.held)
    return RegisterEntries(entries=entries, gone=lines.gone, path=rel)


def _dispatch_additions(repo_root: Path, state_dir: str, branch: str) -> DispatchAdditions:
    rel = f"{state_dir}/{DISPATCH_ADDITIONS_DIRECTORY}/{branch}.md"
    text = committed_text(repo_root, rel) or ""
    count = sum(1 for line in text.split("\n") if line.startswith(DOCS_BLOCK_HEADING))
    return DispatchAdditions(count=count, path=rel if count else None)
