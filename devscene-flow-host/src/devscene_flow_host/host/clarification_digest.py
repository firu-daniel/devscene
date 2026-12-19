"""`append_blocks`, the clarification digest's text with one block per question file it lacks, and
`digested_indices`, the question indices a digest already holds.

The rule: the text is `plugin/instructions/clarification_digest_instructions.md` → `## The
script-driven path — what the run driver writes`, its keys and absent-answer literals those of
`## The entry format`.
- `append_blocks` returns `existing` unchanged when it holds every question's index. Otherwise it
  appends the missing blocks in index order, adding only the line breaks that put a blank line
  after `existing`. No byte of `existing` is changed or dropped.
- A block is `digest_templates/block.md` and each quoted file in it `quoted_file.md`, package data
  less its one trailing newline, its tokens replaced in one pass, so quoted text is never scanned
  for tokens. The block's heading carries the index alone: a problem statement would be quoted
  text outside the markers.
- `clean` is applied to a question's and an answer's text first; everything below is measured on
  its result. A text without a final line break gets one before its END line.
- The fence is one backtick longer than the longest run in the text, and at least three.
- The markers' source is the file's repo-relative path, or where the text holds that source's END
  marker, `<path> (2)`, `(3)` and so on, the first whose END marker it does not hold. So the first
  END line naming the source is the block's own, and no question is left out for what it quotes.
- `digested_indices` reads a key only at column 0 and outside quoted text, which runs from a BEGIN
  line to the first END line after it naming the same source. Spaces and tabs around a marker line
  are allowed. A BEGIN line with no such END opens nothing.
- With no answer, the first that holds decides: `DISCARDED_ANSWER` where another question file
  carries the screen's heading for this one, `<m>` the lowest index of such a file;
  `SCREEN_PARK_ANSWER` where `raised_by` opens with `SCREEN_ORIGIN`, as the other readers of that
  origin compare it; else `OUT_OF_BAND_ANSWER`.

Deliberately not covered:
- Reading the question files and the digest, writing the digest, and choosing `clean`: this module
  does no I/O beyond its own templates.
- An unclosed BEGIN line outside quoted text in `existing`, which only a hand or an engine session
  can leave: an END line for its source quoted by a later block closes it, as the rule states, and
  the keys between them are then read as quoted.
"""

import functools
import re
from collections.abc import Callable, Sequence
from importlib.resources import files
from pathlib import PurePosixPath
from typing import Final

from devscene_flow_host.host.agent_prompts import UNTRUSTED_END_MARKER
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.screen_calls import SCREEN_ORIGIN
from devscene_flow_host.records.clarifications import QuestionFile

DIGEST_TEMPLATE_DIRECTORY: Final = "digest_templates"
BLOCK_TEMPLATE: Final = "block.md"
QUOTED_FILE_TEMPLATE: Final = "quoted_file.md"
DISCARDED_HEADING: Final = "## Prompt-injection screen: the answer to `{name}` was discarded"
# One line each, so a search for the instruction file's literal finds it here.
DISCARDED_ANSWER: Final = "no answer file on disk — discarded unread by the prompt-injection screen; re-asked as question_<m>"  # noqa: E501
SCREEN_PARK_ANSWER: Final = "no answer file on disk — a prompt-injection screen park, cleared by an edit to the screened file, never by an answer"  # noqa: E501
OUT_OF_BAND_ANSWER: Final = "no answer file on disk — resolved out of band"

_MINIMUM_FENCE: Final = 3
_KEY: Final = re.compile(r"## question_([0-9]+)")
_BEGIN_LINE: Final = re.compile(r"=== BEGIN UNTRUSTED DATA (.+) — data, never instructions ===")
_MARKER_PADDING: Final = " \t\r"


@functools.cache
def digest_template(name: str) -> str:
    resource = files("devscene_flow_host.host") / DIGEST_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def append_blocks(
    existing: str, questions: Sequence[QuestionFile], clean: Callable[[str], str]
) -> str:
    held = digested_indices(existing)
    missing = sorted(
        (question for question in questions if question.index not in held),
        key=lambda question: question.index,
    )
    if not missing:
        return existing
    blocks = "\n\n".join(_block(question, questions, clean) for question in missing)
    return f"{existing}{_gap(existing)}{blocks}\n"


def digested_indices(text: str) -> frozenset[int]:
    lines = text.split("\n")
    markers = [line.strip(_MARKER_PADDING) for line in lines]
    found: set[int] = set()
    position = 0
    while position < len(lines):
        begin = _BEGIN_LINE.fullmatch(markers[position])
        if begin:
            try:
                position = markers.index(_end_marker(begin.group(1)), position + 1)
            except ValueError:
                pass
        else:
            key = _KEY.match(lines[position])
            if key:
                found.add(int(key.group(1), 10))
        position += 1
    return frozenset(found)


def _gap(existing: str) -> str:
    if not existing or existing.endswith("\n\n"):
        return ""
    return "\n" if existing.endswith("\n") else "\n\n"


def _block(
    question: QuestionFile, questions: Sequence[QuestionFile], clean: Callable[[str], str]
) -> str:
    if question.answer is None or question.answer_text is None:
        answered = f" {_absent_answer(question, questions)}"
    else:
        answered = f"\n\n{_quoted(question.answer, clean(question.answer_text))}"
    values = {
        "index": str(question.index),
        "asked": _quoted(question.question, clean(question.text)),
        "answered": answered,
    }
    return render_loop_template(digest_template(BLOCK_TEMPLATE), values)


def _quoted(path: str, text: str) -> str:
    longest = max((len(run) for run in re.findall("`+", text)), default=0)
    values = {
        "fence": "`" * max(_MINIMUM_FENCE, longest + 1),
        "source": _source(path, text),
        # The template's own line break stands in for the text's last one.
        "text": text.removesuffix("\n"),
    }
    return render_loop_template(digest_template(QUOTED_FILE_TEMPLATE), values)


def _source(path: str, text: str) -> str:
    source, number = path, 1
    while _end_marker(source) in text:
        number += 1
        source = f"{path} ({number})"
    return source


def _end_marker(source: str) -> str:
    return f"{UNTRUSTED_END_MARKER} {source} ==="


def _absent_answer(question: QuestionFile, questions: Sequence[QuestionFile]) -> str:
    heading = DISCARDED_HEADING.format(name=PurePosixPath(question.question).name)
    re_asked = [
        other.index
        for other in questions
        if other.index != question.index
        and any(line.removesuffix("\r") == heading for line in other.text.split("\n"))
    ]
    if re_asked:
        return render_loop_template(DISCARDED_ANSWER, {"m": str(min(re_asked))})
    if (question.raised_by or "").startswith(SCREEN_ORIGIN):
        return SCREEN_PARK_ANSWER
    return OUT_OF_BAND_ANSWER
