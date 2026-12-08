"""The rule this file exists to enforce: four strings the branch review driver states in host code
and package data stay byte-equal to the plugin documents that own them.

1. `host/loop_rows.py` → `CODE_REVIEW_ROW.generator.questions_origin` occurs backticked in
   `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every
   one parks`, and in the sentence of
   `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2` → (a)
   that keeps such a pair away from every writer dispatch.
2. `records/review_park.py` → `REVIEW_PARK_PREFIX` + `<index path>` occurs in the core's same
   section, the string its lookup is run for.
3. `host/loop_templates/review_revision.md`, rendered for the code review, occurs in the core's
   `### B.2 Meta-review the review plan`.
4. `host/loop_templates/review_answers.md`, rendered the same way, equals the fenced line under
   `plugin/agents/branch-reviewer.md` → **Re-dispatch with answers.**; its text before
   ` Park answer:` is a line of the core's `## Review questions` answer block; and
   `records/review_park.py` → `PARK_ANSWER_CONSUMED_PREFIX` occurs in that agent paragraph.

This is a source guard, the last resort `.claude/context/conventions.md` → `## The testing bar`
permits: no behavioural test starts a session that reads the plugin corpus. Each owner document is
read once, as read-only input, from this checkout; each agreement also runs on an in-memory copy
of its owner text with the literal changed by one character, so no case passes vacuously. A
mismatch is fixed in the copy that drifted, never here.

Deliberately not covered:
- Whether a live reviewer or orchestrator session follows the route these strings name.
"""

from collections.abc import Callable, Mapping
from pathlib import Path

import pytest

from devscene_flow_host.host.loop_prompts import (
    REVIEW_ANSWERS_TEMPLATE,
    REVIEW_REVISION_TEMPLATE,
    loop_template,
    render_loop_template,
)
from devscene_flow_host.host.loop_rows import CODE_REVIEW_ROW
from devscene_flow_host.records.review_park import (
    PARK_ANSWER_CONSUMED_PREFIX,
    REVIEW_PARK_PREFIX,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_CORE = "plugin/instructions/plan_orchestration_instructions_core.md"
_AUTONOMOUS = "plugin/instructions/task_plan_writing_instructions_autonomous.md"
_REVIEWER = "plugin/agents/branch-reviewer.md"

_QUESTIONS_HEADING = "## Review questions — every one parks"
_B2_HEADING = "### B.2 Meta-review the review plan"
_OVERRIDE_2_HEADING = "## Override 2 — resumability"
_OVERRIDE_2A_LEAD = "- **(a) "
_EXCLUSION_MARK = "is NOT appended to any writer dispatch"
_REDISPATCH_LEAD = "**Re-dispatch with answers.**"
_PARK_ANSWER_CLAUSE = " Park answer:"

_RENDER_VALUES: Mapping[str, str] = {
    "review_noun": "code-review",
    "index_path": "<code_review_path>",
    "findings_dir": "<code_review_findings_dir>",
    "findings_file": "<findings_file>",
    "park_pairs": "<question_file> + <answer_file>",
}

Texts = Mapping[str, str]


def _read_owners() -> dict[str, str]:
    return {
        relative: (_REPO_ROOT / relative).read_text(encoding="utf-8")
        for relative in (_CORE, _AUTONOMOUS, _REVIEWER)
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


def _origin() -> str:
    generator = CODE_REVIEW_ROW.generator
    assert generator is not None, "host/loop_rows.py: CODE_REVIEW_ROW has no generator"
    origin = generator.questions_origin
    assert origin is not None, (
        "host/loop_rows.py: CODE_REVIEW_ROW's generator has no questions_origin"
    )
    return origin


def _agreement_1(texts: Texts) -> list[str]:
    origin = f"`{_origin()}`"
    found: list[str] = []
    try:
        if origin not in _section(texts[_CORE], _QUESTIONS_HEADING, _CORE):
            found.append(
                f"host/loop_rows.py questions_origin {origin} not in {_CORE} → {_QUESTIONS_HEADING}"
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
                f"host/loop_rows.py questions_origin {origin} not in {_AUTONOMOUS} → "
                f"{_OVERRIDE_2_HEADING} → (a)'s exclusion sentence"
            )
    except _Missing as missing:
        found.append(str(missing))
    return found


def _agreement_2(texts: Texts) -> list[str]:
    wanted = REVIEW_PARK_PREFIX + "<index path>"
    try:
        if wanted not in _section(texts[_CORE], _QUESTIONS_HEADING, _CORE):
            return [f"records/review_park.py {wanted!r} not in {_CORE} → {_QUESTIONS_HEADING}"]
    except _Missing as missing:
        return [str(missing)]
    return []


def _agreement_3(texts: Texts) -> list[str]:
    rendered = render_loop_template(loop_template(REVIEW_REVISION_TEMPLATE), _RENDER_VALUES)
    try:
        if rendered not in _section(texts[_CORE], _B2_HEADING, _CORE):
            return [
                f"host/loop_templates/{REVIEW_REVISION_TEMPLATE} rendered {rendered!r} "
                f"not in {_CORE} → {_B2_HEADING}"
            ]
    except _Missing as missing:
        return [str(missing)]
    return []


def _agreement_4(texts: Texts) -> list[str]:
    rendered = render_loop_template(loop_template(REVIEW_ANSWERS_TEMPLATE), _RENDER_VALUES)
    template = f"host/loop_templates/{REVIEW_ANSWERS_TEMPLATE}"
    found: list[str] = []
    try:
        paragraph = _paragraph(texts[_REVIEWER], _REDISPATCH_LEAD, _REVIEWER)
        fenced = _fenced_lines(paragraph)
        if fenced != [rendered]:
            found.append(
                f"{template} rendered {rendered!r} != the fenced line {fenced!r} under "
                f"{_REVIEWER} → {_REDISPATCH_LEAD}"
            )
        if PARK_ANSWER_CONSUMED_PREFIX not in paragraph:
            found.append(
                f"records/review_park.py {PARK_ANSWER_CONSUMED_PREFIX!r} not in "
                f"{_REVIEWER} → {_REDISPATCH_LEAD}"
            )
    except _Missing as missing:
        found.append(str(missing))
    head, clause, _ = rendered.partition(_PARK_ANSWER_CLAUSE)
    if not clause:
        found.append(f"{template} rendered {rendered!r} carries no {_PARK_ANSWER_CLAUSE!r}")
    try:
        section = _section(texts[_CORE], _QUESTIONS_HEADING, _CORE)
        if head not in (line.strip() for line in _fenced_lines(section)):
            found.append(
                f"{template} rendered {head!r} is not a line of {_CORE} → "
                f"{_QUESTIONS_HEADING}'s answer block"
            )
    except _Missing as missing:
        found.append(str(missing))
    return found


Agreement = Callable[[Texts], list[str]]


def test_1_the_questions_origin_is_the_cores_and_override_2as() -> None:
    assert _agreement_1(_OWNERS) == []


def test_2_the_review_park_line_is_the_cores() -> None:
    assert _agreement_2(_OWNERS) == []


def test_3_the_revision_prompt_is_b2s() -> None:
    assert _agreement_3(_OWNERS) == []


def test_4_the_answers_prompt_is_the_reviewers_and_the_cores() -> None:
    assert _agreement_4(_OWNERS) == []


# Each owner literal below is written from the plugin document, with one character changed.
_MUTATIONS: list[tuple[str, Agreement, str, str, str]] = [
    ("1-core", _agreement_1, _CORE, "`Phase B review questions`", "`Phase B review questionz`"),
    (
        "1-override-2a",
        _agreement_1,
        _AUTONOMOUS,
        "`Phase B review questions`",
        "`Phase B review questionz`",
    ),
    ("2-core", _agreement_2, _CORE, "Review park: <index path>", "Review park; <index path>"),
    (
        "3-b2",
        _agreement_3,
        _CORE,
        "per-finding files in <code_review_findings_dir> per findings at <findings_file>.",
        "per-finding files in <code_review_findings_dir> per findings at <findings_file>!",
    ),
    (
        "4-reviewer-fence",
        _agreement_4,
        _REVIEWER,
        "Park answer: <question_file> + <answer_file>.",
        "Park answer: <question_file> + <answer_file>!",
    ),
    (
        "4-core-answer-block",
        _agreement_4,
        _CORE,
        "<code_review_findings_dir> per the answers to your questions.",
        "<code_review_findings_dir> per the answers to your questionz.",
    ),
    (
        "4-reviewer-consumed",
        _agreement_4,
        _REVIEWER,
        "`Park answer consumed: `",
        "`Park answer consumed; `",
    ),
]


@pytest.mark.parametrize(
    ("agreement", "relative", "old", "new"),
    [pytest.param(*case[1:], id=case[0]) for case in _MUTATIONS],
)
def test_a_one_character_change_to_the_owner_is_rejected(
    agreement: Agreement, relative: str, old: str, new: str
) -> None:
    assert old in _OWNERS[relative], f"{relative} no longer carries {old!r}"
    mutated = dict(_OWNERS)
    mutated[relative] = _OWNERS[relative].replace(old, new)
    assert agreement(mutated) != []


def test_a_missing_heading_fails_by_name() -> None:
    mutated = dict(_OWNERS)
    mutated[_CORE] = _OWNERS[_CORE].replace(_B2_HEADING, "### B.2 Gone")
    assert _agreement_3(mutated) == [f"{_CORE}: heading {_B2_HEADING!r} not found"]
