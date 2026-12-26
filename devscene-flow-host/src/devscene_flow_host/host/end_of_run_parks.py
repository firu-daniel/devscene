"""The title and body of each park the end-of-run step raises.

The rule:
- A body is an `end_of_run_templates/` file beside this module, read through `importlib.resources`
  less its one trailing newline, its `<…>` tokens replaced in one pass, so a substituted value is
  never rescanned. It ends with one `## Q1 — …` question, and the title names the check.
- `still_failing_park` gives the fix's last exit status, the workflow files put back, and the last
  `OUTPUT_LINES` lines of the check's output in a fence longer than any run of backticks in them.
  `undone` adds that the configured fixes undo one another.
- `not_run_park` names the script, or `END_OF_RUN_CHECKS_KEY` and the configuration file for a check
  list that cannot be read.
- `not_committed_park` names the checks whose fixes ran; with `fixed` empty, an earlier drive made
  the fixes, and it names every configured check, or the key when the list cannot be read.
- `users_changes_park` names the check whose fix is due and lists at most `CHANGED_PATHS_SHOWN` of
  the changed paths, then how many more.
- Every value but the output is made one line that UTF-8 can encode.

Deliberately not covered:
- Choosing the park and writing its file: the end-of-run step's, through `write_park`.
- Taking this machine's paths out of the output: git ignores a question file.
"""

import functools
import re
from collections.abc import Sequence
from dataclasses import dataclass
from importlib.resources import files
from typing import Final

from devscene_flow_host.host.loop_prompts import render_loop_template
from devscene_flow_host.records.config import CONFIG_FILENAME
from devscene_flow_host.records.end_of_run_checks import END_OF_RUN_CHECKS_KEY, EndOfRunCheck
from devscene_flow_host.records.text import encodable_line

END_OF_RUN_TEMPLATE_DIRECTORY: Final = "end_of_run_templates"
STILL_FAILING_TEMPLATE: Final = "still_failing.md"
NOT_RUN_TEMPLATE: Final = "not_run.md"
NOT_COMMITTED_TEMPLATE: Final = "not_committed.md"
USERS_CHANGES_TEMPLATE: Final = "users_changes.md"
OUTPUT_LINES: Final = 60
CHANGED_PATHS_SHOWN: Final = 20

STILL_FAILING_TITLE: Final = "End-of-run check {name} still fails"
NOT_RUN_TITLE: Final = "End-of-run check {name} could not be run"
NOT_COMMITTED_TITLE: Final = "The end-of-run fixes were not committed: {names}"
USERS_CHANGES_TITLE: Final = "End-of-run check {name} needs a fix, and you have uncommitted changes"
MORE_CHANGED_PATHS: Final = "\nand {count} more.\n"
FIX_EXITED: Final = "The fix exited {code}."
FIX_NOT_STARTED: Final = "The fix did not run: no further fix was allowed."
UNDONE_NOTE: Final = (
    "The configured fixes undo one another: every allowed round of fixes ran, and a check that had "
    "passed failed again."
)
PUT_BACK_NOTE: Final = (
    "The run put these workflow files back to what the branch holds, because no unattended run may "
    "commit one:"
)
FIXED_CHECKS: Final = "Fixed checks: {names}"
EARLIER_FIXES: Final = "An earlier drive made the fixes. Configured checks: {names}"
_NO_OUTPUT: Final = "(no output)"
_BACKTICKS: Final = re.compile("`+")


@dataclass(frozen=True)
class EndOfRunPark:
    title: str
    body: str


def still_failing_park(
    check: EndOfRunCheck,
    *,
    fix_exit: int | None,
    undone: bool,
    output: str,
    put_back: Sequence[str],
) -> EndOfRunPark:
    notes = ""
    if undone:
        notes += f"\n{UNDONE_NOTE}\n"
    if put_back:
        listed = "\n".join(f"- `{encodable_line(rel)}`" for rel in put_back)
        notes += f"\n{PUT_BACK_NOTE}\n\n{listed}\n"
    name = encodable_line(check.name)
    body = _render(
        STILL_FAILING_TEMPLATE,
        name=name,
        check=encodable_line(check.check),
        fix=encodable_line(check.fix),
        fix_result=FIX_NOT_STARTED if fix_exit is None else FIX_EXITED.format(code=fix_exit),
        notes=notes,
        limit=str(OUTPUT_LINES),
        output=_fenced(output),
    )
    return EndOfRunPark(STILL_FAILING_TITLE.format(name=name), body)


def not_run_park(*, name: str, script: str, cause: str) -> EndOfRunPark:
    name = encodable_line(name)
    body = _render(
        NOT_RUN_TEMPLATE, name=name, script=encodable_line(script), cause=encodable_line(cause)
    )
    return EndOfRunPark(NOT_RUN_TITLE.format(name=name), body)


def unreadable_list_park(cause: str) -> EndOfRunPark:
    return not_run_park(name=END_OF_RUN_CHECKS_KEY, script=CONFIG_FILENAME, cause=cause)


def not_committed_park(
    *, fixed: Sequence[str], configured: Sequence[str], cause: str
) -> EndOfRunPark:
    names = encodable_line(", ".join(fixed or configured or (END_OF_RUN_CHECKS_KEY,)))
    line = FIXED_CHECKS if fixed else EARLIER_FIXES
    body = _render(
        NOT_COMMITTED_TEMPLATE, checks=line.format(names=names), cause=encodable_line(cause)
    )
    return EndOfRunPark(NOT_COMMITTED_TITLE.format(names=names), body)


def users_changes_park(*, name: str, paths: Sequence[str]) -> EndOfRunPark:
    name = encodable_line(name)
    more = len(paths) - CHANGED_PATHS_SHOWN
    body = _render(
        USERS_CHANGES_TEMPLATE,
        name=name,
        paths="\n".join(f"- `{encodable_line(rel)}`" for rel in paths[:CHANGED_PATHS_SHOWN]),
        more=MORE_CHANGED_PATHS.format(count=more) if more > 0 else "",
    )
    return EndOfRunPark(USERS_CHANGES_TITLE.format(name=name), body)


def _fenced(output: str) -> str:
    text = "\n".join(output.splitlines()[-OUTPUT_LINES:]) or _NO_OUTPUT
    longest = max((len(run) for run in _BACKTICKS.findall(text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}\n{text}\n{fence}"


def _render(template: str, **values: str) -> str:
    return render_loop_template(_template(template), values)


@functools.cache
def _template(name: str) -> str:
    resource = files("devscene_flow_host.host") / END_OF_RUN_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")
