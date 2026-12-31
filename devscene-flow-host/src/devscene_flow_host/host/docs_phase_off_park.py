"""`docs_phase_off_park`, the title and body of the park a docs phase found off raises.

The rule:
- The body is `docs_survey_templates/phase_off_park.md`, read by `host/docs_target_list.py` →
  `docs_survey_template`, its `<node>` and `<detail>` tokens replaced in one pass, so a substituted
  value is never rescanned.
- It names the node, quotes `detail` verbatim, gives the two ways on, with the documents and
  without them, says that a value that is neither `true` nor `false` must be set first, and ends
  with one `## Q1 — …` question whose answer re-runs the node.
- No `host` module this one reaches imports `host/call_failures.py`, which imports this one.

Deliberately not covered:
- Which result picks this text: `host/call_failures.py` → `function_failure_park`.
- `detail`, and what the answered run does: `host/docs_phase_off.py`'s.
- Raising, writing and resuming the park: the row runner's.
"""

from typing import Final

from devscene_flow_host.host.docs_target_list import docs_survey_template
from devscene_flow_host.host.loop_prompts import render_loop_template

PHASE_OFF_PARK_TEMPLATE: Final = "phase_off_park.md"
PHASE_OFF_TITLE: Final = "The docs phase was found off at {node}"


def docs_phase_off_park(node: str, detail: str) -> tuple[str, str]:
    template = docs_survey_template(PHASE_OFF_PARK_TEMPLATE)
    body = render_loop_template(template, {"node": node, "detail": detail})
    return PHASE_OFF_TITLE.format(node=node), body
