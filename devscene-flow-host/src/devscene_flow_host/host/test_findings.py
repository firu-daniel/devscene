"""`read_test_findings`, the findings one interactive test's index lists, and `merged_index_text`,
the text of a failed round's merged index.

The rule: the merged index has the form
`plugin/instructions/plan_orchestration_instructions_core.md` →
`### E.2 Aggregate the per-test returns into the round verdict and index` gives it, and a test's
index the one `plugin/agents/qa-tester.md` → `### 2. Some tests fail` gives it. No bash reader of a
test's index exists.
- The entries are read by `records/readiness.py` and a finding's group by `records/fix_severity.py`.
  Entries and `### K. Title` headings pair one to one by number. A finding's pointer is the first
  line under its heading that is not blank.
- A pointer's target is resolved by `records/finding_files.py`, to a file inside the round's folder.
- An entry with no heading in a group, a heading with no entry, a number used twice, a missing
  pointer, a pointer to anything else, a file the commit wrapper could not read back from the
  merged index (`is_readable_path`), and an index with no finding are each a `RecordError` naming
  the index.
- The merged findings are numbered from 1, ordered by group, Must Fix first, then by test number,
  then as the tester listed them. This differs from the core, whose session chooses a "recommended
  ship order": here the order is fixed.
- An entry's text, with its layer tag, is carried over byte for byte. Its pointer line is written
  from the resolved file, `→ [<file name>](<folder name>/<path below the folder>)`, whatever form
  the tester used, so that `ucl_detail_file` finds each one.
- Only the indices of the round's `FAIL` results are read, never what else the folder holds.
- A blocked test's cause is agent text, so it is flattened to one encodable line and passed through
  `clean`, the caller's machine-path cleaner. `records/blocked_tests.py` owns the list's wording.
- The fixed text is `test_round_templates/merged_index.md`, its tokens replaced in one pass.

Deliberately not covered:
- Writing and committing the merged index, and whether the round failed. A round with no `FAIL` is a
  `ValueError`.
- The content of a finding file, and whether an entry has a layer tag.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from importlib.resources import files
from pathlib import Path
from typing import Final

from devscene_flow_host.host.loop_prompts import FAIL_OUTCOME, PASS_OUTCOME, render_loop_template
from devscene_flow_host.host.test_results import BLOCKED_OUTCOME, RoundResults
from devscene_flow_host.records.blocked_tests import blocked_list
from devscene_flow_host.records.errors import RecordError
from devscene_flow_host.records.finding_files import (
    is_readable_path,
    pointed_file,
    pointer_target,
)
from devscene_flow_host.records.fix_severity import FixSeverity, read_fix_severity
from devscene_flow_host.records.readiness import READINESS_HEADING, read_readiness
from devscene_flow_host.records.text import encodable_line
from devscene_flow_host.records.ui_test_rounds import test_index_path

TEST_ROUND_TEMPLATE_DIRECTORY: Final = "test_round_templates"
MERGED_INDEX_TEMPLATE: Final = "merged_index.md"

_FINDING_WORD: Final = "Finding"
_GROUPS: Final[tuple[tuple[FixSeverity, str], ...]] = (
    ("must", "## Must Fix"),
    ("should", "## Should Fix"),
    ("nice", "## Nice to Have"),
)
_HEADING: Final = re.compile(r"### (?P<number>[0-9]+)\. (?P<title>.+)")


@dataclass(frozen=True)
class TestFinding:
    """`entry` is the readiness entry's text after its dash, the layer tag included; `file` is the
    repo-relative path of the finding file its pointer names."""

    title: str
    entry: str
    group: FixSeverity
    file: str


def read_test_findings(repo_root: Path, index: str) -> tuple[TestFinding, ...]:
    """The findings of the repo-relative `index`, in the order of its readiness entries."""
    path = repo_root / index
    numbers = [entry.id for entry in read_readiness(path) if entry.word == _FINDING_WORD]
    if not numbers:
        raise RecordError(f"{path}: lists no finding")
    lines = path.read_bytes().decode("utf-8").split("\n")
    headings = _headings(path, lines)
    for number in numbers:
        if numbers.count(number) > 1:
            raise RecordError(f"{path}: lists Finding {number} twice")
    for number in headings:
        if number not in numbers:
            raise RecordError(f"{path}: the heading '### {number}.' has no readiness entry")
    section = lines[lines.index(READINESS_HEADING) + 1 :]
    findings: list[TestFinding] = []
    for number in numbers:
        group = read_fix_severity(path, number)
        if number not in headings or group is None:
            raise RecordError(f"{path}: Finding {number} has no heading in a severity group")
        title, position = headings[number]
        pointer = next((line for line in lines[position + 1 :] if line.strip()), "")
        findings.append(
            TestFinding(
                title=title,
                entry=_entry_text(section, number),
                group=group,
                file=_finding_file(repo_root, index, number, pointer),
            )
        )
    return tuple(findings)


def merged_index_text(
    repo_root: Path,
    state_dir: str,
    branch: str,
    held: RoundResults,
    *,
    today: date,
    clean: Callable[[str], str],
) -> str:
    failed = _tests(held, FAIL_OUTCOME)
    if not failed:
        raise ValueError(f"round {held.round} has no failed test")
    found = [
        finding
        for test in failed
        for finding in read_test_findings(
            repo_root, test_index_path(state_dir, branch, held.round, test)
        )
    ]
    # The parent of the round's folder, which every pointer is written from.
    rounds = Path(test_index_path(state_dir, branch, held.round, failed[0])).parent.parent
    entries: list[str] = []
    groups: list[str] = []
    for group, heading in _GROUPS:
        blocks: list[str] = []
        for finding in found:
            if finding.group != group:
                continue
            number = len(entries) + 1
            entries.append(f"{number}. [ ] **{_FINDING_WORD} {number}** — {finding.entry}")
            file = Path(finding.file)
            target = file.relative_to(rounds).as_posix()
            blocks.append(f"### {number}. {finding.title}\n→ [{file.name}]({target})")
        if blocks:
            groups.append("\n\n".join([heading, *blocks]))
    blocked = [
        (test, clean(encodable_line(held.results[test].cause or "")).strip())
        for test in _tests(held, BLOCKED_OUTCOME)
    ]
    values = {
        "branch": branch,
        "date": today.isoformat(),
        "round": str(held.round),
        "passed": str(len({*held.passed, *_tests(held, PASS_OUTCOME)})),
        "failed": str(len(failed)),
        "blocked": str(len(blocked)),
        "blocked_tests": blocked_list(blocked),
        "entries": "\n".join(entries),
        "groups": "\n\n".join(groups),
    }
    return render_loop_template(_template(), values) + "\n"


def _template() -> str:
    directory = files("devscene_flow_host.host") / TEST_ROUND_TEMPLATE_DIRECTORY
    return (directory / MERGED_INDEX_TEMPLATE).read_bytes().decode("utf-8").removesuffix("\n")


def _tests(held: RoundResults, outcome: str) -> list[int]:
    return sorted(test for test, result in held.results.items() if result.outcome == outcome)


def _headings(path: Path, lines: list[str]) -> dict[str, tuple[str, int]]:
    found: dict[str, tuple[str, int]] = {}
    for position, line in enumerate(lines):
        match = _HEADING.fullmatch(line)
        if match is None:
            continue
        if match["number"] in found:
            raise RecordError(f"{path}: has the heading '### {match['number']}.' twice")
        found[match["number"]] = (match["title"], position)
    return found


def _entry_text(section: list[str], number: str) -> str:
    # `ReadinessEntry` holds the title and the layers parsed, not the bytes the tester wrote.
    entry = re.compile(
        rf"[0-9]+\. \[[ x]\] \*\*{_FINDING_WORD} {re.escape(number)}\*\* — (.*)", re.DOTALL
    )
    return next(match[1] for line in section if (match := entry.fullmatch(line)) is not None)


def _finding_file(repo_root: Path, index: str, number: str, pointer: str) -> str:
    path = repo_root / index
    target = pointer_target(pointer)
    if target is None:
        raise RecordError(f"{path}: Finding {number} has no pointer line under its heading")
    file = pointed_file(repo_root, index, target)
    if file is None:
        raise RecordError(
            f"{path}: Finding {number} points to '{target}', no file in the round's folder"
        )
    below = Path(file).relative_to(Path(index).parent).as_posix()
    if not is_readable_path(below):
        raise RecordError(
            f"{path}: Finding {number} points to '{below}', a file name the commit wrapper cannot "
            "read back"
        )
    return file
