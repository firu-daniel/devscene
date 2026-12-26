"""Reads a user-review finding's severity from its fix-plan index, and its commit type from its
finding file.

The rule: `read_fix_severity` reads as `cli/templates/scripts/lib/unit-commit-lib.sh` →
`ucl_severity` does: the severity of the section the first line opening `### <finding_id>. ` sits
under, the section opened by a line that is `## Must Fix`, `## Should Fix` or `## Nice to Have`,
alone or followed by a space and more text; any other line opening `## ` closes it, a trailing CR
included, as it is there. A pointer under no such section, and no pointer, are both `None`.
`read_commit_type` reads the first line that is exactly `**Commit type:** refactor` or
`**Commit type:** chore`, a trailing CR stripped, and is `None` with no such line; no bash reader of
that line exists. In both, an absent file and text that is not UTF-8 are each a `RecordError`.

Deliberately not checked:
- Which severity takes a commit type, and what a missing one becomes: `host/entry_loop.py`'s.
- An `OSError` other than a missing file: it propagates.
"""

from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, TypeAlias

from devscene_flow_host.records.errors import RecordError

FixSeverity: TypeAlias = Literal["must", "should", "nice"]
CommitType: TypeAlias = Literal["refactor", "chore"]

_SEVERITY_HEADINGS: Final[Mapping[str, FixSeverity]] = MappingProxyType(
    {"## Must Fix": "must", "## Should Fix": "should", "## Nice to Have": "nice"}
)
_COMMIT_TYPE_LINES: Final[Mapping[str, CommitType]] = MappingProxyType(
    {"**Commit type:** refactor": "refactor", "**Commit type:** chore": "chore"}
)


def read_fix_severity(index: Path, finding_id: str) -> FixSeverity | None:
    severity: FixSeverity | None = None
    for line in _lines(index, "fix-plan index"):
        if line.startswith("## "):
            severity = _section_severity(line)
        elif line.startswith(f"### {finding_id}. "):
            return severity
    return None


def read_commit_type(detail: Path) -> CommitType | None:
    for line in _lines(detail, "finding file"):
        commit_type = _COMMIT_TYPE_LINES.get(line.removesuffix("\r"))
        if commit_type is not None:
            return commit_type
    return None


def _section_severity(line: str) -> FixSeverity | None:
    for heading, severity in _SEVERITY_HEADINGS.items():
        if line == heading or line.startswith(f"{heading} "):
            return severity
    return None


def _lines(path: Path, noun: str) -> list[str]:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise RecordError(f"the {noun} '{path}' does not exist") from None
    try:
        return raw.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        raise RecordError(f"{path}: not UTF-8 text") from None
