"""The rule this file exists to enforce: the statistics and the observations of a user-review round
cut at any point go on when the round is started again, whichever way it ran before and runs next.
No committed step is done again, none is passed over that was not committed, no step's commit holds
the other's file, and the round asks about none of its own leftovers.

Every round starts with every entry up to `R5d` resolved, a statistics file of the task run at
`HEAD` and a note of the session about the interactive tests. But for one case `HEAD` holds an
observations file of the task run too. The points the round is cut at:
- the statistics writer, before it wrote and after;
- a process killed at the commit of the statistics, at that of the observations and at the lone tick
  of either entry: before the commit, with the tick made and nothing committed, and right after the
  commit landed. The host makes a lone tick before it asks for its commit, so there the first two
  are one;
- a call that ends between the observations' write and the note of their digest;
- a session with no note of its own, killed with `R5o` ticked, between two headless drives.
The first two are a session taken up both ways, and a headless drive taken up by a session. No
order of them is left out: each route leaves another record of its observations. The third is a
session's alone, since a headless drive notes no digest. In the fourth the round's block is all the
session added, so the start of the next drive leaves the file as `HEAD` has it.

The stops, each with its `go_on:` line and continued on one route: STOP while the writer is out and
once its return is there, the kill switch at the first, PAUSE at the second, and three overloaded
returns. Statistics that were written and not committed have the writer sent out again. PAUSE alone
waits for their commit.
The questions, one of each step, left open when the session ended: asked again with nothing driven
and then answered, or answered before the next start, and continued both ways.
A return handed back after a headless drive went on is refused with nothing changed.

Every case ends with the statistics, observations, ledger marks and commits of the uninterrupted
round: one commit of the statistics and one block under the round's label. The observations are read
whole. These differences are allowed, and each is a literal where it occurs:
- a round whose writer wrote nothing has no commit of the statistics, and one whose observations'
  commit was refused has no block of its own, interrupted or not;
- a drive that finds `R5o` ticked is ended at the tick of `R5c`;
- a drive that noticed nothing before the observations' step has its own section only once it is
  stopped: a session adds it at the end of the file, a headless drive before the round's block;
- the commits a question adds: the answer's screen, and what each call noticed that ended after the
  observations' step.

What a headless drive does otherwise than a session, asserted as it is today: it does not take back
a lone tick of `R5s` or `R5o` that no commit holds. It commits the ledger as it is on disk, under
another subject, and goes on.

A drive of either route is ended by a `STOP` once `R5o` is committed, and commits that observation.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graphs and the commit-message
policy, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered, with what proves each:
- A headless drive taken up by a headless one: `test_user_review_statistics_interruptions.py` and
  `test_user_review_observations_interruptions.py`.
- The kill switch once the writer returned, PAUSE while it is out, and each stop continued on the
  other route: `test_terminal_closing_interruptions.py` →
  `test_a_stop_keeps_the_answer_of_the_writer_that_is_out`, through the same signals.
- The three overloaded returns continued by a session: that file's
  `test_three_overloaded_returns_stop_the_run_and_the_writer_goes_out_again`.
- A held push of the statistics left open: that file's
  `test_a_question_left_open_is_asked_until_it_is_answered`.
- A refused tick of `R5o`, and a tick that landed wrong:
  `test_terminal_review_closing_agreement.py` → `test_a_refused_tick` and
  `test_a_tick_that_landed_wrong`.
- What each route sends the writer: that same agreement suite.
- A cut at a step after `R5o`.
- A change of the user's own in either file, and the question about it.
"""

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Final, Protocol, TypeAlias

import pytest

from devscene_flow_host.host.closing_files import ClosingFilesRecord
from docs_catalog_drive_run import SCREEN_REVIEWER
from fix_plan_drive_run import LEDGER, PAIRS, Cut
from round_fixtures import git
from round_planning_run import RoundPlanningRun, outcome_of, updates_statistics
from task_planning_run import (
    OBSERVATIONS,
    STATISTICS,
    STATISTICS_WRITER,
    Script,
    answers_in_a_terminal,
    marked,
    writes_no_statistics,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
    read_action,
)

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x"
_NOTES: Final = "state/scratch/session_observations/feat_x/user_review_1.md"
_WORKFLOW: Final = ".github/workflows/ci.yml"
_BEFORE: Final = "# Statistics\n"
_AFTER: Final = "# Statistics\n\nAfter the review.\n"
_CUT_SHORT: Final = "# Cut short\n"
_WRITES: Final[Script] = {STATISTICS_WRITER: [updates_statistics(_AFTER)]}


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


# --- the commits ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked and the one before it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()

    def without_its_tick(self) -> "_Landed":
        return _Landed(self.subject, tuple(each for each in self.files if each != LEDGER))


def _flip(entry: str) -> _Landed:
    return _Landed(f"chore: Flow progress {entry} for feat_x", (LEDGER,), (entry,))


def _ledger_as_on_disk(entry: str) -> _Landed:
    return _Landed("chore: Add flow-progress ledger for feat_x", (LEDGER,), (entry,))


_UPDATED: Final = _Landed(
    "chore: Update branch statistics for feat_x", (STATISTICS, LEDGER), ("R5s",)
)
_OBSERVED: Final = _Landed(
    "chore: Log improvement observations for feat_x", (LEDGER, OBSERVATIONS), ("R5o",)
)
# Those a drive or a call had left when it ended.
_AT_THE_END: Final = _OBSERVED.without_its_tick()
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress R0 for feat_x", (LEDGER,))


def _log(run: RoundPlanningRun) -> list[_Landed]:
    """The commits after the planted ones."""
    run.assert_no_refused_commit()
    landed, before = [], set[str]()
    for sha in git(run.copy, "log", "--reverse", "--format=%H").splitlines():
        files = tuple(git(run.copy, "show", "--format=", "--name-only", sha).splitlines())
        held = git(run.copy, "ls-tree", "--name-only", sha, LEDGER)
        entries = {*marked(git(run.copy, "show", f"{sha}:{LEDGER}"), "x")} if held else set[str]()
        message = git(run.copy, "show", "-s", "--format=%B", sha).strip()
        assert before <= entries, f"{message} takes a tick back"
        if message != "fixture":
            landed.append(_Landed(message, files, tuple(sorted(entries - before))))
        before = entries
    return landed


# --- the observations -----------------------------------------------------------------------------

# An entry's problem and its evidence.
_Entry: TypeAlias = tuple[str, str]
_Section: TypeAlias = tuple[_Entry, ...]
# A `# ` line, a drive's without its time, with the entries under it.
_Block: TypeAlias = tuple[str, _Section]

_DRIVE: Final = "# Run driver"
_HEADING: Final = re.compile(r"^(# .+)\n", re.MULTILINE)
_DRIVE_HEADING: Final = re.compile(r"# Run driver — \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
_ENTRY: Final = re.compile(
    r"## (?P<problem>.+)\n- \*\*category:\*\* .+\n- \*\*evidence:\*\* (?P<evidence>.+)\n"
    r"- \*\*cost this run:\*\* .+\n\n"
)
_TABLE: Final = "seq node agent attempt result duration cost: "
_SESSIONS: Final = "Agent sessions of this drive"


def _observed(run: RoundPlanningRun) -> list[_Block]:
    """The whole file at `HEAD`. A line that is in no entry fails the case."""
    first, *parts = _HEADING.split(git(run.copy, "show", f"HEAD:{OBSERVATIONS}"))
    assert first == "", first
    blocks = []
    for heading, text in zip(parts[::2], parts[1::2], strict=True):
        body = text.removeprefix("\n")
        found = list(_ENTRY.finditer(body))
        assert "".join(each[0] for each in found) == body, body
        entries = tuple(_unmeasured(each["problem"], each["evidence"]) for each in found)
        blocks.append((_DRIVE if _DRIVE_HEADING.fullmatch(heading) else heading, entries))
    return blocks


def _unmeasured(problem: str, evidence: str) -> _Entry:
    """A session's row loses its number, duration and cost, which a terminal knows otherwise."""
    if problem != _SESSIONS:
        return problem, evidence
    rows = []
    for row in evidence.removeprefix(_TABLE).split("; "):
        _, *words = row.split()
        rows.append(" ".join(words if words[-1] == "running" else words[:-2]))
    return _sessions(*rows)


def _sessions(*rows: str) -> _Entry:
    return (_SESSIONS, "; ".join(rows))


_SCREEN: Final = "screen_review prompt-injection-reviewer 1/3 SAFE"
_WROTE: Final = _sessions("write statistics-plan-writer 1/3 written")
_OUT: Final = _sessions("write statistics-plan-writer running")
_INTERRUPTED: Final[_Entry] = (
    "Work was redone after a resume",
    "still running when the last drive was killed: write (statistics-plan-writer)",
)
_NOTED: Final[_Entry] = ("The test server was started twice", "two starts")
_STOPPED: Final[_Entry] = ("A STOP file ended the run", "state/STOP present")
_TASK_RUN: Final[_Block] = ("# Task run", ())
_LABEL: Final = "# User-review fix round 1 — Fix 1"
_ROUND: Final[_Block] = (
    _LABEL,
    (("A phase or reviewer changed nothing", "the fix plan's architecture review"),),
)


# --- the planted round and its variants -----------------------------------------------------------


def _nothing(_run: RoundPlanningRun) -> None:
    return None


@dataclass(frozen=True)
class _Variant:
    """A round by what its steps have to commit. `commits` are those of the uninterrupted round,
    less those of a drive's or a call's end, and `at_the_writer` is what it observes there. `before`
    acts on the planted round. `labelled` is whether the round's own block lands."""

    name: str
    commits: tuple[_Landed, ...]
    script: Script
    at_the_writer: _Section
    before: Callable[[RoundPlanningRun], None] = _nothing
    statistics: str = _AFTER
    labelled: bool = True

    def plant(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        observed: bool = True,
        noted: bool = True,
    ) -> RoundPlanningRun:
        """With `observed`, `HEAD` holds the task run's observations. With `noted`, the session has
        noted something about the interactive tests."""
        run = RoundPlanningRun(tmp_path, monkeypatch)
        run.restore_at_start()
        if observed:
            run.write(OBSERVATIONS, "# Task run\n")
            run.commit(OBSERVATIONS)
        run.plant_documented(typed=True, statistics=_BEFORE)
        if noted:
            run.notes_tests()
        self.before(run)
        return run


_WHOLE: Final = _Variant("whole", (_UPDATED, _OBSERVED), _WRITES, (_WROTE,))
# Each of these leaves one step nothing to commit but its tick.
_NO_STATISTICS: Final = _Variant(
    "no-statistics",
    (_flip("R5s"), _OBSERVED),
    {STATISTICS_WRITER: [writes_no_statistics("no story index")]},
    (
        _sessions("write statistics-plan-writer 1/3 not_written"),
        ("The statistics writer wrote no branch statistics", "no story index"),
    ),
    statistics=_BEFORE,
)
_NO_OBSERVATIONS: Final = _Variant(
    "observations-refused",
    (_UPDATED, _flip("R5o"), _AT_THE_END),
    _WRITES,
    (_WROTE,),
    before=lambda run: run.refuse_commit_of("observations-R5o", times=1),
    labelled=False,
)


# --- going on, and the end every case shares ------------------------------------------------------

_REPLY: Final = "It is done.\n"


@dataclass(frozen=True)
class _Reply:
    """The answer to question 1: given once it is asked again, or there already."""

    asked_again: bool


class _GoOn(Protocol):
    def __call__(
        self, run: RoundPlanningRun, script: Script, reply: _Reply | None = None, /
    ) -> None: ...


def _until(run: RoundPlanningRun, reply: _Reply | None, *, over: bool) -> str:
    """The entry whose commit ends the next drive: `R5o`, or `R5c` when the drive finds that one
    ticked, as `over` says. With a `reply` the latter ends at the screen of its answer."""
    if over and reply is not None:
        run.stop_at_the_answer()
    return "R5c" if over and reply is None else "R5o"


def _typed_again(run: RoundPlanningRun, script: Script, reply: _Reply | None = None, /) -> None:
    replies = [_REPLY] if reply is not None and reply.asked_again else []
    # A session takes back a tick `HEAD` lacks.
    over = "R5o" in marked(git(run.copy, "show", f"HEAD:{LEDGER}"), "x")
    with run.stops_after(_until(run, reply, over=over)):
        action = drive_session(run, "user_review", answers_in_a_terminal(script), replies=replies)
    assert (action.kind, action.reason) == ("stopped", "stop"), action


def _headless(run: RoundPlanningRun, script: Script, reply: _Reply | None = None, /) -> None:
    if reply is not None and reply.asked_again:
        run.answer(1, _REPLY)
    until = _until(run, reply, over="R5o" in marked(run.read(LEDGER), "x"))
    _drive_headless(run, script, until, consumed="" if reply is None else "consumed: 1\n")


def _drive_headless(run: RoundPlanningRun, script: Script, until: str, consumed: str = "") -> None:
    run.script(script)
    assert run.drive_headless(until=until) == (3, f"stopped: stop\n{consumed}", ""), run.log()


_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)
_three_orders: Final = pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)


def _drives(*sections: _Section) -> list[_Block]:
    """A drive that noticed nothing has no section."""
    return [(_DRIVE, section) for section in sections if section]


def _commits_changing(run: RoundPlanningRun, text: str, relative: str) -> list[str]:
    """The commits that change how often `text` is in the file."""
    return git(run.copy, "log", "--format=%H", f"-S{text}", "--", relative).splitlines()


def _assert_ended(
    run: RoundPlanningRun,
    commits: Sequence[_Landed],
    observed: Sequence[_Block],
    *,
    variant: _Variant = _WHOLE,
    writers: int = 1,
    digested: bool = False,
) -> None:
    """`writers` is how often the writer went out. With `digested` the last drive went on to the
    tick of `R5c`."""
    log = _log(run)
    assert log == list(commits)
    assert _observed(run) == list(observed)
    labels = git(run.copy, "show", f"HEAD:{OBSERVATIONS}").count(_LABEL)
    assert labels == variant.labelled
    labelling = _commits_changing(run, _LABEL, OBSERVATIONS)
    assert labelling == (_commits_changing(run, "- [x] R5o. ", LEDGER) if variant.labelled else [])
    subjects = [each.subject for each in log]
    assert subjects.count(_UPDATED.subject) == (variant.statistics == _AFTER)
    for each in log:
        assert not {STATISTICS, OBSERVATIONS} <= {*each.files}

    agents = [each.agent for each in run.started if each.agent != SCREEN_REVIEWER]
    assert agents == [STATISTICS_WRITER] * writers
    outcome = outcome_of(run)
    assert outcome.uncommitted == ()
    assert outcome.files[STATISTICS] == variant.statistics
    ticked = ("R0", "R1", "R2", "R3", "RG", "R5s", "R5o", *(["R5c"] if digested else []))
    assert marked(outcome.ledger, "x") == ticked
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")
    assert not run.exists(_NOTES)


@_both_ways
@pytest.mark.parametrize(
    "variant", [_WHOLE, _NO_STATISTICS, _NO_OBSERVATIONS], ids=lambda variant: variant.name
)
def test_an_uninterrupted_round_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variant: _Variant, go_on: _GoOn
) -> None:
    run = variant.plant(tmp_path, monkeypatch)

    go_on(run, variant.script)

    commits = [*variant.commits, *([_AT_THE_END] if variant.labelled else [])]
    section = (*variant.at_the_writer, _NOTED, _STOPPED)
    block = [_ROUND] if variant.labelled else []
    _assert_ended(run, commits, [_TASK_RUN, *_drives(section), *block], variant=variant)


# --- a cut at the writer --------------------------------------------------------------------------


def _cut_a_session(run: RoundPlanningRun, *, wrote: bool) -> Action:
    answers = answers_in_a_terminal({STATISTICS_WRITER: [updates_statistics(_CUT_SHORT)]})
    return drive_session(run, "user_review", answers, cut=SessionCut(1, wrote))


@_three_orders
@pytest.mark.parametrize("wrote", [False, True], ids=["out", "wrote"])
def test_a_round_cut_at_the_writer_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wrote: bool, was_headless: bool, go_on: _GoOn
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch)
    if was_headless:
        run.script(_WRITES)
        left = {STATISTICS: _CUT_SHORT} if wrote else {}
        run.drive_until_killed(Cut(STATISTICS_WRITER.partition(":")[2], 1, left))
    else:
        _cut_a_session(run, wrote=wrote)
    assert run.read(STATISTICS) == (_CUT_SHORT if wrote else _BEFORE)
    assert _log(run) == []

    go_on(run, _WRITES)

    sections = _drives((_OUT,), (_INTERRUPTED, _WROTE, _NOTED, _STOPPED))
    commits = [*_WHOLE.commits, _AT_THE_END]
    _assert_ended(run, commits, [_TASK_RUN, *sections, _ROUND], writers=2)


# --- a kill at a commit ---------------------------------------------------------------------------


def _drive_to_the_kill(run: RoundPlanningRun, script: Script, *, headless: bool) -> None:
    if headless:
        run.script(script)
        run.drive_until_killed()
    else:
        drive_session_until_killed(run, "user_review", answers_in_a_terminal(script))


_KILLS: Final = (
    ("statistics-update-R5s", _WHOLE, ("before", "ticked", "landed")),
    ("observations-R5o", _WHOLE, ("before", "ticked", "landed")),
    # The host itself sets a tick made alone before it asks for the commit.
    ("ledger-flip-R5s", _NO_STATISTICS, ("before", "landed")),
    ("ledger-flip-R5o", _NO_OBSERVATIONS, ("before", "landed")),
)


@_three_orders
@pytest.mark.parametrize(
    ("kind", "variant", "when"),
    [
        pytest.param(kind, variant, when, id=f"{kind}-{when}")
        for kind, variant, points in _KILLS
        for when in points
    ],
)
def test_a_round_killed_at_a_commit_is_taken_up(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
    variant: _Variant,
    when: str,
    was_headless: bool,
    go_on: _GoOn,
) -> None:
    run = variant.plant(tmp_path, monkeypatch)
    run.kill_at_commit(kind, landed=when == "landed", ticked=when == "ticked")
    _drive_to_the_kill(run, variant.script, headless=was_headless)
    at_the_statistics = kind.endswith("R5s")
    at = 0 if at_the_statistics else 1
    made = variant.commits[: at + (when == "landed")]
    assert _log(run) == list(made)
    lone = kind.startswith("ledger-flip")
    assert (kind[-3:] in marked(run.read(LEDGER), "x")) == (lone or when != "before")

    headless = go_on is _headless
    again = kind == "statistics-update-R5s" and when != "landed"
    script = _WRITES if again else {}
    if headless and when == "ticked":
        # The drive takes the tick back, so it ends as after a kill before the commit.
        _drive_headless(run, script, "R5o")
    else:
        go_on(run, script)

    commits = list(variant.commits)
    # A session takes back a lone tick `HEAD` lacks, and a headless drive commits it.
    if headless and lone and when != "landed":
        commits = [*made, _ledger_as_on_disk(kind[-3:]), *variant.commits[at + 1 :]]
    block = [_ROUND] if variant.labelled else []
    # The drive that writes the observations takes the note over.
    first: _Section = (*variant.at_the_writer, _NOTED)
    second: _Section = ()
    if at_the_statistics:
        first = variant.at_the_writer
        second = (_WROTE, _NOTED) if again else (_NOTED,)
    digested = not at_the_statistics and (when == "landed" or (headless and lone))
    # What a refused commit left is in the one commit at that drive's end.
    kept = commits if variant.labelled else commits[:-1]
    commits = [*kept, *([_flip("R5c")] if digested else []), _AT_THE_END]
    if digested or not (headless or second):
        blocks = [*_drives(first), *block, *_drives((_STOPPED,))]
    else:
        blocks = [*_drives(first, (*second, _STOPPED)), *block]
    _assert_ended(
        run,
        commits,
        [_TASK_RUN, *blocks],
        variant=variant,
        writers=1 + again,
        digested=digested,
    )


def test_a_block_that_is_all_a_killed_session_added_is_written_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch, noted=False)
    _drive_headless(run, _WRITES, "R5s")
    run.kill_at_commit("observations-R5o", landed=False, ticked=True)
    _drive_to_the_kill(run, {}, headless=False)
    assert _log(run) == [_UPDATED, _AT_THE_END]
    assert "R5o" in marked(run.read(LEDGER), "x")
    assert run.read(OBSERVATIONS).count(f"{_LABEL}\n") == 1

    _drive_headless(run, {}, "R5o")

    commits = [_UPDATED, _AT_THE_END, _OBSERVED, _AT_THE_END]
    sections = _drives((_WROTE, _STOPPED), (_STOPPED,))
    _assert_ended(run, commits, [_TASK_RUN, *sections, _ROUND])


# --- a kill between the observations' write and the note of its digest ----------------------------


class _Killed(BaseException):
    """Stands for a killed call: no `except Exception` may catch it."""


@_both_ways
@pytest.mark.parametrize("observed", [True, False], ids=["file-at-head", "new-file"])
def test_a_round_killed_before_the_digest_of_its_observations_is_noted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, observed: bool, go_on: _GoOn
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch, observed=observed)
    note = ClosingFilesRecord.note

    def dies(record: ClosingFilesRecord, rel: str) -> None:
        if rel == OBSERVATIONS:
            raise _Killed
        note(record, rel)

    with monkeypatch.context() as patched:
        patched.setattr(ClosingFilesRecord, "note", dies)
        with pytest.raises(_Killed):
            drive_session(run, "user_review", answers_in_a_terminal(_WRITES))
    assert _log(run) == [_UPDATED]
    assert run.read(OBSERVATIONS).count(f"{_LABEL}\n") == 1
    status = " M" if observed else "??"
    assert outcome_of(run).uncommitted == (f"{status} {OBSERVATIONS}",)

    go_on(run, {})

    noticed, stopped = _drives((_WROTE, _NOTED), (_STOPPED,))
    commits = [*_WHOLE.commits, _AT_THE_END]
    older = [_TASK_RUN] if observed else []
    later = [stopped, _ROUND] if go_on is _headless else [_ROUND, stopped]
    _assert_ended(run, commits, [*older, noticed, *later])
    assert run.questions() == []


# --- the stops ------------------------------------------------------------------------------------

_KILL_SWITCH: Final[_Entry] = (
    "The global kill switch ended the run",
    "state/AUTONOMOUS_STOP (main checkout) present",
)


@pytest.mark.parametrize(
    ("name", "reason", "noticed", "returned", "go_on"),
    [
        pytest.param("STOP", "stop", (_STOPPED,), False, _typed_again, id="STOP-writer-out"),
        pytest.param("STOP", "stop", (_STOPPED,), True, _headless, id="STOP-between-two-calls"),
        pytest.param(
            *("AUTONOMOUS_STOP", "kill-switch", (_KILL_SWITCH,), False, _headless),
            id="kill-switch-writer-out",
        ),
        # A PAUSE is the user's own, and is no observation.
        pytest.param("PAUSE", "pause", (), True, _typed_again, id="PAUSE-between-two-calls"),
    ],
)
def test_a_stop_at_the_writer_is_gone_on_from(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    noticed: _Section,
    returned: bool,
    go_on: _GoOn,
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch)
    placed = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    answers = answers_in_a_terminal(_WRITES)
    if returned:
        cut = drive_session(run, "user_review", answers, cut=SessionCut(1, wrote=True))
        placed.touch()
        status, out, err = hand_back(run, cut)
        assert (status, err) == (0, "")
        action = read_action(out)
    else:
        action = drive_session(run, "user_review", answers, while_out={1: placed.touch})

    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {placed}, then type {_TYPED} to go on."
    assert [path for path in (run.copy / _RETURN_FILES).rglob("*") if path.is_file()] == []
    placed.unlink()
    # A PAUSE alone waits for the commit of the statistics.
    paused = name == "PAUSE"
    assert _log(run) == ([_UPDATED] if paused else [])
    assert outcome_of(run).uncommitted == (() if paused else (f" M {STATISTICS}",))

    go_on(run, {} if paused else _WRITES)

    again = (*([] if paused else [_WROTE]), _NOTED, _STOPPED)
    commits = [*_WHOLE.commits, _AT_THE_END]
    blocks = [_TASK_RUN, *_drives((_WROTE, *noticed), again), _ROUND]
    _assert_ended(run, commits, blocks, writers=1 if paused else 2)


def test_three_overloaded_returns_stop_the_round_and_the_writer_goes_out_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch)
    answers = answers_in_a_terminal({})
    answers[STATISTICS_WRITER] = [overload({STATISTICS: _CUT_SHORT})] * 3

    action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    assert _log(run) == []

    _headless(run, _WRITES)

    failed = "write statistics-plan-writer 1/3 failed"
    undelivered = [
        (
            "An undelivered dispatch was re-dispatched",
            f"nodes: write; consecutive undelivered sets: {n}; "
            "reason: API error: API Error: 529 Overloaded",
        )
        for n in (1, 2)
    ]
    stopped = (_sessions(failed, failed, failed), *undelivered)
    blocks = [_TASK_RUN, *_drives(stopped, (_WROTE, _NOTED, _STOPPED)), _ROUND]
    _assert_ended(run, [*_WHOLE.commits, _AT_THE_END], blocks, writers=4)


# --- the questions --------------------------------------------------------------------------------


def _hold_the_push_of_the_observations(run: RoundPlanningRun) -> None:
    run.await_push_of_a_workflow()
    run.hold_push_after("observations-R5o")


@dataclass(frozen=True)
class _Question:
    """`before` acts on the planted round and `remedy` is what the user does before answering.
    `made` are the commits when it is asked, `typed` and `headless` those after it on each route,
    and `first` is the section of the asked drive."""

    name: str
    title: str
    before: Callable[[RoundPlanningRun], None]
    remedy: Callable[[RoundPlanningRun], None]
    made: tuple[_Landed, ...]
    typed: tuple[_Landed, ...]
    headless: tuple[_Landed, ...]
    first: _Section
    variant: _Variant = _WHOLE


_QUESTIONS: Final = (
    _Question(
        "tick-R5s",
        "A call failed at tick (tick_statistics)",
        lambda run: run.refuse_commit_of("ledger-flip-R5s", times=1),
        _nothing,
        (),
        (_SCREENED, *_NO_STATISTICS.commits, _AT_THE_END),
        (_ledger_as_on_disk("R5s"), _SCREENED, _OBSERVED, _AT_THE_END),
        _NO_STATISTICS.at_the_writer,
        _NO_STATISTICS,
    ),
    # The step is over when it is asked, so every call that ends commits what it noticed. A session
    # screens the answer a second time, at its archived path.
    _Question(
        "held-push-of-the-observations",
        "Commits that change a workflow file need a push by hand",
        _hold_the_push_of_the_observations,
        RoundPlanningRun.take_pushes,
        (_UPDATED, _OBSERVED, _AT_THE_END),
        (_AT_THE_END, _AT_THE_END, _SCREENED, _AT_THE_END),
        (_SCREENED, _AT_THE_END),
        (_WROTE, _NOTED, ("A held push parked the run", _WORKFLOW)),
    ),
)


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """`HEAD` and every file of the run copy and of the main checkout outside `.git`."""
    files = {
        path.relative_to(root.parent).as_posix(): path.read_bytes()
        for root in (run.copy, run.main_repo)
        for path in root.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }
    # `run` clears the terminal record, an aid no answer depends on.
    record = (run.copy / "state/.flow_walker_state/terminal_runs/feat_x.json").relative_to(
        run.copy.parent
    )
    files.pop(record.as_posix(), None)
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


@_both_ways
@pytest.mark.parametrize("asked_again", [True, False], ids=["asked-again", "answered-at-once"])
@pytest.mark.parametrize("asked", _QUESTIONS, ids=lambda asked: asked.name)
def test_a_question_left_open_is_asked_until_it_is_answered(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    asked: _Question,
    asked_again: bool,
    go_on: _GoOn,
) -> None:
    run = asked.variant.plant(tmp_path, monkeypatch)
    asked.before(run)
    pair = (run.copy / PAIRS / "question_1.md", run.copy / PAIRS / "answer_1.md")

    action = drive_session(run, "user_review", answers_in_a_terminal(asked.variant.script))
    assert (action.kind, action.questions) == ("ask", (pair,)), action
    assert pair[0].read_text(encoding="utf-8").startswith(f"# {asked.title}\n")
    assert _log(run) == list(asked.made)

    if asked_again:
        files, started = _files(run), len(run.started)
        again = drive_session(run, "user_review", {})
        assert (again.kind, again.questions) == ("ask", (pair,)), again
        assert _files(run) == files
        assert len(run.started) == started

    asked.remedy(run)
    if not asked_again:
        run.answer(1, _REPLY)
    go_on(run, {}, _Reply(asked_again))

    headless = go_on is _headless
    if asked.name == "tick-R5s":
        later = _drives(asked.first, (_sessions(_SCREEN), _NOTED, _STOPPED))
        blocks = [_TASK_RUN, *later, _ROUND]
    else:
        screens = _sessions(_SCREEN) if headless else _sessions(_SCREEN, _SCREEN)
        blocks = [_TASK_RUN, *_drives(asked.first), _ROUND, *_drives((screens, _STOPPED))]
    commits = [*asked.made, *(asked.headless if headless else asked.typed)]
    _assert_ended(run, commits, blocks, variant=asked.variant)


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "killed-on-its-way"])
def test_a_return_typed_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, finished: bool
) -> None:
    run = _WHOLE.plant(tmp_path, monkeypatch)
    # The writer answered, so nothing but the other route refuses the call.
    action = _cut_a_session(run, wrote=True)
    if finished:
        _headless(run, _WRITES)
    else:
        run.kill_at_commit("observations-R5o", landed=False)
        _drive_to_the_kill(run, _WRITES, headless=True)
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files
    _typed_again(run, {})
    section = (_INTERRUPTED, _WROTE, _NOTED, *([_STOPPED] if finished else []))
    commits = [*_WHOLE.commits, *([_AT_THE_END, _flip("R5c")] if finished else []), _AT_THE_END]
    blocks = [_TASK_RUN, *_drives((_OUT,), section), _ROUND, *_drives((_STOPPED,))]
    _assert_ended(run, commits, blocks, writers=2, digested=finished)
