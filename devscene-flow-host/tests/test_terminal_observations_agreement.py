"""The rule this file exists to enforce: the improvement observations of a task run typed in a
terminal hold what `devscene-run-driver --engine task` records of the same events, from every part
the flow host drove, with nothing twice and each difference named.

- Each case plants the run twice under `tmp_path`, drives one each way over the same agent answers,
  and compares the committed files entry by entry. A section's time is left out, and a commit's id
  in an entry reads as its subject. The typed run's entries are literals, so two equal wrong runs do
  not pass.
- The file is read whole: any line that is no heading, entry or closing label fails the case.
- One typed `run` with its `returned` calls is one section, however many calls and sessions they
  are. The `run` after a question or a stop opens the next one, as a headless launch does.
- Until its own step the file is not in the typed run's checkout and in no commit of it, after every
  call. What is recorded after that step lands in a second commit, on both routes.
- No heading of a closing entry or of a session's note is twice in a file, and no machine path is in
  one.
- A terminal run starts no agent session: the agent CLI first on `PATH` is never called.

These differences are allowed, and each is asserted:
- an agent's duration, its cost and its refused tool calls: only a session's stream says them, so in
  a terminal the first two read `-` and the third have no entry;
- the number of a session: a typed drive counts its own sessions from 1, where a headless one counts
  on from the branch's stream files. It is not the heartbeat's dispatch number, which starts again
  within a drive;
- a run whose session ended while a gate round ran has one section more, since the command is typed
  again;
- the files an interrupted agent changed: a `note:` of the call names them, where a headless run's
  entry about redone work has the line of its restore. After a stop with an agent's work
  uncommitted, that entry is the headless run's alone;
- the notes a session wrote itself, which a headless run has none of;
- a reviewer's return that asks questions: its row has no number in a headless run, since
  `host/node_sessions.py` → `NodeSessions._pair` finds no usage for a result the loop re-routed;
- after a held push the answer is screened a second time in the terminal, at its archived path,
  which is one more row;
- a headless drive that ends before the observations' step commits them as it ends, where a typed
  one keeps them for its next section.

The terminal's side is `terminal_docs_run.py`'s stand-in. Every expected value is a literal written
from the graphs, the entry's form and the steps' problem texts, never taken from the output of the
code under test.

Deliberately not covered:
- The commits, prompts and other files of the two routes: `test_terminal_closing_agreement.py`.
- What the interactive tests add: the runs here have no UI-test plan.
- A run taken over by the other route, and a change of the user's own in the file.
- The forms a session's note may have: `test_session_notes.py`.
"""

import os
import re
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Final, TypeAlias

import pytest

import terminal_docs_run
from docs_catalog_drive_run import DOCS_WRITER, ScriptedAnswer
from docs_drive_run import GUIDE_TARGET
from drive_scripts import set_push_stdout
from fake_launcher import ends, runs_on
from round_fixtures import commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    PLAN_REVIEWER,
    PLAN_WRITER,
    REVIEW_CHECKER,
    SKEPTIC_REVIEWER,
    STATISTICS_WRITER,
    TASK,
    AgentAnswer,
    HeadlessCut,
    PlannedTask,
    Script,
    TaskPlanningRun,
    answers_in_a_terminal,
    asks,
    blocks,
    checks,
    fails,
    forbid_agent_cli,
    implements,
    marked,
    passes,
    reviews,
    surveys_documents,
    writes_no_statistics,
    writes_plan,
    writes_statistics,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    WaitCut,
    drive_session,
    hand_back,
    read_action,
)

_NOTES: Final = "state/scratch/session_observations/feat_x.md"
_STOP: Final = "state/STOP"
_OVERLOAD: Final = "API Error: 529"
_TABLE: Final = "seq node agent attempt result duration cost: "
_SESSIONS: Final = "Agent sessions of this drive"
_REFUSED_CALLS: Final = "Agent sessions had refused tool calls"


# --- the file -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Entry:
    category: str
    problem: str
    evidence: str
    cost: str


_Section: TypeAlias = tuple[_Entry, ...]
_Sections: TypeAlias = tuple[_Section, ...]

_HEADING: Final = re.compile(r"# Run driver — \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\n\n")
_ENTRY: Final = re.compile(
    r"## (?P<problem>.+)\n- \*\*category:\*\* (?P<category>.+)\n"
    r"- \*\*evidence:\*\* (?P<evidence>.+)\n- \*\*cost this run:\*\* (?P<cost>.+)\n\n"
)
# A path from the root of the disk. `1/3` and `docs/guide.md` are none.
_MACHINE_PATH: Final = re.compile(r"(?<![\w.*<>/-])/\w")
_ROW: Final = re.compile(r"(\d+|-) (\S+ \S+ \d/\d \S+) (\d+s|-) (\d+\.\d+|-)")
_RUNNING_ROW: Final = re.compile(r"(\d+) (\S+ \S+ running)")

# The problems of the closing entries and of the notes below, each at most once in a file.
_ROUNDS: Final = "A unit needed three or more review rounds"
_NO_CHANGE: Final = "A phase or reviewer changed nothing"
_NO_FIX: Final = "A unit was closed without a fix"
_SLOW: Final = "The browser took long to start"
_ODD: Final = "The page loaded twice"
_ONCE: Final = (_ROUNDS, _NO_CHANGE, _NO_FIX, _SLOW, _ODD)


def _read(text: str) -> _Sections:
    """The whole of `text`: each drive's entries, with the closing label last."""
    sections: list[_Section] = []
    at = 0
    while (heading := _HEADING.match(text, at)) is not None:
        at = heading.end()
        entries = []
        while (found := _ENTRY.match(text, at)) is not None:
            at = found.end()
            entries.append(_Entry(**found.groupdict()))
        sections.append(tuple(entries))
    assert text[at:] == "# Task run (Phase D)\n", f"not an entry: {text[at:]}"
    return tuple(sections)


def _versions(run: TaskPlanningRun) -> list[_Sections]:
    """The file as each commit that holds it left it."""

    def named(found: re.Match[str]) -> str:
        return f"({git(run.copy, 'show', '-s', '--format=%s', found[1]).strip()})"

    versions = []
    for sha in git(run.copy, "log", "--reverse", "--format=%H", "--", OBSERVATIONS).splitlines():
        text = git(run.copy, "show", f"{sha}:{OBSERVATIONS}")
        assert _MACHINE_PATH.search(text) is None, text
        sections = _read(re.sub(r"\(([0-9a-f]{7,40})\)", named, text))
        problems = Counter(entry.problem for section in sections for entry in section)
        assert [each for each in _ONCE if problems[each] > 1] == []
        versions.append(sections)
    assert run.read(OBSERVATIONS) == git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    return versions


def _as_typed(sections: _Sections) -> _Sections:
    """A headless run's sections less what a terminal cannot know, each drive's sessions numbered
    from 1."""
    typed = []
    before = 0
    for section in sections:
        count = 0
        entries = []
        for entry in section:
            if entry.problem == _REFUSED_CALLS:
                continue
            if entry.problem == _SESSIONS:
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
    return tuple(typed)


def _typed_row(row: str, before: int) -> str:
    running = _RUNNING_ROW.fullmatch(row)
    if running is not None:
        return f"{int(running[1]) - before} {running[2]}"
    ended = _ROW.fullmatch(row)
    assert ended is not None, row
    number, session, duration, cost = ended.groups()
    known = number != "-"
    assert (duration != "-", cost != "-") == (known, known), row
    return f"{int(number) - before if known else number} {session} - -"


def _table(*rows: str) -> _Entry:
    evidence = _TABLE + "; ".join(f"{n} {row}" for n, row in enumerate(rows, start=1))
    return _Entry("flow-efficiency", _SESSIONS, evidence, f"{len(rows)} agent session(s)")


def _sessions(*rows: str) -> _Entry:
    """The table of ended sessions, each row `<node> <agent> <attempt>/<max> <outcome>`."""
    return _table(*(f"{row} - -" for row in rows))


_SCREENED: Final = "screen_review prompt-injection-reviewer 1/3 SAFE"
_STATED: Final = "write statistics-plan-writer 1/3 written"
_REVIEWED: Final = (
    "generate architecture-reviewer 1/3 PASS",
    "generate branch-reviewer 1/3 returned",
    "meta review-plan-reviewer 1/3 PASS",
    "generate skeptic-reviewer 1/3 PASS",
)


def _unchanged(*names: str) -> _Entry:
    cost = f"{len(names)} phase(s) or reviewer(s) that changed nothing"
    return _Entry("optimization", _NO_CHANGE, "; ".join(names), cost)


# What the closing step derives from the planted reviews, which have no check of the code review,
# and from those the run makes itself.
_PLANTED_CLEAN: Final = _unchanged(
    "the architecture review", "the code review", "the skeptic review"
)
_REVIEWED_CLEAN: Final = _unchanged(
    "the architecture review",
    "the code review",
    "the meta-review of the code review",
    "the skeptic review",
)


# --- both runs ------------------------------------------------------------------------------------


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


def _nothing(run: TaskPlanningRun) -> None:
    """The user does nothing."""


def _from_the_prompt(run: TaskPlanningRun) -> None:
    run.gates(ends("pass"))


def _from_the_plan(run: TaskPlanningRun) -> None:
    run.gates(ends("pass"))
    run.commit_plan([PlannedTask(1, "one")])


def _from_the_reviews(run: TaskPlanningRun) -> None:
    run.gates(ends("pass"))
    run.commit_implementation()


def _from_the_statistics(run: TaskPlanningRun) -> None:
    run.commit_docs()


def _written_by(run: TaskPlanningRun, act: Callable[[TaskPlanningRun], None]) -> dict[str, str]:
    """Each file `act` writes in the run's folder, by its path from the run copy, taken back
    again."""

    def files() -> dict[Path, str]:
        return {
            path: path.read_text(encoding="utf-8")
            for path in run.copy.parent.rglob("*")
            if path.is_file() and ".git" not in path.parts
        }

    before = files()
    act(run)
    written = {path: text for path, text in files().items() if before.get(path) != text}
    assert written, "nothing was written"
    for path in written:
        if path in before:
            path.write_text(before[path], encoding="utf-8")
        else:
            path.unlink()
    return {os.path.relpath(path, run.copy): text for path, text in written.items()}


def _planted(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    start: Callable[[TaskPlanningRun], None],
    *,
    docs: bool = False,
) -> TaskPlanningRun:
    root.mkdir()
    run = TaskPlanningRun(root, monkeypatch, docs=docs, closes=True)
    run.restore_at_start()
    start(run)
    return run


def _answers(script: Script) -> dict[str, list[ScriptedAnswer]]:
    answers = answers_in_a_terminal(script)
    for agent, scripted in script.items():
        for n, each in enumerate(scripted):
            if isinstance(each, _Overloaded):
                answers[agent][n] = ScriptedAnswer({}, _OVERLOAD)
    return answers


def _assert_held(run: TaskPlanningRun) -> None:
    """Before their own step the observations are in no commit and not in the checkout."""
    if "Do" in marked(git(run.copy, "show", f"HEAD:{LEDGER}"), " "):
        assert not run.exists(OBSERVATIONS)
        assert git(run.copy, "log", "--format=%H", "--", OBSERVATIONS) == ""


def _typed(
    run: TaskPlanningRun,
    monkeypatch: pytest.MonkeyPatch,
    answers: Mapping[str, list[ScriptedAnswer]],
    *,
    cut: SessionCut | WaitCut | None = None,
    while_waiting: Mapping[int, Callable[[], None]] | None = None,
) -> list[Action]:
    """The action of each call of one session."""
    actions: list[Action] = []

    def looked_at(text: str) -> Action:
        _assert_held(run)
        actions.append(read_action(text))
        return actions[-1]

    path = run.copy.parent / f"path-of-session-{len(run.started)}"
    path.mkdir()
    with monkeypatch.context() as patched:
        called = forbid_agent_cli(path, patched)
        patched.setattr(terminal_docs_run, "read_action", looked_at)
        drive_session(run, "task", answers, cut=cut, while_waiting=while_waiting)
    assert not called.exists(), "a call started an agent"
    return actions


def _assert_done(action: Action) -> None:
    assert (action.kind, action.next_entry) == ("done", None), action


@dataclass(frozen=True)
class _Case:
    """`while_out` acts while the first session of the script's first agent is out: that session
    leaves the files the act writes, so it happens at the same moment on both routes. A run that
    asks a question or stops goes on once `remedy` is done and `reply`, if any, is given."""

    script: Script
    start: Callable[[TaskPlanningRun], None] = _from_the_statistics
    docs: bool = False
    while_out: Callable[[TaskPlanningRun], None] | None = None
    reply: str | None = None
    remedy: Callable[[TaskPlanningRun], None] = _nothing

    @property
    def goes_on(self) -> bool:
        return self.reply is not None or self.remedy is not _nothing

    def plant(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[TaskPlanningRun, Script]:
        run = _planted(root, monkeypatch, self.start, docs=self.docs)
        script = dict(self.script)
        if self.while_out is not None:
            agent = next(iter(script))
            first, *others = script[agent]
            left = {**first.writes, **_written_by(run, self.while_out)}
            script[agent] = [replace(first, writes=left), *others]
        return run, script

    def headless(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
        run, script = self.plant(root, monkeypatch)
        run.script(script)
        if self.goes_on:
            status, _, _ = run.drive(until="D")
            assert status == 3, run.log()
            self.remedy(run)
            if self.reply is not None:
                run.answer(1, self.reply)
        status, _, _ = run.drive(until="D")
        assert status == 0, run.log()
        return run

    def terminal(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
        run, script = self.plant(root, monkeypatch)
        answers = _answers(script)
        if self.goes_on:
            action = _typed(run, monkeypatch, answers)[-1]
            assert action.kind == ("stopped" if self.reply is None else "ask"), action
            self.remedy(run)
            if self.reply is not None:
                [(_, answer_file)] = action.questions
                assert answer_file is not None
                answer_file.write_text(self.reply, encoding="utf-8")
        _assert_done(_typed(run, monkeypatch, answers)[-1])
        return run


@dataclass(frozen=True)
class _Both:
    """The file as each commit of it left it, and the agents each run started."""

    headless: list[_Sections]
    terminal: list[_Sections]
    agents: tuple[list[str], list[str]]


def _both(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: _Case) -> _Both:
    headless = case.headless(tmp_path / "headless", monkeypatch)
    terminal = case.terminal(tmp_path / "terminal", monkeypatch)
    agents = tuple([each.agent for each in run.started] for run in (headless, terminal))
    return _Both(_versions(headless), _versions(terminal), (agents[0], agents[1]))


def _agreed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: _Case, expected: _Sections
) -> _Both:
    """Both runs end with the `expected` sections, the typed one committing them once."""
    both = _both(tmp_path, monkeypatch, case)
    assert both.terminal == [expected]
    assert _as_typed(both.headless[-1]) == expected
    # A headless drive that ends before the step commits what it has.
    earlier = [expected[:1]] if case.goes_on else []
    assert [_as_typed(each) for each in both.headless[:-1]] == earlier
    return both


# --- the events -----------------------------------------------------------------------------------

_TASKS: Final = (PlannedTask(1, "one"), PlannedTask(2, "two"))
_CLEAN_REVIEWS: Final[Script] = {
    ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
    BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER)],
    REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
    SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
    STATISTICS_WRITER: [writes_statistics()],
}
_REDISPATCHED: Final = "An agent session failed for an infrastructure reason and was re-dispatched"
_BAD_RETURN: Final = (
    "the return fails its schema: (root): {{'outcome': '{outcome}'}} is not valid under any of the "
    "given schemas"
)


def _tried_again(number: int, node: str, agent: str, attempt: int, outcome: str) -> _Entry:
    reason = _BAD_RETURN.format(outcome=outcome)
    evidence = f"#{number} {node} ({agent}): attempt {attempt} of 3: {reason}"
    return _Entry("flow-efficiency", _REDISPATCHED, evidence, f"one re-dispatch of {node}")


def test_a_run_from_the_task_prompt_to_its_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed attempt, a question, stale documents, three rounds of the plan, an undelivered
    dispatch, a task closed without a fix, clean reviews, a skipped document and a statistics writer
    that wrote no file."""
    refused = "### Task 1 — one\n\n## Disposition\n\n**Cause:** the write is refused\n"
    script = {
        PLAN_WRITER: [
            AgentAnswer({"outcome": "returned"}),
            asks("Which cache?"),
            writes_plan(stale=["stale-rule: a rule", "missing: /home/x/rules.md"], tasks=_TASKS),
            writes_plan(1, tasks=_TASKS),
            writes_plan(2, tasks=_TASKS),
        ],
        PLAN_REVIEWER: [fails(PLAN_REVIEWER), fails(PLAN_REVIEWER, 1), passes(PLAN_REVIEWER, 2)],
        IMPLEMENTER: [
            _Overloaded({}),
            implements({TASK: refused}, outcome="prohibited", cause="the write is refused"),
            implements({"two.txt": "two\n"}),
        ],
        **_CLEAN_REVIEWS,
        ARCHITECTURE_REVIEWER: [
            *(passes(ARCHITECTURE_REVIEWER, n) for n in range(3)),
            reviews(ARCHITECTURE_REVIEWER),
        ],
        DOCS_WRITER: [surveys_documents(GUIDE_TARGET), blocks("No command.")],
        STATISTICS_WRITER: [writes_statistics(None)],
    }
    case = _Case(script, _from_the_prompt, docs=True, reply="The shared one.\n")

    def planned(verdict: str) -> list[str]:
        return [
            "plan_writer task-plan-writer 1/3 returned",
            "architecture_review architecture-reviewer 1/3 PASS",
            f"plan_review task-plan-reviewer 1/3 {verdict}",
        ]

    asked: _Section = (
        _sessions(
            _SCREENED,
            "plan_writer task-plan-writer 1/3 failed",
            "plan_writer task-plan-writer 2/3 questions",
        ),
        _tried_again(2, "plan_writer", "task-plan-writer", 1, "returned"),
        _Entry(
            "flow-efficiency",
            "A writer's questions parked script-driven planning",
            "task-plan-writer at plan_writer",
            "planning parked",
        ),
    )
    went_on: _Section = (
        _sessions(
            _SCREENED,
            *planned("FAIL"),
            *planned("FAIL"),
            *planned("PASS"),
            "implement layer-implementer 1/3 failed",
            "implement layer-implementer 1/3 prohibited",
            "implement layer-implementer 1/3 implemented",
            *_REVIEWED,
            "survey docs-writer 1/3 targets",
            "write docs-writer 1/3 blocker",
            _STATED,
        ),
        _Entry(
            "tooling-gap",
            "The plan writer reported stale or missing conventions documents",
            "stale-rule: a rule; missing: rules.md (machine path)",
            "2 reported item(s)",
        ),
        _Entry(
            "flow-efficiency",
            "An undelivered dispatch was re-dispatched",
            f"nodes: implement; consecutive undelivered sets: 1; reason: API error: {_OVERLOAD}",
            "one re-dispatch per node",
        ),
        _Entry(
            "silent-failure",
            "The docs target guide was skipped",
            "No command.",
            "the branch's changes are not documented in docs/guide.md",
        ),
        _Entry(
            "silent-failure",
            "The statistics writer reported a file it did not write",
            "the writer returned written and wrote no state/branch_statistics/feat_x/statistics.md",
            "the run closes without branch statistics",
        ),
        _Entry(
            "optimization", _ROUNDS, "the plan: 3 rounds", "1 unit(s) with three or more rounds"
        ),
        _unchanged(
            "the plan's architecture review",
            "the architecture review",
            "the code review",
            "the meta-review of the code review",
            "the skeptic review",
        ),
        _Entry(
            "agent-contract",
            _NO_FIX,
            "Task 1 (feat: Task 1 — one): the write is refused",
            "1 unit(s) closed without a fix",
        ),
    )
    both = _agreed(tmp_path, monkeypatch, case, (asked, went_on))

    # One ended row per agent session, on both routes.
    for agents, sections in zip(
        both.agents, (_as_typed(both.headless[-1]), both.terminal[-1]), strict=True
    ):
        rows = [
            row.split()[2]
            for section in sections
            for entry in section
            if entry.problem == _SESSIONS
            for row in entry.evidence.removeprefix(_TABLE).split("; ")
        ]
        assert Counter(rows) == Counter(each.partition(":")[2] for each in agents)


_FAILED_WRITER: Final = "write statistics-plan-writer {n}/3 failed"


@pytest.mark.parametrize(
    ("case", "rows", "entries"),
    [
        (
            _Case({STATISTICS_WRITER: [AgentAnswer({"outcome": "written"})] * 3}),
            [_FAILED_WRITER.format(n=n) for n in (1, 2, 3)],
            [
                _tried_again(1, "write", "statistics-plan-writer", 1, "written"),
                _tried_again(2, "write", "statistics-plan-writer", 2, "written"),
                _Entry(
                    "silent-failure",
                    "An agent session ended in error",
                    f"#3 write (statistics-plan-writer): {_BAD_RETURN.format(outcome='written')}",
                    "one dispatch recorded as error",
                ),
            ],
        ),
        (
            _Case({STATISTICS_WRITER: [writes_no_statistics("no story index")]}),
            ["write statistics-plan-writer 1/3 not_written"],
            [
                _Entry(
                    "silent-failure",
                    "The statistics writer wrote no branch statistics",
                    "no story index",
                    "the run closes without branch statistics",
                )
            ],
        ),
        (
            _Case(
                {
                    DOCS_WRITER: [blocks("the diff is unreadable")],
                    STATISTICS_WRITER: [writes_statistics()],
                },
                lambda run: run.commit_gates(),
                docs=True,
            ),
            ["survey docs-writer 1/3 blocker", _STATED],
            [
                _Entry(
                    "silent-failure",
                    "The docs survey was not made",
                    "the diff is unreadable",
                    "the driver records no documentation targets for the branch",
                )
            ],
        ),
        (
            _Case(
                {STATISTICS_WRITER: [writes_statistics()]},
                while_out=lambda run: run.fail_next_push("statistics"),
            ),
            [_STATED],
            [
                _Entry(
                    "silent-failure",
                    "A branch-statistics commit could not be pushed",
                    "pushed: failed",
                    "the landed commit stays unpushed until the next push",
                )
            ],
        ),
    ],
    ids=["ended in error", "no statistics", "failed survey", "failed push"],
)
def test_what_goes_wrong_without_ending_the_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: _Case,
    rows: Sequence[str],
    entries: Sequence[_Entry],
) -> None:
    _agreed(tmp_path, monkeypatch, case, ((_sessions(*rows), *entries, _PLANTED_CLEAN),))


# --- the sections ---------------------------------------------------------------------------------


def _leave_a_workflow_file_unpushed(run: TaskPlanningRun) -> None:
    run.commit_docs()
    git(run.copy, "update-ref", "refs/remotes/origin/feat_x", "HEAD")
    run.write(".github/workflows/ci.yml", "on: push\n")
    commit(run.copy, [run.copy / ".github/workflows/ci.yml"], "change a workflow")


def _push_by_hand(run: TaskPlanningRun) -> None:
    run.hold_pushes(False)
    git(run.copy, "update-ref", "refs/remotes/origin/feat_x", "HEAD")


def test_a_held_push(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case(
        {STATISTICS_WRITER: [writes_statistics()]},
        _leave_a_workflow_file_unpushed,
        # The start of either route pushes too, and a hold there would come before the writer.
        while_out=lambda run: run.hold_pushes(),
        reply="It is pushed.\n",
        remedy=_push_by_hand,
    )
    both = _both(tmp_path, monkeypatch, case)

    held: _Section = (
        _sessions(_STATED),
        _Entry(
            "flow-efficiency",
            "A held push parked the run",
            ".github/workflows/ci.yml",
            "run parked",
        ),
    )
    assert both.terminal == [(held, (_sessions(_SCREENED, _SCREENED), _PLANTED_CLEAN))]
    assert [_as_typed(each) for each in both.headless] == [
        (held,),
        (held, (_sessions(_SCREENED), _PLANTED_CLEAN)),
    ]


def test_a_reviewers_question(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = {
        **_CLEAN_REVIEWS,
        BRANCH_REVIEWER: [
            reviews(BRANCH_REVIEWER, questions=["Which name?"]),
            reviews(BRANCH_REVIEWER, used=[1]),
        ],
    }
    both = _both(tmp_path, monkeypatch, _Case(script, _from_the_reviews, reply="Keep it.\n"))

    asked = "generate branch-reviewer 1/3 questions"
    table = _sessions(_REVIEWED[0], asked)
    parked = _Entry(
        "flow-efficiency",
        "A reviewer's questions parked the run driver",
        "branch-reviewer at questions_push",
        "planning parked",
    )
    went_on: _Section = (
        _sessions(_SCREENED, "answer branch-reviewer 1/3 returned", *_REVIEWED[2:], _STATED),
        _REVIEWED_CLEAN,
    )
    assert both.terminal == [((table, parked), went_on)]
    unnumbered = replace(table, evidence=table.evidence.replace(f"2 {asked}", f"- {asked}"))
    assert [_as_typed(each) for each in both.headless] == [
        ((unnumbered, parked),),
        ((unnumbered, parked), went_on),
    ]


def test_a_stop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case(
        {IMPLEMENTER: [implements({"one.txt": "one\n"})] * 2, **_CLEAN_REVIEWS},
        _from_the_plan,
        while_out=lambda run: run.write(_STOP, ""),
        remedy=lambda run: (run.copy / _STOP).unlink(),
    )
    both = _both(tmp_path, monkeypatch, case)

    implemented = "implement layer-implementer 1/3 implemented"
    stopped: _Section = (
        _sessions(implemented),
        _Entry(
            "flow-efficiency",
            "A STOP file ended the A loop",
            "state/STOP present",
            "no further dispatch",
        ),
    )
    went_on: _Section = (_sessions(implemented, *_REVIEWED, _STATED), _REVIEWED_CLEAN)
    assert both.terminal == [(stopped, went_on)]
    redone = _redone("restored: 0 tracked, 1 untracked")
    assert [_as_typed(each) for each in both.headless] == [
        (stopped,),
        (stopped, (redone, *went_on)),
    ]


def _redone(evidence: str) -> _Entry:
    cost = "the uncommitted work is done again"
    return _Entry("flow-efficiency", "Work was redone after a resume", evidence, cost)


def test_an_interrupted_agent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    left = {"left.txt": "left behind\n"}
    script = {IMPLEMENTER: [implements({"one.txt": "one\n"})], **_CLEAN_REVIEWS}

    headless = _planted(tmp_path / "headless", monkeypatch, _from_the_plan)
    headless.script({})
    headless.drive_until_killed(HeadlessCut(IMPLEMENTER, left))
    headless.script(script)
    assert headless.drive(until="D")[0] == 0, headless.log()

    terminal = _planted(tmp_path / "terminal", monkeypatch, _from_the_plan)
    cut = {IMPLEMENTER: [implements(left)]}
    _typed(terminal, monkeypatch, _answers(cut), cut=SessionCut(1, wrote=True))
    actions = _typed(terminal, monkeypatch, _answers(script))
    _assert_done(actions[-1])

    out: _Section = (_table("implement layer-implementer running"),)
    interrupted = "still running when the last drive was killed: implement (layer-implementer)"
    went_on: _Section = (
        _sessions("implement layer-implementer 1/3 implemented", *_REVIEWED, _STATED),
        _REVIEWED_CLEAN,
    )
    assert _versions(terminal) == [(out, (_redone(interrupted), *went_on))]
    restored = f"{interrupted}; restored: 0 tracked, 1 untracked"
    # A killed drive commits nothing.
    assert [_as_typed(each) for each in _versions(headless)] == [
        (out, (_redone(restored), *went_on))
    ]
    put_back = "Task 1 is done again from the start: put back left.txt; what they held is kept in "
    notes = [note for action in actions for note in action.notes]
    assert len([note for note in notes if note.startswith(put_back)]) == 1


# --- the calls and the sessions -------------------------------------------------------------------

_PUSH_DOWN: Final = "push-branch.sh: push failed for feat_x: the remote is down"
_NOT_WRITTEN: Final = _Entry(
    "silent-failure",
    "The run summary was not written",
    "run-summary.sh write exited 2: run-summary: planted failure",
    "the branch has no run summary for this run",
)


def _with_no_agent_left(run: TaskPlanningRun) -> None:
    """A run at the tick of `A`, its reviews done and its statistics ticked by hand. It observes
    something before its gate round, after it, and after the observations' step."""
    run.commit_reviews()
    ledger = run.read(LEDGER)
    for was, now in (("- [ ] Ds. ", "- [x] Ds. "), ("- [x] A. ", "- [ ] A. ")):
        assert ledger.count(was) == 1, ledger
        ledger = ledger.replace(was, now)
    run.write(LEDGER, ledger)
    commit(run.copy, [run.copy / LEDGER], "tick the statistics")
    set_push_stdout(run.copy.parent / "records", f"{_PUSH_DOWN}\n")
    run.fail_summary_script()


@pytest.mark.parametrize(
    ("calls", "sessions"),
    [(1, 1), (3, 1), (9, 1), (3, 2)],
    ids=["one call", "three calls", "many calls", "two sessions"],
)
def test_a_run_cut_into_calls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, calls: int, sessions: int
) -> None:
    headless = _planted(tmp_path / "headless", monkeypatch, _with_no_agent_left)
    headless.gates(ends("pass"))
    headless.script({})
    assert headless.drive(until="D")[0] == 0, headless.log()

    run = _planted(tmp_path / "terminal", monkeypatch, _with_no_agent_left)
    run.gates(ends("pass") if calls == 1 else runs_on())
    # Every call but the first and the last ends in a wait too.
    last_wait = calls - 1
    if sessions == 1:
        waiting = {last_wait: lambda: run.finish_round("pass")}
        actions = _typed(run, monkeypatch, {}, while_waiting=waiting)
        _assert_done(actions[-1])
    else:
        actions = _typed(run, monkeypatch, {}, cut=WaitCut(last_wait))
        run.finish_round("pass")
        status, out, err = hand_back(run, actions[-1])
        assert (status, err) == (0, "")
        actions.append(read_action(out))
        _assert_done(actions[-1])
    assert len(actions) == calls

    unpushed = _Entry(
        "silent-failure",
        "The drive start could not publish a landed commit",
        _PUSH_DOWN,
        "the landed commit stays unpushed until the walk's next push",
    )
    # After the ticks of `A` and of `G`, one on each side of the round.
    unpushed_tick = _Entry(
        "silent-failure",
        "A push node could not publish a landed commit",
        _PUSH_DOWN,
        "the landed commit stays unpushed until the next push",
    )
    step: _Section = (unpushed, unpushed_tick, unpushed_tick, _PLANTED_CLEAN)
    expected = [(step,), ((*step, _NOT_WRITTEN),)]
    assert _versions(headless) == expected
    assert _versions(run) == expected


def test_a_session_that_ends_with_its_agents_return_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path / "terminal", monkeypatch, _from_the_reviews)
    actions = _typed(run, monkeypatch, _answers(_CLEAN_REVIEWS), cut=SessionCut(5, wrote=True))
    status, out, err = hand_back(run, actions[-1])
    assert (status, err) == (0, "")
    _assert_done(read_action(out))

    headless = _Case(_CLEAN_REVIEWS, _from_the_reviews).headless(tmp_path / "headless", monkeypatch)
    expected: _Sections = ((_sessions(*_REVIEWED, _STATED), _REVIEWED_CLEAN),)
    assert _versions(run) == [expected]
    assert [_as_typed(each) for each in _versions(headless)] == [expected]


# --- the interactive tests ------------------------------------------------------------------------


def _with_the_tests_open(run: TaskPlanningRun) -> None:
    run.gates(ends("pass"))
    run.commit_implementation(tests_open=True)


def _note(run: TaskPlanningRun) -> None:
    text = (
        f"## {_SLOW}\n- **category:** tooling-gap\n"
        f"- **evidence:** {run.copy}/app took a minute\n- **cost this run:** one minute\n"
        "- **hypothesis:** a cold cache\n\n"
        f"## {_ODD}\n- **category:** surprise\n- **evidence:** test 1\n"
        "- **cost this run:** none\n"
    )
    run.write(_NOTES, text)


_NOTED: Final = (
    _Entry("tooling-gap", _SLOW, "app took a minute; hypothesis: a cold cache", "one minute"),
    _Entry("flow-efficiency", _ODD, "test 1", "none"),
)


@pytest.mark.parametrize(
    ("noted", "ends_first"),
    [(True, False), (True, True), (False, False)],
    ids=["notes", "notes of a session that ended", "no notes"],
)
def test_the_interactive_tests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, noted: bool, ends_first: bool
) -> None:
    """With no UI-test plan the run goes on to its gates, and the session notes what it noted while
    their round runs."""
    run = _planted(tmp_path / "terminal", monkeypatch, _with_the_tests_open)
    run.gates(runs_on())
    answers = _answers(_CLEAN_REVIEWS)

    def round_ends() -> None:
        if noted:
            _note(run)
        run.finish_round("pass")

    if ends_first:
        waiting = _typed(run, monkeypatch, answers, cut=WaitCut(1))[-1]
        assert waiting.kind == "wait", waiting
        round_ends()
        _assert_done(_typed(run, monkeypatch, answers)[-1])
    else:
        _assert_done(_typed(run, monkeypatch, answers, while_waiting={1: round_ends})[-1])

    headless = _Case(_CLEAN_REVIEWS, _with_the_tests_open).headless(
        tmp_path / "headless", monkeypatch
    )
    notes = _NOTED if noted else ()
    in_one: _Sections = ((_sessions(*_REVIEWED, _STATED), _REVIEWED_CLEAN, *notes),)
    in_two: _Sections = ((_sessions(*_REVIEWED),), (_sessions(_STATED), _REVIEWED_CLEAN, *notes))
    assert _versions(run) == [in_two if ends_first else in_one]
    assert not run.exists(_NOTES)
    assert [_as_typed(each) for each in _versions(headless)] == [
        ((_sessions(*_REVIEWED, _STATED), _REVIEWED_CLEAN),)
    ]


# --- after the observations' step -----------------------------------------------------------------


def test_what_is_recorded_after_the_step_lands_in_a_second_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def start(run: TaskPlanningRun) -> None:
        run.commit_docs()
        run.write(f"{PAIRS}/answered/question_1.md", "# Asked\n\n## Q1 — Which cache?\n")
        run.write(f"{PAIRS}/answered/answer_1.md", "The shared cache.\n")
        run.refuse_next_commits("clarification-digest", 1)
        run.fail_summary_script()

    both = _both(tmp_path, monkeypatch, _Case({STATISTICS_WRITER: [writes_statistics()]}, start))

    step: _Section = (_sessions(_SCREENED, _STATED), _PLANTED_CLEAN)
    digest = _Entry(
        "silent-failure",
        "The clarification digest was written but not committed",
        "commit-on-branch.sh --artifact clarification-digest exited 1: this commit is refused",
        "the branch's clarification digest lacks this run's questions and answers",
    )
    expected = [(step,), ((*step, digest, _NOT_WRITTEN),)]
    assert both.terminal == expected
    assert [_as_typed(each) for each in both.headless] == expected


# --- what a terminal cannot know ------------------------------------------------------------------


def test_what_only_a_sessions_stream_says(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    written = writes_statistics()
    case = _Case({STATISTICS_WRITER: [_WithRefusedCalls(written.document, written.writes)]})
    both = _agreed(tmp_path, monkeypatch, case, ((_sessions(_STATED), _PLANTED_CLEAN),))

    [(table, refused, closing)] = both.headless[-1]
    assert re.fullmatch(rf"{re.escape(_TABLE)}1 {_STATED} \d+s 0\.0", table.evidence)
    assert refused == _Entry(
        "tooling-gap",
        _REFUSED_CALLS,
        "statistics-plan-writer: 2 call(s) in 1 session(s)",
        "2 refused tool call(s)",
    )
    assert closing == _PLANTED_CLEAN


def test_a_heartbeats_number_is_not_its_sessions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path / "terminal", monkeypatch, _from_the_reviews)
    actions = _typed(run, monkeypatch, _answers(_CLEAN_REVIEWS))

    heartbeats = [each.heartbeat for action in actions for each in action.agents]
    numbers = [each.rpartition("  ")[2] for each in heartbeats]
    assert numbers == ["(#1)", "(#1)", "(#2)", "(#1)", "(#2)"]
    assert _versions(run) == [((_sessions(*_REVIEWED, _STATED), _REVIEWED_CLEAN),)]
