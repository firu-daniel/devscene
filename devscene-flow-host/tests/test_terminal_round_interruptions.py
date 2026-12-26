"""The rule this file exists to enforce: a user-review round cut at any step up to its committed fix
plan goes on when it is started again, whichever way it ran before and runs next, and ends as an
uninterrupted one does: the same fix plan and review files, ledger marks and commits, each round and
the plan committed once, and every commit made before the cut still there.

The round has a lesson, a review round that fails and a revision that passes. It is cut at these
points, each taken up by the command typed again and by a headless drive when a session was cut, and
by a session when a headless drive was:
- an agent handed out, and an agent that wrote its files and whose return was never handed back:
  every agent of the round. It goes out again. A headless screen has only the first point, since its
  reviewer writes no file;
- a process killed inside a call, before and right after each commit landed. With the plan landed, a
  headless drive goes on to the first finding.
With the parity phase on, a round one gate of which had answered closes once, and both gates go out
again.

The stops, each with its `go_on:` line, then continued both ways:
- STOP, PAUSE and the kill switch placed while a gate is out: its return is kept and its round is
  committed before the run stops. A PAUSE placed during the round that passes stops nothing, since
  no agent goes out after it;
- PAUSE placed while the writer is out: its draft is committed;
- three overloaded returns, of a gate and of the writer, whose half-written work reaches no commit;
- a question left unanswered, asked again with nothing changed. Its answer goes into the plan once,
  wherever the session is cut after it.
A session also takes over from a headless drive that parked, the question open or answered. A return
handed back after a headless drive went on is refused, and that drive's files stay.

The commits that differ from the uninterrupted round's are literals here: the partial commit of a
gate that answered beside an overloaded one; a second lessons commit where the writer added a lesson
before it asked; the line of a screened answer; and the ledger's own subject over the screen's mark,
where a kill left that mark on disk.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graphs, the ledger's template
and `unit-commit-lib.sh` → `ucl_artifact`, and no case asserts a duration.

Deliberately not covered:
- A kill inside a call anywhere but at a commit.
- A headless drive taken up by a headless one: `tests/test_user_review_fix_plan_interruptions.py`.
- A change of the user's own found on the way, and the observations' entries.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from fix_plan_drive_run import PAIRS, REVIEW, Cut
from round_fixtures import FAIL_BODY, PASS_BODY, git
from round_planning_run import (
    ANSWERS,
    FINDING,
    INDEX,
    LESSONS,
    ROUND_WRITER,
    RoundPlanningRun,
    gate,
    gate_file,
    outcome_of,
    revision_note,
    writes_round_plan,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IMPLEMENTER,
    OBSERVATIONS,
    PARITY_REVIEWER,
    AgentAnswer,
    answers_in_a_terminal,
    asks,
    blocks,
    marked,
)
from terminal_docs_run import (
    SessionCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
)

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_STOPPED: Final = (3, "stopped: stop\n", "")
_STOPPED_ANSWERED: Final = (3, "stopped: stop\nconsumed: 1\n", "")
_PARKED: Final = (3, "stopped: park\n", "")

# An agent and the number of the review round it is started for.
_Step: TypeAlias = tuple[str, int]
_SCREEN: Final[_Step] = (SCREEN_REVIEWER, 0)
# The agents of an uninterrupted round, in order. Each goes out alone.
_STEPS: Final[tuple[_Step, ...]] = (
    _SCREEN,
    (ROUND_WRITER, 0),
    (ARCHITECTURE_REVIEWER, 0),
    (ROUND_WRITER, 1),
    (ARCHITECTURE_REVIEWER, 1),
)
_LESSON: Final = "- **Centre every button** _(taught by: feat_x)_\n"
_ANSWERS: Final[Mapping[_Step, AgentAnswer]] = {
    (ROUND_WRITER, 0): writes_round_plan(lessons=_LESSON),
    (ARCHITECTURE_REVIEWER, 0): gate(ARCHITECTURE_REVIEWER, passed=False),
    (PARITY_REVIEWER, 0): gate(PARITY_REVIEWER),
    (ROUND_WRITER, 1): writes_round_plan(1),
    (ARCHITECTURE_REVIEWER, 1): gate(ARCHITECTURE_REVIEWER, 1),
    (PARITY_REVIEWER, 1): gate(PARITY_REVIEWER, 1),
}

_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_SCREENED_SUBJECT: Final = "chore: Flow progress R0 for feat_x"
_LESSONS_SUBJECT: Final = "chore: Record lessons for feat_x"
_DRAFT_SUBJECT: Final = "chore: Fix plan 1 round {k} partial for feat_x"
_ROUND_SUBJECT: Final = "chore: Fix plan 1 round {k} for feat_x"
_PLAN_SUBJECT: Final = "chore: Add user-review fix plan for feat_x"
_SUBJECTS: Final = (
    "fixture",
    _LEDGER_SUBJECT,
    _SCREENED_SUBJECT,
    _SCREENED_SUBJECT,
    _LESSONS_SUBJECT,
    "chore: Fix plan 1 round 0 partial for feat_x",
    "chore: Fix plan 1 round 0 for feat_x",
    "chore: Fix plan 1 round 1 partial for feat_x",
    "chore: Fix plan 1 round 1 for feat_x",
    _PLAN_SUBJECT,
)
# How many of `_SUBJECTS` have landed when each of `_STEPS` goes out.
_LANDED: Final = (2, 4, 6, 7, 8)

_FILES: Final = {
    REVIEW: "1. The button is off centre\n",
    INDEX: (
        "# User-review fix plan\n\nDraft 1.\n\n### 1. Fix 1\n\n"
        "## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [ ] **Finding 1** — Fix 1 _(layer: general)_\n"
    ),
    FINDING: "### 1. Fix 1\n\nDraft 1.\n",
    LESSONS: _LESSON,
    revision_note(1): "- Revision 1\n",
    gate_file(ARCHITECTURE_REVIEWER): FAIL_BODY,
    gate_file(ARCHITECTURE_REVIEWER, 1): PASS_BODY,
}
# What the parity phase adds.
_PARITY_FILES: Final = {gate_file(PARITY_REVIEWER, k): PASS_BODY for k in (0, 1)}


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, parity: bool = False
) -> RoundPlanningRun:
    return RoundPlanningRun(tmp_path, monkeypatch, parity=parity, layers=True)


def _step(session: Session) -> _Step:
    """The round is read from the prompt, so an agent started for another one is another step."""
    if session.agent == ROUND_WRITER:
        found = re.search(r"^Revision note: .*_revision_(\d+)\.md$", session.prompt, re.M)
        return session.agent, 0 if found is None else int(found[1])
    if session.agent in (ARCHITECTURE_REVIEWER, PARITY_REVIEWER):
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


def _started(run: RoundPlanningRun, since: int = 0) -> list[_Step]:
    return [_step(each) for each in run.started[since:]]


def _in_sets(steps: Sequence[_Step]) -> list[list[_Step]]:
    """A headless drive starts the gates of one round in any order."""
    grouped = groupby(steps, key=lambda step: step[0] in (ARCHITECTURE_REVIEWER, PARITY_REVIEWER))
    return [sorted(group) if gates else list(group) for gates, group in grouped]


def _log(run: RoundPlanningRun, form: str) -> list[str]:
    return git(run.copy, "log", "--reverse", f"--format={form}").splitlines()


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(run: RoundPlanningRun, left: Sequence[_Step], replies: Sequence[str]) -> None:
    answers = answers_in_a_terminal(_script(left))
    action = drive_session(run, "user_review", answers, replies=replies)
    assert (action.kind, action.next_entry) == ("done", "R3"), action


def _headless(run: RoundPlanningRun, left: Sequence[_Step], replies: Sequence[str]) -> None:
    run.script(_script(left))
    for n, reply in enumerate(replies, start=1):
        run.answer(n, reply)
    # A pair the plan has not taken yet; one it took is archived.
    unused = run.exists(f"{PAIRS}/question_1.md")
    assert run.drive_headless() == (_STOPPED_ANSWERED if unused else _STOPPED)


_GoOn: TypeAlias = Callable[[RoundPlanningRun, Sequence[_Step], Sequence[str]], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


def _assert_ended_whole(
    run: RoundPlanningRun,
    subjects: Sequence[str],
    *,
    uncommitted: Sequence[str] = (),
    more_files: Mapping[str, str] | None = None,
) -> None:
    outcome = outcome_of(run)
    found = [each.subject for each in outcome.commits]
    assert found == list(subjects)
    for once in (*(_ROUND_SUBJECT.format(k=k) for k in (0, 1)), _PLAN_SUBJECT):
        assert found.count(once) == 1
    assert outcome.files == {**_FILES, **(more_files or {})}
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2")
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")
    assert outcome.uncommitted == tuple(uncommitted)


def _goes_on(
    run: RoundPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    made: Sequence[str],
    rest: Sequence[str],
    was_headless: bool = False,
    replies: Sequence[str] = (),
    more_files: Mapping[str, str] | None = None,
) -> None:
    """Goes on to the committed plan. `left` is the agents still to go out, `made` the subjects
    there are, and `rest` those to come."""
    assert [each.subject for each in outcome_of(run).commits] == list(made)
    before, started = _log(run, "%H"), len(run.started)

    go_on(run, left, replies)

    assert _in_sets(_started(run, started)) == _in_sets(left)
    assert _log(run, "%H")[: len(before)] == before
    _assert_ended_whole(
        run,
        [*made, *rest],
        # A killed drive never commits its observations, and a session leaves them alone.
        uncommitted=[f"?? {OBSERVATIONS}"] if was_headless and go_on is _typed_again else [],
        more_files=more_files,
    )


def test_an_uninterrupted_session_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _run(tmp_path, monkeypatch)
    _typed_again(run, _STEPS, ())
    assert _started(run) == list(_STEPS)
    _assert_ended_whole(run, _SUBJECTS)


# --- a cut at an agent ----------------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """Agent `of` of `_STEPS`, counted from 0."""

    of: int
    wrote: bool

    @property
    def step(self) -> _Step:
        return _STEPS[self.of]

    @property
    def name(self) -> str:
        agent, k = self.step
        return f"{agent.partition(':')[2]}-{k}-{'wrote' if self.wrote else 'out'}"

    def kills(self, run: RoundPlanningRun) -> None:
        """A headless drive, from the start of the round up to here."""
        run.script(_script(_STEPS))
        agent, k = self.step
        leaving = _ANSWERS[self.step].writes if self.wrote else {}
        run.drive_until_killed(Cut(agent.partition(":")[2], k + 1, leaving))

    def assert_files(self, run: RoundPlanningRun) -> None:
        if self.step == _SCREEN:
            return
        for relative, text in _ANSWERS[self.step].writes.items():
            assert (run.exists(relative) and run.read(relative) == text) == self.wrote, relative


_AGENTS: Final = tuple(_At(of, wrote) for of in range(len(_STEPS)) for wrote in (False, True))


@_both_ways
@pytest.mark.parametrize("at", _AGENTS, ids=lambda at: at.name)
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    answers = answers_in_a_terminal(_script(_STEPS))
    action = drive_session(run, "user_review", answers, cut=SessionCut(at.of + 1, at.wrote))
    assert [each.return_file.exists() for each in action.agents] == [at.wrote]
    assert _started(run) == list(_STEPS[: at.of + 1])
    at.assert_files(run)

    landed = _LANDED[at.of]
    _goes_on(run, go_on, _STEPS[at.of :], made=_SUBJECTS[:landed], rest=_SUBJECTS[landed:])


@pytest.mark.parametrize(
    "at",
    # A headless screen's reviewer writes no file.
    [each for each in _AGENTS if not (each.step == _SCREEN and each.wrote)],
    ids=lambda at: at.name,
)
def test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At
) -> None:
    run = _run(tmp_path, monkeypatch)
    at.kills(run)
    assert _started(run) == list(_STEPS[: at.of + 1])
    at.assert_files(run)

    landed = _LANDED[at.of]
    _goes_on(
        run,
        _typed_again,
        _STEPS[at.of :],
        made=_SUBJECTS[:landed],
        rest=_SUBJECTS[landed:],
        was_headless=True,
    )


# --- a kill inside a call -------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """The `nth` commit of `kind`. `before` is how many of `_SUBJECTS` landed before it, and
    `answered` how many of `_STEPS` had returned."""

    kind: str
    nth: int
    before: int
    answered: int


_KILLS: Final = {
    "ledger": _Kill("ledger", 1, 1, 0),
    "screened-line": _Kill("ledger-flip", 1, 2, 1),
    "screened-mark": _Kill("ledger-flip", 2, 3, 1),
    "lessons": _Kill("lessons", 1, 4, 2),
    "draft": _Kill("fix-plan-round-partial", 1, 5, 2),
    "failed-round": _Kill("fix-plan-round", 1, 6, 3),
    "revision": _Kill("fix-plan-round-partial", 2, 7, 4),
    "passed-round": _Kill("fix-plan-round", 2, 8, 5),
    "fix-plan": _Kill("fix-plan", 1, 9, 5),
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
    run.kill_at_commit(kill.kind, kill.nth, landed=landed)
    drive_session_until_killed(run, "user_review", answers_in_a_terminal(_script(_STEPS)))
    assert _started(run) == list(_STEPS[: kill.answered])

    made = kill.before + landed
    if go_on is _headless and made == len(_SUBJECTS):
        _assert_a_headless_drive_goes_to_the_first_finding(run)
        return
    rest = _rest_after_a_kill(kill, landed)
    _goes_on(run, go_on, _STEPS[kill.answered :], made=_SUBJECTS[:made], rest=rest)


def _rest_after_a_kill(kill: _Kill, landed: bool) -> tuple[str, ...]:
    """A kill before the commit of the screen's mark leaves the mark on disk. The start then runs
    again from its first step, whose ledger commit takes it."""
    if kill == _KILLS["screened-mark"] and not landed:
        return (_LEDGER_SUBJECT, *_SUBJECTS[kill.before + 1 :])
    return _SUBJECTS[kill.before + landed :]


def _assert_a_headless_drive_goes_to_the_first_finding(run: RoundPlanningRun) -> None:
    before = _log(run, "%H")
    run.script({IMPLEMENTER: [blocks("no access")]})
    started = len(run.started)
    assert run.drive_headless() == _PARKED
    (only,) = run.started[started:]
    assert only.agent == IMPLEMENTER
    assert only.prompt.splitlines()[0] == f"Implement 1. Fix 1 from {FINDING}."
    assert _log(run, "%H")[: len(before)] == before
    _assert_ended_whole(run, _SUBJECTS)


@_around_it
@_at_every_commit
def test_a_headless_drive_killed_at_a_commit_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, landed: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.script(_script(_STEPS))
    run.kill_at_commit(kill.kind, kill.nth, landed=landed)
    run.drive_until_killed()
    assert _started(run) == list(_STEPS[: kill.answered])

    made = kill.before + landed
    _goes_on(
        run,
        _typed_again,
        _STEPS[kill.answered :],
        made=_SUBJECTS[:made],
        rest=_rest_after_a_kill(kill, landed),
        was_headless=True,
    )


# --- a round of two gates -------------------------------------------------------------------------


@pytest.mark.parametrize("k", [0, 1], ids=["failed-round", "passed-round"])
def test_a_round_one_gate_of_which_had_answered_closes_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, k: int
) -> None:
    run = _run(tmp_path, monkeypatch, parity=True)
    writers: tuple[_Step, ...] = ((ROUND_WRITER, 0), (ROUND_WRITER, 1))
    rounds = [[(PARITY_REVIEWER, n), (ARCHITECTURE_REVIEWER, n)] for n in (0, 1)]
    whole = [_SCREEN, writers[0], *rounds[0], writers[1], *rounds[1]]
    # The first gate of the round returns, then the session ends.
    first_gate = whole.index(rounds[k][0]) + 1
    action = drive_session(
        run,
        "user_review",
        answers_in_a_terminal(_script(whole)),
        cut=SessionCut(first_gate, wrote=True),
    )
    assert [each.agent for each in action.agents] == [PARITY_REVIEWER, ARCHITECTURE_REVIEWER]
    assert [each.return_file.exists() for each in action.agents] == [True, False]
    assert _started(run) == whole[: first_gate + 1]

    landed = _LANDED[_STEPS.index((ARCHITECTURE_REVIEWER, k))]
    _goes_on(
        run,
        _typed_again,
        # Both gates go out again, the one that had answered too.
        whole[first_gate - 1 :],
        made=_SUBJECTS[:landed],
        rest=_SUBJECTS[landed:],
        more_files=_PARITY_FILES,
    )
    for n in (0, 1):
        assert _gates_in(run, _ROUND_SUBJECT.format(k=n)) == {
            gate_file(PARITY_REVIEWER, n),
            gate_file(ARCHITECTURE_REVIEWER, n),
        }


def _gates_in(run: RoundPlanningRun, subject: str) -> set[str]:
    """The review files in the one commit of that subject."""
    (files,) = [each.files for each in outcome_of(run).commits if each.subject == subject]
    return {path for path in files if "_user_review_reviews/" in path}


# --- the stops ------------------------------------------------------------------------------------

_in_either_round: Final = pytest.mark.parametrize("k", [0, 1], ids=["failed-round", "passed-round"])


def _stopped_by(run: RoundPlanningRun, name: str, reason: str, *, while_out: _Step) -> None:
    """Stops the round by a file placed while `while_out` is out, then removes the file."""
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    number = _STEPS.index(while_out) + 1
    action = drive_session(
        run,
        "user_review",
        answers_in_a_terminal(_script(_STEPS)),
        while_out={number: signal.touch},
    )
    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    assert _started(run) == list(_STEPS[:number])
    signal.unlink()


@_both_ways
@pytest.mark.parametrize(
    ("name", "reason", "k"),
    [
        pytest.param("STOP", "stop", 0, id="stop-failed-round"),
        pytest.param("STOP", "stop", 1, id="stop-passed-round"),
        pytest.param("PAUSE", "pause", 0, id="pause-failed-round"),
        pytest.param("AUTONOMOUS_STOP", "kill-switch", 0, id="kill-switch-failed-round"),
        pytest.param("AUTONOMOUS_STOP", "kill-switch", 1, id="kill-switch-passed-round"),
    ],
)
def test_a_signal_placed_while_the_gate_is_out_keeps_its_return(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, reason: str, k: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    out = _STEPS.index((ARCHITECTURE_REVIEWER, k))
    _stopped_by(run, name, reason, while_out=_STEPS[out])

    # The round is committed before the run stops.
    landed = _LANDED[out] + 1
    _goes_on(run, go_on, _STEPS[out + 1 :], made=_SUBJECTS[:landed], rest=_SUBJECTS[landed:])


def test_a_pause_placed_while_the_last_gate_is_out_stops_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A pause falls before an agent goes out, and none does after the round that passes."""
    run = _run(tmp_path, monkeypatch)
    pause = run.copy / "state/PAUSE"
    answers = answers_in_a_terminal(_script(_STEPS))

    action = drive_session(run, "user_review", answers, while_out={len(_STEPS): pause.touch})

    assert (action.kind, action.next_entry) == ("done", "R3")
    assert pause.exists()
    assert _started(run) == list(_STEPS)
    _assert_ended_whole(run, _SUBJECTS)


@_both_ways
def test_a_pause_placed_while_two_gates_are_out_keeps_both_returns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch, parity=True)
    pause = run.copy / "state/PAUSE"
    first = [_SCREEN, (ROUND_WRITER, 0), (PARITY_REVIEWER, 0), (ARCHITECTURE_REVIEWER, 0)]
    # The first gate has returned and the second one is still out.
    action = drive_session(
        run, "user_review", answers_in_a_terminal(_script(first)), while_out={3: pause.touch}
    )
    assert (action.kind, action.reason) == ("stopped", "pause")
    assert action.go_on == f"Delete {pause}, then type {_TYPED} to go on."
    assert _started(run) == first
    pause.unlink()

    _goes_on(
        run,
        go_on,
        [(ROUND_WRITER, 1), (PARITY_REVIEWER, 1), (ARCHITECTURE_REVIEWER, 1)],
        made=_SUBJECTS[:7],
        rest=_SUBJECTS[7:],
        more_files=_PARITY_FILES,
    )
    assert _gates_in(run, _ROUND_SUBJECT.format(k=0)) == {
        gate_file(PARITY_REVIEWER),
        gate_file(ARCHITECTURE_REVIEWER),
    }


@_both_ways
@_in_either_round
def test_three_overloaded_returns_stop_the_round_and_the_gate_goes_out_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, k: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    out = _STEPS.index((ARCHITECTURE_REVIEWER, k))
    answers = answers_in_a_terminal(_script(_STEPS))
    answers[ARCHITECTURE_REVIEWER][k:] = [overload()] * 3

    action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    assert _started(run) == [*_STEPS[: out + 1], _STEPS[out], _STEPS[out]]
    landed = _LANDED[out]
    _goes_on(run, go_on, _STEPS[out:], made=_SUBJECTS[:landed], rest=_SUBJECTS[landed:])


@_both_ways
def test_a_gate_that_answered_beside_an_overloaded_one_is_kept_in_a_partial_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch, parity=True)
    alone = (ARCHITECTURE_REVIEWER, 0)
    first = [_SCREEN, (ROUND_WRITER, 0), (PARITY_REVIEWER, 0)]
    answers = answers_in_a_terminal(_script(first))
    answers[ARCHITECTURE_REVIEWER] = [overload()] * 3

    action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert _started(run) == [*first, alone, alone, alone]
    partial = _DRAFT_SUBJECT.format(k=0)
    _goes_on(
        run,
        go_on,
        [alone, (ROUND_WRITER, 1), (PARITY_REVIEWER, 1), (ARCHITECTURE_REVIEWER, 1)],
        # The stop's commit, beside the draft's of the same subject.
        made=[*_SUBJECTS[:6], partial],
        rest=_SUBJECTS[6:],
        more_files=_PARITY_FILES,
    )
    held = [
        gate_file(PARITY_REVIEWER) in each.files
        for each in outcome_of(run).commits
        if each.subject == partial
    ]
    assert held == [False, True]
    assert _gates_in(run, _ROUND_SUBJECT.format(k=0)) == {gate_file(ARCHITECTURE_REVIEWER)}


@_both_ways
def test_three_overloaded_returns_of_the_writer_leave_no_commit_of_its_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    answers = answers_in_a_terminal({})
    answers[ROUND_WRITER] = [overload({LESSONS: "- **Half", INDEX: "# Half a"})] * 3

    action = drive_session(run, "user_review", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    writer = _STEPS[1]
    assert _started(run) == [_SCREEN, writer, writer, writer]
    _goes_on(run, go_on, _STEPS[1:], made=_SUBJECTS[:4], rest=_SUBJECTS[4:])


@_both_ways
@_in_either_round
def test_a_pause_placed_while_the_writer_is_out_keeps_its_draft(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, k: int, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    out = _STEPS.index((ROUND_WRITER, k))
    _stopped_by(run, "PAUSE", "pause", while_out=_STEPS[out])

    landed = _LANDED[out + 1]
    _goes_on(run, go_on, _STEPS[out + 1 :], made=_SUBJECTS[:landed], rest=_SUBJECTS[landed:])


# --- a question -----------------------------------------------------------------------------------

_REPLY: Final = "The settings screen.\n"
_ASKS: Final = asks("Which screen is meant?")
# One line per answer the plan took.
_APPLIED_ONCE: Final = {
    ANSWERS: "# Answers applied to the fix plan\n\n- round 0: question_1.md\n",
}


def _goes_on_from_the_question(
    run: RoundPlanningRun, go_on: _GoOn, *, was_headless: bool = False, answered: bool = False
) -> None:
    """The answer is screened before the writer gets it, which adds a line to the ledger."""
    started = len(run.started)
    _goes_on(
        run,
        go_on,
        _STEPS,
        made=_SUBJECTS[:4],
        rest=[_SCREENED_SUBJECT, *_SUBJECTS[4:]],
        was_headless=was_headless,
        replies=() if answered else [_REPLY],
        more_files=_APPLIED_ONCE,
    )
    assert _carried(run, started) == [(ROUND_WRITER, 0)]


def _carried(run: RoundPlanningRun, since: int) -> list[_Step]:
    """The agents whose prompt holds the answer."""
    return [_step(each) for each in run.started[since:] if _REPLY in each.prompt]


@_both_ways
def test_a_question_left_unanswered_is_asked_again_and_then_gone_on_from(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    question, answer = (run.copy / PAIRS / f"{name}_1.md" for name in ("question", "answer"))
    action = drive_session(run, "user_review", answers_in_a_terminal({ROUND_WRITER: [_ASKS]}))
    assert (action.kind, action.questions) == ("ask", ((question, answer),))
    assert "## Q1 — Which screen is meant?\n" in run.question(1)
    assert _started(run) == list(_STEPS[:2])

    files = _files(run)
    _assert_asked_again(run, files)
    _goes_on_from_the_question(run, go_on)


def _assert_asked_again(run: RoundPlanningRun, files: dict[str, bytes]) -> None:
    question, answer = (run.copy / PAIRS / f"{name}_1.md" for name in ("question", "answer"))
    started = len(run.started)
    again = drive_session(run, "user_review", {})
    assert (again.kind, again.questions) == ("ask", ((question, answer),))
    assert len(run.started) == started
    # `run` clears the terminal record, an aid no answer depends on, and takes its lock.
    record = "state/.flow_walker_state/terminal_runs/feat_x.json"
    left = _files(run)
    for path in (record, f"{record}.lock"):
        files.pop(path, None)
        left.pop(path, None)
    assert left == files


@_both_ways
def test_a_lesson_written_before_the_question_splits_the_lessons_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    lesson = "- **Centre it** _(taught by: feat_x)_\n"
    asking = AgentAnswer(_ASKS.document, {LESSONS: lesson})
    action = drive_session(run, "user_review", answers_in_a_terminal({ROUND_WRITER: [asking]}))
    assert action.kind == "ask"
    assert git(run.copy, "show", f"HEAD:{LESSONS}") == lesson

    _goes_on(
        run,
        go_on,
        _STEPS,
        made=[*_SUBJECTS[:4], _LESSONS_SUBJECT],
        rest=[_SCREENED_SUBJECT, _LESSONS_SUBJECT, *_SUBJECTS[5:]],
        replies=[_REPLY],
        more_files=_APPLIED_ONCE,
    )


@pytest.mark.parametrize("answered", [False, True], ids=["open", "answered"])
def test_a_session_takes_over_from_a_headless_drive_that_parked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answered: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    run.script({ROUND_WRITER: [_ASKS]})
    assert run.drive_headless() == _PARKED
    assert _started(run) == list(_STEPS[:2])

    if answered:
        run.answer(1, _REPLY)
    else:
        _assert_asked_again(run, _files(run))
    _goes_on_from_the_question(run, _typed_again, answered=answered)


@_both_ways
@pytest.mark.parametrize("applied", [False, True], ids=["writer-wrote", "gate-wrote"])
def test_an_answer_goes_into_the_plan_once_whatever_the_session_was_cut_at(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, applied: bool, go_on: _GoOn
) -> None:
    run = _run(tmp_path, monkeypatch)
    answers = answers_in_a_terminal(_script(_STEPS))
    answers[ROUND_WRITER][:0] = answers_in_a_terminal({ROUND_WRITER: [_ASKS]})[ROUND_WRITER]
    # The review file's screen, the writer who asks, the answer's screen, the writer, the gate.
    cut = SessionCut(5 if applied else 4, wrote=True)
    drive_session(run, "user_review", answers, replies=[_REPLY], cut=cut)
    assert _carried(run, 0) == [(ROUND_WRITER, 0)]

    started = len(run.started)
    made = [*_SUBJECTS[:4], _SCREENED_SUBJECT, *(_SUBJECTS[4:6] if applied else [])]
    _goes_on(
        run,
        go_on,
        _STEPS[2:] if applied else _STEPS[1:],
        made=made,
        rest=_SUBJECTS[6:] if applied else _SUBJECTS[4:],
        more_files=_APPLIED_ONCE,
    )
    assert _carried(run, started) == ([] if applied else [(ROUND_WRITER, 0)])


# --- a return handed back too late----------------------------------------------------------------


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "killed-later"])
@pytest.mark.parametrize("out", [1, 2], ids=["writer", "gate"])
def test_a_return_handed_back_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: int, finished: bool
) -> None:
    run = _run(tmp_path, monkeypatch)
    # The agent answered, so nothing but the other route refuses the call.
    answers = answers_in_a_terminal(_script(_STEPS))
    action = drive_session(run, "user_review", answers, cut=SessionCut(out + 1, wrote=True))
    left = _STEPS[out:]
    run.script(_script(left))
    if finished:
        assert run.drive_headless() == _STOPPED
    else:
        # The revising writer had half a plan on disk.
        writers = len([step for step in left if step[0] == ROUND_WRITER])
        run.drive_until_killed(Cut(ROUND_WRITER.partition(":")[2], writers, {INDEX: "# Half a"}))
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files
    if finished:
        _assert_ended_whole(run, _SUBJECTS)
        return
    assert run.read(INDEX) == "# Half a"
    _goes_on(
        run,
        _typed_again,
        _STEPS[3:],
        made=_SUBJECTS[:7],
        rest=_SUBJECTS[7:],
        was_headless=True,
    )
