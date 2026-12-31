"""The title and body of each question the interactive tests of a typed run stop with:
`round_cap_park`, `not_started_park`, `blocker_park` and `error_park`; and `scoped_body`.

The rule:
- A title opens with the scope's `title_prefix`.
- A body is a `test_round_templates/` file, its tokens replaced in one pass, and ends in its one
  `## Q1 — …` question. `scoped_body` puts a user-review round's `park_line` above it, on a line of
  its own, by which `QaScope.answered_pairs` finds the round's questions.
- `round_cap_park` has the line `host/test_round_functions.py` → `TEST_ROUND_LINE` on its own, by
  which `cap_answered` finds the answered question.
- A text an agent, a script or a log gave is quoted by `host/gates_parks.py` → `quote_block`, so
  none of its lines can open a section, a question, a `Test round:` line or a `park_line`. One that
  holds `UNTRUSTED_END_MARKER` is replaced by a stand-in, and a character UTF-8 cannot encode by
  `?`, since the question's file could not be written otherwise.
- No text tells the user to change a file the run writes, except the ledger's mark of the scope's
  `entry`.

Deliberately not covered:
- The questions of a failed call, a wrong commit and a held push: `host/call_failures.py` →
  `function_failure_park`. The caller passes their body through `scoped_body`.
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
from devscene_flow_host.host.qa_scope import TASK_QA, QaScope
from devscene_flow_host.host.test_findings import TEST_ROUND_TEMPLATE_DIRECTORY

ROUND_CAP_TEMPLATE: Final = "round_cap_park.md"
NOT_STARTED_TEMPLATE: Final = "not_started_park.md"
BLOCKER_TEMPLATE: Final = "blocker_park.md"
ERROR_TEMPLATE: Final = "error_park.md"

ROUND_CAP_TITLE: Final = "{prefix}: {failed} rounds of the interactive tests failed"
NOT_STARTED_TITLE: Final = "{prefix}: the dev server did not start or did not answer"
BLOCKER_TITLE: Final = "{prefix}: the tester of test {test} cannot proceed"
ERROR_TITLE: Final = "{prefix}: no return of test {test}'s tester could be read"
EMPTY_LOG: Final = "no output"
TESTER_MARKER_TEXT: Final = "the tester's text contains a reserved marker and is not shown"
SERVER_MARKER_TEXT: Final = "the dev server's text contains a reserved marker and is not shown"


@dataclass(frozen=True)
class RoundPark:
    title: str
    body: str


def round_cap_park(failed: int, index: str, scope: QaScope = TASK_QA) -> RoundPark:
    """`index` is the repo-relative merged index of the round that failed last."""
    values = {"failed": str(failed), "index": index, "entry": scope.entry}
    title = ROUND_CAP_TITLE.format(prefix=scope.title_prefix, failed=failed)
    return RoundPark(title, scoped_body(scope, _render(ROUND_CAP_TEMPLATE, values)))


def not_started_park(cause: str, log: str, scope: QaScope = TASK_QA) -> RoundPark:
    values = {
        "cause": _quoted(cause, NOT_CAPTURED, SERVER_MARKER_TEXT),
        "log": _quoted(log, EMPTY_LOG, SERVER_MARKER_TEXT),
    }
    title = NOT_STARTED_TITLE.format(prefix=scope.title_prefix)
    return RoundPark(title, scoped_body(scope, _render(NOT_STARTED_TEMPLATE, values)))


def blocker_park(test: int, blocker: str | None, scope: QaScope = TASK_QA) -> RoundPark:
    quoted = _quoted(blocker or "", NOT_CAPTURED, TESTER_MARKER_TEXT)
    body = _render(BLOCKER_TEMPLATE, {"test": str(test), "blocker": quoted})
    title = BLOCKER_TITLE.format(prefix=scope.title_prefix, test=test)
    return RoundPark(title, scoped_body(scope, body))


def error_park(test: int, attempts: Sequence[str], scope: QaScope = TASK_QA) -> RoundPark:
    """`attempts` has one text per attempt, as `NodeSessions.exhausted_attempts` lists them."""
    quoted = _quoted("\n\n".join(attempts), NOT_CAPTURED, TESTER_MARKER_TEXT)
    body = _render(ERROR_TEMPLATE, {"test": str(test), "attempts": quoted})
    title = ERROR_TITLE.format(prefix=scope.title_prefix, test=test)
    return RoundPark(title, scoped_body(scope, body))


def scoped_body(scope: QaScope, body: str) -> str:
    return body if scope.park_line is None else f"{scope.park_line}\n\n{body}"


def _quoted(text: str, when_empty: str, stand_in: str) -> str:
    shown = without_marker(text, stand_in) if text.strip() else when_empty
    return quote_block(shown.encode("utf-8", errors="replace").decode("utf-8"))


def _render(name: str, values: Mapping[str, str]) -> str:
    resource = files("devscene_flow_host.host") / TEST_ROUND_TEMPLATE_DIRECTORY / name
    template = resource.read_bytes().decode("utf-8").removesuffix("\n")
    return render_loop_template(template, values)
