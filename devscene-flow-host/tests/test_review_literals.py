"""The rule this file exists to enforce: four strings each review driver row states in host code
and package data stay byte-equal to the plugin documents that own them, for both rows —
`host/loop_rows.py` → `CODE_REVIEW_ROW` against `plugin/agents/branch-reviewer.md` and the core's
`### B.2 Meta-review the review plan`, and `SKEPTIC_REVIEW_ROW` against
`plugin/agents/skeptic-reviewer.md` and the core's `### C2.2 Meta-review the skeptic review`.

Per row:
1. The row's `generator.questions_origin` occurs backticked in
   `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every
   one parks`, and in the sentence of
   `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2` → (a)
   that keeps such a pair away from every writer dispatch.
2. `records/review_park.py` → `REVIEW_PARK_PREFIX` + `<index path>` occurs in the core's same
   section, the string its lookup is run for, on a line naming the row's own index placeholder.
3. `host/loop_templates/review_revision.md`, rendered with the row's values, occurs in the row's
   meta-review heading of the core.
4. `host/loop_templates/review_answers.md`, rendered the same way, equals the fenced line under
   the row's reviewer agent → **Re-dispatch with answers.**; its text before ` Park answer:` is a
   line of the core's `## Review questions` answer block; and `records/review_park.py` →
   `PARK_ANSWER_CONSUMED_PREFIX` occurs in that agent paragraph.

This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
permits: no behavioural test starts a session that reads the plugin corpus. Each owner document is
read once, as read-only input, from this checkout; each agreement also runs on an in-memory copy
of its owner text with the literal changed by one character, so no case passes vacuously. A
mismatch is fixed in the copy that drifted, never here.

Deliberately not covered:
- Whether a live reviewer or orchestrator session follows the route these strings name.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

import pytest

from devscene_flow_host.host.entry_loop import LoopRow
from devscene_flow_host.host.loop_prompts import (
    REVIEW_ANSWERS_TEMPLATE,
    REVIEW_REVISION_TEMPLATE,
    loop_template,
    render_loop_template,
)
from devscene_flow_host.host.loop_rows import CODE_REVIEW_ROW, SKEPTIC_REVIEW_ROW
from devscene_flow_host.records.review_park import (
    PARK_ANSWER_CONSUMED_PREFIX,
    REVIEW_PARK_PREFIX,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_CORE = "plugin/instructions/plan_orchestration_instructions_core.md"
_AUTONOMOUS = "plugin/instructions/task_plan_writing_instructions_autonomous.md"
_BRANCH_REVIEWER = "plugin/agents/branch-reviewer.md"
_SKEPTIC_REVIEWER = "plugin/agents/skeptic-reviewer.md"

_QUESTIONS_HEADING = "## Review questions — every one parks"
_B2_HEADING = "### B.2 Meta-review the review plan"
_C22_HEADING = "### C2.2 Meta-review the skeptic review"
_OVERRIDE_2_HEADING = "## Override 2 — resumability"
_OVERRIDE_2A_LEAD = "- **(a) "
_EXCLUSION_MARK = "is NOT appended to any writer dispatch"
_REDISPATCH_LEAD = "**Re-dispatch with answers.**"
_PARK_ANSWER_CLAUSE = " Park answer:"
_PARK_LINE = REVIEW_PARK_PREFIX + "<index path>"


@dataclass(frozen=True)
class _Row:
    name: str
    loop_row: LoopRow
    reviewer: str
    revision_heading: str
    render_values: Mapping[str, str]


_CODE = _Row(
    name="CODE_REVIEW_ROW",
    loop_row=CODE_REVIEW_ROW,
    reviewer=_BRANCH_REVIEWER,
    revision_heading=_B2_HEADING,
    render_values={
        "review_noun": "code-review",
        "index_path": "<code_review_path>",
        "findings_dir": "<code_review_findings_dir>",
        "findings_file": "<findings_file>",
        "park_pairs": "<question_file> + <answer_file>",
    },
)

_SKEPTIC = _Row(
    name="SKEPTIC_REVIEW_ROW",
    loop_row=SKEPTIC_REVIEW_ROW,
    reviewer=_SKEPTIC_REVIEWER,
    revision_heading=_C22_HEADING,
    render_values={
        "review_noun": "skeptic-review",
        "index_path": "<skeptic_review_path>",
        "findings_dir": "<skeptic_review_findings_dir>",
        "findings_file": "<findings_file>",
        "park_pairs": "<question_file> + <answer_file>",
    },
)

_ROWS: list[_Row] = [_CODE, _SKEPTIC]

Texts = Mapping[str, str]


def _read_owners() -> dict[str, str]:
    return {
        relative: (_REPO_ROOT / relative).read_text(encoding="utf-8")
        for relative in (_CORE, _AUTONOMOUS, _BRANCH_REVIEWER, _SKEPTIC_REVIEWER)
    }


_OWNERS = _read_owners()


class _Missing(Exception):
    pass


def _heading_level(line: str) -> int:
    marks = len(line) - len(line.lstrip("#"))
    return marks if marks and line[marks : marks + 1] == " " else 0


def _section(text: str, heading: str, relative: str) -> str:
    """The lines from `heading` to the next heading of the same or a higher level, fences
    skipped."""
    lines = text.splitlines()
    level = _heading_level(heading)
    start: int | None = None
    fenced = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if start is None:
            if line == heading:
                start = index
            continue
        found = _heading_level(line)
        if found and found <= level:
            return "\n".join(lines[start:index])
    if start is None:
        raise _Missing(f"{relative}: heading {heading!r} not found")
    return "\n".join(lines[start:])


def _paragraph(text: str, lead: str, relative: str) -> str:
    """From the line opening `lead` to the next bold-lead line, bold-lead bullet or heading, fences
    skipped."""
    lines = text.splitlines()
    start: int | None = None
    fenced = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if start is None:
            if line.startswith(lead):
                start = index
            continue
        if _heading_level(line) or line.startswith(("**", "- **")):
            return "\n".join(lines[start:index])
    if start is None:
        raise _Missing(f"{relative}: paragraph {lead!r} not found")
    return "\n".join(lines[start:])


def _fenced_lines(text: str) -> list[str]:
    inside: list[str] = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            inside.append(line)
    return inside


def _origin(row: _Row) -> str:
    generator = row.loop_row.generator
    assert generator is not None, f"host/loop_rows.py: {row.name} has no generator"
    origin = generator.questions_origin
    assert origin is not None, f"host/loop_rows.py: {row.name}'s generator has no questions_origin"
    return origin


def _agreement_1(row: _Row, texts: Texts) -> list[str]:
    origin = f"`{_origin(row)}`"
    found: list[str] = []
    try:
        if origin not in _section(texts[_CORE], _QUESTIONS_HEADING, _CORE):
            found.append(
                f"host/loop_rows.py {row.name} questions_origin {origin} not in {_CORE} → "
                f"{_QUESTIONS_HEADING}"
            )
    except _Missing as missing:
        found.append(str(missing))
    try:
        override = _section(texts[_AUTONOMOUS], _OVERRIDE_2_HEADING, _AUTONOMOUS)
        bullet = _paragraph(override, _OVERRIDE_2A_LEAD, _AUTONOMOUS)
        sentences = [
            sentence
            for sentence in bullet.split("**")
            if _EXCLUSION_MARK in sentence and "origin" in sentence
        ]
        if not any(origin in sentence for sentence in sentences):
            found.append(
                f"host/loop_rows.py {row.name} questions_origin {origin} not in {_AUTONOMOUS} → "
                f"{_OVERRIDE_2_HEADING} → (a)'s exclusion sentence"
            )
    except _Missing as missing:
        found.append(str(missing))
    return found


def _agreement_2(row: _Row, texts: Texts) -> list[str]:
    index = row.render_values["index_path"]
    try:
        section = _section(texts[_CORE], _QUESTIONS_HEADING, _CORE)
    except _Missing as missing:
        return [str(missing)]
    if not any(_PARK_LINE in line and index in line for line in section.splitlines()):
        return [
            f"records/review_park.py {_PARK_LINE!r} not on a line naming {index} in {_CORE} → "
            f"{_QUESTIONS_HEADING} ({row.name})"
        ]
    return []


def _agreement_3(row: _Row, texts: Texts) -> list[str]:
    rendered = render_loop_template(loop_template(REVIEW_REVISION_TEMPLATE), row.render_values)
    try:
        if rendered not in _section(texts[_CORE], row.revision_heading, _CORE):
            return [
                f"host/loop_templates/{REVIEW_REVISION_TEMPLATE} rendered for {row.name} "
                f"{rendered!r} not in {_CORE} → {row.revision_heading}"
            ]
    except _Missing as missing:
        return [str(missing)]
    return []


def _agreement_4(row: _Row, texts: Texts) -> list[str]:
    rendered = render_loop_template(loop_template(REVIEW_ANSWERS_TEMPLATE), row.render_values)
    template = f"host/loop_templates/{REVIEW_ANSWERS_TEMPLATE} rendered for {row.name}"
    found: list[str] = []
    try:
        paragraph = _paragraph(texts[row.reviewer], _REDISPATCH_LEAD, row.reviewer)
        fenced = _fenced_lines(paragraph)
        if fenced != [rendered]:
            found.append(
                f"{template} {rendered!r} != the fenced line {fenced!r} under "
                f"{row.reviewer} → {_REDISPATCH_LEAD}"
            )
        if PARK_ANSWER_CONSUMED_PREFIX not in paragraph:
            found.append(
                f"records/review_park.py {PARK_ANSWER_CONSUMED_PREFIX!r} not in "
                f"{row.reviewer} → {_REDISPATCH_LEAD}"
            )
    except _Missing as missing:
        found.append(str(missing))
    head, clause, _ = rendered.partition(_PARK_ANSWER_CLAUSE)
    if not clause:
        found.append(f"{template} {rendered!r} carries no {_PARK_ANSWER_CLAUSE!r}")
    try:
        section = _section(texts[_CORE], _QUESTIONS_HEADING, _CORE)
        if head not in (line.strip() for line in _fenced_lines(section)):
            found.append(
                f"{template} {head!r} is not a line of {_CORE} → "
                f"{_QUESTIONS_HEADING}'s answer block"
            )
    except _Missing as missing:
        found.append(str(missing))
    return found


Agreement = Callable[[_Row, Texts], list[str]]

_ROW_PARAMS = [pytest.param(row, id=row.name) for row in _ROWS]


@pytest.mark.parametrize("row", _ROW_PARAMS)
def test_1_the_questions_origin_is_the_cores_and_override_2as(row: _Row) -> None:
    assert _agreement_1(row, _OWNERS) == []


@pytest.mark.parametrize("row", _ROW_PARAMS)
def test_2_the_review_park_line_is_the_cores(row: _Row) -> None:
    assert _agreement_2(row, _OWNERS) == []


@pytest.mark.parametrize("row", _ROW_PARAMS)
def test_3_the_revision_prompt_is_the_meta_review_headings(row: _Row) -> None:
    assert _agreement_3(row, _OWNERS) == []


@pytest.mark.parametrize("row", _ROW_PARAMS)
def test_4_the_answers_prompt_is_the_reviewers_and_the_cores(row: _Row) -> None:
    assert _agreement_4(row, _OWNERS) == []


# Each owner literal below is written from the plugin document, with one character changed.
_MUTATIONS: list[tuple[str, _Row, Agreement, str, str, str]] = [
    (
        "code-1-core",
        _CODE,
        _agreement_1,
        _CORE,
        "`Phase B review questions`",
        "`Phase B review questionz`",
    ),
    (
        "code-1-override-2a",
        _CODE,
        _agreement_1,
        _AUTONOMOUS,
        "`Phase B review questions`",
        "`Phase B review questionz`",
    ),
    (
        "code-2-core",
        _CODE,
        _agreement_2,
        _CORE,
        "Review park: <index path>",
        "Review park; <index path>",
    ),
    (
        "code-2-core-index",
        _CODE,
        _agreement_2,
        _CORE,
        "repo-relative `<code_review_path>`",
        "repo-relative `<code_review_pathz>`",
    ),
    (
        "code-3-b2",
        _CODE,
        _agreement_3,
        _CORE,
        "per-finding files in <code_review_findings_dir> per findings at <findings_file>.",
        "per-finding files in <code_review_findings_dir> per findings at <findings_file>!",
    ),
    (
        "code-4-reviewer-fence",
        _CODE,
        _agreement_4,
        _BRANCH_REVIEWER,
        "Park answer: <question_file> + <answer_file>.",
        "Park answer: <question_file> + <answer_file>!",
    ),
    (
        "code-4-core-answer-block",
        _CODE,
        _agreement_4,
        _CORE,
        "<code_review_findings_dir> per the answers to your questions.",
        "<code_review_findings_dir> per the answers to your questionz.",
    ),
    (
        "code-4-reviewer-consumed",
        _CODE,
        _agreement_4,
        _BRANCH_REVIEWER,
        "`Park answer consumed: `",
        "`Park answer consumed; `",
    ),
    (
        "skeptic-1-core",
        _SKEPTIC,
        _agreement_1,
        _CORE,
        "`Phase C2 review questions`",
        "`Phase C2 review questionz`",
    ),
    (
        "skeptic-1-override-2a",
        _SKEPTIC,
        _agreement_1,
        _AUTONOMOUS,
        "`Phase C2 review questions`",
        "`Phase C2 review questionz`",
    ),
    (
        "skeptic-2-core",
        _SKEPTIC,
        _agreement_2,
        _CORE,
        "Review park: <index path>",
        "Review park; <index path>",
    ),
    (
        "skeptic-2-core-index",
        _SKEPTIC,
        _agreement_2,
        _CORE,
        "or `<skeptic_review_path>`. Add nothing",
        "or `<skeptic_review_pathz>`. Add nothing",
    ),
    (
        "skeptic-3-c22",
        _SKEPTIC,
        _agreement_3,
        _CORE,
        "per-finding files in <skeptic_review_findings_dir> per findings at <findings_file>.",
        "per-finding files in <skeptic_review_findings_dir> per findings at <findings_file>!",
    ),
    (
        "skeptic-4-reviewer-fence",
        _SKEPTIC,
        _agreement_4,
        _SKEPTIC_REVIEWER,
        "Park answer: <question_file> + <answer_file>.",
        "Park answer: <question_file> + <answer_file>!",
    ),
    (
        "skeptic-4-core-answer-block",
        _SKEPTIC,
        _agreement_4,
        _CORE,
        "<skeptic_review_findings_dir> per the answers to your questions.",
        "<skeptic_review_findings_dir> per the answers to your questionz.",
    ),
    (
        "skeptic-4-reviewer-consumed",
        _SKEPTIC,
        _agreement_4,
        _SKEPTIC_REVIEWER,
        "`Park answer consumed: `",
        "`Park answer consumed; `",
    ),
]


@pytest.mark.parametrize(
    ("row", "agreement", "relative", "old", "new"),
    [pytest.param(*case[1:], id=case[0]) for case in _MUTATIONS],
)
def test_a_one_character_change_to_the_owner_is_rejected(
    row: _Row, agreement: Agreement, relative: str, old: str, new: str
) -> None:
    assert old in _OWNERS[relative], f"{relative} no longer carries {old!r}"
    mutated = dict(_OWNERS)
    mutated[relative] = _OWNERS[relative].replace(old, new)
    assert agreement(row, mutated) != []


@pytest.mark.parametrize(
    ("row", "gone"),
    [
        pytest.param(_CODE, "### B.2 Gone", id=_CODE.name),
        pytest.param(_SKEPTIC, "### C2.2 Gone", id=_SKEPTIC.name),
    ],
)
def test_a_missing_heading_fails_by_name(row: _Row, gone: str) -> None:
    mutated = dict(_OWNERS)
    mutated[_CORE] = _OWNERS[_CORE].replace(row.revision_heading, gone)
    assert _agreement_3(row, mutated) == [f"{_CORE}: heading {row.revision_heading!r} not found"]
