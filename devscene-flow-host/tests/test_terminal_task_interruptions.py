"""The rule this file exists to enforce: a task run cut at any step up to its committed plan goes on
when it is started again, whichever way it ran before and runs next, and ends as an uninterrupted
one does: the same plan and review files, ledger marks and commits, each round and plan committed
once, and every commit made before the cut still there.

A session's run ends here where the parity reviewer is handed out, right after the tick of `A`.

The run has a round that fails, a revision whose round passes, and a UI-test plan. The points it is
cut at, each taken up by the command typed again and by a headless drive when a session was cut, and
by a session when a headless drive was:
- an agent handed out, and an agent that wrote its files and whose return was never handed back:
  every agent of the run. Of a round's three reviewers those before it have answered and those after
  it have not. The whole set goes out again. The UI-test plan's reviewer, once its file is written,
  goes out again for the next number, and both files are kept. A headless screen has only the first
  point, since its reviewer writes no file;
- a process killed inside a call, before and right after each commit landed: either round's, the
  UI-test plan's and the task plan's.

The stops, each with its `go_on:` line, then continued both ways:
- PAUSE placed while a round is out: its answers are kept, and the round is committed before the run
  stops. STOP and the kill switch: the answers are kept, and the next call commits the round, with
  no reviewer started again;
- PAUSE placed while the writer is out, and three overloaded returns of a reviewer: what is there of
  the round is committed as partial;
- a question left unanswered when the session ended.
A return handed back after a headless drive went on is refused, and that drive's files stay.

Three differences from the uninterrupted run are allowed, and each is a literal here: a partial
round's commit; the run reports committed at a stop too, and by a session that finds them
uncommitted before it goes on; and, where a headless drive takes over from a session, one more
ledger commit, which marks the interactive tests skipped.

Each case runs over the run `task_planning_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the task plan's
rules, the graphs and the ledger's template, never taken from the output of the code under test, and
no case asserts a duration.

Deliberately not covered:
- A kill inside a call anywhere but at a commit of a round or a plan.
- A headless run taken up by a headless one.
- A change of the user's own found on the way, and a plan with a task to implement.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from round_fixtures import FAIL_BODY, PASS_BODY, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    CLOSED_LIST,
    OBSERVATIONS,
    PAIRS,
    PARITY_REVIEWER,
    PLAN_REVIEWER,
    PLAN_WRITER,
    PROMPT,
    REPORTS,
    REVIEW_NODE,
    REVISION_NOTE,
    STORY,
    TASK,
    UI_INDEX,
    UI_REVIEWER,
    UI_TEST,
    UI_WRITER,
    AgentAnswer,
    HeadlessCut,
    TaskPlanningRun,
    answers_in_a_terminal,
    fails,
    outcome_of,
    passes,
    review_file,
    writes_plan,
    writes_ui_tests,
)
from terminal_docs_run import (
    SessionCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
)

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_STOPPED: Final = (3, "stopped: stop\n", "")
_STOPPED_ANSWERED: Final = (3, "stopped: stop\nconsumed: 1\n", "")

# An agent and the number of the round it is started for.
_Step: TypeAlias = tuple[str, int]
_GATES: Final = (PARITY_REVIEWER, ARCHITECTURE_REVIEWER, PLAN_REVIEWER)
_SCREEN: Final[_Step] = (SCREEN_REVIEWER, 0)
# The sets of agents an uninterrupted run hands out, in order.
_SETS: Final[tuple[tuple[_Step, ...], ...]] = (
    (_SCREEN,),
    ((PLAN_WRITER, 0),),
    tuple((gate, 0) for gate in _GATES),
    ((PLAN_WRITER, 1),),
    tuple((gate, 1) for gate in _GATES),
    ((UI_WRITER, 0),),
    ((UI_REVIEWER, 0),),
)
# Its number is the first with no review file, so a review that was written keeps its file.
_UI_REVIEW_AGAIN: Final[_Step] = (UI_REVIEWER, 1)
_WRITER_SETS: Final = (1, 3)
_ROUND_SETS: Final = (2, 4)
_ANSWERS: Final[Mapping[_Step, AgentAnswer]] = {
    (PLAN_WRITER, 0): writes_plan(),
    (PARITY_REVIEWER, 0): passes(PARITY_REVIEWER),
    (ARCHITECTURE_REVIEWER, 0): passes(ARCHITECTURE_REVIEWER),
    (PLAN_REVIEWER, 0): fails(PLAN_REVIEWER),
    (PLAN_WRITER, 1): writes_plan(1),
    (PARITY_REVIEWER, 1): passes(PARITY_REVIEWER, 1),
    (ARCHITECTURE_REVIEWER, 1): passes(ARCHITECTURE_REVIEWER, 1),
    (PLAN_REVIEWER, 1): passes(PLAN_REVIEWER, 1),
    (UI_WRITER, 0): writes_ui_tests(),
    (UI_REVIEWER, 0): passes(UI_REVIEWER),
    (UI_REVIEWER, 1): passes(UI_REVIEWER, 1),
}

_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_SCREENED_SUBJECT: Final = "chore: Flow progress P0 for feat_x"
_ROUND_SUBJECT: Final = "chore: Plan round {n} for feat_x"
_PARTIAL_SUBJECT: Final = "chore: Plan round {n} partial for feat_x"
_PLAN_SUBJECT: Final = "chore: Add task plan for feat_x"
_REPORTS_SUBJECT: Final = "chore: Record run reports for feat_x"
_IMPLEMENTED_SUBJECT: Final = "chore: Flow progress A for feat_x"
_SUBJECTS: Final = (
    "fixture",
    _LEDGER_SUBJECT,
    _SCREENED_SUBJECT,
    _SCREENED_SUBJECT,
    "chore: Plan round 0 for feat_x",
    "chore: Plan round 1 for feat_x",
    "chore: Add UI-test plan for feat_x",
    _PLAN_SUBJECT,
    _REPORTS_SUBJECT,
    _IMPLEMENTED_SUBJECT,
)
_ROUND_0_AT: Final = 4
_REPORTS_AT: Final = 8
# How many of `_SUBJECTS` have landed when each of `_SETS` goes out.
_LANDED: Final = (2, 4, 4, 5, 5, 6, 6)

_FILES: Final = {
    PROMPT: "# Task\n",
    STORY: f"# Story\n\nDraft 1.\n{CLOSED_LIST}",
    TASK: "### Task 1\n\nDraft 1.\n",
    REVISION_NOTE.format(n=1): "- Revision 1\n",
    review_file(PARITY_REVIEWER, 0): PASS_BODY,
    review_file(ARCHITECTURE_REVIEWER, 0): PASS_BODY,
    review_file(PLAN_REVIEWER, 0): FAIL_BODY,
    review_file(PARITY_REVIEWER, 1): PASS_BODY,
    review_file(ARCHITECTURE_REVIEWER, 1): PASS_BODY,
    review_file(PLAN_REVIEWER, 1): PASS_BODY,
    UI_INDEX: "# UI tests\n\nDraft 0.\n",
    UI_TEST: "### Test 1\n\nDraft 0.\n",
    review_file(UI_REVIEWER, 0): PASS_BODY,
    REPORTS: (
        '{\n  "reports": {\n    "task-plan-writer": {\n      "corpus_staleness": [],\n'
        '      "returns": 2\n    }\n  }\n}\n'
    ),
}


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    return TaskPlanningRun(tmp_path, monkeypatch, parity=True, qa=True)


def _step(session: Session) -> _Step:
    """The round is read from the prompt, so an agent started for another one is another step."""
    if session.agent == PLAN_WRITER:
        found = re.search(r"^Revision note: .*_revision_(\d+)\.md$", session.prompt, re.M)
        return session.agent, 0 if found is None else int(found[1])
    if session.agent in (*_GATES, UI_REVIEWER):
        found = re.search(r"^iteration: (\d+)$", session.prompt, re.M)
        assert found is not None, session.prompt
        return session.agent, int(found[1])
    return session.agent, 0


def _script(steps: Sequence[_Step]) -> dict[str, list[AgentAnswer]]:
    script: dict[str, list[AgentAnswer]] = {}
    for step in steps:
        if step != _SCREEN:
            script.setdefault(step[0], []).append(_ANSWERS[step])
    return script


def _flat(sets: Sequence[Sequence[_Step]]) -> list[_Step]:
    return [step for each in sets for step in each]


def _subjects(run: TaskPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%s").splitlines()


def _shas(run: TaskPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: TaskPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


def _assert_started(sessions: Sequence[Session], sets: Sequence[Sequence[_Step]]) -> None:
    """A headless drive starts the agents of one set in any order."""
    left = [_step(each) for each in sessions]
    found = []
    for each in sets:
        found.append(sorted(left[: len(each)]))
        left = left[len(each) :]
    assert (found, left) == ([sorted(each) for each in sets], [])


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(run: TaskPlanningRun, left: Sequence[_Step], replies: Sequence[str]) -> None:
    answers = answers_in_a_terminal(_script(left))
    action = drive_session(run, "task", answers, replies=replies, until=REVIEW_NODE)
    assert [each.agent for each in action.agents] == [PARITY_REVIEWER], action


def _headless(run: TaskPlanningRun, left: Sequence[_Step], replies: Sequence[str]) -> None:
    run.script(_script(left))
    for n, reply in enumerate(replies, start=1):
        run.answer(n, reply)
    assert run.drive() == (_STOPPED_ANSWERED if replies else _STOPPED)


_GoOn: TypeAlias = Callable[[TaskPlanningRun, Sequence[_Step], Sequence[str]], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


def _assert_ended_whole(
    run: TaskPlanningRun,
    subjects: Sequence[str],
    *,
    was_headless: bool,
    uncommitted: Sequence[str] = (),
    more_files: Mapping[str, str] | None = None,
) -> None:
    outcome = outcome_of(run)
    found = [each.subject for each in outcome.commits]
    assert found == list(subjects)
    rounds = (_ROUND_SUBJECT.format(n=n) for n in (0, 1))
    for once in (*rounds, _PLAN_SUBJECT, _IMPLEMENTED_SUBJECT):
        assert found.count(once) == 1
    assert outcome.files == {**_FILES, **(more_files or {})}
    marks = {mark: re.findall(rf"^- \[{mark}\] (\S+)\.\s", outcome.ledger, re.M) for mark in "x-"}
    ticked = ["P0", "P1", "P2", "P3", "A"]
    assert marks == {"x": ticked, "-": ["E", "Dd"] if was_headless else ["Dd"]}
    assert outcome.uncommitted == tuple(uncommitted)


def _goes_on(
    run: TaskPlanningRun,
    go_on: _GoOn,
    left: Sequence[Sequence[_Step]],
    *,
    made: Sequence[str],
    rest: Sequence[str],
    was_headless: bool = False,
    replies: Sequence[str] = (),
) -> None:
    """Goes on to the tick of `A`. `left` is the sets still to go out, `made` the subjects there
    are, and `rest` those to come."""
    assert _subjects(run) == list(made)
    before, started = _shas(run), len(run.started)

    go_on(run, _flat(left), replies)

    _assert_started(run.started[started:], left)
    assert _shas(run)[: len(before)] == before
    takes_over = go_on is _headless
    _assert_ended_whole(
        run,
        [*made, *([_LEDGER_SUBJECT] if takes_over else []), *rest],
        was_headless=was_headless or takes_over,
        # A killed drive never commits its observations, and a session leaves them alone.
        uncommitted=[f"?? {OBSERVATIONS}"] if was_headless and not takes_over else [],
        more_files=_ANSWERS[_UI_REVIEW_AGAIN].writes if _UI_REVIEW_AGAIN in _flat(left) else {},
    )


def _rest_after_a_cut(landed: int, answered: int, go_on: _GoOn) -> tuple[str, ...]:
    """The subjects to come once `answered` of `_SETS` had answered. Before it goes on, a session
    commits the run reports the cut left uncommitted; only the writer's revision still adds to
    them. A headless drive that adds nothing to them commits them at its end, after `A`."""
    if go_on is _headless and answered > _WRITER_SETS[1]:
        return (*_SUBJECTS[landed:_REPORTS_AT], _IMPLEMENTED_SUBJECT, _REPORTS_SUBJECT)
    if go_on is _headless or answered <= _WRITER_SETS[0]:
        return _SUBJECTS[landed:]
    again = (_REPORTS_SUBJECT,) if answered <= _WRITER_SETS[1] else ()
    return (_REPORTS_SUBJECT, *_SUBJECTS[landed:_REPORTS_AT], *again, _IMPLEMENTED_SUBJECT)


def test_an_uninterrupted_session_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    _typed_again(run, _flat(_SETS), ())
    _assert_started(run.started, _SETS)
    _assert_ended_whole(run, _SUBJECTS, was_headless=False)


# --- a cut at an agent ----------------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """Agent `member` of set `of`, both counted from 0."""

    of: int
    member: int
    wrote: bool

    @property
    def step(self) -> _Step:
        return _SETS[self.of][self.member]

    @property
    def name(self) -> str:
        agent, n = self.step
        return f"{agent.partition(':')[2]}-{n}-{'wrote' if self.wrote else 'out'}"

    @property
    def landed(self) -> int:
        return _LANDED[self.of]

    @property
    def left(self) -> tuple[tuple[_Step, ...], ...]:
        if self.step == (UI_REVIEWER, 0) and self.wrote:
            return ((_UI_REVIEW_AGAIN,),)
        return _SETS[self.of :]

    def session_cut(self) -> SessionCut:
        return SessionCut(len(_flat(_SETS[: self.of])) + self.member + 1, self.wrote)

    def kills(self, run: TaskPlanningRun) -> None:
        """A headless drive, from the start of the run up to here."""
        agents = _SETS[self.of]
        run.script(_script([*_flat(_SETS[: self.of]), *agents[: self.member]]))
        leaving = _ANSWERS[self.step].writes if self.wrote else {}
        held = [agent for agent, _ in agents[self.member + 1 :]]
        run.drive_until_killed(HeadlessCut(self.step[0], leaving, held))

    def assert_files(self, run: TaskPlanningRun) -> None:
        """Of the set, the agents before this one wrote their files and those after it did not."""
        for n, step in enumerate(_SETS[self.of]):
            if step == _SCREEN:
                continue
            wrote = n < self.member or (n == self.member and self.wrote)
            for relative, text in _ANSWERS[step].writes.items():
                assert (run.exists(relative) and run.read(relative) == text) == wrote, relative


_AGENTS: Final = tuple(
    _At(of, member, wrote)
    for of, agents in enumerate(_SETS)
    for member in range(len(agents))
    for wrote in (False, True)
)


def _assert_round_holds_its_reviews(run: TaskPlanningRun, n: int) -> None:
    subject = _ROUND_SUBJECT.format(n=n)
    (files,) = [each.files for each in outcome_of(run).commits if each.subject == subject]
    assert {review_file(gate, n) for gate in _GATES} <= set(files)


@_both_ways
@pytest.mark.parametrize("at", _AGENTS, ids=lambda at: at.name)
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    answers = answers_in_a_terminal(_script(_flat(_SETS)))
    action = drive_session(run, "task", answers, cut=at.session_cut())
    answered = at.member + at.wrote
    assert [each.return_file.exists() for each in action.agents] == [
        n < answered for n in range(len(_SETS[at.of]))
    ]
    _assert_started(run.started, _SETS[: at.of + 1])
    at.assert_files(run)

    rest = _rest_after_a_cut(at.landed, at.of, go_on)
    _goes_on(run, go_on, at.left, made=_SUBJECTS[: at.landed], rest=rest)
    for n in (0, 1):
        _assert_round_holds_its_reviews(run, n)


@pytest.mark.parametrize(
    "at",
    [each for each in _AGENTS if not (each.step == _SCREEN and each.wrote)],
    ids=lambda at: at.name,
)
def test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At
) -> None:
    run = _run(tmp_path, monkeypatch)
    at.kills(run)
    _assert_started(run.started, _SETS[: at.of + 1])
    at.assert_files(run)

    _goes_on(
        run,
        _typed_again,
        at.left,
        made=_SUBJECTS[: at.landed],
        rest=_rest_after_a_cut(at.landed, at.of, _typed_again),
        was_headless=True,
    )
    for n in (0, 1):
        _assert_round_holds_its_reviews(run, n)


# --- a kill inside a call -------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """`before` is how many of `_SUBJECTS` landed before the commit, and `sets` how many of `_SETS`
    had answered."""

    kind: str
    round_number: int | None
    before: int
    sets: int


_KILLS: Final = {
    "failed-round": _Kill("plan-round", 0, 4, 3),
    "passed-round": _Kill("plan-round", 1, 5, 5),
    "ui-test-plan": _Kill("ui-test-plan", None, 6, 7),
    "task-plan": _Kill("task-plan", None, 7, 7),
}
_at_every_commit: Final = pytest.mark.parametrize("kill", _KILLS.values(), ids=_KILLS.keys())
_around_it: Final = pytest.mark.parametrize("landed", [False, True], ids=["before", "after"])


@_both_ways
@_around_it
@_at_every_commit
def test_a_call_killed_at_a_commit_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, landed: bool, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.kill_at_commit(kill.kind, kill.round_number, landed=landed)
    drive_session_until_killed(run, "task", answers_in_a_terminal(_script(_flat(_SETS))))
    _assert_started(run.started, _SETS[: kill.sets])

    made = kill.before + landed
    rest = _rest_after_a_cut(made, kill.sets, go_on)
    _goes_on(run, go_on, _SETS[kill.sets :], made=_SUBJECTS[:made], rest=rest)


@_around_it
@_at_every_commit
def test_a_headless_drive_killed_at_a_commit_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, landed: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.script(_script(_flat(_SETS)))
    run.kill_at_commit(kill.kind, kill.round_number, landed=landed)
    run.drive_until_killed()
    _assert_started(run.started, _SETS[: kill.sets])

    made = kill.before + landed
    _goes_on(
        run,
        _typed_again,
        _SETS[kill.sets :],
        made=_SUBJECTS[:made],
        rest=_rest_after_a_cut(made, kill.sets, _typed_again),
        was_headless=True,
    )


# --- the stops ------------------------------------------------------------------------------------

_in_either_round: Final = pytest.mark.parametrize("n", [0, 1], ids=["failed-round", "passed-round"])


def _rest_after_a_stop(landed: int, n: int) -> tuple[str, ...]:
    """The stop committed the run reports. Only round 0's revision still adds to them."""
    if n == 0:
        return _SUBJECTS[landed:]
    return (*_SUBJECTS[landed:_REPORTS_AT], _IMPLEMENTED_SUBJECT)


def _stopped_by(run: TaskPlanningRun, name: str, reason: str, *, while_out: int) -> None:
    """Stops the run by a file placed while the first agent of set `while_out` is out, then removes
    the file."""
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    signal.parent.mkdir(exist_ok=True)
    action = drive_session(
        run,
        "task",
        answers_in_a_terminal(_script(_flat(_SETS))),
        while_out={len(_flat(_SETS[:while_out])) + 1: signal.touch},
    )
    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    _assert_started(run.started, _SETS[: while_out + 1])
    signal.unlink()


@_both_ways
@_in_either_round
@pytest.mark.parametrize(
    ("name", "reason", "commits_the_round"),
    [("STOP", "stop", False), ("PAUSE", "pause", True), ("AUTONOMOUS_STOP", "kill-switch", False)],
)
def test_a_signal_placed_while_a_round_is_out_keeps_its_answers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    commits_the_round: bool,
    n: int,
    go_on: _GoOn,
) -> None:
    run = _run(tmp_path, monkeypatch)
    _stopped_by(run, name, reason, while_out=_ROUND_SETS[n])

    landed = _ROUND_0_AT + n + commits_the_round
    _goes_on(
        run,
        go_on,
        _SETS[_ROUND_SETS[n] + 1 :],
        made=[*_SUBJECTS[:landed], _REPORTS_SUBJECT],
        rest=_rest_after_a_stop(landed, n),
    )
    _assert_round_holds_its_reviews(run, n)


@_both_ways
@_in_either_round
def test_a_pause_placed_while_the_writer_is_out_commits_its_draft_as_partial(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, n: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", while_out=_WRITER_SETS[n])

    landed = _ROUND_0_AT + n
    _goes_on(
        run,
        go_on,
        _SETS[_ROUND_SETS[n] :],
        made=[*_SUBJECTS[:landed], _PARTIAL_SUBJECT.format(n=n), _REPORTS_SUBJECT],
        rest=_rest_after_a_stop(landed, n),
    )
    _assert_round_holds_its_reviews(run, n)


@_both_ways
@_in_either_round
def test_three_overloaded_returns_stop_the_run_and_that_reviewer_goes_out_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, n: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    answers = answers_in_a_terminal(_script(_flat(_SETS)))
    answers[ARCHITECTURE_REVIEWER][n:] = [overload()] * 3

    action = drive_session(run, "task", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    alone = ((ARCHITECTURE_REVIEWER, n),)
    _assert_started(run.started, [*_SETS[: _ROUND_SETS[n] + 1], alone, alone])

    landed = _ROUND_0_AT + n
    partial = _PARTIAL_SUBJECT.format(n=n)
    _goes_on(
        run,
        go_on,
        [alone, *_SETS[_ROUND_SETS[n] + 1 :]],
        made=[*_SUBJECTS[:landed], partial, _REPORTS_SUBJECT],
        rest=_rest_after_a_stop(landed, n),
    )
    holds = {
        each.subject: {gate for gate in _GATES if review_file(gate, n) in each.files}
        for each in outcome_of(run).commits
    }
    assert holds[partial] == {PARITY_REVIEWER, PLAN_REVIEWER}
    assert holds[_ROUND_SUBJECT.format(n=n)] == {ARCHITECTURE_REVIEWER}


# --- a question -----------------------------------------------------------------------------------


@_both_ways
def test_a_question_left_unanswered_is_asked_again_and_then_gone_on_from(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    question, answer = (run.copy / PAIRS / f"{name}_1.md" for name in ("question", "answer"))
    asks = AgentAnswer({"outcome": "questions", "questions": ["Which cache?"]})
    action = drive_session(run, "task", answers_in_a_terminal({PLAN_WRITER: [asks]}))
    assert (action.kind, action.questions) == ("ask", ((question, answer),))
    assert "## Q1 — Which cache?\n" in question.read_text(encoding="utf-8")
    _assert_started(run.started, _SETS[:2])

    files = _files(run)
    again = drive_session(run, "task", {})
    assert (again.kind, again.questions) == ("ask", ((question, answer),))
    _assert_started(run.started, _SETS[:2])
    # `run` clears the terminal record, an aid no answer depends on.
    files.pop("state/.flow_walker_state/terminal_runs/feat_x.json", None)
    assert _files(run) == files

    # The answer is screened before the writer gets it, which adds a line to the ledger.
    _goes_on(
        run,
        go_on,
        _SETS,
        made=_SUBJECTS[:_ROUND_0_AT],
        rest=[_SCREENED_SUBJECT, *_SUBJECTS[_ROUND_0_AT:]],
        replies=["The shared cache.\n"],
    )
    (prompt,) = [each.prompt for each in run.started[2:] if _step(each) == (PLAN_WRITER, 0)]
    assert "\nThe shared cache.\n" in prompt


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "killed-later"])
@pytest.mark.parametrize("out", [1, 2], ids=["writer", "round"])
def test_a_return_handed_back_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: int, finished: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    # Every agent of the set answered, so nothing but the other route refuses the call.
    last = _At(out, len(_SETS[out]) - 1, wrote=True)
    answers = answers_in_a_terminal(_script(_flat(_SETS)))
    action = drive_session(run, "task", answers, cut=last.session_cut())
    if finished:
        _headless(run, _flat(_SETS[out:]), ())
    else:
        run.script(_script(_flat(_SETS[out:3])))
        run.drive_until_killed(HeadlessCut(PLAN_WRITER, {STORY: "# Story\n\nHalf a"}))
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files
    made = [*_SUBJECTS[:_ROUND_0_AT], _LEDGER_SUBJECT]
    if finished:
        subjects = [*made, *_SUBJECTS[_ROUND_0_AT:]]
        _assert_ended_whole(run, subjects, was_headless=True)
        return
    assert run.read(STORY) == "# Story\n\nHalf a"
    made.append(_SUBJECTS[_ROUND_0_AT])
    rest = _rest_after_a_cut(_ROUND_0_AT + 1, 3, _typed_again)
    _goes_on(run, _typed_again, _SETS[3:], made=made, rest=rest, was_headless=True)
