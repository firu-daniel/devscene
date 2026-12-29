"""The title and body of each question the interactive tests of a typed run stop with:
`round_cap_park`, `not_started_park`, `blocker_park` and `error_park`.

The rule:
- A body is a `test_round_templates/` file, its tokens replaced in one pass, and ends in its one
  `## Q1 — …` question.
- `round_cap_park` has the line `host/test_round_functions.py` → `TEST_ROUND_LINE` on its own, by
  which `cap_answered` finds the answered question.
- A text an agent, a script or a log gave is quoted by `host/gates_parks.py` → `quote_block`, so
  none of its lines can open a section, a question or a `Test round:` line. One that holds
  `UNTRUSTED_END_MARKER` is replaced by a stand-in, and a character UTF-8 cannot encode by `?`,
  since the question's file could not be written otherwise.
- No text tells the user to change a file the run writes, except the ledger's mark of `E`.

Deliberately not covered:
- The questions of a failed call, a wrong commit and a held push: `host/call_failures.py` →
  `function_failure_park`.
- Writing the question, and choosing which one.
- Machine paths in a quoted text: the caller cleans it first.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from importlib.resources import files
from typing import Final

from devscene_flow_host.host.call_failures import NOT_CAPTURED
from devscene_flow_host.host.gates_parks import quote_block, without_marker
from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.host.test_findings import TEST_ROUND_TEMPLATE_DIRECTORY

ROUND_CAP_TEMPLATE: Final = "round_cap_park.md"
NOT_STARTED_TEMPLATE: Final = "not_started_park.md"
BLOCKER_TEMPLATE: Final = "blocker_park.md"
ERROR_TEMPLATE: Final = "error_park.md"

ROUND_CAP_TITLE: Final = "Phase E: {failed} rounds of the interactive tests failed"
NOT_STARTED_TITLE: Final = "Phase E: the dev server did not start or did not answer"
BLOCKER_TITLE: Final = "Phase E: the tester of test {test} cannot proceed"
ERROR_TITLE: Final = "Phase E: no return of test {test}'s tester could be read"
EMPTY_LOG: Final = "no output"
TESTER_MARKER_TEXT: Final = "the tester's text contains a reserved marker and is not shown"
SERVER_MARKER_TEXT: Final = "the dev server's text contains a reserved marker and is not shown"


@dataclass(frozen=True)
class RoundPark:
    title: str
    body: str


def round_cap_park(failed: int, index: str) -> RoundPark:
    """`index` is the repo-relative merged index of the round that failed last."""
    body = _render(ROUND_CAP_TEMPLATE, {"failed": str(failed), "index": index})
    return RoundPark(ROUND_CAP_TITLE.format(failed=failed), body)


def not_started_park(cause: str, log: str) -> RoundPark:
    values = {
        "cause": _quoted(cause, NOT_CAPTURED, SERVER_MARKER_TEXT),
        "log": _quoted(log, EMPTY_LOG, SERVER_MARKER_TEXT),
    }
    return RoundPark(NOT_STARTED_TITLE, _render(NOT_STARTED_TEMPLATE, values))


def blocker_park(test: int, blocker: str | None) -> RoundPark:
    quoted = _quoted(blocker or "", NOT_CAPTURED, TESTER_MARKER_TEXT)
    body = _render(BLOCKER_TEMPLATE, {"test": str(test), "blocker": quoted})
    return RoundPark(BLOCKER_TITLE.format(test=test), body)


def error_park(test: int, attempts: Sequence[str]) -> RoundPark:
    """`attempts` has one text per attempt, as `NodeSessions.exhausted_attempts` lists them."""
    quoted = _quoted("\n\n".join(attempts), NOT_CAPTURED, TESTER_MARKER_TEXT)
    body = _render(ERROR_TEMPLATE, {"test": str(test), "attempts": quoted})
    return RoundPark(ERROR_TITLE.format(test=test), body)


def _quoted(text: str, when_empty: str, stand_in: str) -> str:
    shown = without_marker(text, stand_in) if text.strip() else when_empty
    return quote_block(shown.encode("utf-8", errors="replace").decode("utf-8"))


def _render(name: str, values: Mapping[str, str]) -> str:
    resource = files("devscene_flow_host.host") / TEST_ROUND_TEMPLATE_DIRECTORY / name
    template = resource.read_bytes().decode("utf-8").removesuffix("\n")
    return render_loop_template(template, values)
