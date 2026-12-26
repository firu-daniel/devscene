"""The rule this file exists to enforce: what went wrong in a user-review round up to its committed
fix plan is in the branch's observations file once the round's own observations step is over, on
either route and after any change of route, and nothing is there twice.

- One case per kind of entry a headless drive makes up to the plan: an agent that failed and went
  out again, one that ended in error, an overloaded return, a push that failed, a park, and work
  redone after a resume. A typed round's entries are literals, and a headless drive over the same
  answers leaves the same ones.
- One typed start that noticed something is one section, however often the round is typed again.
- A round that changed its route has its entries from the headless run's step or from the session's
  call, never from both.
- A finished round's entries are not written again by the next round, also when a person took them
  out of the file. A step whose commit was refused loses them.
- No typed call commits the file: only the session's step or a headless drive does.

These differences between the routes are allowed, and each is asserted:
- a session's duration and cost, `-` in a typed round, and its refused calls, which have no entry
  there;
- the number of a session, which a headless run counts on across its drives;
- the `STOP` file by which `round_planning_run.py` ends a headless drive after the plan, which is an
  entry of that drive.

The runs and the session's step at `R5o` are `round_planning_run.py`'s, and the session up to the
plan is `terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the
graphs, the entry's form and the hosts' problem texts, never taken from the output of the code under
test.

Deliberately not covered:
- The fixes and what follows them: their ledger entries are ticked by hand.
- A change of the user's own in the file before the step, and a hand-over that cannot be written:
  `tests/test_observations.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import ScriptedAnswer
from drive_scripts import pushed
from fix_plan_drive_run import LEDGER, Cut
from round_fixtures import git
from round_planning_run import (
    ROUND_WRITER,
    RoundPlanningRun,
    gate,
    round_index,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    OBSERVATIONS,
    AgentAnswer,
    Script,
    answers_in_a_terminal,
    asks,
)
from terminal_docs_run import SessionCut, drive_session, overload

_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_PUSH_STDOUT: Final = "../records/push-branch.out"
_PUSH_DOWN: Final = "push-branch.sh: push failed for feat_x: the remote is down"
_REPLY: Final = "Go on.\n"

_DRIVE: Final = "# Run driver"
_ROUND_1: Final = "# User-review fix round 1"
_ROUND_2: Final = "# User-review fix round 2"
_OWN: Final = "## The test server was started twice"
_TASK_RUN: Final = "# Task run"
_SESSIONS: Final = "## Agent sessions of this drive"
_REDISPATCHED: Final = (
    "## An agent session failed for an infrastructure reason and was re-dispatched"
)
_ERROR: Final = "## An agent session ended in error"
_UNDELIVERED: Final = "## An undelivered dispatch was re-dispatched"
_NOT_PUSHED: Final = "## A push node could not publish a landed commit"
_ASKED: Final = "## A writer's questions parked script-driven planning"
_ESCALATED: Final = "## A walker escalation parked script-driven planning"
_REDONE: Final = "## Work was redone after a resume"
_REFUSED_CALLS: Final = "## Agent sessions had refused tool calls"
_STOPPED: Final = "## A STOP file ended the run"
_NONE: Final = "observations: none\n"


def _added(count: int) -> str:
    return f"observations: {count} added to {OBSERVATIONS}\n"


# --- the file -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Entry:
    heading: str
    category: str
    evidence: str
    cost: str


_Section: TypeAlias = tuple[_Entry, ...]

_DRIVE_HEADING: Final = re.compile(r"^# Run driver — \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$", re.M)
_ENTRY: Final = re.compile(
    r"(?P<heading>## .+)\n- \*\*category:\*\* (?P<category>.+)\n"
    r"- \*\*evidence:\*\* (?P<evidence>.+)\n- \*\*cost this run:\*\* (?P<cost>.+)\n\n"
)
_TABLE: Final = "seq node agent attempt result duration cost: "
_ROW: Final = re.compile(r"(\d+) (\S+ \S+ \d/\d \S+) (\d+s) (\d+\.\d+)")
_RUNNING: Final = re.compile(r"(\d+) (\S+ \S+ running)")


def _committed(run: RoundPlanningRun) -> str:
    """The file at `HEAD`, which is the one on disk."""
    text = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    assert run.read(OBSERVATIONS) == text
    return text


def _headings(run: RoundPlanningRun) -> list[str]:
    """Every heading of the committed file in order, a drive's without its time."""
    text = _DRIVE_HEADING.sub(_DRIVE, _committed(run))
    return [line for line in text.splitlines() if line.startswith(("# ", "## "))]


def _sections(run: RoundPlanningRun) -> list[_Section]:
    """The entries of each drive's section, read whole: any other line fails the case."""
    first, *parts = _DRIVE_HEADING.split(_committed(run))
    assert first == ""
    sections = []
    for part in parts:
        body = part.partition(f"{_ROUND_1}\n")[0].removeprefix("\n\n")
        found = list(_ENTRY.finditer(body))
        assert "".join(each[0] for each in found) == body, body
        sections.append(tuple(_Entry(**each.groupdict()) for each in found))
    return sections


def _as_typed(sections: Sequence[_Section]) -> list[_Section]:
    """A headless run's sections less what a typed round cannot know, with each drive's sessions
    numbered from 1 and without the entry of the `STOP` file that ended the last drive."""
    typed = []
    before = 0
    for section in sections:
        count = 0
        entries = []
        for entry in section:
            if entry.heading in (_REFUSED_CALLS, _STOPPED):
                continue
            if entry.heading == _SESSIONS:
                rows = entry.evidence.removeprefix(_TABLE).split("; ")
                count = len(rows)
                own = "; ".join(_typed_row(row, before) for row in rows)
                entry = replace(entry, evidence=_TABLE + own)
            elif (numbered := re.match(r"#(\d+) ", entry.evidence)) is not None:
                own = f"#{int(numbered[1]) - before} {entry.evidence[numbered.end() :]}"
                entry = replace(entry, evidence=own)
            entries.append(entry)
        typed.append(tuple(entries))
        before += count
    return typed


def _typed_row(row: str, before: int) -> str:
    running = _RUNNING.fullmatch(row)
    if running is not None:
        return f"{int(running[1]) - before} {running[2]}"
    ended = _ROW.fullmatch(row)
    assert ended is not None, row
    return f"{int(ended[1]) - before} {ended[2]} - -"


def _table(*rows: str) -> _Entry:
    evidence = _TABLE + "; ".join(f"{n} {row}" for n, row in enumerate(rows, start=1))
    return _Entry(_SESSIONS, "flow-efficiency", evidence, f"{len(rows)} agent session(s)")


_SCREENED: Final = "screen_review prompt-injection-reviewer 1/3 SAFE - -"
_WRITER_ROW: Final = "fix_plan_writer user-review-fix-plan-writer {} - -"
_WRITER_OUT: Final = "fix_plan_writer user-review-fix-plan-writer running"
_WRITTEN: Final = _WRITER_ROW.format("1/3 returned")
_GATE_ROW: Final = "architecture_review architecture-reviewer {} - -"
_GATE_OUT: Final = "architecture_review architecture-reviewer running"
_PASSED: Final = _GATE_ROW.format("1/3 PASS")


# --- driving --------------------------------------------------------------------------------------


class _Overloaded(AgentAnswer):
    """The API refused the agent as overloaded."""

    def for_a_session(self) -> dict[str, object]:
        return {"overloaded": True}


class _WithRefusedCalls(AgentAnswer):
    """Two tool calls of the agent were refused, which its session's stream says."""

    def for_a_session(self) -> dict[str, object]:
        return {**super().for_a_session(), "denials": 2}


@pytest.fixture(autouse=True)
def _a_minute_per_reading(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two drives that start in one second would share a heading, and so a section."""

    class _Clock:
        readings = 0

        @classmethod
        def now(cls, tz: tzinfo | None = None) -> datetime:
            cls.readings += 1
            return datetime(2026, 1, 1, tzinfo=tz) + timedelta(minutes=cls.readings)

    for command in ("run_driver", "terminal_run"):
        monkeypatch.setattr(f"devscene_flow_host.commands.{command}.datetime", _Clock)


def _commits(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "log", "--format=%H", "--", OBSERVATIONS).split()


def _answers(script: Script) -> dict[str, list[ScriptedAnswer]]:
    answers = answers_in_a_terminal(script)
    for agent, scripted in script.items():
        for n, each in enumerate(scripted):
            if isinstance(each, _Overloaded):
                answers[agent][n] = overload()
    return answers


def _typed(
    run: RoundPlanningRun,
    script: Script,
    *,
    cut: SessionCut | None = None,
    replies: Sequence[str] = (),
    before_reply: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    """One session, up to its cut or to the hand-off. It leaves the file alone."""
    commits = _commits(run)
    action = drive_session(
        run, "user_review", _answers(script), cut=cut, replies=replies, before_reply=before_reply
    )
    assert _commits(run) == commits
    if cut is None:
        assert (action.kind, action.next_entry) == ("done", "R3"), action


def _headless(run: RoundPlanningRun, script: Script) -> None:
    """One drive, up to the committed plan."""
    run.script(script)
    status, out, err = run.drive_headless()
    assert (status, out.splitlines()[0], err) == (3, "stopped: stop", "")


def _tick(run: RoundPlanningRun, *entries: str, number: int = 1) -> None:
    """Resolves the entries by hand, and with `R3` the round's one finding."""
    index = round_index(number)
    lines = {LEDGER: [rf"- \[ \] {entry}\. " for entry in entries]}
    if "R3" in entries:
        lines[index] = [r"1\. \[ \] "]
    for path, patterns in lines.items():
        text = run.read(path)
        for pattern in patterns:
            text, count = re.subn(
                f"^{pattern}", lambda found: found[0].replace("[ ]", "[x]"), text, flags=re.M
            )
            assert count == 1, pattern
        run.write(path, text)
    run.commit(*lines)


def _closes(run: RoundPlanningRun, number: int = 1, *, refused: bool = False) -> str:
    """The session's fixes and its step at `R5o`. What the call for the entries said."""
    _tick(run, "R3", "RG", "R5s", number=number)
    commits = _commits(run)
    answer = run.close_observations(number, refused=refused)
    assert len(_commits(run)) == len(commits) + (not refused)
    assert "\n- [x] R5o. " in git(run.copy, "show", f"HEAD:{LEDGER}")
    return answer


def _assert_nothing_left(run: RoundPlanningRun) -> None:
    """The call typed again after the step. It empties the record, so a case about the next round
    leaves it out."""
    text = _committed(run)
    assert run.take_over_observations() == _NONE
    assert _committed(run) == text


# --- each kind of entry ---------------------------------------------------------------------------

_BAD: Final = AgentAnswer({"outcome": "returned"})
_BAD_REASON: Final = (
    "the return fails its schema: (root): {'outcome': 'returned'} is not valid under any of the "
    "given schemas"
)


def _script(
    writer: Sequence[AgentAnswer] = (writes_round_plan(),),
    reviewer: Sequence[AgentAnswer] = (gate(ARCHITECTURE_REVIEWER),),
) -> Script:
    return {ROUND_WRITER: list(writer), ARCHITECTURE_REVIEWER: list(reviewer)}


def _tried_again(attempt: int) -> _Entry:
    """The screen's session is the first, so the writer's are one ahead of its attempts."""
    who = f"#{attempt + 1} fix_plan_writer (user-review-fix-plan-writer)"
    return _Entry(
        _REDISPATCHED,
        "flow-efficiency",
        f"{who}: attempt {attempt} of 3: {_BAD_REASON}",
        "one re-dispatch of fix_plan_writer",
    )


def _with_a_push_that_fails() -> Script:
    """The remote is down from the writer's return to the reviewer's: one push."""
    plan, review = writes_round_plan(), gate(ARCHITECTURE_REVIEWER)
    down = {**plan.writes, _PUSH_STDOUT: f"{_PUSH_DOWN}\n"}
    up = {**review.writes, _PUSH_STDOUT: pushed("feat_x")}
    return _script([replace(plan, writes=down)], [replace(review, writes=up)])


@dataclass(frozen=True)
class _Kind:
    """`reply` answers the one question the round asks, if any. `headings` are the typed round's
    before the session's own block, and `sections` its entries."""

    script: Script
    headings: Sequence[str]
    sections: Sequence[_Section]
    reply: str | None = None


_KINDS: Final = {
    "failed-and-went-out-again": _Kind(
        _script([_BAD, writes_round_plan()]),
        [_DRIVE, _SESSIONS, _REDISPATCHED],
        [
            (
                _table(
                    _SCREENED,
                    _WRITER_ROW.format("1/3 failed"),
                    _WRITER_ROW.format("2/3 returned"),
                    _PASSED,
                ),
                _tried_again(1),
            )
        ],
    ),
    "ended-in-error": _Kind(
        _script([_BAD, _BAD, _BAD, writes_round_plan()]),
        [
            *(_DRIVE, _SESSIONS, _REDISPATCHED, _REDISPATCHED, _ERROR, _ESCALATED),
            *(_DRIVE, _SESSIONS),
        ],
        [
            (
                _table(_SCREENED, *(_WRITER_ROW.format(f"{n}/3 failed") for n in (1, 2, 3))),
                _tried_again(1),
                _tried_again(2),
                _Entry(
                    _ERROR,
                    "silent-failure",
                    f"#4 fix_plan_writer (user-review-fix-plan-writer): {_BAD_REASON}",
                    "one dispatch recorded as error",
                ),
                _Entry(
                    _ESCALATED,
                    "flow-efficiency",
                    "binding <escalate> at fix_plan_writer, reason error",
                    "planning parked",
                ),
            ),
            (_table(_SCREENED, _WRITTEN, _PASSED),),
        ],
        _REPLY,
    ),
    "overloaded": _Kind(
        _script(reviewer=[_Overloaded({}), gate(ARCHITECTURE_REVIEWER)]),
        [_DRIVE, _SESSIONS, _UNDELIVERED],
        [
            (
                _table(_SCREENED, _WRITTEN, _GATE_ROW.format("1/3 failed"), _PASSED),
                _Entry(
                    _UNDELIVERED,
                    "flow-efficiency",
                    "nodes: architecture_review; consecutive undelivered sets: 1; "
                    "reason: {overloaded}",
                    "one re-dispatch per node",
                ),
            )
        ],
    ),
    "push-failed": _Kind(
        _with_a_push_that_fails(),
        [_DRIVE, _SESSIONS, _NOT_PUSHED],
        [
            (
                _table(_SCREENED, _WRITTEN, _PASSED),
                _Entry(
                    _NOT_PUSHED,
                    "silent-failure",
                    _PUSH_DOWN,
                    "the landed commit stays unpushed until the next push",
                ),
            )
        ],
    ),
    "park": _Kind(
        _script([asks("Which screen is meant?"), writes_round_plan()]),
        [_DRIVE, _SESSIONS, _ASKED, _DRIVE, _SESSIONS],
        [
            (
                _table(_SCREENED, _WRITER_ROW.format("1/3 questions")),
                _Entry(
                    _ASKED,
                    "flow-efficiency",
                    "user-review-fix-plan-writer at fix_plan_writer",
                    "planning parked",
                ),
            ),
            (_table(_SCREENED, _WRITTEN, _PASSED),),
        ],
        _REPLY,
    ),
}


def _overload_reason(sections: Sequence[_Section], reason: str) -> list[_Section]:
    """`sections` with the text of the API's refusal, which each route's stand-in words itself."""
    return [
        tuple(
            replace(each, evidence=each.evidence.replace("{overloaded}", f"API error: {reason}"))
            for each in section
        )
        for section in sections
    ]


@pytest.mark.parametrize("kind", _KINDS.values(), ids=_KINDS.keys())
def test_each_kind_of_entry_is_in_the_rounds_file_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: _Kind
) -> None:
    run = _planted(tmp_path / "terminal", monkeypatch)
    _typed(run, kind.script, replies=[] if kind.reply is None else [kind.reply])
    assert not run.exists(OBSERVATIONS)
    entries = sum(each.startswith("## ") for each in kind.headings)

    assert _closes(run) == _added(entries)

    assert _headings(run) == [*kind.headings, _ROUND_1, _OWN]
    assert _sections(run) == _overload_reason(kind.sections, "API Error: 529 Overloaded")
    _assert_nothing_left(run)

    headless = _planted(tmp_path / "headless", monkeypatch)
    if kind.reply is not None:
        headless.script(kind.script)
        assert headless.drive_headless() == (3, "stopped: park\n", "")
        headless.answer(1, kind.reply)
        # The answers left go on in order.
        assert headless.drive_headless() == (3, "stopped: stop\nconsumed: 1\n", "")
    else:
        _headless(headless, kind.script)
    assert _headings(headless) == [*kind.headings, _STOPPED]
    assert _as_typed(_sections(headless)) == _overload_reason(kind.sections, "API Error: 529")


def _planted(root: Path, monkeypatch: pytest.MonkeyPatch) -> RoundPlanningRun:
    root.mkdir(exist_ok=True)
    return RoundPlanningRun(root, monkeypatch, layers=True)


def _redone(session: str) -> _Entry:
    return _Entry(
        _REDONE,
        "flow-efficiency",
        f"still running when the last drive was killed: {session}",
        "the uncommitted work is done again",
    )


def _kill_at_the_writer(run: RoundPlanningRun) -> None:
    run.script(_script())
    run.drive_until_killed(Cut("user-review-fix-plan-writer"))


_CUT_AT_THE_WRITER: Final = [_DRIVE, _SESSIONS, _DRIVE, _REDONE, _SESSIONS]
_AT_THE_WRITER: Final[list[_Section]] = [
    (_table(_SCREENED, _WRITER_OUT),),
    (
        _redone("fix_plan_writer (user-review-fix-plan-writer)"),
        _table(_WRITTEN, _PASSED),
    ),
]


def test_work_redone_after_a_resume_is_in_the_rounds_file_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path / "terminal", monkeypatch)
    _typed(run, {}, cut=SessionCut(2, wrote=False))
    _typed(run, _script())
    assert _closes(run) == _added(3)
    assert _headings(run) == [*_CUT_AT_THE_WRITER, _ROUND_1, _OWN]
    assert _sections(run) == _AT_THE_WRITER

    headless = _planted(tmp_path / "headless", monkeypatch)
    _kill_at_the_writer(headless)
    _headless(headless, _script())
    assert _headings(headless) == [*_CUT_AT_THE_WRITER, _STOPPED]
    assert _as_typed(_sections(headless)) == _AT_THE_WRITER


def test_what_only_a_sessions_stream_says(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    passing = gate(ARCHITECTURE_REVIEWER)
    script = _script(reviewer=[_WithRefusedCalls(passing.document, passing.writes)])
    run = _planted(tmp_path / "terminal", monkeypatch)
    _typed(run, script)
    assert _closes(run) == _added(1)
    assert _headings(run) == [_DRIVE, _SESSIONS, _ROUND_1, _OWN]
    assert _sections(run) == [(_table(_SCREENED, _WRITTEN, _PASSED),)]

    headless = _planted(tmp_path / "headless", monkeypatch)
    _headless(headless, script)
    assert _headings(headless) == [_DRIVE, _SESSIONS, _REFUSED_CALLS, _STOPPED]
    [(table, refused, _)] = _sections(headless)
    rows = table.evidence.removeprefix(_TABLE).split("; ")
    assert [_ROW.fullmatch(row) is not None for row in rows] == [True, True, True]
    assert refused == _Entry(
        _REFUSED_CALLS,
        "tooling-gap",
        "architecture-reviewer: 2 call(s) in 1 session(s)",
        "2 refused tool call(s)",
    )


# --- a round typed again --------------------------------------------------------------------------


def test_a_round_interrupted_and_typed_again_twice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _typed(run, {}, cut=SessionCut(2, wrote=False))
    _typed(run, _script(reviewer=[]), cut=SessionCut(2, wrote=False))
    _typed(run, _script(writer=[]))

    assert _closes(run) == _added(5)

    assert _headings(run) == [
        *(_DRIVE, _SESSIONS),
        *(_DRIVE, _REDONE, _SESSIONS),
        *(_DRIVE, _REDONE, _SESSIONS),
        *(_ROUND_1, _OWN),
    ]
    assert _sections(run) == [
        (_table(_SCREENED, _WRITER_OUT),),
        (
            _redone("fix_plan_writer (user-review-fix-plan-writer)"),
            _table(_WRITTEN, _GATE_OUT),
        ),
        (_redone("architecture_review (architecture-reviewer)"), _table(_PASSED)),
    ]


def test_a_round_typed_again_during_the_fixes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first start after the plan asks about a modified file and screens the answer. The second
    one notices nothing."""
    run = _planted(tmp_path, monkeypatch)
    _typed(run, _script())
    run.write("src/a.py", "a = 2\n")
    _typed(
        run,
        {},
        replies=["Put back.\n"],
        before_reply={1: lambda: run.write("src/a.py", "a = 1\n")},
    )
    _typed(run, {})

    assert _closes(run) == _added(2)

    assert _headings(run) == [_DRIVE, _SESSIONS, _DRIVE, _SESSIONS, _ROUND_1, _OWN]
    assert _sections(run) == [(_table(_SCREENED, _WRITTEN, _PASSED),), (_table(_SCREENED),)]


# --- changes of route -----------------------------------------------------------------------------


def _headless_step(run: RoundPlanningRun) -> None:
    """The fixes and the later entries are ticked, so the drive makes its step and ends."""
    _tick(run, "R3", "RG", "R5s", "R5c", "R5")
    run.script({})
    assert run.drive_headless() == (0, "consumed:\nnext: done\n", "")
    assert "\n- [x] R5o. " in git(run.copy, "show", f"HEAD:{LEDGER}")


def test_a_headless_run_that_takes_over_at_the_fixes_writes_the_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _typed(run, _script([_BAD, writes_round_plan()]))

    _headless_step(run)

    assert len(_commits(run)) == 1
    assert _headings(run) == [_DRIVE, _SESSIONS, _REDISPATCHED]
    _assert_nothing_left(run)


def test_a_headless_run_that_takes_over_after_the_call_writes_nothing_twice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The session ended between the call and its commit."""
    run = _planted(tmp_path, monkeypatch)
    _typed(run, _script([_BAD, writes_round_plan()]))
    assert run.take_over_observations() == _added(2)
    assert run.take_over_observations() == _NONE

    _headless_step(run)

    assert _headings(run) == [_DRIVE, _SESSIONS, _REDISPATCHED]


def test_a_headless_run_that_takes_over_the_planning_writes_the_sessions_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _typed(run, {}, cut=SessionCut(2, wrote=False))
    _headless(run, _script())
    assert len(_commits(run)) == 1
    assert _headings(run) == [*_CUT_AT_THE_WRITER, _STOPPED]

    # The session is back for the fixes. The headless run has written everything.
    _typed(run, {})
    assert _closes(run) == _NONE

    assert _headings(run) == [*_CUT_AT_THE_WRITER, _STOPPED, _ROUND_1, _OWN]


def test_a_session_that_takes_over_from_a_killed_headless_run_writes_its_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _kill_at_the_writer(run)
    # A killed drive leaves its file uncommitted.
    assert run.exists(OBSERVATIONS)
    _typed(run, _script())

    # The killed drive's one entry is in the file already.
    assert _closes(run) == _added(2)

    assert _headings(run) == [*_CUT_AT_THE_WRITER, _ROUND_1, _OWN]
    _assert_nothing_left(run)


# --- the next round -------------------------------------------------------------------------------


def _next_round(run: RoundPlanningRun, *, typed: bool) -> list[str]:
    """Finishes round 1 and plans round 2, which a session also closes. The headings it added."""
    _tick(run, "R5c", "R5")
    run.write(_REVIEW_2, "1. The label is cut\n")
    script = _script(
        [writes_round_plan(number=2)],
        [gate(ARCHITECTURE_REVIEWER, number=2)],
    )
    before = _headings(run)
    if typed:
        _typed(run, script)
        assert _closes(run, 2) == _added(1)
    else:
        _headless(run, script)
    after = _headings(run)
    assert after[: len(before)] == before
    return after[len(before) :]


_NEXT: Final = pytest.mark.parametrize("typed", [False, True], ids=["headless", "typed"])
_ROUND_2_ALONE: Final = {
    True: [_DRIVE, _SESSIONS, _ROUND_2, _OWN],
    False: [_DRIVE, _SESSIONS, _STOPPED],
}


@_NEXT
@pytest.mark.parametrize("taken_out", [False, True], ids=["kept", "taken-out"])
def test_the_next_round_gains_nothing_of_the_finished_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, taken_out: bool, typed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _typed(run, _script([_BAD, writes_round_plan()]))
    assert _closes(run) == _added(2)
    kept = [_DRIVE, _SESSIONS, _REDISPATCHED, _ROUND_1, _OWN]
    if taken_out:
        text = _committed(run)
        run.write(OBSERVATIONS, text[text.index(_ROUND_1) :])
        run.commit(OBSERVATIONS)
        kept = [_ROUND_1, _OWN]
    assert _headings(run) == kept

    assert _next_round(run, typed=typed) == _ROUND_2_ALONE[typed]


@_NEXT
def test_a_round_whose_step_failed_at_its_commit_loses_its_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, typed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.plant_finished_task(typed=True)
    _typed(run, _script([_BAD, writes_round_plan()]))
    assert _closes(run, refused=True) == _added(2)
    assert _headings(run) == [_TASK_RUN]

    assert _next_round(run, typed=typed) == _ROUND_2_ALONE[typed]
