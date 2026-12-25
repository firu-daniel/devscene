"""`UnitAnswers`, the answered escalation parks a loop drive delivers to each unit's implementer,
and `ReviewAnswers`, the answered review-question pairs it delivers to the reviewer; with
`escalation_unit`, the unit an escalation park names.

The rule:
- `escalation_unit(text, row)` is the `<unit>` of the first line of `text`, a trailing CR
  stripped, matched whole by the first line of `loop_templates/escalation_park.md` with its
  `<row>` filled and its `<node>`, `<reason>` and `<unit>` tokens any non-empty text; else `None`.
  The pattern is built from the template read through `loop_prompts.loop_template`, never from a
  second copy of its wording.
- `UnitAnswers` keeps the answered pairs whose origin, read against the loop graph by
  `call_failures.origin_node` — so a `<flow> <node>` park of another loop graph is not this one's —
  is a `DispatchNode` of that graph, `implement` or the reviewer's `generate`, and whose question
  text, read through
  `records/clarifications.py` → `read_pair_text`, yields a unit label — for a `generate` park,
  `ReviewGenerator.label`. Only those questions are
  opened at construction; an answer is opened when its pair is delivered. A `RecordError`
  propagates.
- With `function_parks=True`, `UnitAnswers` also keeps a pair whose origin is a `FunctionNode` of
  that graph, such as `commit`'s `no_work` escalation, under the same condition on its question
  text. A failed call's park (`call_failures.function_failure_park`) does not match the
  escalation template, so neither setting keeps it.
- `notes_for(label)` renders that unit's undelivered pairs, in index order, each through
  `loop_templates/answered_escalation.md` in one pass, the blocks joined by a newline; `""` when
  there are none. A pair file's text goes in less one trailing newline.
  Every later call for the same label returns the text the first call returned, so a retried or
  redispatched implementer dispatch is given the same agent prompt (`host/claude_executor.py` →
  `AgentPromptBuilder`).
  A pair either of whose texts contains `records/digest_keys.py` → `UNTRUSTED_END_MARKER` renders
  the template's first line alone, naming both paths and inlining neither
  (`plugin/instructions/untrusted_input.md` → `## The markers`).
- `unit_committed(label)` marks every kept pair naming that unit consumed, once; `consumed()` is
  those indices, in the order they were marked. A pair whose unit does not commit in this drive is
  never in it, so a pause-type stop inside the unit leaves it at the top level for the unit's
  whole re-run on the next drive.
- `kept()` is the index of every kept pair, in index order, whether or not its unit committed;
  `host/engine_run.py` reads it on a park to name the escalations the drive is still holding.
  `kept(units=…)` is only those whose unit is in `units`; an empty `units` is `()`.
- `ReviewAnswers` keeps a review park's pairs, raised by the function node `questions_push`,
  which `UnitAnswers` never keeps; they reach the reviewer only as the `Park answer:` clause.
  `deliver()` returns the pairs and marks them delivered, every later call returning the same
  tuple, so a retried answer dispatch gets the same prompt. `review_committed(label)`, when
  `label` is the generator's label, marks every delivered pair consumed, once; any other label
  changes nothing, and a pair never delivered is never consumed. A pair is consumed only once a
  review commit lands after its delivery (`harness-runs/lessons.md` → *"An answered park is
  archived only once the unit it rules on has landed"*). `consumed()` is those indices in the
  order marked.
- `ReviewAnswers.state` is the delivered pairs' indices, ascending, as a JSON list, empty before
  `deliver`. `ReviewAnswers.restored` is, in a new process, such an object over the pairs pending
  now: only a pair the state names counts as delivered, so one answered in between is not consumed
  before a reviewer was given it, and an index no pending pair has is dropped. A value `state` does
  not write is a `ValueError` naming the wrong part.

Deliberately not covered:
- Where the notes go in the prompt, and which dispatch takes them: `host/loop_prompts.py` →
  `LoopPromptBuilder`.
- Archiving a consumed pair: the watcher's, from the command's `consumed:` line.
- Screening the answer's text: the setup row's prompt-injection screen.
- Reading which review park pairs are pending: `records/review_park.py`'s.
"""

import re
from collections.abc import Collection, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from graphscene import DispatchNode, FlowGraph, FunctionNode

from devscene_flow_host.host.call_failures import origin_node
from devscene_flow_host.host.loop_prompts import (
    ANSWERED_ESCALATION_TEMPLATE,
    ESCALATION_PARK_TEMPLATE,
    loop_template,
    render_loop_template,
)
from devscene_flow_host.records.clarifications import AnsweredPair, read_pair_text
from devscene_flow_host.records.digest_keys import UNTRUSTED_END_MARKER
from devscene_flow_host.records.review_park import ReviewParkPair

_ROW_TOKEN: Final = "row"
_UNIT_TOKEN: Final = "unit"
_CAPTURED_TOKENS: Final = ("node", "reason", _UNIT_TOKEN)
_TOKEN: Final = re.compile("<(" + "|".join((_ROW_TOKEN, *_CAPTURED_TOKENS)) + ")>")


def _escalation_pattern(row: str) -> re.Pattern[str]:
    first_line = loop_template(ESCALATION_PARK_TEMPLATE).split("\n", 1)[0]
    parts: list[str] = []
    end = 0
    for match in _TOKEN.finditer(first_line):
        parts.append(re.escape(first_line[end : match.start()]))
        token = match.group(1)
        parts.append(re.escape(row) if token == _ROW_TOKEN else f"(?P<{token}>.+?)")
        end = match.end()
    parts.append(re.escape(first_line[end:]))
    return re.compile("".join(parts))


def escalation_unit(text: str, row: str) -> str | None:
    pattern = _escalation_pattern(row)
    for line in text.split("\n"):
        match = pattern.fullmatch(line.removesuffix("\r"))
        if match is not None:
            return match.group(_UNIT_TOKEN)
    return None


@dataclass(frozen=True)
class _KeptPair:
    pair: AnsweredPair
    unit: str
    question_text: str


class UnitAnswers:
    def __init__(
        self,
        pairs: Sequence[AnsweredPair],
        graph: FlowGraph,
        row: str,
        *,
        repo_root: Path,
        function_parks: bool = False,
    ) -> None:
        self._repo_root = repo_root
        self._kept: list[_KeptPair] = []
        self._consumed: list[int] = []
        self._rendered: dict[str, str] = {}
        origins = (DispatchNode, FunctionNode) if function_parks else (DispatchNode,)
        for pair in pairs:
            if not isinstance(graph.nodes.get(origin_node(graph, pair.raised_by)), origins):
                continue
            text = read_pair_text(repo_root, pair.question)
            unit = escalation_unit(text, row)
            if unit is not None:
                self._kept.append(_KeptPair(pair, unit, text))

    def notes_for(self, label: str) -> str:
        rendered = self._rendered.get(label)
        if rendered is not None:
            return rendered
        blocks: list[str] = []
        for kept in self._kept:
            pair = kept.pair
            if kept.unit != label:
                continue
            answer_text = read_pair_text(self._repo_root, pair.answer)
            template = loop_template(ANSWERED_ESCALATION_TEMPLATE)
            if UNTRUSTED_END_MARKER in kept.question_text or UNTRUSTED_END_MARKER in answer_text:
                template = template.split("\n", 1)[0]
            blocks.append(
                render_loop_template(
                    template,
                    {
                        _UNIT_TOKEN: label,
                        "question_path": pair.question,
                        "answer_path": pair.answer,
                        "question_text": kept.question_text.removesuffix("\n"),
                        "answer_text": answer_text.removesuffix("\n"),
                    },
                )
            )
        text = "\n".join(blocks)
        self._rendered[label] = text
        return text

    def unit_committed(self, label: str) -> None:
        for kept in self._kept:
            index = kept.pair.index
            if kept.unit == label and index not in self._consumed:
                self._consumed.append(index)

    def consumed(self) -> tuple[int, ...]:
        return tuple(self._consumed)

    def kept(self, units: Collection[str] | None = None) -> tuple[int, ...]:
        return tuple(kept.pair.index for kept in self._kept if units is None or kept.unit in units)


class ReviewAnswers:
    def __init__(self, pairs: Sequence[ReviewParkPair], label: str) -> None:
        self._pairs = tuple(pairs)
        self._label = label
        self._delivered: frozenset[int] = frozenset()
        self._consumed: list[int] = []

    @classmethod
    def restored(
        cls, pairs: Sequence[ReviewParkPair], label: str, state: object
    ) -> "ReviewAnswers":
        delivered = _state_indices(state)
        answers = cls(pairs, label)
        answers._delivered = delivered & {pair.index for pair in answers._pairs}
        return answers

    def state(self) -> list[int]:
        return sorted(self._delivered)

    def deliver(self) -> tuple[ReviewParkPair, ...]:
        self._delivered = frozenset(pair.index for pair in self._pairs)
        return self._pairs

    def review_committed(self, label: str) -> None:
        if label != self._label:
            return
        for pair in self._pairs:
            if pair.index in self._delivered and pair.index not in self._consumed:
                self._consumed.append(pair.index)

    def consumed(self) -> tuple[int, ...]:
        return tuple(self._consumed)


def _state_indices(state: object) -> frozenset[int]:
    if not isinstance(state, list):
        raise ValueError("the review answers' delivered pairs are not a list")
    for index in state:
        if not isinstance(index, int) or isinstance(index, bool) or index < 0:
            raise ValueError("the review answers' delivered pairs carry a value that is no index")
    indices = frozenset(state)
    if state != sorted(indices):
        raise ValueError("the review answers' delivered pairs are not ascending")
    return indices
