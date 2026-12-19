"""`incomplete_park`, the title and body of the park a failed completion check raises.

The rule: the text is `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.8`'s remedy.
- The body is `run_complete_templates/incomplete_park.md` beside this module, read through
  `importlib.resources` less its one trailing newline, its `<node>` and `<detail>` tokens replaced
  in one pass, so a substituted value is never rescanned.
- It names the check's node, quotes `detail` — every unresolved entry and every disagreeing
  `phases.*` value — verbatim, gives the operator's four dispositions, states that the run never
  edits a marker to clear the check, and ends with one `## Q1 — …` question whose answer re-runs
  the node.
- This module imports nothing from `host`, so `host/call_failures.py` imports it without a cycle.

Deliberately not covered:
- Which outcome routes to the park: the graph's.
- Which result picks this text: `host/call_failures.py` → `function_failure_park`.
- Raising, writing and resuming the park: the row runner's.
- The check's predicate and its detail lines: `host/completion_check.py`.
"""

import functools
import re
from importlib.resources import files
from typing import Final

INCOMPLETE_OUTCOME: Final = "incomplete"
RUN_COMPLETE_TEMPLATE_DIRECTORY: Final = "run_complete_templates"
INCOMPLETE_PARK_TEMPLATE: Final = "incomplete_park.md"
INCOMPLETE_TITLE: Final = "The completion check found the run not complete at {node}"

_TOKENS: Final = re.compile("<(node|detail)>")


@functools.cache
def _template(name: str) -> str:
    resource = files("devscene_flow_host.host") / RUN_COMPLETE_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def incomplete_park(node: str, detail: str) -> tuple[str, str]:
    values = {"node": node, "detail": detail}
    body = _TOKENS.sub(lambda match: values[match.group(1)], _template(INCOMPLETE_PARK_TEMPLATE))
    return INCOMPLETE_TITLE.format(node=node), body
