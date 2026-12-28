"""`incomplete_park`, the title and body of the park a failed completion check raises.

The rule: the park hands the operator four dispositions, and the run picks none of them: the phase
is owed, so run it; it was switched off before the run began and its marker never seeded, so correct
the recorded block and its markers; a `phases.*` value was edited mid-branch, so restore the
recorded line and its markers or re-seed the ledger; the entry is stale for a reason the operator
names.
- The body is `run_complete_templates/incomplete_park.md` beside this module, read through
  `importlib.resources` less its one trailing newline, its `<node>`, `<detail>`, `<entry>` and
  `<commit_step>` tokens replaced in one pass, so a substituted value is never rescanned.
- It names the check's node, quotes `detail` — every unresolved entry and every disagreeing
  `phases.*` value — verbatim, gives the four dispositions, states that the run never
  edits a marker to clear the check, and ends with one `## Q1 — …` question whose answer re-runs
  the node.
- `entry` is the ledger entry that stays open until the check passes: `D` for a task run, `R5` for
  a user-review round.
- `<commit_step>` is nothing for a task run. For `ROUND_COMPLETE_ENTRY` it is the paragraph of
  `run_complete_templates/round_commit_step.md`, which has the operator commit each correction
  before answering: a headless launch of a round checks the working tree before any row runs, so an
  uncommitted `devscene.config.json` parks it before the check, and a round typed in a terminal
  takes back an uncommitted ledger mark. A task run does neither.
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

from devscene_flow_host.records.ledger import ROUND_COMPLETE_ENTRY

INCOMPLETE_OUTCOME: Final = "incomplete"
RUN_COMPLETE_TEMPLATE_DIRECTORY: Final = "run_complete_templates"
INCOMPLETE_PARK_TEMPLATE: Final = "incomplete_park.md"
ROUND_COMMIT_STEP_TEMPLATE: Final = "round_commit_step.md"
INCOMPLETE_TITLE: Final = "The completion check found the run not complete at {node}"

_TOKENS: Final = re.compile("<(node|detail|entry|commit_step)>")


@functools.cache
def _template(name: str) -> str:
    resource = files("devscene_flow_host.host") / RUN_COMPLETE_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def incomplete_park(node: str, detail: str, entry: str) -> tuple[str, str]:
    commit_step = ""
    if entry == ROUND_COMPLETE_ENTRY:
        commit_step = f"\n{_template(ROUND_COMMIT_STEP_TEMPLATE)}\n"
    values = {"node": node, "detail": detail, "entry": entry, "commit_step": commit_step}
    body = _TOKENS.sub(lambda match: values[match.group(1)], _template(INCOMPLETE_PARK_TEMPLATE))
    return INCOMPLETE_TITLE.format(node=node), body
