"""Reads what the docs phase of one run wrote, skipped and left open, from the documentation
target list `<state_dir>/docs_catalog/<branch>_doc_targets.md`.

The rule: `parse_docs_targets` reads the list's `## Survey — <run>` section alone, up to the next
`## ` line or the end of the text. `run` is `TASK_RUN`, the default, or a user-review round's
`review_round_run`. It is `NoDocsTargetList` when the text has no such section; otherwise the
section's first `- result:` line decides:
- `none` is `NothingToDocument` with the text of the section's `- reason:` line;
- `targets` is `DocsTargets` over its entries, the lines opening `- [`: `[x]` a written document,
  `[ ]` an open target, `[-]` a `SkippedTarget` with the text of the `cause:` line under it. An
  entry is ``- [<mark>] `<slug>` · <new|update> · <path>``, and only a `[-]` entry may have the path
  `none`.
Anything else — no `- result:` line, another value, `targets` with no entry, a malformed entry, a
skipped entry with no cause, `none` with no reason — is a `RecordError` naming the path and the
problem, and, for a round, always the heading read.
`parse_docs_section` reads the same section entry by entry: `None` where `parse_docs_targets` is
`NoDocsTargetList` or `NothingToDocument`, and the same `RecordError` where it raises one.
`earlier_sections` gives every survey section before the first heading of `run`, in file order, and
every one of the text when `run` has none. Each is found by its position, so two under one heading
are both given; a malformed one is the `RecordError` `parse_docs_targets` raises for its run.
`read_docs_targets` is `parse_docs_targets` over the list at `HEAD`, and `NoDocsTargetList` when
`HEAD` holds none. `docs_list_text` is the text of the list on disk with its line endings kept,
`None` when the file is missing and a `RecordError` when it is not UTF-8. `has_survey_section` is
true when any line opens with `SURVEY_HEADING_PREFIX`, whichever run's section it heads.
Every line form read here is written by `plugin/instructions/docs_phase_instructions.md` →
`## The target list` or by `host/docs_target_list.py`. No bash reader of them exists. It reads
values and decides no wording.

Deliberately not covered:
- A section after `run`'s own: only `has_survey_section` sees it. One before it is read by
  `earlier_sections` alone; `DocsSection.follows_another` says only that there is one.
- Which run or round is the branch's current one: the caller names it.
- The `surveyed` line, an entry's `reason` and `hints` lines, and a `cause` under an entry that is
  not skipped: none is checked; `parse_docs_section` and `earlier_sections` give each as it stands,
  `""` when absent.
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

SURVEY_HEADING_PREFIX: Final = "## Survey — "
TASK_RUN: Final = "task"
TASK_SURVEY_HEADING: Final = f"{SURVEY_HEADING_PREFIX}{TASK_RUN}"
SECTION_PREFIX: Final = "## "
SURVEYED_PREFIX: Final = "- surveyed:"
RESULT_PREFIX: Final = "- result:"
REASON_PREFIX: Final = "- reason:"
ENTRY_REASON_PREFIX: Final = "  - reason:"
HINTS_PREFIX: Final = "  - hints:"
CAUSE_PREFIX: Final = "  - cause:"
ENTRY_PREFIX: Final = "- ["
RESULT_TARGETS: Final = "targets"
RESULT_NONE: Final = "none"
OPEN_MARK: Final = " "
WRITTEN_MARK: Final = "x"
SKIPPED_MARK: Final = "-"
NO_PATH: Final = "none"
_ENTRY: Final = re.compile(
    r"- \[(?P<mark>[ x-])\] `(?P<slug>[^`]+)` · (?P<action>new|update) · (?P<path>\S.*)"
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


@dataclass(frozen=True)
class DocsTarget:
    """`mark` is `OPEN_MARK`, `WRITTEN_MARK` or `SKIPPED_MARK`."""

    mark: str
    slug: str
    action: str
    path: str
    reason: str
    hints: str
    cause: str


@dataclass(frozen=True)
class DocsSection:
    """`follows_another` is true when another run's survey section stands before this one."""

    surveyed: str
    follows_another: bool
    targets: tuple[DocsTarget, ...]


@dataclass(frozen=True)
class SurveySection:
    """`line` is the index of the section's heading among the text's lines split at `"\\n"`;
    `targets` is `()` when the survey found nothing to document."""

    run: str
    line: int
    surveyed: str
    targets: tuple[DocsTarget, ...]


def review_round_run(number: int) -> str:
    return f"user_review round {number}"


def read_docs_targets(
    repo_root: Path, state_dir: str, branch: str, *, run: str = TASK_RUN
) -> DocsTargets | NothingToDocument | NoDocsTargetList:
    rel = DOCS_TARGETS.format(state_dir=state_dir, branch=branch)
    text = committed_text(repo_root, rel)
    if text is None:
        return NoDocsTargetList()
    return parse_docs_targets(text, repo_root / rel, run=run)


def docs_list_text(path: Path) -> str | None:
    try:
        # Bytes, because a text read would lose the list's `\r\n`.
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return None
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None


def parse_docs_targets(
    text: str, path: Path, *, run: str = TASK_RUN
) -> DocsTargets | NothingToDocument | NoDocsTargetList:
    section = _parse(text, path, run)
    if not isinstance(section, DocsSection):
        return section
    marks = [target.mark for target in section.targets]
    return DocsTargets(
        written=marks.count(WRITTEN_MARK),
        skipped=tuple(
            SkippedTarget(slug=target.slug, cause=target.cause)
            for target in section.targets
            if target.mark == SKIPPED_MARK
        ),
        open=marks.count(OPEN_MARK),
    )


def parse_docs_section(text: str, path: Path, *, run: str = TASK_RUN) -> DocsSection | None:
    section = _parse(text, path, run)
    return section if isinstance(section, DocsSection) else None


def earlier_sections(text: str, path: Path, *, run: str = TASK_RUN) -> tuple[SurveySection, ...]:
    lines = _stripped_lines(text)
    own_heading = f"{SURVEY_HEADING_PREFIX}{run}"
    end = lines.index(own_heading) if own_heading in lines else len(lines)
    return tuple(
        _survey_section(lines, position, path)
        for position in range(end)
        if lines[position].startswith(SURVEY_HEADING_PREFIX)
    )


def has_survey_section(text: str) -> bool:
    return _holds_survey_heading(text.split("\n"))


def _parse(text: str, path: Path, run: str) -> DocsSection | NothingToDocument | NoDocsTargetList:
    lines = _stripped_lines(text)
    heading = f"{SURVEY_HEADING_PREFIX}{run}"
    if heading not in lines:
        return NoDocsTargetList()
    position = lines.index(heading)
    targets = _targets_at(lines, position, path)
    if isinstance(targets, NothingToDocument):
        return targets
    return DocsSection(
        surveyed=_surveyed_at(lines, position),
        follows_another=_holds_survey_heading(lines[:position]),
        targets=targets,
    )


def _survey_section(lines: list[str], position: int, path: Path) -> SurveySection:
    targets = _targets_at(lines, position, path)
    return SurveySection(
        run=lines[position].removeprefix(SURVEY_HEADING_PREFIX),
        line=position,
        surveyed=_surveyed_at(lines, position),
        targets=() if isinstance(targets, NothingToDocument) else targets,
    )


def _targets_at(
    lines: list[str], position: int, path: Path
) -> tuple[DocsTarget, ...] | NothingToDocument:
    heading = lines[position]
    section = _section_under(lines, position)
    # The task run's messages keep their wording; a round's says which of the sections it means.
    where = "" if heading == TASK_SURVEY_HEADING else f", in '{heading}'"
    result = _value(section, RESULT_PREFIX)
    if result is None:
        raise RecordError(f"{path}: no '{RESULT_PREFIX}' line under '{heading}'")
    if result == RESULT_NONE:
        reason = _value(section, REASON_PREFIX)
        if not reason:
            raise RecordError(f"{path}: '{RESULT_PREFIX} {RESULT_NONE}' has no reason{where}")
        return NothingToDocument(reason)
    if result != RESULT_TARGETS:
        raise RecordError(f"{path}: unknown result '{result}' under '{heading}'")
    return _entries(path, section, where)


def _surveyed_at(lines: list[str], position: int) -> str:
    return _value(_section_under(lines, position), SURVEYED_PREFIX) or ""


def _stripped_lines(text: str) -> list[str]:
    return [line.rstrip() for line in text.split("\n")]


def _holds_survey_heading(lines: list[str]) -> bool:
    return any(line.startswith(SURVEY_HEADING_PREFIX) for line in lines)


def _section_under(lines: list[str], heading: int) -> list[str]:
    start = heading + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith(SECTION_PREFIX)),
        len(lines),
    )
    return lines[start:end]


def _value(lines: list[str], prefix: str) -> str | None:
    return next(
        (line.removeprefix(prefix).strip() for line in lines if line.startswith(prefix)), None
    )


def _entries(path: Path, section: list[str], where: str) -> tuple[DocsTarget, ...]:
    starts = [index for index, line in enumerate(section) if line.startswith(ENTRY_PREFIX)]
    if not starts:
        raise RecordError(f"{path}: no entry under '{RESULT_PREFIX} {RESULT_TARGETS}'{where}")
    return tuple(
        _entry(path, section[start:end], where)
        for start, end in zip(starts, [*starts[1:], len(section)], strict=True)
    )


def _entry(path: Path, lines: list[str], where: str) -> DocsTarget:
    match = _ENTRY.fullmatch(lines[0])
    if match is None or (match["path"] == NO_PATH and match["mark"] != SKIPPED_MARK):
        raise RecordError(f"{path}: not a valid target entry: '{lines[0]}'{where}")
    cause = _value(lines, CAUSE_PREFIX) or ""
    if match["mark"] == SKIPPED_MARK and not cause:
        raise RecordError(f"{path}: the skipped target '{match['slug']}' has no cause{where}")
    return DocsTarget(
        mark=match["mark"],
        slug=match["slug"],
        action=match["action"],
        path=match["path"],
        reason=_value(lines, ENTRY_REASON_PREFIX) or "",
        hints=_value(lines, HINTS_PREFIX) or "",
        cause=cause,
    )
