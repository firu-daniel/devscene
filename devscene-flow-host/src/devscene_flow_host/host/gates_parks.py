"""`gates_park` and `round_cap_park`, the title and body of each park the run driver raises for
Phase G's G.2 and G.3, and for G.1's `fail` at the round cap; and `users_files_park`, those of the
park a run typed in a terminal raises when the user's changes hold the gates back.

The rule: the text is `plugin/instructions/plan_orchestration_instructions_core.md` →
`### G.2 Write and review the test fix plan`'s six return routes, `### G.2.1 Architecture gate
over the test fix plan`'s escalations, and **The `fixable: 0` park's routes.**
- The body is a `gates_templates/` file beside this module, read through `importlib.resources`
  less its one trailing newline, its `<…>` tokens replaced in one pass, so a substituted value is
  never rescanned; in `not_fixable_park.md`, `<state_dir>` is replaced by the configured
  `stateDir` and `<run_gates_entry>` by `entry`, the ledger's Run gates entry — `G`
  (`RUN_GATES_ENTRY`) for the task run, `RG` (`USER_REVIEW_RUN_GATES_ENTRY`) for a user-review
  round — and every other `<…>` stays literal.
- `not_fixable` at `unfixable_push` is `not_fixable_park.md`: always naming the index by
  `Test fix plan: <index_path>` and its `## Not fixable on this branch` section, offering the two
  routes and the two sentences after them as the core states them, and nothing else.
- `questions`, `blocker` and `error` at `write` or `revise` are `writer_park.md`; `blocker`,
  `error` and `cap` at `arch` are `gate_park.md`. Their `Test fix plan: <index_path>` line is
  present exactly when `under_clause` is true, since without the clause no index is pending and
  naming one would make the park look like one an agent reads.
- Their `<detail>` is the questions for `questions`, else a template of its own, rendered the same
  way and closing on the `## Q1 — How should Phase G continue?` section: `blocker_detail.md`,
  `error_detail.md` with `WRITER_FAILED` or `GATE_FAILED` as its `<cause>`, and
  `cap_detail.md`.
- A writer's `questions` park without the clause puts `rerun_note.md` before the questions: no
  agent reads its answer, so the note states when a resumed run runs the gates again and names
  `commit_path`, the file whose deletion makes it do so: the gate round's `.commit` file in a
  headless task run or user-review round, its `.verdict` file in one typed in a terminal, which may
  keep a verdict without reading `.commit`. Under the clause the answer is read, and no note is
  added.
- Each `questions` item is `## Q<k> — <first line>`, its remaining lines, leading blank lines
  dropped, as the body, as `host/run_exits.py` renders an ask park. A `blocker` is quoted; `error`
  quotes the dispatch's recorded failure reason, `failure`, else `call_failures.NOT_CAPTURED`;
  `cap` names `findings_file` and the index's `## Rejected findings` section. An agent-returned
  text holding `UNTRUSTED_END_MARKER` is never inlined: `RESERVED_MARKER_TEXT` (the writer's) or
  `GATE_RESERVED_MARKER_TEXT` (the gate's) stands in its place.
- `round_cap_park` is `round_cap_park.md`, the text of `### G.1 Run the gates`' bullet on a `fail`
  at `MAX_GATE_ROUNDS`: every log in the order given, the latest index, and `rerun_note.md`. No
  log is a `ValueError`, since the round that failed always has one.
- `users_files_park` is `users_files_park.md` around the refusal `host/terminal_gates.py` →
  `prepare_gates` answered. It names no round and no test fix plan, since no walk has started; a
  user-review round's line is put above it by `host/review_gates_exits.py` → `park_users_files`.
- An unknown reason, a node outside `write`/`revise`/`arch`/`unfixable_push`, a reason the node
  does not raise, `questions` with no item, `blocker` with none, `cap` with no `findings_file`,
  or `questions` without the clause and with no `commit_path` is a `ValueError`.

Deliberately not covered:
- Writing the question file, its `# <title>` and `Raised by:` lines: `host/run_records.py` →
  `write_park`.
- Choosing the raising node, and deciding when a walk parks.
- Finding the round-cap park's logs and latest index, which is the caller's.
- Consuming an answered pair; no question or answer file is opened or quoted here.
"""

import functools
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from importlib.resources import files
from typing import Final

from devscene_flow_host.host.call_failures import NOT_CAPTURED
from devscene_flow_host.host.entry_loop import QUESTIONS_OUTCOME
from devscene_flow_host.host.gates_dispatch import (
    ARCH_NODE,
    BLOCKER_OUTCOME,
    NOT_FIXABLE_OUTCOME,
    REVISE_NODE,
    WRITE_NODE,
)
from devscene_flow_host.records.digest_keys import UNTRUSTED_END_MARKER
from devscene_flow_host.records.ledger import RUN_GATES_ENTRY

GATES_TEMPLATE_DIRECTORY: Final = "gates_templates"
NOT_FIXABLE_TEMPLATE: Final = "not_fixable_park.md"
WRITER_TEMPLATE: Final = "writer_park.md"
GATE_TEMPLATE: Final = "gate_park.md"
BLOCKER_DETAIL_TEMPLATE: Final = "blocker_detail.md"
ERROR_DETAIL_TEMPLATE: Final = "error_detail.md"
CAP_DETAIL_TEMPLATE: Final = "cap_detail.md"
RERUN_NOTE_TEMPLATE: Final = "rerun_note.md"
ROUND_CAP_TEMPLATE: Final = "round_cap_park.md"
USERS_FILES_TEMPLATE: Final = "users_files_park.md"
UNFIXABLE_PUSH_NODE: Final = "unfixable_push"
ERROR_REASON: Final = "error"
CAP_REASON: Final = "cap"

NOT_FIXABLE_TITLE: Final = (
    "Phase G round {gate_round}: nothing on the test fix plan is the branch's to fix"
)
WRITER_TITLE: Final = "Phase G round {gate_round}: test-fix-plan-writer escalated ({reason})"
GATE_TITLE: Final = "Phase G round {gate_round}: the architecture gate escalated ({reason})"
ROUND_CAP_TITLE: Final = "Phase G round {gate_round}: the gates failed at the round cap of {cap}"
USERS_FILES_TITLE: Final = "Phase G: a check for your changes held the gates back"
INDEX_LINE: Final = "\nTest fix plan: {index_path}"
QUESTION_HEADING: Final = "## Q{k} — {first}"
WRITER_FAILED: Final = "Cause: the writer's dispatch failed:\n\n{reason}"
GATE_FAILED: Final = "Cause: the architecture gate's dispatch failed:\n\n{reason}"
RESERVED_MARKER_TEXT: Final = "the writer's text contains a reserved marker; see the run log"
GATE_RESERVED_MARKER_TEXT: Final = "the gate's text contains a reserved marker; see the run log"

_WRITER_REASONS: Final = (QUESTIONS_OUTCOME, BLOCKER_OUTCOME, ERROR_REASON)
_GATE_REASONS: Final = (BLOCKER_OUTCOME, ERROR_REASON, CAP_REASON)
_REASONS: Final = (NOT_FIXABLE_OUTCOME, *_WRITER_REASONS, CAP_REASON)
_NODES: Final = (WRITE_NODE, REVISE_NODE, ARCH_NODE, UNFIXABLE_PUSH_NODE)


@dataclass(frozen=True)
class GatesPark:
    title: str
    body: str


@functools.cache
def gates_template(name: str) -> str:
    resource = files("devscene_flow_host.host") / GATES_TEMPLATE_DIRECTORY / name
    return resource.read_bytes().decode("utf-8").removesuffix("\n")


def _render(template: str, values: Mapping[str, str]) -> str:
    pattern = re.compile("<(" + "|".join(re.escape(token) for token in values) + ")>")
    return pattern.sub(lambda match: values[match.group(1)], template)


def without_marker(text: str, stand_in: str) -> str:
    return stand_in if UNTRUSTED_END_MARKER in text else text


def quote_block(text: str) -> str:
    return "\n".join(f"> {line}" if line else ">" for line in text.splitlines())


def _question_sections(questions: Sequence[str]) -> str:
    sections: list[str] = []
    for k, item in enumerate(questions, start=1):
        first, _, rest = without_marker(item, RESERVED_MARKER_TEXT).partition("\n")
        section = QUESTION_HEADING.format(k=k, first=first)
        rest = rest.lstrip("\n").rstrip("\n")
        sections.append(f"{section}\n\n{rest}" if rest else section)
    return "\n\n".join(sections)


def _rerun_note(gate_round: int, commit_path: str) -> str:
    return _render(
        gates_template(RERUN_NOTE_TEMPLATE),
        {"gate_round": str(gate_round), "commit_path": commit_path},
    )


def _detail(
    reason: str,
    *,
    writer: bool,
    questions: Sequence[str],
    blocker: str | None,
    findings_file: str | None,
    cap: int,
    failure: str | None,
) -> str:
    if reason == QUESTIONS_OUTCOME:
        if not questions:
            raise ValueError("a questions park needs at least one question")
        return _question_sections(questions)
    if reason == BLOCKER_OUTCOME:
        if blocker is None:
            raise ValueError("a blocker park needs the blocker text")
        stand_in = RESERVED_MARKER_TEXT if writer else GATE_RESERVED_MARKER_TEXT
        text = quote_block(without_marker(blocker, stand_in))
        return _render(gates_template(BLOCKER_DETAIL_TEMPLATE), {"blocker": text})
    if reason == ERROR_REASON:
        stand_in = RESERVED_MARKER_TEXT if writer else GATE_RESERVED_MARKER_TEXT
        quoted = quote_block(without_marker(failure or NOT_CAPTURED, stand_in))
        cause = (WRITER_FAILED if writer else GATE_FAILED).format(reason=quoted)
        return _render(gates_template(ERROR_DETAIL_TEMPLATE), {"cause": cause})
    if findings_file is None:
        raise ValueError("a cap park needs the latest findings file")
    values = {"cap": str(cap), "findings_file": findings_file}
    return _render(gates_template(CAP_DETAIL_TEMPLATE), values)


def gates_park(
    reason: str,
    *,
    node: str,
    gate_round: int,
    index_path: str,
    under_clause: bool,
    questions: Sequence[str],
    blocker: str | None,
    findings_file: str | None,
    cap: int,
    state_dir: str,
    failure: str | None,
    commit_path: str | None = None,
    entry: str = RUN_GATES_ENTRY,
) -> GatesPark:
    if reason not in _REASONS:
        raise ValueError(f"unknown Phase G park reason '{reason}'")
    if node not in _NODES:
        raise ValueError(f"'{node}' raises no Phase G park")
    if reason == NOT_FIXABLE_OUTCOME and node == UNFIXABLE_PUSH_NODE:
        body = _render(
            gates_template(NOT_FIXABLE_TEMPLATE),
            {
                "index_path": index_path,
                "gate_round": str(gate_round),
                "state_dir": state_dir,
                "run_gates_entry": entry,
            },
        )
        return GatesPark(NOT_FIXABLE_TITLE.format(gate_round=gate_round), body)
    writer = node in (WRITE_NODE, REVISE_NODE)
    if writer and reason in _WRITER_REASONS:
        template, title = WRITER_TEMPLATE, WRITER_TITLE
    elif node == ARCH_NODE and reason in _GATE_REASONS:
        template, title = GATE_TEMPLATE, GATE_TITLE
    else:
        raise ValueError(f"'{node}' raises no Phase G park for reason '{reason}'")
    detail = _detail(
        reason,
        writer=writer,
        questions=questions,
        blocker=blocker,
        findings_file=findings_file,
        cap=cap,
        failure=failure,
    )
    if writer and reason == QUESTIONS_OUTCOME and not under_clause:
        if commit_path is None:
            raise ValueError("a questions park without the clause needs the commit path")
        detail = f"{_rerun_note(gate_round, commit_path)}\n\n{detail}"
    values = {
        "index_line": INDEX_LINE.format(index_path=index_path) if under_clause else "",
        "node": node,
        "gate_round": str(gate_round),
        "reason": reason,
        "detail": detail,
    }
    body = _render(gates_template(template), values)
    return GatesPark(title.format(gate_round=gate_round, reason=reason), body)


def round_cap_park(
    *, gate_round: int, cap: int, logs: Sequence[str], index_path: str, commit_path: str
) -> GatesPark:
    if not logs:
        raise ValueError("a round-cap park needs at least one log")
    values = {
        "gate_round": str(gate_round),
        "cap": str(cap),
        "logs": "\n".join(f"- `{log}`" for log in logs),
        "index_path": index_path,
        "rerun_note": _rerun_note(gate_round, commit_path),
    }
    body = _render(gates_template(ROUND_CAP_TEMPLATE), values)
    return GatesPark(ROUND_CAP_TITLE.format(gate_round=gate_round, cap=cap), body)


def users_files_park(refusal: str) -> GatesPark:
    body = _render(gates_template(USERS_FILES_TEMPLATE), {"refusal": refusal})
    return GatesPark(USERS_FILES_TITLE, body)
