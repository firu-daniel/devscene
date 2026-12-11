"""`gate_park`: the question file the Run gates row raises for a G.2 `<escalate>` stop.

The rule, from `plugin/instructions/plan_orchestration_instructions_core.md` →
`### G.2 Write and review the test fix plan`:
- The origin is `GATE_ORIGIN` for a stop at `GATE_NODE`, else `WRITER_ORIGIN`, `unfixable` at
  `ROUTE_NODE` included. The title is the origin; the raiser is `RAISER`, the origin then
  `(Run gates, round <j>)`. `is_gate_park_raiser` holds for a raiser opening `RAISER_PREFIX` with
  either origin.
- `questions` at a writer node is `questions_park.md`, one `QUESTION_HEADING` section per
  `questions` item in `host/run_exits.py`'s ask-park form, verbatim and ungraded. `blocker` and
  `error` at a writer node or `GATE_NODE`, and `cap` at `GATE_NODE`, are `escalation_park.md`:
  `blocker` quotes the document's `blocker`, `error` quotes `reason_text` as the check that
  failed, `cap` names `reason_text` as the latest findings file and the index's
  `## Rejected findings` section and quotes `stop.summary`. `unfixable` at `ROUTE_NODE` is
  `unfixable_park.md`. A value with nothing to quote is `NOT_CAPTURED`; any other reason or node
  is a `ValueError`.
- `INDEX_LINE` names `index` under the clause (`gate_round.arm == "answer"`) and on `unfixable`,
  and nowhere else. Off those, every quoted value has each occurrence of `index` replaced by
  `INDEX_STAND_IN`, so no other park's body contains the path for `records/clarifications.py` →
  `pairs_naming` to match.

Deliberately not covered:
- When a park is written, writing it and narrating it: the driver's, through
  `host/run_records.py` → `write_park`.
- `branch_gone`'s park: `host/run_exits.py` → `act_on_exit`'s.
- Archiving an answered park.
"""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Final

from graphscene import Stop

from devscene_flow_host.host.call_failures import NOT_CAPTURED
from devscene_flow_host.host.fix_plan_prompts import (
    ANSWER_NODE,
    GATE_AGENT,
    GATE_NODE,
    REVISE_NODE,
    WRITE_NODE,
    WRITER_AGENT,
    gate_template,
)
from devscene_flow_host.host.gate_rounds import GateRound
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.run_exits import (
    QUESTION_BODY,
    QUESTION_HEADING,
    QUESTIONS_FIELD,
    QUESTIONS_NOT_CAPTURED,
)

WRITER_ORIGIN: Final = "Phase G test-fix-plan-writer"
GATE_ORIGIN: Final = "Phase G architecture-reviewer gate"
RAISER_PREFIX: Final = "{origin} (Run gates, round "
RAISER: Final = RAISER_PREFIX + "{j})"
ROUTE_NODE: Final = "route"
WRITER_NODES: Final = (WRITE_NODE, ANSWER_NODE, REVISE_NODE)
ANSWER_ARM: Final = "answer"

QUESTIONS_REASON: Final = "questions"
BLOCKER_REASON: Final = "blocker"
ERROR_REASON: Final = "error"
CAP_REASON: Final = "cap"
UNFIXABLE_REASON: Final = "unfixable"
BLOCKER_FIELD: Final = "blocker"

QUESTIONS_PARK_TEMPLATE: Final = "questions_park.md"
ESCALATION_PARK_TEMPLATE: Final = "escalation_park.md"
UNFIXABLE_PARK_TEMPLATE: Final = "unfixable_park.md"
INDEX_LINE: Final = "Test fix plan: {index}\n\n"
INDEX_STAND_IN: Final = "the test fix plan index"
BLOCKER_LEAD: Final = "`{agent}` returned `blocker`:"
ERROR_LEAD: Final = "The check that failed:"
CAP_LEAD: Final = (
    "The latest architecture findings file is `{findings}`; the findings the writer rejected are "
    "in the index's `## Rejected findings` section. The walk's summary:"
)


@dataclass(frozen=True)
class GatePark:
    raised_by: str
    title: str
    body: str


def is_gate_park_raiser(raised_by: str) -> bool:
    return any(
        raised_by.startswith(RAISER_PREFIX.format(origin=origin))
        for origin in (WRITER_ORIGIN, GATE_ORIGIN)
    )


def gate_park(
    stop: Stop,
    *,
    gate_round: GateRound,
    index: str,
    document: Mapping[str, object] | None,
    reason_text: str | None,
) -> GatePark:
    node, reason = stop.node, stop.reason
    writer = node in WRITER_NODES
    allowed = (
        (reason == QUESTIONS_REASON and writer)
        or (reason in (BLOCKER_REASON, ERROR_REASON) and (writer or node == GATE_NODE))
        or (reason == CAP_REASON and node == GATE_NODE)
        or (reason == UNFIXABLE_REASON and node == ROUTE_NODE)
    )
    if not allowed:
        raise ValueError(f"no G.2 park for reason '{reason}' at '{node}'")
    if not index:
        raise ValueError("a G.2 park needs the round's test fix plan index")
    names_index = gate_round.arm == ANSWER_ARM or reason == UNFIXABLE_REASON

    def scrub(value: str) -> str:
        return value if names_index else value.replace(index, INDEX_STAND_IN)

    def quoted(value: str | None) -> str:
        return scrub(value) if value else NOT_CAPTURED

    origin = GATE_ORIGIN if node == GATE_NODE else WRITER_ORIGIN
    agent = GATE_AGENT if node == GATE_NODE else WRITER_AGENT
    values = {
        "agent": agent,
        "round": str(gate_round.number),
        "node": node,
        "reason": reason,
        "index_line": INDEX_LINE.format(index=index) if names_index else "",
    }
    if reason == QUESTIONS_REASON:
        values["questions"] = _sections(document, scrub)
        template = QUESTIONS_PARK_TEMPLATE
    elif reason == UNFIXABLE_REASON:
        template = UNFIXABLE_PARK_TEMPLATE
    else:
        if reason == BLOCKER_REASON:
            blocker = None if document is None else document.get(BLOCKER_FIELD)
            lead = BLOCKER_LEAD.format(agent=agent)
            text = quoted(blocker if isinstance(blocker, str) else None)
        elif reason == ERROR_REASON:
            lead, text = ERROR_LEAD, quoted(reason_text)
        else:
            lead = CAP_LEAD.format(findings=quoted(reason_text))
            text = quoted(stop.summary)
        values["lead"], values["quoted"] = lead, text
        template = ESCALATION_PARK_TEMPLATE
    body = render_loop_template(gate_template(template), values) + "\n"
    return GatePark(
        raised_by=RAISER.format(origin=origin, j=gate_round.number), title=origin, body=body
    )


def _sections(document: Mapping[str, object] | None, scrub: Callable[[str], str]) -> str:
    items = None if document is None else document.get(QUESTIONS_FIELD)
    sections = ""
    if isinstance(items, list):
        for k, raw in enumerate(items, start=1):
            item = (
                raw
                if isinstance(raw, str)
                else json.dumps(raw, separators=(",", ":"), ensure_ascii=False)
            )
            first, _, rest = scrub(item).partition("\n")
            lines = rest.split("\n")
            while lines and not lines[0].strip():
                lines.pop(0)
            detail = "\n".join(lines).rstrip("\n")
            sections += QUESTION_HEADING.format(k=k, first=first)
            if detail:
                sections += QUESTION_BODY.format(rest=detail)
    if not sections:
        return QUESTIONS_NOT_CAPTURED.format(agent=WRITER_AGENT).rstrip("\n")
    return sections.rstrip("\n")
