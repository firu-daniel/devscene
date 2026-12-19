"""Reads what the docs phase of a task run wrote, skipped and left open, from the committed
documentation target list `<state_dir>/docs_catalog/<branch>_doc_targets.md`.

The rule: `read_docs_targets` reads the list at `HEAD` and its `## Survey — task` section alone, up
to the next `## ` line or the end of the file. It is `NoDocsTargetList` when `HEAD` holds no list or
the list has no such section; otherwise the section's first `- result:` line decides:
- `none` is `NothingToDocument` with the text of the section's `- reason:` line;
- `targets` is `DocsTargets` over its entries, the lines opening `- [`: `[x]` a written document,
  `[ ]` an open target, `[-]` a `SkippedTarget` with the text of the `cause:` line under it. An
  entry is ``- [<mark>] `<slug>` · <new|update> · <path>``, and only a `[-]` entry may have the path
  `none`.
Anything else — no `- result:` line, another value, a malformed entry, a skipped entry with no
cause, `none` with no reason — is a `RecordError` naming the path and the problem.
`plugin/instructions/docs_phase_instructions.md` → `## The target list` writes every line form read
here. No bash reader of them exists. It reads values and decides no wording.

Deliberately not covered:
- A user-review round's section, which is not the task run's.
- The `surveyed` line, an entry's `reason` and `hints` lines, and a `cause` under an entry that is
  not skipped: none is checked.
- An entry under `result: none`, which is ignored.
- Why a run has no list: the cause is in the run log only.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from devscene_flow_host.records.branch_artifacts import DOCS_TARGETS
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.git_tracked import committed_text

TASK_SURVEY_HEADING: Final = "## Survey — task"
SECTION_PREFIX: Final = "## "
RESULT_PREFIX: Final = "- result:"
REASON_PREFIX: Final = "- reason:"
CAUSE_PREFIX: Final = "  - cause:"
ENTRY_PREFIX: Final = "- ["
RESULT_TARGETS: Final = "targets"
RESULT_NONE: Final = "none"
WRITTEN_MARK: Final = "x"
SKIPPED_MARK: Final = "-"
NO_PATH: Final = "none"
_ENTRY: Final = re.compile(
    r"- \[(?P<mark>[ x-])\] `(?P<slug>[^`]+)` · (?:new|update) · (?P<path>\S.*)"
)


@dataclass(frozen=True)
class SkippedTarget:
    slug: str
    cause: str


@dataclass(frozen=True)
class DocsTargets:
    written: int
    skipped: tuple[SkippedTarget, ...]
    open: int


@dataclass(frozen=True)
class NothingToDocument:
    reason: str


@dataclass(frozen=True)
class NoDocsTargetList:
    pass


def read_docs_targets(
    repo_root: Path, state_dir: str, branch: str
) -> DocsTargets | NothingToDocument | NoDocsTargetList:
    rel = DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
    text = committed_text(repo_root, rel)
    section = None if text is None else _task_section(text)
    if section is None:
        return NoDocsTargetList()
    path = repo_root / rel
    result = _value(section, RESULT_PREFIX)
    if result is None:
        raise RecordError(f"{path}: no '{RESULT_PREFIX}' line under '{TASK_SURVEY_HEADING}'")
    if result == RESULT_NONE:
        reason = _value(section, REASON_PREFIX)
        if not reason:
            raise RecordError(f"{path}: '{RESULT_PREFIX} {RESULT_NONE}' has no reason")
        return NothingToDocument(reason)
    if result != RESULT_TARGETS:
        raise RecordError(f"{path}: unknown result '{result}' under '{TASK_SURVEY_HEADING}'")
    return _targets(path, section)


def _task_section(text: str) -> list[str] | None:
    lines = [line.rstrip() for line in text.split("\n")]
    if TASK_SURVEY_HEADING not in lines:
        return None
    start = lines.index(TASK_SURVEY_HEADING) + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith(SECTION_PREFIX)),
        len(lines),
    )
    return lines[start:end]


def _value(lines: list[str], prefix: str) -> str | None:
    return next(
        (line.removeprefix(prefix).strip() for line in lines if line.startswith(prefix)), None
    )


def _targets(path: Path, section: list[str]) -> DocsTargets:
    starts = [index for index, line in enumerate(section) if line.startswith(ENTRY_PREFIX)]
    written = 0
    still_open = 0
    skipped: list[SkippedTarget] = []
    for start, end in zip(starts, [*starts[1:], len(section)], strict=True):
        line = section[start]
        match = _ENTRY.fullmatch(line)
        if match is None or (match["path"] == NO_PATH and match["mark"] != SKIPPED_MARK):
            raise RecordError(f"{path}: not a valid target entry: '{line}'")
        if match["mark"] == WRITTEN_MARK:
            written += 1
        elif match["mark"] == SKIPPED_MARK:
            cause = _value(section[start + 1 : end], CAUSE_PREFIX)
            if not cause:
                raise RecordError(f"{path}: the skipped target '{match['slug']}' has no cause")
            skipped.append(SkippedTarget(slug=match["slug"], cause=cause))
        else:
            still_open += 1
    return DocsTargets(written=written, skipped=tuple(skipped), open=still_open)
