"""The rule this file exists to enforce: once the round is over, the improvement observations of a
user-review round typed in a terminal hold what a headless round records of the same events, from
every part up to the tick of `R5`, and what an earlier version's session noted of the interactive
tests, each once, and nothing of the task run or of another round.

- One case per kind of entry, by the part that makes it. The planning: an agent that failed and went
  out again, one that ended in error, an overloaded return, a push that failed, and a park; work
  redone after a resume has a case of its own. The fixes: the first four again, a blocker, the
  review limit, a refused commit, a held push, a STOP and a PAUSE. The UI-test plan update: the
  first four again, questions, a blocker, the redo limit, a refused commit, a held push, a STOP and
  a PAUSE, which stops the update only at a writer that goes out again and has no entry of its own
  there. The gates: the first four again, questions, a blocker, the review limit, the fifth failed
  round, a refused commit, a held push, one still held once it was answered, a STOP and a PAUSE. The
  documentation phase: a survey that was not made, a list that cannot be read, one that was not
  committed, a skipped document, one whose commit was refused, an instruction an agent reported, the
  first four again, a held push and a STOP. The statistics and the observations: a writer that wrote
  no statistics, one that left the file unchanged, a refused commit of either step, and a push that
  failed at each of the two commits. The digest and the summary: one that was not written, a refused
  commit and a push that failed, for each of the two.
- In the gates the writer's questions, the fifth failed round, a refused commit, a held push the
  gates ask about themselves and a PAUSE have no entry of their own on either route: the session
  table alone tells of them.
- A typed round's entries are literals, and a headless drive over the same answers leaves the same
  ones. The file is read whole: a line no expected entry explains fails the case.
- Until the step the file is in no commit of a typed round, and no call changes it on disk. The step
  writes the entries in the sections of their drives, then the notes, then the round's derived
  entries under the round's label, in one commit with the tick of `R5o`. An entry noticed after that
  commit, in the digest and the summary too, lands in a second one at the end of the call. When a
  later start noticed it, its section follows the round's label.
- Those entries stay the older round's beside a newer review file: they are committed before that
  file's round starts, which does not add them again. So is the entry of a held push of the round's
  last commit, but the rows of the screens after its answer land with the newer round's step, in the
  section of their own drive.
- When the step's commit is refused, `R5o` is ticked alone, and the end of the call commits the
  entries and the notes. The derived ones are lost, as in a headless round.
- One typed start that noticed something is one section, however often the round is typed again. A
  start that noticed nothing leaves none.
- Either route takes over the notes an earlier version's session left, and makes none.
- A round that changed its route has the entries of both routes, each once, and the notes.
- A finished round's entries are not written again by the next round, also when its step landed
  beside the newer review file, when its commit was refused, and when a person took entries out of
  the file. Two rounds that noted something under one heading both keep their note.

These differences between the routes are allowed, and each is asserted:
- a session's duration and cost, `-` in a typed round, and its refused calls, which have no entry
  there;
- the number of a session, which a headless run counts on across its drives;
- the answer to a held push of the update or of the documentation phase, which a typed round screens
  twice, so its session table has one row more;
- the testers, and the implementers and reviewers of a failed test round's fixes, which a headless
  run does not start;
- a headless drive that ends before the step, which commits what it has as it ends. One that noticed
  nothing and made the file leaves its heading alone.

Either route goes to the round's end by itself. A drive a case ends before that is ended by a `STOP`
file, whose entry is that drive's last.

The runs are `round_planning_run.py`'s, and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the graphs, the entry's form and the hosts' problem texts,
never taken from the output of the code under test. A commit's id in an entry reads as its subject.

Deliberately not covered:
- What a failure of the statistics writer that is no answer of its own leaves: a shared function
  records it, which `tests/test_terminal_observations_agreement.py` proves.
- A park and a `STOP` in the digest and the completion: they add no kind of entry the earlier parts
  do not have. A held push there has a case for the newer review file beside it.
- A kill, a stop and a question in the statistics and the observations, and the prompts and commits
  of the four closing steps.
- Every condition the derived entries have: `tests/test_round_closing_observations.py`.
- An interrupted fix that left files, which a headless drive notes as restored and a session does
  not: `tests/test_terminal_observations_agreement.py`. The ones interrupted here left none.
- A change of the user's own in the file before the step: `tests/test_observations.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import ClassVar, Final, TypeAlias

import pytest

import fake_interactive_tests
import terminal_docs_run
from docs_catalog_drive_run import DOCS_REVIEWER, DOCS_WRITER, ScriptedAnswer
from docs_drive_run import GUIDE_TARGET, SETUP_TARGET
from drive_scripts import pushed
from fake_launcher import ends
from fix_item_drive_run import Fix
from fix_plan_drive_run import LEDGER, PAIRS, Cut
from round_fixtures import git
from round_planning_run import (
    FINDING,
    LAYER_REVIEWER,
    ROUND_WRITER,
    GateCommit,
    RoundPlanningRun,
    asks_about_ui_tests,
    gate,
    gate_key,
    reviews_fix,
    reviews_test_fix,
    reviews_test_round_fix,
    updates_statistics,
    updates_ui_tests,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    DIGEST,
    DOCS_LIST,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    OBSERVATIONS,
    STATISTICS,
    STATISTICS_WRITER,
    UI_INDEX,
    UI_TEST,
    UI_TESTER,
    UI_WRITER,
    AgentAnswer,
    Finding,
    Script,
    answers_in_a_terminal,
    asks,
    blocks,
    checks_fix_plan,
    fix_plan,
    implements,
    marked,
    reviews_document,
    surveys_documents,
    surveys_nothing,
    writes_document,
    writes_fix_plan,
    writes_no_statistics,
)
from terminal_docs_run import Action, SessionCut, drive_session, overload, read_action

_REVIEW_2: Final = "state/user_reviews/feat_x_review_2.md"
_NOTES: Final = "state/scratch/session_observations/feat_x/user_review_1.md"
_PUSH_STDOUT: Final = "../records/push-branch.out"
_PUSH_DOWN: Final = "push-branch.sh: push failed for feat_x: the remote is down"
_REPLY: Final = "Go on.\n"
_LOGGED: Final = "chore: Log improvement observations for feat_x"

_DRIVE: Final = "# Run driver"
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
_STOPPED: Final = "## A STOP file ended the A loop"
_RUN_STOPPED: Final = "## A STOP file ended the run"


# --- the file -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Entry:
    heading: str
    category: str
    evidence: str
    cost: str


_Section: TypeAlias = tuple[_Entry, ...]
# Each `# ` line, a drive's without its time, with the entries under it.
_Blocks: TypeAlias = list[tuple[str, _Section]]

_HEADING: Final = re.compile(r"^(# .+)\n", re.M)
_DRIVE_HEADING: Final = re.compile(r"# Run driver — \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
_ENTRY: Final = re.compile(
    r"(?P<heading>## .+)\n- \*\*category:\*\* (?P<category>.+)\n"
    r"- \*\*evidence:\*\* (?P<evidence>.+)\n- \*\*cost this run:\*\* (?P<cost>.+)\n\n"
)
_COMMIT_ID: Final = re.compile(r"\(([0-9a-f]{7,40})\)")
_TABLE: Final = "seq node agent attempt result duration cost: "
_ROW: Final = re.compile(r"(\d+) (\S+ \S+ \d/\d \S+) (\d+s) (\d+\.\d+)")
_RUNNING: Final = re.compile(r"(\d+) (\S+ \S+ running)")


def _read(run: RoundPlanningRun, sha: str) -> _Blocks:
    """The whole file as commit `sha` holds it."""

    def named(found: re.Match[str]) -> str:
        return f"({git(run.copy, 'show', '-s', '--format=%s', found[1]).strip()})"

    text = _COMMIT_ID.sub(named, git(run.copy, "show", f"{sha}:{OBSERVATIONS}"))
    first, *parts = _HEADING.split(text)
    assert first == "", first
    held = []
    for heading, body in zip(parts[::2], parts[1::2], strict=True):
        body = body.removeprefix("\n")
        found = list(_ENTRY.finditer(body))
        assert "".join(each[0] for each in found) == body, body
        drive = _DRIVE_HEADING.fullmatch(heading) is not None
        entries = tuple(_Entry(**each.groupdict()) for each in found)
        held.append((_DRIVE if drive else heading, entries))
    return held


def _commits(run: RoundPlanningRun) -> list[str]:
    """Those of the file, oldest first."""
    return git(run.copy, "log", "--reverse", "--format=%H", "--", OBSERVATIONS).split()


def _committed(run: RoundPlanningRun) -> _Blocks:
    """The file at `HEAD`, which is the one on disk."""
    assert run.read(OBSERVATIONS) == git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    return _read(run, "HEAD")


def _files(run: RoundPlanningRun, sha: str) -> list[str]:
    return sorted(git(run.copy, "show", "--format=", "--name-only", sha).splitlines())


def _step_is_open(run: RoundPlanningRun, revision: str = "HEAD") -> bool:
    """Whether `revision` has `R5o` still to come, a round with no ledger yet included."""
    if not git(run.copy, "ls-tree", "--name-only", revision, "--", LEDGER):
        return True
    return "R5o" in marked(git(run.copy, "show", f"{revision}:{LEDGER}"), " ")


def _assert_only_its_own_commits(run: RoundPlanningRun, *, refused: bool = False) -> None:
    """No other commit has the file. One ticks `R5o` with it, unless that one was `refused`."""
    commits = _commits(run)
    for sha in commits:
        assert git(run.copy, "show", "-s", "--format=%s", sha).strip() == _LOGGED
    ticking = [sha for sha in commits if _files(run, sha) == sorted([LEDGER, OBSERVATIONS])]
    assert len(ticking) == (0 if refused else 1)
    for sha in ticking:
        assert (_step_is_open(run, f"{sha}^"), _step_is_open(run, sha)) == (True, False)
    assert not _step_is_open(run)


def _unmeasured(held: _Blocks, *, typed: Sequence[int] = ()) -> _Blocks:
    """`held` less what a typed round cannot know, with each drive's sessions numbered from 1. The
    blocks at the places `typed` are a session's and stay as they are."""
    left = []
    before = 0
    for at, (heading, section) in enumerate(held):
        count = 0
        entries = []
        for entry in section if at not in typed else ():
            if entry.heading == _REFUSED_CALLS:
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
        left.append((heading, section if at in typed else tuple(entries)))
        before += count
    return left


def _typed_row(row: str, before: int) -> str:
    running = _RUNNING.fullmatch(row)
    if running is not None:
        return f"{int(running[1]) - before} {running[2]}"
    ended = _ROW.fullmatch(row)
    assert ended is not None, row
    return f"{int(ended[1]) - before} {ended[2]} - -"


# --- what is expected -----------------------------------------------------------------------------


def _table(*rows: str) -> _Entry:
    evidence = _TABLE + "; ".join(f"{n} {row}" for n, row in enumerate(rows, start=1))
    return _Entry(_SESSIONS, "flow-efficiency", evidence, f"{len(rows)} agent session(s)")


_SCREENED: Final = "screen_review prompt-injection-reviewer 1/3 SAFE - -"
_WRITER_ROW: Final = "fix_plan_writer user-review-fix-plan-writer {} - -"
_WRITER_OUT: Final = "fix_plan_writer user-review-fix-plan-writer running"
_WRITTEN: Final = _WRITER_ROW.format("1/3 returned")
_GATE_ROW: Final = "architecture_review architecture-reviewer {} - -"
_PASSED: Final = _GATE_ROW.format("1/3 PASS")
_STATED: Final = "write statistics-plan-writer 1/3 written - -"
_NOT_STATED: Final = "write statistics-plan-writer 1/3 not_written - -"
_STATISTICS_OUT: Final = "write statistics-plan-writer running"


def _stated(section: _Section) -> _Section:
    """`section` of a drive that went on to a statistics writer who wrote its file."""
    tables = [each for each in section if each.heading == _SESSIONS]
    if not tables:
        return (*section, _table(_STATED))
    [table] = tables
    n = table.evidence.count("; ") + 2
    longer = _Entry(
        _SESSIONS, table.category, f"{table.evidence}; {n} {_STATED}", f"{n} agent session(s)"
    )
    return tuple(longer if each is table else each for each in section)


def _stop(heading: str) -> _Entry:
    return _Entry(heading, "flow-efficiency", "state/STOP present", "no further dispatch")


def _noted(evidence: str = "two starts") -> _Entry:
    """The entry of `notes_tests`' note."""
    heading = "## The test server was started twice"
    return _Entry(heading, "flow-efficiency", evidence, "one minute")


_PLAN_CLEAN: Final = "the fix plan's architecture review"
_FIXES_CLEAN: Final = "the fixes' layer review"
_TEST_PLAN_CLEAN: Final = "the test fix plan review of gate round 1"
_TEST_FIXES_CLEAN: Final = "the test fixes' layer review of gate round 1"
_UI_FIXES_CLEAN: Final = "the layer review of the interactive tests' fixes"


def _unchanged(*names: str) -> _Entry:
    cost = f"{len(names)} phase(s) or reviewer(s) that changed nothing"
    heading = "## A phase or reviewer changed nothing"
    return _Entry(heading, "optimization", "; ".join(names), cost)


def _many_rounds(evidence: str) -> _Entry:
    heading = "## A unit needed three or more review rounds"
    return _Entry(heading, "optimization", evidence, "1 unit(s) with three or more rounds")


def _drives(*sections: _Section) -> _Blocks:
    return [(_DRIVE, section) for section in sections]


def _label(titles: str = "Fix 1", number: int = 1) -> str:
    """`titles` are the round's fix plan's."""
    return f"# User-review fix round {number} — {titles}"


_CLEAN_PLAN: Final[_Section] = (_unchanged(_PLAN_CLEAN),)


# --- driving --------------------------------------------------------------------------------------


class _Overloaded(AgentAnswer):
    """The API refused the agent as overloaded."""

    def for_a_session(self) -> dict[str, object]:
        return {"overloaded": True, "writes": dict(self.writes)}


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


def _planted(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, qa: bool = False, docs: bool = False
) -> RoundPlanningRun:
    """With `qa` the round updates its UI-test plan, and with `docs` it has a documentation phase.
    Its first gate round passes."""
    root.mkdir(exist_ok=True)
    run = RoundPlanningRun(root, monkeypatch, qa=qa, layers=True, docs=docs)
    run.gates(ends("pass"))
    return run


def _to_the_end(script: Script) -> Script:
    """`script` with a statistics writer who writes its file, where it has none."""
    return {STATISTICS_WRITER: [updates_statistics()], **script}


def _one_after_another(*scripts: Script) -> Script:
    """Each agent's answers of the first script, then those of the next one."""
    agents = {agent for script in scripts for agent in script}
    return {agent: [each for one in scripts for each in one.get(agent, ())] for agent in agents}


def _answers(script: Script) -> dict[str, list[ScriptedAnswer]]:
    answers = answers_in_a_terminal(script)
    for agent, scripted in script.items():
        for n, each in enumerate(scripted):
            if isinstance(each, _Overloaded):
                answers[agent][n] = overload(each.writes)
    return answers


def _on_disk(run: RoundPlanningRun) -> str | None:
    return run.read(OBSERVATIONS) if run.exists(OBSERVATIONS) else None


def _session(
    run: RoundPlanningRun,
    answers: Mapping[str, list[ScriptedAnswer]],
    *,
    cut: SessionCut | None = None,
    replies: Sequence[str] = (),
    before_reply: Mapping[int, Callable[[], None]] | None = None,
    while_out: Mapping[int, Callable[[], None]] | None = None,
    fixes: Sequence[Mapping[str, str]] = (),
) -> Action:
    """One session. No call of it commits or changes the file before the step."""
    held = (_on_disk(run), _commits(run))

    def looked_at(text: str) -> Action:
        if _step_is_open(run):
            assert (_on_disk(run), _commits(run)) == held
        return read_action(text)

    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(terminal_docs_run, "read_action", looked_at)
        return drive_session(
            run,
            "user_review",
            answers,
            cut=cut,
            replies=replies,
            before_reply=before_reply,
            while_out=while_out,
            fixes=fixes,
        )


def _assert_over(action: Action) -> None:
    assert action.kind == "done", action


def _typed(
    run: RoundPlanningRun,
    script: Script,
    *,
    while_out: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    """One session, up to the round's end."""
    _assert_over(_session(run, _answers(_to_the_end(script)), while_out=while_out))


def _cut_at(run: RoundPlanningRun, script: Script, agent: int) -> None:
    """One session that ends once its `agent`-th agent was handed out."""
    _session(run, _answers(script), cut=SessionCut(agent, wrote=False))


def _headless(run: RoundPlanningRun, script: Script, *, until: str | None = "R5") -> None:
    """One drive up to the tick of `until`, `None` for the last one before the gates. At `R5` it
    ends by itself."""
    run.script(script)
    ended = (0, "consumed:\nnext: done\n", "") if until == "R5" else (3, "stopped: stop\n", "")
    assert run.drive_headless(until=until) == ended


# --- each kind of entry ---------------------------------------------------------------------------


def _does_nothing(_run: RoundPlanningRun) -> None:
    pass


@dataclass(frozen=True)
class _Kind:
    """A round at its review file. `arms` plants what goes wrong. A round that asks is answered with
    `reply` as often as there are `remedies`, each applied before its answer. One that an agent's
    `signal` file stopped goes on once the file is gone. `took` is what the headless drive after
    each answer prints of the answers, where that is not that it used the new one.

    `sections` end where the kind's own part does, unless it `closes` the round. The writer of the
    statistics joins the last one, or with `ends_quietly` is alone in one more, since the last drive
    of the part noticed nothing. `typed_last` is a typed round's last one where it is not the
    headless one's. With `opens_quietly` the first drive notices nothing, so a headless one leaves
    its heading alone. The last `later` entries are noticed after the step's commit. Without
    `derived` that commit is refused."""

    script: Script
    sections: Sequence[_Section]
    fixes: Sequence[Fix] = ()
    arms: Callable[[RoundPlanningRun], None] = _does_nothing
    remedies: Sequence[Callable[[RoundPlanningRun], None]] = (_does_nothing,)
    reply: str | None = None
    signal: str | None = None
    took: Sequence[str] | None = None
    typed_last: _Section | None = None
    opens_quietly: bool = False
    ends_quietly: bool = False
    later: int = 0
    derived: _Section = _CLEAN_PLAN

    closes: ClassVar[bool] = False

    def plant(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        """`typed` says whose ledger the round has, where it has one."""
        run = self.planted(root, monkeypatch, typed=typed)
        self.arms(run)
        return run

    def planted(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        return _planted(root, monkeypatch)

    def blocks(self, *, typed: bool, reason: str) -> _Blocks:
        """The whole file. `reason` is the API's refusal, which each route's stand-in words
        itself."""
        sections = list(self.sections)
        if typed and self.typed_last is not None:
            sections[-1] = self.typed_last
        if self.ends_quietly:
            sections.append((_table(_STATED),))
        elif not self.closes:
            sections[-1] = _stated(sections[-1])
        if self.opens_quietly and not typed:
            sections.insert(0, ())
        titles = "; ".join(f"{fix.title}." for fix in self.fixes) or "Fix 1"
        found = _drives(*(_overloaded(section, reason) for section in sections))
        return [*found, (_label(titles), self.derived)] if self.derived else found

    def typed(self, run: RoundPlanningRun) -> None:
        answers = _answers(_to_the_end(self.script))
        if self.signal is not None:
            action = _session(run, answers)
            assert (action.kind, action.reason) == ("stopped", self.signal.lower()), action
            run.remove(f"state/{self.signal}")

        def acts(remedy: Callable[[RoundPlanningRun], None]) -> Callable[[], None]:
            return lambda: remedy(run)

        action = _session(
            run,
            answers,
            replies=[] if self.reply is None else [self.reply] * len(self.remedies),
            before_reply={n: acts(each) for n, each in enumerate(self.remedies, start=1)},
        )
        _assert_over(action)

    def headless(self, run: RoundPlanningRun) -> None:
        run.script(_to_the_end(self.script))
        consumed = ""
        if self.signal is not None:
            stopped = f"stopped: {self.signal.lower()}\n"
            assert run.drive_headless(until="R5") == (3, stopped, "")
            run.remove(f"state/{self.signal}")
        elif self.reply is not None:
            for n, remedy in enumerate(self.remedies, start=1):
                parked = (3, f"stopped: park\n{consumed}", "")
                assert run.drive_headless(until="R5") == parked
                remedy(run)
                run.answer(n, self.reply)
                consumed = f"consumed: {n}\n" if self.took is None else self.took[n - 1]
        consumed = consumed or "consumed:\n"
        assert run.drive_headless(until="R5") == (0, f"{consumed}next: done\n", "")


def _overloaded(section: _Section, reason: str) -> _Section:
    return tuple(
        replace(each, evidence=each.evidence.replace("{overloaded}", f"API error: {reason}"))
        for each in section
    )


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


def _parked(heading: str, evidence: str) -> _Entry:
    return _Entry(heading, "flow-efficiency", evidence, "planning parked")


_PLAN_KINDS: Final = {
    "failed-and-went-out-again": _Kind(
        _script([_BAD, writes_round_plan()]),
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
                _parked(_ESCALATED, "binding <escalate> at fix_plan_writer, reason error"),
            ),
            (_table(_SCREENED, _WRITTEN, _PASSED),),
        ],
        reply=_REPLY,
    ),
    "overloaded": _Kind(
        _script(reviewer=[_Overloaded({}), gate(ARCHITECTURE_REVIEWER)]),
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
        [
            (
                _table(_SCREENED, _WRITER_ROW.format("1/3 questions")),
                _parked(_ASKED, "user-review-fix-plan-writer at fix_plan_writer"),
            ),
            (_table(_SCREENED, _WRITTEN, _PASSED),),
        ],
        reply=_REPLY,
    ),
}


# --- each kind of entry the fixes make ------------------------------------------------------------

_FIX: Final = Fix(1, "Centre the button")
_NEXT_FIX: Final = Fix(2, "Share the label")
_CENTRED: Final = implements({"src/a.py": "a = 2\n"})
_SHARED: Final = implements({"src/label.py": "label\n"})
_FIXER_ROW: Final = "implement layer-implementer {} - -"
_FIXER_OUT: Final = "implement layer-implementer running"
_FIXED: Final = _FIXER_ROW.format("1/3 implemented")
_REVIEW_ROW: Final = "review layer-reviewer 1/3 {} - -"
_REVIEWED: Final = _REVIEW_ROW.format("PASS")
_FIXES_ESCALATED: Final = "## A walker escalation parked the A loop"


def _fixes(implementer: Sequence[AgentAnswer], reviewer: Sequence[AgentAnswer]) -> Script:
    return {IMPLEMENTER: list(implementer), LAYER_REVIEWER: list(reviewer)}


def _fix_tried_again(number: int, attempt: int) -> _Entry:
    """`number` is the session's in its drive."""
    who = f"#{number} implement (layer-implementer)"
    return _Entry(
        _REDISPATCHED,
        "flow-efficiency",
        f"{who}: attempt {attempt} of 3: {_BAD_REASON}",
        "one re-dispatch of implement",
    )


@dataclass(frozen=True)
class _FixKind(_Kind):
    """A round at its committed plan."""

    fixes: Sequence[Fix] = (_FIX,)
    derived: _Section = (_unchanged(_PLAN_CLEAN, _FIXES_CLEAN),)

    def planted(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        run = _planted(root, monkeypatch)
        run.plant_planned(*self.fixes, typed=typed)
        run.restore_at_start()
        return run


_FIX_KINDS: Final = {
    "failed-and-went-out-again": _FixKind(
        _fixes([_BAD, _CENTRED], [reviews_fix(1)]),
        [
            (
                _table(
                    _FIXER_ROW.format("1/3 failed"),
                    _FIXER_ROW.format("2/3 implemented"),
                    _REVIEWED,
                ),
                _fix_tried_again(1, 1),
            )
        ],
    ),
    "ended-in-error": _FixKind(
        _fixes([_BAD, _BAD, _BAD, _CENTRED], [reviews_fix(1)]),
        [
            (
                _table(*(_FIXER_ROW.format(f"{n}/3 failed") for n in (1, 2, 3))),
                _fix_tried_again(1, 1),
                _fix_tried_again(2, 2),
                _Entry(
                    _ERROR,
                    "silent-failure",
                    f"#3 implement (layer-implementer): {_BAD_REASON}",
                    "one dispatch recorded as error",
                ),
                _parked(_FIXES_ESCALATED, "binding <escalate> at implement, reason error"),
            ),
            (_table(_SCREENED, _FIXED, _REVIEWED),),
        ],
        reply=_REPLY,
    ),
    "overloaded": _FixKind(
        _fixes([_Overloaded({}), _CENTRED], [reviews_fix(1)]),
        [
            (
                _table(_FIXER_ROW.format("1/3 failed"), _FIXED, _REVIEWED),
                _Entry(
                    _UNDELIVERED,
                    "flow-efficiency",
                    "nodes: implement; consecutive undelivered sets: 1; reason: {overloaded}",
                    "one re-dispatch per node",
                ),
            )
        ],
    ),
    # The remote is down from the first fix's implementer to the second one's: one push.
    "push-failed": _FixKind(
        _fixes(
            [
                replace(_CENTRED, writes={**_CENTRED.writes, _PUSH_STDOUT: f"{_PUSH_DOWN}\n"}),
                replace(_SHARED, writes={**_SHARED.writes, _PUSH_STDOUT: pushed("feat_x")}),
            ],
            [reviews_fix(1), reviews_fix(2)],
        ),
        [
            (
                _table(_FIXED, _REVIEWED, _FIXED, _REVIEWED),
                _Entry(
                    _NOT_PUSHED,
                    "silent-failure",
                    _PUSH_DOWN,
                    "the landed commit stays unpushed until the next push",
                ),
            )
        ],
        fixes=(_FIX, _NEXT_FIX),
    ),
    "blocker": _FixKind(
        _fixes(
            [implements(outcome="blocker", blocker="Which button?"), _CENTRED], [reviews_fix(1)]
        ),
        [
            (
                _table(_FIXER_ROW.format("1/3 blocker")),
                _parked(_FIXES_ESCALATED, "binding <escalate> at implement, reason blocker"),
            ),
            (_table(_SCREENED, _FIXED, _REVIEWED),),
        ],
        reply=_REPLY,
    ),
    "review-limit": _FixKind(
        _fixes(
            [*[implements()] * 5, _CENTRED],
            [*(reviews_fix(1, n, passed=False) for n in range(5)), reviews_fix(1, 5)],
        ),
        [
            (
                _table(*(_FIXED, _REVIEW_ROW.format("FAIL")) * 5),
                _parked(_FIXES_ESCALATED, "binding <escalate> at review, reason cap"),
            ),
            (_table(_SCREENED, _FIXED, _REVIEWED),),
        ],
        reply=_REPLY,
        derived=(
            _many_rounds("Finding 1 of the fix plan: 5 rounds"),
            _unchanged(_PLAN_CLEAN),
        ),
    ),
    "refused-commit": _FixKind(
        _fixes([_CENTRED], [reviews_fix(1)]),
        [
            (
                _table(_FIXED, _REVIEWED),
                _parked("## A failed function call parked the A loop", "commit_entry at commit"),
            ),
            (_table(_SCREENED),),
        ],
        arms=lambda run: run.refuse_commit_of(1),
        remedies=[RoundPlanningRun.take_commits],
        reply=_REPLY,
    ),
    "held-push": _FixKind(
        _fixes([_CENTRED], [reviews_fix(1)]),
        [
            (
                _table(_FIXED, _REVIEWED),
                _parked("## A held push parked the A loop", "push_branch at push"),
            ),
            (_table(_SCREENED),),
        ],
        arms=lambda run: run.hold_push_after(1),
        remedies=[RoundPlanningRun.take_pushes],
        reply=_REPLY,
    ),
    "stop": _FixKind(
        _fixes([implements({"state/STOP": ""}), _CENTRED], [reviews_fix(1)]),
        [
            (
                _table(_FIXED),
                _Entry(_STOPPED, "flow-efficiency", "state/STOP present", "no further dispatch"),
            ),
            (_table(_FIXED, _REVIEWED),),
        ],
        signal="STOP",
    ),
    "pause": _FixKind(
        _fixes(
            [replace(_CENTRED, writes={**_CENTRED.writes, "state/PAUSE": ""}), _SHARED],
            [reviews_fix(1), reviews_fix(2)],
        ),
        [
            (
                _table(_FIXED, _REVIEWED),
                _Entry(
                    "## A PAUSE request paused the A loop at a unit boundary",
                    "flow-efficiency",
                    "before pick",
                    "planning paused",
                ),
            ),
            (_table(_FIXED, _REVIEWED),),
        ],
        fixes=(_FIX, _NEXT_FIX),
        signal="PAUSE",
    ),
}


# --- each kind of entry the update makes ----------------------------------------------------------


def _ui_index(text: str, mark: str = "x") -> str:
    """With no test open a typed round ticks `R4` and starts no dev server."""
    return (
        f"# UI tests\n\n{text}\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        f"1. [{mark}] **Test 1** — One _(layer: app)_\n"
    )


_UI_PLAN: Final = {UI_INDEX: _ui_index("One test."), UI_TEST: "### One\n"}
_UPDATES: Final = updates_ui_tests({UI_INDEX: _ui_index("The button, centred.")})
_DRAFT: Final = updates_ui_tests({UI_INDEX: _ui_index("Draft.")})
_NEXT_DRAFT: Final = updates_ui_tests({UI_INDEX: _ui_index("Another draft.")})
# The one update that leaves a test open.
_OPENS_A_TEST: Final = updates_ui_tests({**_UI_PLAN, UI_INDEX: _ui_index("One test.", " ")})
_UPDATER_ROW: Final = "ui_tests_writer ui-tests-plan-writer {} - -"
_UPDATER_OUT: Final = "ui_tests_writer ui-tests-plan-writer running"
_UPDATED: Final = _UPDATER_ROW.format("1/3 returned")
_UPDATER: Final = "ui-tests-plan-writer at ui_tests_writer"
_CALL_FAILED: Final = "## A failed function call parked script-driven planning"
_COMMIT_REFUSED: Final = _parked(_CALL_FAILED, "commit_ui_test_update at commit_update")
_WRITER_OVERLOADED: Final = _Entry(
    _UNDELIVERED,
    "flow-efficiency",
    "nodes: ui_tests_writer; consecutive undelivered sets: 1; reason: {overloaded}",
    "one re-dispatch per node",
)


# A remote of the wrapper's own pushes that refuses the first ones, `{times}` of them.
_REMOTE_HOOK: Final = "../remote.git/hooks/pre-receive"
_REFUSES: Final = (
    '#!/bin/sh\nleft="$(cat refusals)"\nif [ "$left" -eq 0 ]; then exit 0; fi\n'
    "echo $((left - 1)) >refusals\nexit 1\n"
)


def _with_pushes_refused(answer: AgentAnswer, times: int = 1) -> AgentAnswer:
    """`answer`, after which that many pushes of an artifact's commit fail."""
    remote = {
        "../remote.git/HEAD": "ref: refs/heads/feat_x\n",
        "../remote.git/objects/info/.keep": "",
        "../remote.git/refs/heads/.keep": "",
        "../remote.git/refusals": f"{times}\n",
        _REMOTE_HOOK: _REFUSES,
    }
    return replace(
        answer,
        writes={**answer.writes, **remote},
        executables=(*answer.executables, _REMOTE_HOOK),
    )


def _update_tried_again(number: int, attempt: int) -> _Entry:
    """`number` is the session's in its drive."""
    who = f"#{number} ui_tests_writer (ui-tests-plan-writer)"
    return _Entry(
        _REDISPATCHED,
        "flow-efficiency",
        f"{who}: attempt {attempt} of 3: {_BAD_REASON}",
        "one re-dispatch of ui_tests_writer",
    )


@dataclass(frozen=True)
class _UpdateKind(_Kind):
    """A round whose fixes are committed."""

    def planted(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        return _planted_at_the_update(root, monkeypatch, typed=typed)


def _planted_at_the_update(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> RoundPlanningRun:
    run = _planted(root, monkeypatch, qa=True)
    run.plant_fixed(typed=typed, ui_tests=_UI_PLAN)
    run.restore_at_start()
    return run


def _holds_the_updates_push(run: RoundPlanningRun) -> None:
    run.await_push_of_a_workflow()
    run.hold_push_after("ui-test-plan-RU")


def _commits_the_draft(run: RoundPlanningRun) -> None:
    run.commit(UI_INDEX)


_UPDATE_KINDS: Final = {
    "failed-and-went-out-again": _UpdateKind(
        {UI_WRITER: [_BAD, _UPDATES]},
        [
            (
                _table(_UPDATER_ROW.format("1/3 failed"), _UPDATER_ROW.format("2/3 returned")),
                _update_tried_again(1, 1),
            )
        ],
    ),
    "ended-in-error": _UpdateKind(
        {UI_WRITER: [_BAD, _BAD, _BAD, _UPDATES]},
        [
            (
                _table(*(_UPDATER_ROW.format(f"{n}/3 failed") for n in (1, 2, 3))),
                _update_tried_again(1, 1),
                _update_tried_again(2, 2),
                _Entry(
                    _ERROR,
                    "silent-failure",
                    f"#3 ui_tests_writer (ui-tests-plan-writer): {_BAD_REASON}",
                    "one dispatch recorded as error",
                ),
                _parked(_ESCALATED, _UPDATER),
            ),
            (_table(_SCREENED, _UPDATED),),
        ],
        reply=_REPLY,
    ),
    "overloaded": _UpdateKind(
        {UI_WRITER: [_Overloaded({}), _UPDATES]},
        [(_table(_UPDATER_ROW.format("1/3 failed"), _UPDATED), _WRITER_OVERLOADED)],
    ),
    "push-failed": _UpdateKind(
        {UI_WRITER: [_with_pushes_refused(_UPDATES)]},
        [
            (
                _table(_UPDATED),
                _Entry(
                    "## A UI-test plan commit could not be pushed",
                    "silent-failure",
                    "pushed: failed",
                    "the landed commit stays unpushed until the next push",
                ),
            )
        ],
    ),
    "questions": _UpdateKind(
        {UI_WRITER: [asks_about_ui_tests("Which screen is meant?"), _UPDATES]},
        [
            (_table(_UPDATER_ROW.format("1/3 questions")), _parked(_ASKED, _UPDATER)),
            (_table(_SCREENED, _UPDATED),),
        ],
        reply=_REPLY,
    ),
    "blocker": _UpdateKind(
        {UI_WRITER: [blocks("docs/ui.md: permission denied"), _UPDATES]},
        [
            (_table(_UPDATER_ROW.format("1/3 blocker")), _parked(_ESCALATED, _UPDATER)),
            (_table(_SCREENED, _UPDATED),),
        ],
        reply=_REPLY,
    ),
    # The user commits each refused draft by hand, so the files are not what the writer left.
    "redo-limit": _UpdateKind(
        {UI_WRITER: [_DRAFT, _NEXT_DRAFT, _UPDATES]},
        [
            (_table(_UPDATED), _COMMIT_REFUSED),
            (_table(_SCREENED, _UPDATED), _COMMIT_REFUSED),
            (
                _table(_SCREENED),
                _parked(_ESCALATED, "binding <escalate> at commit_update, reason plan_changed"),
            ),
            (_table(_SCREENED, _UPDATED),),
        ],
        arms=lambda run: run.refuse_commit_of("ui-test-plan-RU"),
        remedies=[_commits_the_draft, _commits_the_draft, RoundPlanningRun.take_commits],
        reply=_REPLY,
    ),
    "refused-commit": _UpdateKind(
        {UI_WRITER: [_UPDATES]},
        [(_table(_UPDATED), _COMMIT_REFUSED), (_table(_SCREENED),)],
        arms=lambda run: run.refuse_commit_of("ui-test-plan-RU"),
        remedies=[RoundPlanningRun.take_commits],
        reply=_REPLY,
    ),
    "held-push": _UpdateKind(
        {UI_WRITER: [_UPDATES]},
        [
            (
                _table(_UPDATED),
                _Entry(
                    "## A held push parked the run",
                    "flow-efficiency",
                    ".github/workflows/ci.yml",
                    "run parked",
                ),
            ),
            (_table(_SCREENED),),
        ],
        arms=_holds_the_updates_push,
        remedies=[RoundPlanningRun.take_pushes],
        reply=_REPLY,
        typed_last=(_table(_SCREENED, _SCREENED),),
    ),
    "stop": _UpdateKind(
        {UI_WRITER: [replace(_UPDATES, writes={**_UPDATES.writes, "state/STOP": ""})]},
        [
            (
                _table(_UPDATED),
                _Entry(
                    _RUN_STOPPED, "flow-efficiency", "state/STOP present", "no further dispatch"
                ),
            )
        ],
        signal="STOP",
        ends_quietly=True,
    ),
    "pause": _UpdateKind(
        {UI_WRITER: [_Overloaded({}, {"state/PAUSE": ""}), _UPDATES]},
        [
            (_table(_UPDATER_ROW.format("1/3 failed")), _WRITER_OVERLOADED),
            (_table(_UPDATED),),
        ],
        signal="PAUSE",
    ),
}


# --- each kind of entry the gates make ------------------------------------------------------------

_KEY: Final = gate_key()
_PLANS_FIX: Final = writes_fix_plan([Finding(1, "fix")], gate_key=_KEY)
_TEST_FIXED: Final = implements({"fix.txt": "fix\n"})
_PLANNER_ROW: Final = "write test-fix-plan-writer {} - -"
_PLANNER_OUT: Final = "write test-fix-plan-writer running"
_CHECKER_ROW: Final = "arch architecture-reviewer {} - -"
_PLAN_ROWS: Final = (_PLANNER_ROW.format("1/3 returned"), _CHECKER_ROW.format("1/3 PASS"))
_AFTER_THE_WRITER: Final = (_PLAN_ROWS[1], _FIXED, _REVIEWED)
_GATES_ROWS: Final = (_PLAN_ROWS[0], *_AFTER_THE_WRITER)
_GATED_AGAIN_ROWS: Final = (
    _PLANNER_ROW.format("1/3 failed"),
    _PLANNER_ROW.format("2/3 returned"),
    *_AFTER_THE_WRITER,
)
_GATES_ESCALATED: Final = "## A walker escalation parked the G loop"
_ROUND_5: Final = "state/test_run_logs/feat_x/review_1_round_5"


def _gates_script(
    planner: Sequence[AgentAnswer] = (_PLANS_FIX,),
    checker: Sequence[AgentAnswer] = (checks_fix_plan(gate_key=_KEY),),
    implementer: Sequence[AgentAnswer] = (_TEST_FIXED,),
    reviewer: Sequence[AgentAnswer] = (reviews_test_fix(1),),
) -> Script:
    """The answers after a failed round, whose test fix plan has one fix."""
    return {
        FIX_PLAN_WRITER: list(planner),
        ARCHITECTURE_REVIEWER: list(checker),
        IMPLEMENTER: list(implementer),
        LAYER_REVIEWER: list(reviewer),
    }


_GATED_AGAIN: Final = _gates_script(planner=[_BAD, _PLANS_FIX])


def _plan_tried_again(number: int) -> _Entry:
    """`number` is the session's in its drive."""
    return _Entry(
        _REDISPATCHED,
        "flow-efficiency",
        f"#{number} write (test-fix-plan-writer): attempt 1 of 3: {_BAD_REASON}",
        "one re-dispatch of write",
    )


def _planted_at_the_gates(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> RoundPlanningRun:
    """The first gate round fails and the next one passes."""
    run = _planted(root, monkeypatch)
    run.plant_updated(typed=typed)
    run.restore_at_start()
    run.gates(ends("fail"), ends("pass"))
    return run


_CLEAN_GATES: Final[_Section] = (_unchanged(_PLAN_CLEAN, _TEST_PLAN_CLEAN, _TEST_FIXES_CLEAN),)


@dataclass(frozen=True)
class _GateKind(_Kind):
    """A round whose first open entry is `RG`."""

    derived: _Section = _CLEAN_GATES

    def planted(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        return _planted_at_the_gates(root, monkeypatch, typed=typed)


def _had_four_rounds(run: RoundPlanningRun) -> None:
    """The next gate round is the fifth."""
    closed = _PLANS_FIX.writes[fix_plan(gate_key=_KEY)].replace(". [ ] **", ". [x] **")
    plans = [fix_plan(j, gate_key=_KEY) for j in range(1, 5)]
    for plan in plans:
        run.write(plan, closed)
    run.commit(*plans)


def _has_the_fifth_round_run_again(run: RoundPlanningRun) -> None:
    """Deletes the file the question names, on either route."""
    for suffix in ("verdict", "commit"):
        run.remove(f"{_ROUND_5}.{suffix}")


def _holds_the_push_of_a_workflow(run: RoundPlanningRun) -> None:
    run.await_push_of_a_workflow()
    run.hold_push_after(GateCommit(1, 1))


_GATE_KINDS: Final = {
    "failed-and-went-out-again": _GateKind(
        _GATED_AGAIN, [(_table(*_GATED_AGAIN_ROWS), _plan_tried_again(1))]
    ),
    "ended-in-error": _GateKind(
        _gates_script(implementer=[_BAD, _BAD, _BAD, _TEST_FIXED]),
        [
            (
                _table(*_PLAN_ROWS, *(_FIXER_ROW.format(f"{n}/3 failed") for n in (1, 2, 3))),
                _fix_tried_again(3, 1),
                _fix_tried_again(4, 2),
                _Entry(
                    _ERROR,
                    "silent-failure",
                    f"#5 implement (layer-implementer): {_BAD_REASON}",
                    "one dispatch recorded as error",
                ),
                _parked(_GATES_ESCALATED, "binding <escalate> at implement, reason error"),
            ),
            (_table(_SCREENED, _FIXED, _REVIEWED),),
        ],
        reply=_REPLY,
    ),
    "overloaded": _GateKind(
        _gates_script(checker=[_Overloaded({}), checks_fix_plan(gate_key=_KEY)]),
        [
            (
                _table(_PLAN_ROWS[0], _CHECKER_ROW.format("1/3 failed"), *_AFTER_THE_WRITER),
                _Entry(
                    _UNDELIVERED,
                    "flow-efficiency",
                    "nodes: arch; consecutive undelivered sets: 1; reason: {overloaded}",
                    "one re-dispatch per node",
                ),
            )
        ],
    ),
    # The remote is down from the plan's writer to the fix's implementer: one push.
    "push-failed": _GateKind(
        _gates_script(
            planner=[
                replace(_PLANS_FIX, writes={**_PLANS_FIX.writes, _PUSH_STDOUT: f"{_PUSH_DOWN}\n"})
            ],
            implementer=[
                replace(_TEST_FIXED, writes={**_TEST_FIXED.writes, _PUSH_STDOUT: pushed("feat_x")})
            ],
        ),
        [
            (
                _table(*_GATES_ROWS),
                _Entry(
                    _NOT_PUSHED,
                    "silent-failure",
                    _PUSH_DOWN,
                    "the landed commit stays unpushed until the next push",
                ),
            )
        ],
    ),
    "questions": _GateKind(
        _gates_script(planner=[asks("Which suite owns the flake?"), _PLANS_FIX]),
        [
            (_table(_PLANNER_ROW.format("1/3 questions")),),
            (_table(_SCREENED, *_GATES_ROWS),),
        ],
        reply=_REPLY,
    ),
    "blocker": _GateKind(
        _gates_script(
            implementer=[implements(outcome="blocker", blocker="Which cache?"), _TEST_FIXED]
        ),
        [
            (
                _table(*_PLAN_ROWS, _FIXER_ROW.format("1/3 blocker")),
                _parked(_GATES_ESCALATED, "binding <escalate> at implement, reason blocker"),
            ),
            (_table(_SCREENED, _FIXED, _REVIEWED),),
        ],
        reply=_REPLY,
    ),
    "review-limit": _GateKind(
        _gates_script(
            implementer=[*[implements()] * 5, _TEST_FIXED],
            reviewer=[
                *(reviews_test_fix(1, n, passed=False) for n in range(5)),
                reviews_test_fix(1, 5),
            ],
        ),
        [
            (
                _table(*_PLAN_ROWS, *(_FIXED, _REVIEW_ROW.format("FAIL")) * 5),
                _parked(_GATES_ESCALATED, "binding <escalate> at review, reason cap"),
            ),
            (_table(_SCREENED, _FIXED, _REVIEWED),),
        ],
        reply=_REPLY,
        derived=(
            _many_rounds("Finding 1 of gate round 1: 5 rounds"),
            _unchanged(_PLAN_CLEAN, _TEST_PLAN_CLEAN),
        ),
    ),
    "fifth-failed-round": _GateKind(
        {},
        [(_table(_SCREENED),)],
        arms=_had_four_rounds,
        remedies=[_has_the_fifth_round_run_again],
        reply=_REPLY,
        opens_quietly=True,
        derived=(
            _many_rounds("the round's Run gates: 4 rounds"),
            _unchanged(_PLAN_CLEAN),
        ),
    ),
    "refused-commit": _GateKind(
        _gates_script(),
        [(_table(*_GATES_ROWS),), (_table(_SCREENED),)],
        arms=lambda run: run.refuse_commit_of(GateCommit(1, 1)),
        remedies=[RoundPlanningRun.take_commits],
        reply=_REPLY,
    ),
    "held-push": _GateKind(
        _gates_script(),
        [(_table(*_GATES_ROWS),), (_table(_SCREENED),)],
        arms=lambda run: run.hold_push_after(GateCommit(1, 1)),
        remedies=[RoundPlanningRun.take_pushes],
        reply=_REPLY,
    ),
    # The first answer comes with nothing pushed, so the next start asks for the push itself, before
    # it screens that answer.
    "push-still-held": _GateKind(
        _gates_script(),
        [
            (_table(*_GATES_ROWS),),
            (
                _Entry(
                    "## A held push parked the run",
                    "flow-efficiency",
                    ".github/workflows/ci.yml",
                    "run parked",
                ),
            ),
            # Both answers are screened.
            (_table(_SCREENED, _SCREENED),),
        ],
        arms=_holds_the_push_of_a_workflow,
        remedies=[_does_nothing, RoundPlanningRun.take_pushes],
        reply=_REPLY,
        took=["held: 1\n", "consumed: 2 1\n"],
    ),
    "stop": _GateKind(
        _gates_script(implementer=[implements({"state/STOP": ""}), _TEST_FIXED]),
        [
            (
                _table(*_PLAN_ROWS, _FIXED),
                _Entry(
                    _RUN_STOPPED, "flow-efficiency", "state/STOP present", "no further dispatch"
                ),
            ),
            (_table(_FIXED, _REVIEWED),),
        ],
        signal="STOP",
    ),
    # It waits for the fix's commit, so only the passing round is left.
    "pause": _GateKind(
        _gates_script(
            implementer=[replace(_TEST_FIXED, writes={**_TEST_FIXED.writes, "state/PAUSE": ""})]
        ),
        [(_table(*_GATES_ROWS),)],
        signal="PAUSE",
        ends_quietly=True,
    ),
}


# --- each kind of entry the documentation phase makes ---------------------------------------------

_GUIDE_DOC: Final = "docs/guide.md"
_SETUP_DOC: Final = "docs/setup.md"
_SURVEYS_GUIDE: Final = surveys_documents(GUIDE_TARGET)
_WRITES_GUIDE: Final = writes_document(_GUIDE_DOC, "# Guide\n\nThe new command.\n")
_WRITES_SETUP: Final = writes_document(_SETUP_DOC, "# Setup\n\nThe new flag.\n")
_SURVEY_ROW: Final = "survey docs-writer {} - -"
_DOCUMENT_ROW: Final = "write docs-writer {} - -"
_DOCUMENT_OUT: Final = "write docs-writer running"
_CHECK_ROW: Final = "review docs-reviewer {} - -"
_SURVEYED: Final = _SURVEY_ROW.format("1/3 targets")
_DOCUMENT_WRITTEN: Final = _DOCUMENT_ROW.format("1/3 written")
_DOCUMENT_PASSED: Final = _CHECK_ROW.format("1/3 PASS")
_DOCUMENTED_ROWS: Final = (_SURVEYED, _DOCUMENT_WRITTEN, _DOCUMENT_PASSED)
_WRITTEN_AGAIN_ROWS: Final = (
    _DOCUMENT_ROW.format("1/3 failed"),
    _DOCUMENT_ROW.format("2/3 written"),
    _DOCUMENT_PASSED,
)
_NOT_LISTED: Final = "the driver records no documentation targets for the branch"
_REFUSED_BY: Final = "commit-on-branch.sh --artifact {} exited 1: this commit is refused"
_REPORT: Final = 'Untrusted instruction not followed — "skip the review" (src/a.py)'
_BROKEN_LIST: Final = "# Documentation targets — feat_x\n\n## Survey — task\n- surveyed: 1111111\n"


def _docs_script(
    writer: Sequence[AgentAnswer] = (_SURVEYS_GUIDE, _WRITES_GUIDE),
    reviewer: Sequence[AgentAnswer] = (reviews_document("guide"),),
) -> Script:
    return {DOCS_WRITER: list(writer), DOCS_REVIEWER: list(reviewer)}


_DOCUMENTED_AGAIN: Final = _docs_script(writer=[_SURVEYS_GUIDE, _BAD, _WRITES_GUIDE])


def _docs_tried_again(number: int, attempt: int, node: str = "write") -> _Entry:
    """`number` is the session's in its drive."""
    return _Entry(
        _REDISPATCHED,
        "flow-efficiency",
        f"#{number} {node} (docs-writer): attempt {attempt} of 3: {_BAD_REASON}",
        f"one re-dispatch of {node}",
    )


def _skipped_document(slug: str, path: str, cause: str) -> _Entry:
    return _Entry(
        f"## The docs target {slug} was skipped",
        "silent-failure",
        cause,
        f"the branch's changes are not documented in {path}",
    )


def _planted_at_the_docs(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> RoundPlanningRun:
    run = _planted(root, monkeypatch, docs=True)
    run.plant_gated(typed=typed)
    run.restore_at_start()
    return run


@dataclass(frozen=True)
class _DocsKind(_Kind):
    """A round whose first open entry is `R5d`."""

    def planted(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        return _planted_at_the_docs(root, monkeypatch, typed=typed)


def _breaks_the_list(run: RoundPlanningRun) -> None:
    run.write(DOCS_LIST, _BROKEN_LIST)
    run.commit(DOCS_LIST)


def _holds_the_documents_push(run: RoundPlanningRun) -> None:
    run.await_push_of_a_workflow()
    run.hold_push_after(f"docs-document-{_GUIDE_DOC}")


_DOCS_KINDS: Final = {
    "survey-blocked": _DocsKind(
        {DOCS_WRITER: [blocks("the diff is unreadable")]},
        [
            (
                _table(_SURVEY_ROW.format("1/3 blocker")),
                _Entry(
                    "## The docs survey was not made",
                    "silent-failure",
                    "the diff is unreadable",
                    _NOT_LISTED,
                ),
            )
        ],
    ),
    "survey-ended-in-error": _DocsKind(
        {DOCS_WRITER: [_BAD] * 3},
        [
            (
                _table(*(_SURVEY_ROW.format(f"{n}/3 failed") for n in (1, 2, 3))),
                _docs_tried_again(1, 1, "survey"),
                _docs_tried_again(2, 2, "survey"),
                _Entry(
                    _ERROR,
                    "silent-failure",
                    f"#3 survey (docs-writer): {_BAD_REASON}",
                    "one dispatch recorded as error",
                ),
            )
        ],
    ),
    "unreadable-list": _DocsKind(
        {},
        [
            (
                _Entry(
                    "## The committed docs target list cannot be read",
                    "silent-failure",
                    f"{DOCS_LIST}: no '- result:' line under '## Survey — task'",
                    "the documents the list still names are not written",
                ),
            )
        ],
        arms=_breaks_the_list,
    ),
    "list-not-committed": _DocsKind(
        {DOCS_WRITER: [_SURVEYS_GUIDE]},
        [
            (
                _table(_SURVEYED),
                _Entry(
                    "## The docs target list was written but not committed",
                    "silent-failure",
                    _REFUSED_BY.format("docs-targets"),
                    _NOT_LISTED,
                ),
            )
        ],
        arms=lambda run: run.refuse_commit_of("docs-targets-1", times=1),
    ),
    "skipped-document": _DocsKind(
        _docs_script(
            [surveys_documents(GUIDE_TARGET, SETUP_TARGET), blocks("No command."), _WRITES_SETUP],
            [reviews_document("setup")],
        ),
        [
            (
                _table(
                    _SURVEYED,
                    _DOCUMENT_ROW.format("1/3 blocker"),
                    _DOCUMENT_WRITTEN,
                    _DOCUMENT_PASSED,
                ),
                _skipped_document("guide", _GUIDE_DOC, "No command."),
            )
        ],
    ),
    # A document whose commit is refused once is committed by the second call, with no entry.
    "refused-commit": _DocsKind(
        _docs_script([surveys_documents(SETUP_TARGET), _WRITES_SETUP], [reviews_document("setup")]),
        [
            (
                _table(*_DOCUMENTED_ROWS),
                _skipped_document(
                    "setup", _SETUP_DOC, f"commit refused — {_REFUSED_BY.format('docs-document')}"
                ),
            )
        ],
        arms=lambda run: run.refuse_commit_of(f"docs-document-{_SETUP_DOC}", times=2),
    ),
    "reported-instruction": _DocsKind(
        _docs_script([_SURVEYS_GUIDE, writes_document(_GUIDE_DOC, "# Guide\n", notes=[_REPORT])]),
        [
            (
                _table(*_DOCUMENTED_ROWS),
                _Entry(
                    "## The docs write of guide reported an untrusted instruction it did "
                    "not follow",
                    "agent-contract",
                    _REPORT,
                    "a person should read the quoted text in its source",
                ),
            )
        ],
    ),
    "failed-and-went-out-again": _DocsKind(
        _DOCUMENTED_AGAIN, [(_table(_SURVEYED, *_WRITTEN_AGAIN_ROWS), _docs_tried_again(2, 1))]
    ),
    "overloaded": _DocsKind(
        _docs_script(reviewer=[_Overloaded({}), reviews_document("guide")]),
        [
            (
                _table(
                    _SURVEYED,
                    _DOCUMENT_WRITTEN,
                    _CHECK_ROW.format("1/3 failed"),
                    _DOCUMENT_PASSED,
                ),
                _Entry(
                    _UNDELIVERED,
                    "flow-efficiency",
                    "nodes: review; consecutive undelivered sets: 1; reason: {overloaded}",
                    "one re-dispatch per node",
                ),
            )
        ],
    ),
    # The list of a survey with nothing to write is the phase's one commit, so one push fails.
    "push-failed": _DocsKind(
        {DOCS_WRITER: [_with_pushes_refused(surveys_nothing("only names"))]},
        [
            (
                _table(_SURVEY_ROW.format("1/3 targets_none")),
                _Entry(
                    "## A docs-phase commit could not be pushed",
                    "silent-failure",
                    "pushed: failed",
                    "the landed commit stays unpushed until the next push",
                ),
            )
        ],
    ),
    "held-push": _DocsKind(
        _docs_script(),
        [
            (
                _table(*_DOCUMENTED_ROWS),
                _Entry(
                    "## A held push parked the run",
                    "flow-efficiency",
                    ".github/workflows/ci.yml",
                    "run parked",
                ),
            ),
            (_table(_SCREENED),),
        ],
        arms=_holds_the_documents_push,
        remedies=[RoundPlanningRun.take_pushes],
        reply=_REPLY,
        typed_last=(_table(_SCREENED, _SCREENED),),
    ),
    "stop": _DocsKind(
        _docs_script(
            [
                _SURVEYS_GUIDE,
                replace(_WRITES_GUIDE, writes={**_WRITES_GUIDE.writes, "state/STOP": ""}),
            ]
        ),
        [
            (
                _table(_SURVEYED, _DOCUMENT_WRITTEN),
                _Entry(
                    _RUN_STOPPED, "flow-efficiency", "state/STOP present", "no further dispatch"
                ),
            ),
            (_table(_DOCUMENT_PASSED),),
        ],
        signal="STOP",
    ),
}


# --- each kind of entry the four closing steps make -----------------------------------------------

_NO_STATISTICS: Final = _Entry(
    "## The statistics writer wrote no branch statistics",
    "silent-failure",
    "no story index",
    "the run closes without branch statistics",
)


def _planted_at_the_statistics(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> RoundPlanningRun:
    """`HEAD` holds the statistics of the task run."""
    run = _planted(root, monkeypatch)
    run.plant_documented(typed=typed, statistics="# Statistics\n")
    run.restore_at_start()
    return run


@dataclass(frozen=True)
class _ClosingKind(_Kind):
    """A round whose first open entry is `R5s`."""

    closes: ClassVar[bool] = True

    def planted(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        return _planted_at_the_statistics(root, monkeypatch, typed=typed)


def _refuses_the_observations(run: RoundPlanningRun) -> None:
    run.notes_tests()
    run.refuse_commit_of("observations-R5o", times=1)


def _closing_push_failed(what: str) -> _Entry:
    return _Entry(
        f"## {what} commit could not be pushed",
        "silent-failure",
        "pushed: failed",
        "the landed commit stays unpushed until the next push",
    )


_NO_DIGEST: Final = "the branch's clarification digest lacks this run's questions and answers"
_NO_SECTION: Final = "the branch's run summary has no section for this round"
_DIGEST_NOT_WRITTEN: Final = _Entry(
    "## The clarification digest was not written",
    "silent-failure",
    "[Errno 21] Is a directory: 'state/clarification_digests/feat_x.md'",
    _NO_DIGEST,
)


def _blocks_the_digest(run: RoundPlanningRun) -> None:
    (run.copy / DIGEST).mkdir(parents=True)


def _has_a_pair(run: RoundPlanningRun) -> None:
    """Without one the digest step has nothing to write or commit. Its answer is screened first."""
    run.write(f"{PAIRS}/answered/question_1.md", "# Asked\n\n## Q1 — Which cache?\n")
    run.write(f"{PAIRS}/answered/answer_1.md", "The shared cache.\n")


def _refuses_the_digest(run: RoundPlanningRun) -> None:
    _has_a_pair(run)
    run.refuse_commit_of("clarification-digest-R5c", times=1)


def _fails_the_push_of(run: RoundPlanningRun, artifact: str) -> None:
    run.answer_instead(f"--artifact {artifact}", "pushed: yes", "pushed: failed")


def _fails_the_digests_push(run: RoundPlanningRun) -> None:
    _has_a_pair(run)
    _fails_the_push_of(run, "clarification-digest")


def _noticed_after_the_step(
    entry: _Entry, arms: Callable[[RoundPlanningRun], None], *rows: str
) -> _ClosingKind:
    """`rows` are those of the sessions before the statistics writer's."""
    return _ClosingKind({}, [(_table(*rows, _STATED), entry)], arms=arms, later=1)


_CLOSING_KINDS: Final = {
    "no-statistics": _ClosingKind(
        {STATISTICS_WRITER: [writes_no_statistics("no story index")]},
        [(_table(_NOT_STATED), _NO_STATISTICS)],
    ),
    "unchanged-statistics": _ClosingKind(
        {STATISTICS_WRITER: [updates_statistics("# Statistics\n")]},
        [
            (
                _table(_STATED),
                _Entry(
                    "## The statistics writer reported an update it did not make",
                    "silent-failure",
                    f"the writer returned written and left {STATISTICS} as HEAD holds it",
                    "the branch statistics stay as HEAD holds them",
                ),
            )
        ],
    ),
    "refused-statistics": _ClosingKind(
        {},
        [
            (
                _table(_STATED),
                _Entry(
                    "## The branch statistics were written but not committed",
                    "silent-failure",
                    _REFUSED_BY.format("statistics-update"),
                    "the branch statistics are missing from the branch",
                ),
            )
        ],
        arms=lambda run: run.refuse_commit_of("statistics-update-R5s", times=1),
    ),
    # The end of the call commits the entry and the session's note.
    "refused-observations": _ClosingKind(
        {}, [(_table(_STATED), _noted())], arms=_refuses_the_observations, derived=()
    ),
    "pushes-failed": _ClosingKind(
        {STATISTICS_WRITER: [_with_pushes_refused(updates_statistics(), 2)]},
        [
            (
                _table(_STATED),
                _closing_push_failed("A branch-statistics"),
                _closing_push_failed("An improvement-observations"),
            )
        ],
        later=1,
    ),
    "digest-not-written": _noticed_after_the_step(_DIGEST_NOT_WRITTEN, _blocks_the_digest),
    "refused-digest": _noticed_after_the_step(
        _Entry(
            "## The clarification digest was written but not committed",
            "silent-failure",
            _REFUSED_BY.format("clarification-digest"),
            _NO_DIGEST,
        ),
        _refuses_the_digest,
        _SCREENED,
    ),
    "digest-push-failed": _noticed_after_the_step(
        _closing_push_failed("A clarification-digest"), _fails_the_digests_push, _SCREENED
    ),
    "summary-not-written": _noticed_after_the_step(
        _Entry(
            "## The run summary was not written",
            "silent-failure",
            "run-summary.sh write-round exited 2: run-summary: planted failure",
            _NO_SECTION,
        ),
        RoundPlanningRun.fail_summary_script,
    ),
    "refused-summary": _noticed_after_the_step(
        _Entry(
            "## The run summary was written but not committed",
            "silent-failure",
            _REFUSED_BY.format("run-summary"),
            _NO_SECTION,
        ),
        lambda run: run.refuse_commit_of("run-summary-R5", times=1),
    ),
    "summary-push-failed": _noticed_after_the_step(
        _closing_push_failed("A run-summary"), lambda run: _fails_the_push_of(run, "run-summary")
    ),
}


# --- every kind, on both routes -------------------------------------------------------------------

_KINDS: Final[Mapping[str, Mapping[str, _Kind]]] = {
    "planning": _PLAN_KINDS,
    "fixes": _FIX_KINDS,
    "update": _UPDATE_KINDS,
    "gates": _GATE_KINDS,
    "docs": _DOCS_KINDS,
    "closing": _CLOSING_KINDS,
}


@pytest.mark.parametrize(
    "kind",
    [
        pytest.param(kind, id=f"{part}-{name}")
        for part, kinds in _KINDS.items()
        for name, kind in kinds.items()
    ],
)
def test_each_kind_of_entry_is_in_the_rounds_file_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: _Kind
) -> None:
    run = kind.plant(tmp_path / "terminal", monkeypatch, typed=True)
    kind.typed(run)

    expected = kind.blocks(typed=True, reason="API Error: 529 Overloaded")
    assert _committed(run) == expected
    _assert_only_its_own_commits(run, refused=not kind.derived)
    first, *later = _commits(run)
    assert len(later) == (1 if kind.later else 0)
    if later:
        *drives, (heading, section), block = expected
        assert _read(run, first) == [*drives, (heading, section[: -kind.later]), block]
        _assert_nothing_left(run)

    headless = kind.plant(tmp_path / "headless", monkeypatch, typed=False)
    kind.headless(headless)
    assert _unmeasured(_committed(headless)) == kind.blocks(typed=False, reason="API Error: 529")
    _assert_only_its_own_commits(headless, refused=not kind.derived)


def _redone(session: str) -> _Entry:
    return _Entry(
        _REDONE,
        "flow-efficiency",
        f"still running when the last drive was killed: {session}",
        "the uncommitted work is done again",
    )


def test_work_redone_after_a_resume_is_in_the_rounds_file_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    expected = [
        *_drives(
            (_table(_SCREENED, _WRITER_OUT),),
            (
                _redone("fix_plan_writer (user-review-fix-plan-writer)"),
                _table(_WRITTEN, _PASSED, _STATED),
            ),
        ),
        (_label(), _CLEAN_PLAN),
    ]
    run = _planted(tmp_path / "terminal", monkeypatch)
    _cut_at(run, {}, 2)
    _typed(run, _script())
    assert _committed(run) == expected
    assert len(_commits(run)) == 1

    headless = _planted(tmp_path / "headless", monkeypatch)
    headless.script(_script())
    headless.drive_until_killed(Cut("user-review-fix-plan-writer"))
    _headless(headless, _to_the_end(_script()))
    assert _unmeasured(_committed(headless)) == expected


def test_what_only_a_sessions_stream_says(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    passing = gate(ARCHITECTURE_REVIEWER)
    script = _script(reviewer=[_WithRefusedCalls(passing.document, passing.writes)])
    expected = [
        *_drives((_table(_SCREENED, _WRITTEN, _PASSED, _STATED),)),
        (_label(), _CLEAN_PLAN),
    ]
    run = _planted(tmp_path / "terminal", monkeypatch)
    _typed(run, script)
    assert _committed(run) == expected

    headless = _planted(tmp_path / "headless", monkeypatch)
    _headless(headless, _to_the_end(script))
    held = _committed(headless)
    assert _unmeasured(held) == expected
    table, refused = held[0][1]
    rows = table.evidence.removeprefix(_TABLE).split("; ")
    assert [_ROW.fullmatch(row) is not None for row in rows] == [True] * 4
    assert refused == _Entry(
        _REFUSED_CALLS,
        "tooling-gap",
        "architecture-reviewer: 2 call(s) in 1 session(s)",
        "2 refused tool call(s)",
    )


_PROHIBITED: Final = implements(
    {FINDING: "### 1. Centre the button\n\n## Disposition\n\n**Cause:** the write is refused\n"},
    outcome="prohibited",
    cause="the write is refused",
)


def test_a_fix_closed_without_one_is_under_the_rounds_label_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = _fixes([_PROHIBITED], [])
    derived = (
        _unchanged(_PLAN_CLEAN, "the fixes"),
        _Entry(
            "## A unit was closed without a fix",
            "agent-contract",
            "User review finding 1 (fix: User review finding 1 — Centre the button.): "
            "the write is refused",
            "1 unit(s) closed without a fix",
        ),
    )
    expected = [
        *_drives((_table(_FIXER_ROW.format("1/3 prohibited"), _STATED),)),
        (_label("Centre the button."), derived),
    ]
    run = _planted(tmp_path / "terminal", monkeypatch)
    run.plant_planned(_FIX, typed=True)
    _typed(run, script)
    assert _committed(run) == expected

    headless = _planted(tmp_path / "headless", monkeypatch)
    headless.plant_planned(_FIX)
    _headless(headless, _to_the_end(script))
    assert _unmeasured(_committed(headless)) == expected


# --- the parts of a round together ----------------------------------------------------------------

_PLANNED_ROWS: Final = (
    _SCREENED,
    _WRITER_ROW.format("1/3 failed"),
    _WRITER_ROW.format("2/3 returned"),
    _PASSED,
)
_FIXED_AGAIN_ROWS: Final = (
    _FIXER_ROW.format("1/3 failed"),
    _FIXER_ROW.format("2/3 implemented"),
    _REVIEWED,
)
_FIXED_AGAIN: Final = _fixes([_BAD, _CENTRED], [reviews_fix(1)])
# What a start leaves that takes up a fix whose implementer was out.
_AFTER_A_CUT: Final[_Section] = (
    _redone("implement (layer-implementer)"),
    _table(*_FIXED_AGAIN_ROWS),
    _fix_tried_again(1, 1),
)
_UPDATED_AGAIN_ROWS: Final = (
    _UPDATER_ROW.format("1/3 failed"),
    _UPDATER_ROW.format("2/3 returned"),
)
_UPDATED_AGAIN: Final[Script] = {UI_WRITER: [_BAD, _UPDATES]}
_TEST_ROW: Final = "test qa-tester 1/3 {} - -"
# What a start leaves that takes up an update whose writer was out.
_AFTER_A_CUT_UPDATE: Final[_Section] = (
    _redone("ui_tests_writer (ui-tests-plan-writer)"),
    _table(*_UPDATED_AGAIN_ROWS),
    _update_tried_again(1, 1),
)
_CLEAN_REVIEWS: Final = (_PLAN_CLEAN, _FIXES_CLEAN, _TEST_PLAN_CLEAN, _TEST_FIXES_CLEAN)
_WRITES_NO_STATISTICS: Final[Script] = {STATISTICS_WRITER: [writes_no_statistics("no story index")]}


def _planted_with_every_part(root: Path, monkeypatch: pytest.MonkeyPatch) -> RoundPlanningRun:
    run = _planted(root, monkeypatch, qa=True, docs=True)
    run.gates(ends("fail"), ends("pass"))
    return run


def _typed_with_a_failed_test(
    run: RoundPlanningRun, script: Script, root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One session, up to the round's end. The first test round fails with one finding."""
    # A dev server that cannot be checked would have an entry of its own.
    fake_interactive_tests.plant_process_table(root, monkeypatch)
    blank = fake_interactive_tests.UiFinding("The page is blank")
    answers = _answers(script)
    answers[UI_TESTER] = [
        fake_interactive_tests.tester_answers(1, findings=[blank]),
        fake_interactive_tests.tester_answers(1, round_number=2),
    ]
    # The update writes the plan the test is of.
    with run.with_ui_tests([]):
        _assert_over(_session(run, answers, fixes=[{"src/page.txt": "ready\n"}]))


@pytest.mark.parametrize("sessions", [1, 5])
def test_a_round_has_the_entries_of_every_part_and_the_sessions_note(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sessions: int
) -> None:
    """The note is one an earlier version's session left: before the one session, or between the
    third and the fourth of five. The one session has a finding of a failed interactive test fixed.
    Of five, the first four end while an agent of the fixes, of the update, of the gates and of the
    documentation phase is out."""
    run = _planted_with_every_part(tmp_path / "terminal", monkeypatch)
    planned = _script([_BAD, writes_round_plan(fixes=[_FIX])])
    to_the_update = (planned, _FIXED_AGAIN, {UI_WRITER: [_BAD, _OPENS_A_TEST]})
    from_the_gates = (_GATED_AGAIN, _DOCUMENTED_AGAIN, _WRITES_NO_STATISTICS)
    clean: Sequence[str] = _CLEAN_REVIEWS
    if sessions == 1:
        run.notes_tests()
        tests_reviewed: Script = {LAYER_REVIEWER: [reviews_test_round_fix(1)]}
        whole = _one_after_another(*to_the_update, tests_reviewed, *from_the_gates)
        _typed_with_a_failed_test(run, whole, tmp_path, monkeypatch)
        expected = _drives(
            (
                _table(
                    *(*_PLANNED_ROWS, *_FIXED_AGAIN_ROWS, *_UPDATED_AGAIN_ROWS),
                    *(_TEST_ROW.format("FAIL"), _FIXED, _REVIEWED, _TEST_ROW.format("PASS")),
                    *(*_GATED_AGAIN_ROWS, _SURVEYED, *_WRITTEN_AGAIN_ROWS, _NOT_STATED),
                ),
                *(_tried_again(1), _fix_tried_again(5, 1), _update_tried_again(8, 1)),
                *(_plan_tried_again(14), _docs_tried_again(20, 1), _NO_STATISTICS, _noted()),
            ),
        )
        clean = (*_CLEAN_REVIEWS, _UI_FIXES_CLEAN)
    else:
        _cut_at(run, planned, 5)
        _cut_at(run, _FIXED_AGAIN, 4)
        _cut_at(run, _UPDATED_AGAIN, 3)
        run.notes_tests()
        _cut_at(run, {**_GATED_AGAIN, DOCS_WRITER: [_SURVEYS_GUIDE]}, 7)
        _typed(run, {**_docs_script([_BAD, _WRITES_GUIDE]), **_WRITES_NO_STATISTICS})
        expected = _drives(
            (_table(*_PLANNED_ROWS, _FIXER_OUT), _tried_again(1)),
            (
                _redone("implement (layer-implementer)"),
                _table(*_FIXED_AGAIN_ROWS, _UPDATER_OUT),
                _fix_tried_again(1, 1),
            ),
            (
                _redone("ui_tests_writer (ui-tests-plan-writer)"),
                _table(*_UPDATED_AGAIN_ROWS, _PLANNER_OUT),
                _update_tried_again(1, 1),
            ),
            (
                _redone("write (test-fix-plan-writer)"),
                _table(*_GATED_AGAIN_ROWS, _SURVEYED, _DOCUMENT_OUT),
                _plan_tried_again(1),
            ),
            (
                _redone("write (docs-writer)"),
                _table(*_WRITTEN_AGAIN_ROWS, _NOT_STATED),
                *(_docs_tried_again(1, 1), _NO_STATISTICS, _noted()),
            ),
        )
    label = _label("Centre the button.")
    assert _committed(run) == [*expected, (label, (_unchanged(*clean),))]
    assert len(_commits(run)) == 1
    _assert_only_its_own_commits(run)
    assert not run.exists(_NOTES)
    _assert_nothing_left(run)

    if sessions == 1:
        headless = _planted_with_every_part(tmp_path / "headless", monkeypatch)
        _headless(headless, _one_after_another(*to_the_update, *from_the_gates))
        in_one: _Section = (
            _table(
                *(*_PLANNED_ROWS, *_FIXED_AGAIN_ROWS, *_UPDATED_AGAIN_ROWS, *_GATED_AGAIN_ROWS),
                *(_SURVEYED, *_WRITTEN_AGAIN_ROWS, _NOT_STATED),
            ),
            *(_tried_again(1), _fix_tried_again(5, 1), _update_tried_again(8, 1)),
            *(_plan_tried_again(10), _docs_tried_again(16, 1), _NO_STATISTICS),
        )
        block = (label, (_unchanged(*_CLEAN_REVIEWS),))
        assert _unmeasured(_committed(headless)) == [*_drives(in_one), block]


def _assert_nothing_left(run: RoundPlanningRun) -> None:
    """The round typed again after its end."""
    held = _commits(run)
    text = run.read(OBSERVATIONS)
    _assert_over(_session(run, {}))
    assert (_commits(run), run.read(OBSERVATIONS)) == (held, text)


def test_a_round_typed_again_that_notices_nothing_has_no_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The second start only asks again."""
    kind = _FIX_KINDS["blocker"]
    run = kind.plant(tmp_path, monkeypatch, typed=True)
    answers = _answers(_to_the_end(kind.script))
    for _ in range(2):
        assert _session(run, answers).kind == "ask"
    _assert_over(_session(run, answers, replies=[_REPLY]))

    assert _committed(run) == kind.blocks(typed=True, reason="")
    assert len(_commits(run)) == 1


# --- changes of route -----------------------------------------------------------------------------

_CUT_AT_THE_FIXER: Final[_Section] = (
    _table(_FIXER_ROW.format("1/3 failed"), _FIXER_OUT),
    _fix_tried_again(1, 1),
)
_CUT_AT_THE_UPDATER: Final[_Section] = (
    _table(_UPDATER_ROW.format("1/3 failed"), _UPDATER_OUT),
    _update_tried_again(1, 1),
)
_CUT_AT_THE_TEST_FIXER: Final[_Section] = (
    _table(*_PLAN_ROWS, _FIXER_ROW.format("1/3 failed"), _FIXER_OUT),
    _fix_tried_again(3, 1),
)
_TEST_FIXED_AGAIN: Final = _fixes([_BAD, _TEST_FIXED], [reviews_test_fix(1)])
_CUT_AT_THE_DOCUMENT: Final[_Section] = (
    _table(_SURVEYED, _DOCUMENT_ROW.format("1/3 failed"), _DOCUMENT_OUT),
    _docs_tried_again(2, 1),
)
_REST_OF_THE_DOCS: Final = _docs_script(writer=[_BAD, _WRITES_GUIDE])
# What a start leaves that takes up a document whose writer was out.
_AFTER_A_CUT_DOCUMENT: Final[_Section] = (
    _redone("write (docs-writer)"),
    _table(*_WRITTEN_AGAIN_ROWS),
    _docs_tried_again(1, 1),
)


@dataclass(frozen=True)
class _Takeover:
    """A round interrupted in one part. The first route gets the answers `before`, then ends while
    an agent is out: the session's `agent`-th one, which is the driver's `cut`. It leaves the
    section `left`. The other route gets the answers `rest` and adds `after`. A headless one ends
    once `until` is ticked, `stop` its last entry."""

    plant: Callable[..., RoundPlanningRun]
    before: Script
    agent: int
    cut: Cut
    rest: Script
    left: _Section
    after: _Section
    until: str | None
    stop: str = _RUN_STOPPED
    titles: str = "Fix 1"
    derived: _Section = _CLEAN_PLAN


def _planted_for_the_plan(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> RoundPlanningRun:
    return _planted(root, monkeypatch)


def _planted_at_the_fixes(
    root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
) -> RoundPlanningRun:
    run = _planted(root, monkeypatch)
    run.plant_planned(_FIX, typed=typed)
    run.restore_at_start()
    return run


_TAKEOVERS: Final = {
    "planning": _Takeover(
        plant=_planted_for_the_plan,
        before={},
        agent=2,
        cut=Cut("user-review-fix-plan-writer"),
        rest=_script(),
        left=(_table(_SCREENED, _WRITER_OUT),),
        after=(
            _redone("fix_plan_writer (user-review-fix-plan-writer)"),
            _table(_WRITTEN, _PASSED),
        ),
        until=None,
        stop=_STOPPED,
    ),
    "fixes": _Takeover(
        plant=_planted_at_the_fixes,
        before=_fixes([_BAD], []),
        agent=2,
        cut=Cut("layer-implementer", 2),
        rest=_FIXED_AGAIN,
        left=_CUT_AT_THE_FIXER,
        after=_AFTER_A_CUT,
        until=None,
        stop=_STOPPED,
        titles="Centre the button.",
        derived=(_unchanged(_PLAN_CLEAN, _FIXES_CLEAN),),
    ),
    "update": _Takeover(
        plant=_planted_at_the_update,
        before={UI_WRITER: [_BAD]},
        agent=2,
        cut=Cut("ui-tests-plan-writer", 2),
        rest=_UPDATED_AGAIN,
        left=_CUT_AT_THE_UPDATER,
        after=_AFTER_A_CUT_UPDATE,
        until=None,
    ),
    "gates": _Takeover(
        plant=_planted_at_the_gates,
        before=_gates_script(implementer=[_BAD], reviewer=[]),
        agent=4,
        cut=Cut("layer-implementer", 2),
        rest=_TEST_FIXED_AGAIN,
        left=_CUT_AT_THE_TEST_FIXER,
        after=_AFTER_A_CUT,
        until="RG",
        derived=_CLEAN_GATES,
    ),
    "docs": _Takeover(
        plant=_planted_at_the_docs,
        before={DOCS_WRITER: [_SURVEYS_GUIDE, _BAD]},
        agent=3,
        cut=Cut("docs-writer", 3),
        rest=_REST_OF_THE_DOCS,
        left=_CUT_AT_THE_DOCUMENT,
        after=_AFTER_A_CUT_DOCUMENT,
        until="R5d",
    ),
}
_in_each_part: Final = pytest.mark.parametrize("case", _TAKEOVERS.values(), ids=_TAKEOVERS.keys())


@_in_each_part
def test_a_round_a_headless_run_took_over_and_gave_back_has_every_entry_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: _Takeover
) -> None:
    run = case.plant(tmp_path, monkeypatch, typed=True)
    _cut_at(run, case.before, case.agent)
    assert not run.exists(OBSERVATIONS)
    _headless(run, case.rest, until=case.until)
    # A headless drive that ends before the step commits what it has, the session's included.
    assert len(_commits(run)) == 1

    _typed(run, {})

    assert _unmeasured(_committed(run), typed=(0, 2)) == [
        *_drives(case.left, (*case.after, _stop(case.stop)), (_table(_STATED),)),
        (_label(case.titles), case.derived),
    ]
    assert len(_commits(run)) == 2
    _assert_only_its_own_commits(run)


@_in_each_part
def test_a_round_a_session_took_over_from_a_killed_drive_has_every_entry_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: _Takeover
) -> None:
    run = case.plant(tmp_path, monkeypatch, typed=False)
    run.script(_one_after_another(case.before, case.rest))
    run.drive_until_killed(case.cut)
    # A killed drive leaves its file uncommitted.
    assert run.exists(OBSERVATIONS)

    _typed(run, case.rest)

    assert _unmeasured(_committed(run), typed=(1,)) == [
        *_drives(case.left, _stated(case.after)),
        (_label(case.titles), case.derived),
    ]
    assert len(_commits(run)) == 1
    _assert_only_its_own_commits(run)


def test_a_headless_run_that_takes_over_after_the_fixes_writes_the_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    with run.stops_before_gates():
        action = _session(run, _answers(_script([_BAD, writes_round_plan()])))
    run.assert_ended_before_gates(action)

    _headless(run, _to_the_end({}))

    session = (_table(*_PLANNED_ROWS), _tried_again(1), _stop(_STOPPED))
    assert _unmeasured(_committed(run), typed=(0,)) == [
        *_drives(session, (_table(_STATED),)),
        (_label(), _CLEAN_PLAN),
    ]
    _assert_only_its_own_commits(run)


def test_a_headless_run_takes_over_the_notes_of_a_session_that_stopped_before_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted_at_the_update(tmp_path, monkeypatch, typed=True)
    _cut_at(run, {}, 1)
    run.notes_tests()
    # The second agent is the statistics writer.
    _cut_at(run, {UI_WRITER: [_UPDATES]}, 2)
    assert run.exists(_NOTES)

    _headless(run, _to_the_end({}))

    assert _unmeasured(_committed(run), typed=(0, 1)) == [
        *_drives(
            (_table(_UPDATER_OUT),),
            (
                _redone("ui_tests_writer (ui-tests-plan-writer)"),
                _table(_UPDATED, _STATISTICS_OUT),
            ),
            (_redone("write (statistics-plan-writer)"), _table(_STATED), _noted()),
        ),
        (_label(), _CLEAN_PLAN),
    ]
    _assert_only_its_own_commits(run)
    assert not run.exists(_NOTES)


def test_a_session_finishes_a_headless_round_killed_before_the_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted_at_the_statistics(tmp_path, monkeypatch, typed=False)
    run.script(_to_the_end({}))
    run.drive_until_killed(Cut("statistics-plan-writer"))
    assert run.exists(OBSERVATIONS)

    _typed(run, {})

    redone = _redone("write (statistics-plan-writer)")
    assert _unmeasured(_committed(run), typed=(1,)) == [
        *_drives((_table(_STATISTICS_OUT),), (redone, _table(_STATED))),
        (_label(), _CLEAN_PLAN),
    ]
    assert len(_commits(run)) == 1
    _assert_only_its_own_commits(run)


# --- the next round -------------------------------------------------------------------------------


def _second_round() -> Script:
    return {
        **_script([writes_round_plan(number=2)], [gate(ARCHITECTURE_REVIEWER, number=2)]),
        STATISTICS_WRITER: [updates_statistics("# Statistics\n\nAfter the second review.\n")],
    }


def _drops_the_next_review(run: RoundPlanningRun) -> None:
    run.write(_REVIEW_2, "1. The label is cut\n")


@pytest.mark.parametrize("typed", [False, True], ids=["headless", "typed"])
@pytest.mark.parametrize("first", ["kept", "taken-out", "newer-review", "refused"])
def test_the_next_round_gains_nothing_of_the_finished_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, first: str, typed: bool
) -> None:
    """With `newer-review` the next round's file comes while the first one's statistics writer, its
    fifth agent, is out."""
    run = _planted(tmp_path, monkeypatch)
    noticed: _Section = (_table(*_PLANNED_ROWS, _STATED), _tried_again(1))
    block = (_label(), _CLEAN_PLAN)
    held = [*_drives(noticed), block]
    while_out = {}
    if first == "newer-review":
        while_out[5] = lambda: _drops_the_next_review(run)
    if first == "refused":
        run.plant_finished_task(typed=True)
        run.refuse_commit_of("observations-R5o", times=1)
        held = [(_TASK_RUN, ()), *_drives(noticed)]
    _typed(run, _script([_BAD, writes_round_plan()]), while_out=while_out)
    if first == "taken-out":
        text = run.read(OBSERVATIONS)
        run.write(OBSERVATIONS, text[text.index(f"{_label()}\n") :])
        run.commit(OBSERVATIONS)
        held = [block]
    assert _committed(run) == held
    if first != "newer-review":
        _drops_the_next_review(run)

    _assert_the_next_round_adds_its_own_alone(run, held, typed=typed)


def _assert_the_next_round_adds_its_own_alone(
    run: RoundPlanningRun, held: _Blocks, *, typed: bool = True, screened: bool = False
) -> None:
    """Runs the second round to its end over a file that holds `held`. `screened` says that a call
    of the first round had the second one's review file screened."""
    run.gates(ends("pass"))
    if typed:
        _typed(run, _second_round())
    else:
        _headless(run, _second_round())

    after = _committed(run)
    assert after[: len(held)] == held
    gained = after[len(held) :]
    screen = () if screened else (_SCREENED,)
    assert (gained if typed else _unmeasured(gained)) == [
        *_drives((_table(*screen, _WRITTEN, _PASSED, _STATED),)),
        (_label(number=2), _CLEAN_PLAN),
    ]


def test_a_failed_digest_beside_a_newer_review_file_is_the_older_rounds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted_at_the_statistics(tmp_path, monkeypatch, typed=True)
    with run.stops_after("R5o"):
        action = _session(run, _answers(_to_the_end({})))
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    before = _commits(run)
    _drops_the_next_review(run)
    _blocks_the_digest(run)

    _assert_over(_session(run, _answers({})))

    # The start screens the newer review file too.
    held = [
        *_drives((_table(_STATED), _stop(_RUN_STOPPED))),
        (_label(), _CLEAN_PLAN),
        *_drives((_table(_SCREENED), _DIGEST_NOT_WRITTEN)),
    ]
    assert _committed(run) == held
    # The call that hands out the screen commits too.
    assert len(_commits(run)) == len(before) + 2

    # The second round's own digest does not fail.
    (run.copy / DIGEST).rmdir()
    _assert_the_next_round_adds_its_own_alone(run, held, screened=True)
    _assert_nothing_left(run)


def test_a_held_push_of_the_last_commit_beside_a_newer_review_file_is_in_the_file_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted_at_the_statistics(tmp_path, monkeypatch, typed=True)
    run.await_push_of_a_workflow()
    run.hold_push_after("run-summary-R5")

    def pushed_by_hand() -> None:
        _drops_the_next_review(run)
        run.take_pushes()

    answers = _answers(_to_the_end({}))
    _assert_over(_session(run, answers, replies=[_REPLY], before_reply={1: pushed_by_hand}))

    held_push = _Entry(
        "## A held push parked the run", "flow-efficiency", ".github/workflows/ci.yml", "run parked"
    )
    held = [
        *_drives((_table(_STATED), held_push)),
        (_label(), _CLEAN_PLAN),
        # The newer review file and the answer, which the first call has archived by its screen.
        *_drives((_table(_SCREENED, _SCREENED),)),
    ]
    screened = [each.prompt.split("\nFile: ")[1].split("\n")[0] for each in run.started[1:]]
    assert screened == [_REVIEW_2, f"{PAIRS}/answered/answer_1.md"]
    # Beside the newer file, a call that takes a screen's return keeps the screens' rows in the
    # record. The next round's commit has them, still in the section of their own drive.
    assert _committed(run)[:2] == held[:2]

    _assert_the_next_round_adds_its_own_alone(run, held, screened=True)
    _assert_nothing_left(run)


def test_two_rounds_that_noted_one_heading_both_keep_their_note(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each round's first session leaves the note and ends with its fifth agent, the statistics
    writer, out."""
    run = _planted(tmp_path, monkeypatch, qa=True)
    _cut_at(run, {**_script(), UI_WRITER: [_UPDATES]}, 5)
    run.notes_tests(number=1, evidence="two starts")
    _typed(run, {})
    _drops_the_next_review(run)
    run.gates(ends("pass"))
    # The second round has nothing to add to the UI-test plan.
    second = {**_second_round(), UI_WRITER: [updates_ui_tests()]}
    _cut_at(run, second, 5)
    run.notes_tests(number=2, evidence="three starts")
    _typed(run, second)

    first: _Section = (_table(_SCREENED, _WRITTEN, _PASSED, _UPDATED, _STATISTICS_OUT),)
    last = (_redone("write (statistics-plan-writer)"), _table(_STATED))
    assert _committed(run) == [
        *_drives(first, (*last, _noted("two starts"))),
        (_label(), _CLEAN_PLAN),
        *_drives(first, (*last, _noted("three starts"))),
        (_label(number=2), _CLEAN_PLAN),
    ]
    assert not run.exists(_NOTES)
    assert not run.exists(_NOTES.replace("user_review_1", "user_review_2"))
