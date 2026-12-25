"""The rule this file exists to enforce: an implementation cut at any step goes on when it is
started again, whichever way it ran before and runs next. No committed task is done again, an
interrupted one is done again as a whole, and nothing an interrupted agent left is in any commit.

The plan has three tasks, the second over two layers. The points the run is cut at, each taken up by
the command typed again and by a headless drive when a session was cut, and by a session when a
headless drive was:
- each implementer, before it wrote and after. The one that is cut leaves a new file and a change of
  a committed one that no second run makes: a session puts both back and keeps a copy;
- a process killed at each task's commit, and at the commit of `A`: before the tick, between the
  tick and the commit, and right after the commit landed. The host ticks `A` before it asks for the
  commit, so `A` has no first point.
A return handed back after a headless drive went on is refused with nothing changed, also where that
drive stands at the same node for another task.

The stops, each with its `go_on:` line, then continued both ways:
- STOP and the kill switch placed while an implementer is out: its return is taken, nothing is
  committed, and the task is done again. PAUSE: the task is committed first, its second layer
  included;
- three overloaded returns.
The questions left unanswered when the session ended, asked again with nothing driven, then answered
and continued both ways: a blocker, a workflow park point, a refused commit and a held push. The
park point and the push are asked about once more when they are answered with nothing changed.

Every case ends with the files, ticks, ledger marks and commits of the uninterrupted run. The
commits a question adds are literals here. No agent of these runs adds to the run reports record, so
no case has a commit of it.

Each case runs over the run `task_planning_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the task plan's
rules, the graph and the commit-message policy, never taken from the output of the code under test,
and no case asserts a duration.

Deliberately not covered:
- A headless run taken up by a headless one, which does not take back a tick no commit holds.
- A change of the user's own found on the way.
- The start and the planning: `test_terminal_task_interruptions.py`.
- What the notes of a call say: `test_terminal_loop.py`.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from round_fixtures import commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    PROMPT,
    STORY,
    TASK_FILE,
    AgentAnswer,
    HeadlessCut,
    PlannedTask,
    TaskPlanningRun,
    answers_in_a_terminal,
    implements,
    marked,
    outcome_of,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
)

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_RETURN_FILE: Final = "state/scratch/flow-walker-feat_x/implement.md"
_SET_ASIDE: Final = "state/scratch/set-aside-feat_x"
_WORKFLOW: Final = ".github/workflows/ci.yml"

_TASKS: Final = (
    PlannedTask(1, "one"),
    PlannedTask(2, "two", ("app", "general")),
    PlannedTask(3, "three"),
)
# A task's number and the layer its implementer is started for.
_Step: TypeAlias = tuple[int, str]
# The implementers an uninterrupted run hands out, in order.
_STEPS: Final[tuple[_Step, ...]] = ((1, "general"), (2, "app"), (2, "general"), (3, "general"))
_WRITES: Final[Mapping[_Step, Mapping[str, str]]] = {
    (1, "general"): {"one.txt": "one\n"},
    (2, "app"): {"app/two.txt": "two in app\n"},
    (2, "general"): {"two.txt": "two\n"},
    (3, "general"): {"three.txt": "three\n"},
}
_WORK: Final = {"base.txt": "base\n"}
# What an agent leaves that no second run of it writes: a new file, and a change of a committed one.
_LEFT: Final = {"left.txt": "left behind\n", "base.txt": "half done\n"}

# A commit's subject, body and files.
_Message: TypeAlias = tuple[str, str, tuple[str, ...]]
_TASK_COMMITS: Final[tuple[_Message, ...]] = (
    ("feat: Task 1 — one", "", ("one.txt", STORY)),
    ("feat: Task 2 — two", "", ("app/two.txt", STORY, "two.txt")),
    ("feat: Task 3 — three", "", (STORY, "three.txt")),
)
_CLOSED: Final[_Message] = ("chore: Flow progress A for feat_x", "", (LEDGER,))
_COMMITS: Final = (*_TASK_COMMITS, _CLOSED)
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final[_Message] = ("chore: Flow progress P0 for feat_x", "", (LEDGER,))

_FILES: Final = {
    PROMPT: "# Task\n",
    STORY: (
        "# Story\n\nDraft 0.\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
        "1. [x] **Task 1** — one _(layer: general)_\n"
        "2. [x] **Task 2** — two _(layer: app, general)_\n"
        "3. [x] **Task 3** — three _(layer: general)_\n"
    ),
    TASK_FILE.format(k=1): "### Task 1 — one\n\nDraft 0.\n",
    TASK_FILE.format(k=2): "### Task 2 — two\n\nDraft 0.\n",
    TASK_FILE.format(k=3): "### Task 3 — three\n\nDraft 0.\n",
}
_WORK_FILES: Final = {
    "base.txt": "base\n",
    "one.txt": "one\n",
    "app/two.txt": "two in app\n",
    "two.txt": "two\n",
    "three.txt": "three\n",
}


def _planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TaskPlanningRun:
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.restore_at_start()
    run.commit_plan(_TASKS, _WORK)
    return run


def _answers(steps: Sequence[_Step]) -> list[AgentAnswer]:
    return [implements(_WRITES[step]) for step in steps]


def _from_task(k: int) -> tuple[_Step, ...]:
    return tuple(step for step in _STEPS if step[0] >= k)


def _up_to_task(k: int) -> tuple[_Step, ...]:
    return tuple(step for step in _STEPS if step[0] <= k)


def _steps(sessions: Sequence[Session]) -> list[_Step]:
    """The implementers among `sessions`. Any other agent but an answer's screen is a failure."""
    found = []
    for each in sessions:
        if each.agent == SCREEN_REVIEWER:
            continue
        assert each.agent == IMPLEMENTER, each.agent
        task = re.match(r"Implement Task (\d+) — ", each.prompt)
        layer = re.search(r"^layer: (\S+)$", each.prompt, re.M)
        assert task is not None and layer is not None, each.prompt
        found.append((int(task[1]), layer[1]))
    return found


def _landed(run: TaskPlanningRun) -> list[_Message]:
    """The commits after the plan's."""
    found = [(each.subject, each.body, each.files) for each in outcome_of(run).commits]
    assert [subject for subject, _, _ in found[:2]] == ["fixture", "plan"]
    return found[2:]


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


def _copies(run: TaskPlanningRun) -> dict[str, str]:
    """Every file set aside, by its path in the run copy."""
    folder = run.copy / _SET_ASIDE
    return {
        "/".join(path.relative_to(folder).parts[1:]): path.read_text(encoding="utf-8")
        for path in folder.rglob("*")
        if path.is_file()
    }


# --- going on, and the end every case shares ------------------------------------------------------


def _typed_again(
    run: TaskPlanningRun,
    answers: Sequence[AgentAnswer],
    replies: Mapping[int, str],
    _consumed: str,
) -> None:
    script = answers_in_a_terminal({IMPLEMENTER: answers})
    action = drive_session(run, "task", script, replies=list(replies.values()))
    assert (action.kind, action.next_entry) == ("done", "A2g"), action


def _headless(
    run: TaskPlanningRun,
    answers: Sequence[AgentAnswer],
    replies: Mapping[int, str],
    consumed: str,
) -> None:
    """`consumed` is the line the drive prints of the answers it used, or nothing."""
    run.script({IMPLEMENTER: answers})
    for n, reply in replies.items():
        run.answer(n, reply)
    assert run.drive() == (3, f"stopped: stop\n{consumed}", "")


_GoOn: TypeAlias = Callable[[TaskPlanningRun, Sequence[AgentAnswer], Mapping[int, str], str], None]
_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)


def _assert_ended_whole(
    run: TaskPlanningRun,
    commits: Sequence[_Message] = _COMMITS,
    *,
    work: Mapping[str, str] = _WORK_FILES,
    uncommitted: Sequence[str] = (),
) -> None:
    found = _landed(run)
    assert found == list(commits)
    subjects = [subject for subject, _, _ in found]
    for once, _, _ in _COMMITS:
        assert subjects.count(once) == 1
    outcome = outcome_of(run)
    assert outcome.files == _FILES
    assert marked(outcome.ledger, "x") == ("P0", "P1", "P3", "A")
    listed = git(run.copy, "ls-files", "--", ".", ":!state", ":!.gitignore", ":!*.json")
    assert {path: run.read(path) for path in listed.splitlines()} == work
    assert outcome.uncommitted == tuple(uncommitted)


def _goes_on(
    run: TaskPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    made: Sequence[_Message],
    was_headless: bool = False,
    copies: Mapping[str, str] | None = None,
) -> None:
    """Goes on to the tick of `A`. `left` is the implementers still to go out, `made` the commits
    there are, and `copies` what a session keeps of the interrupted task."""
    assert _landed(run) == list(made)
    before, started = _shas(run), len(run.started)

    go_on(run, _answers(left), {}, "")

    assert _steps(run.started[started:]) == list(left)
    assert _shas(run)[: len(before)] == before
    # A headless drive's restore keeps no copy.
    assert _copies(run) == ({} if go_on is _headless else dict(copies or {}))
    # A killed drive never commits its observations, and a session leaves them alone.
    _assert_ended_whole(run, uncommitted=[f"?? {OBSERVATIONS}"] if was_headless else [])


def test_an_uninterrupted_session_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, _typed_again, _STEPS, made=())


# --- a cut at an implementer ----------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """Implementer `index` of `_STEPS`, before it wrote or after."""

    index: int
    wrote: bool

    @property
    def name(self) -> str:
        k, layer = _STEPS[self.index]
        return f"task-{k}-{layer}-{'wrote' if self.wrote else 'out'}"

    @property
    def task(self) -> int:
        return _STEPS[self.index][0]

    @property
    def made(self) -> tuple[_Message, ...]:
        return _TASK_COMMITS[: self.task - 1]

    @property
    def copies(self) -> dict[str, str]:
        """What the task's earlier layers wrote, and what this agent left."""
        earlier = [step for step in _STEPS[: self.index] if step[0] == self.task]
        found = {path: text for step in earlier for path, text in _WRITES[step].items()}
        return {**found, **(_LEFT if self.wrote else {})}

    def cuts_a_session(self, run: TaskPlanningRun) -> Action:
        answers = [*_answers(_STEPS[: self.index]), implements(_LEFT)]
        script = answers_in_a_terminal({IMPLEMENTER: answers})
        action = drive_session(run, "task", script, cut=SessionCut(self.index + 1, self.wrote))
        assert run.exists(_RETURN_FILE) == self.wrote
        self._assert_left(run)
        return action

    def kills_a_headless_drive(self, run: TaskPlanningRun) -> None:
        """A drive whose first implementer is Task 1's."""
        run.script({IMPLEMENTER: _answers(_STEPS[: self.index])})
        run.drive_until_killed(HeadlessCut(IMPLEMENTER, _LEFT if self.wrote else {}))
        self._assert_left(run)

    def _assert_left(self, run: TaskPlanningRun) -> None:
        assert _steps(run.started)[-1] == _STEPS[self.index]
        assert run.exists("left.txt") == self.wrote


_AGENTS: Final = tuple(_At(index, wrote) for index in range(len(_STEPS)) for wrote in (False, True))
_at_every_agent: Final = pytest.mark.parametrize("at", _AGENTS, ids=lambda at: at.name)


@_both_ways
@_at_every_agent
def test_a_session_cut_at_an_implementer_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.cuts_a_session(run)
    _goes_on(run, go_on, _from_task(at.task), made=at.made, copies=at.copies)


@_at_every_agent
def test_a_headless_drive_killed_at_an_implementer_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.kills_a_headless_drive(run)
    left = _from_task(at.task)
    _goes_on(run, _typed_again, left, made=at.made, was_headless=True, copies=at.copies)


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At the commit of task `k`: `before` its tick, between the tick and the commit (`ticked`), or
    once it `landed`."""

    k: int
    when: str

    @property
    def name(self) -> str:
        return f"task-{self.k}-{self.when}"

    @property
    def landed(self) -> bool:
        return self.when == "landed"

    @property
    def made(self) -> tuple[_Message, ...]:
        return _TASK_COMMITS[: self.k if self.landed else self.k - 1]

    @property
    def left(self) -> tuple[_Step, ...]:
        return _from_task(self.k + 1 if self.landed else self.k)

    @property
    def copies(self) -> dict[str, str]:
        if self.landed:
            return {}
        task = [step for step in _STEPS if step[0] == self.k]
        return {path: text for step in task for path, text in _WRITES[step].items()}

    def plant(self, run: TaskPlanningRun) -> None:
        run.kill_at_commit("task", self.k, landed=self.landed, ticked=self.when == "ticked")

    def assert_killed(self, run: TaskPlanningRun) -> None:
        assert _steps(run.started) == list(_up_to_task(self.k))
        assert (f"[x] **Task {self.k}**" in run.read(STORY)) == (self.when != "before")


_KILLS: Final = tuple(_Kill(k, when) for k in (1, 2, 3) for when in ("before", "ticked", "landed"))
_at_every_commit: Final = pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)


@_both_ways
@_at_every_commit
def test_a_call_killed_at_a_tasks_commit_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant(run)
    answers = answers_in_a_terminal({IMPLEMENTER: _answers(_up_to_task(kill.k))})
    drive_session_until_killed(run, "task", answers)
    kill.assert_killed(run)
    _goes_on(run, go_on, kill.left, made=kill.made, copies=kill.copies)


@_at_every_commit
def test_a_headless_drive_killed_at_a_tasks_commit_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant(run)
    run.script({IMPLEMENTER: _answers(_up_to_task(kill.k))})
    run.drive_until_killed()
    kill.assert_killed(run)
    _goes_on(run, _typed_again, kill.left, made=kill.made, was_headless=True, copies=kill.copies)


# The host ticks `A` before it calls the wrapper, so a kill before this commit is one between the
# tick and the commit.
_around_the_commit_of_a: Final = pytest.mark.parametrize(
    "landed", [False, True], ids=["ticked", "landed"]
)


@_around_the_commit_of_a
@pytest.mark.parametrize("was_headless", [False, True], ids=["session", "headless"])
def test_a_kill_at_the_commit_of_a_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, was_headless: bool, landed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit("ledger-flip", "A", landed=landed)
    if was_headless:
        run.script({IMPLEMENTER: _answers(_STEPS)})
        run.drive_until_killed()
    else:
        script = answers_in_a_terminal({IMPLEMENTER: _answers(_STEPS)})
        drive_session_until_killed(run, "task", script)
    assert "A" in marked(run.read(LEDGER), "x")
    _goes_on(run, _typed_again, (), made=_COMMITS[: 3 + landed], was_headless=was_headless)


@_around_the_commit_of_a
def test_a_call_killed_at_the_commit_of_a_is_taken_up_by_a_headless_drive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, landed: bool
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.kill_at_commit("ledger-flip", "A", landed=landed)
    script = answers_in_a_terminal({IMPLEMENTER: _answers(_STEPS)})
    drive_session_until_killed(run, "task", script)
    started = len(run.started)

    # The next agent is the reviews'.
    run.script({})
    run.drive_until_killed(HeadlessCut(ARCHITECTURE_REVIEWER))

    assert [each.agent for each in run.started[started:]] == [ARCHITECTURE_REVIEWER]
    _assert_ended_whole(run, uncommitted=[f"?? {OBSERVATIONS}"])


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize(
    "other", [None, 0, 1, 3], ids=["finished", "same-task", "next-task", "last-task"]
)
def test_a_return_handed_back_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, other: int | None
) -> None:
    """`other` is the implementer that drive was killed at, where its saved walk stands at the same
    node as the session's."""
    run = _planted(tmp_path, monkeypatch)
    # The agent answered, so nothing but the other route refuses the call.
    action = _At(0, wrote=True).cuts_a_session(run)
    if other is None:
        _headless(run, _answers(_STEPS), {}, "")
    else:
        _At(other, wrote=True).kills_a_headless_drive(run)
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files
    if other is None:
        _assert_ended_whole(run)
        return
    at = _At(other, wrote=True)
    left = _from_task(at.task)
    _goes_on(run, _typed_again, left, made=at.made, was_headless=True, copies=at.copies)


# --- the stops ------------------------------------------------------------------------------------

_while_out: Final = pytest.mark.parametrize(
    "index", [0, 1, 3], ids=["first-task", "first-of-two-layers", "last-task"]
)


def _stopped_by(run: TaskPlanningRun, name: str, reason: str, index: int) -> None:
    """Stops the run by a file placed while implementer `index` is out, then removes the file."""
    signal = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    signal.parent.mkdir(exist_ok=True)
    answers = answers_in_a_terminal({IMPLEMENTER: _answers(_STEPS)})
    action = drive_session(run, "task", answers, while_out={index + 1: signal.touch})
    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {signal}, then type {_TYPED} to go on."
    assert not run.exists(_RETURN_FILE)
    signal.unlink()


@_both_ways
@_while_out
@pytest.mark.parametrize(("name", "reason"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch")])
def test_a_stop_placed_while_an_implementer_is_out_commits_nothing_of_its_task(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    index: int,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, name, reason, index)
    assert _steps(run.started) == list(_STEPS[: index + 1])

    k = _STEPS[index][0]
    copies = _WRITES[_STEPS[index]]
    _goes_on(run, go_on, _from_task(k), made=_TASK_COMMITS[: k - 1], copies=copies)


@_both_ways
@_while_out
def test_a_pause_placed_while_an_implementer_is_out_waits_for_its_tasks_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, index: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", index)
    k = _STEPS[index][0]
    assert _steps(run.started) == list(_up_to_task(k))
    _goes_on(run, go_on, _from_task(k + 1), made=_TASK_COMMITS[:k])


@_both_ways
@pytest.mark.parametrize("index", [0, 2], ids=["first-task", "second-of-two-layers"])
def test_three_overloaded_returns_stop_the_run_and_the_task_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, index: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    answers = answers_in_a_terminal({IMPLEMENTER: _answers(_STEPS[:index])})
    answers[IMPLEMENTER] += [overload(_LEFT)] * 3

    action = drive_session(run, "task", answers)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    assert _steps(run.started) == [*_STEPS[:index], *[_STEPS[index]] * 3]
    at = _At(index, wrote=True)
    _goes_on(run, go_on, _from_task(at.task), made=at.made, copies=at.copies)


# --- the questions --------------------------------------------------------------------------------


def _asked_and_asked_again(
    run: TaskPlanningRun,
    answers: Sequence[AgentAnswer],
    cause: str,
    *,
    n: int = 1,
    replies: Sequence[str] = (),
    while_out: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    """The session ends at question `n`, unanswered, and the command typed again asks it once more
    with nothing driven."""
    question, answer = (run.copy / PAIRS / f"{name}_{n}.md" for name in ("question", "answer"))
    script = answers_in_a_terminal({IMPLEMENTER: answers})
    action = drive_session(run, "task", script, replies=replies, while_out=while_out)
    assert (action.kind, action.questions) == ("ask", ((question, answer),))
    assert cause in question.read_text(encoding="utf-8")

    files, started = _files(run), len(run.started)
    again = drive_session(run, "task", {})
    assert (again.kind, again.questions) == ("ask", ((question, answer),))
    assert len(run.started) == started
    # `run` clears the terminal record, an aid no answer depends on.
    files.pop("state/.flow_walker_state/terminal_runs/feat_x.json", None)
    assert _files(run) == files


@_both_ways
def test_a_blocker_left_unanswered_is_asked_again_and_its_task_done_as_a_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    blocked = implements(_LEFT, outcome="blocker", blocker="Which cache?")
    _asked_and_asked_again(run, [*_answers(_STEPS[:2]), blocked], "\nWhich cache?\n")
    assert _landed(run) == [_TASK_COMMITS[0]]
    started = len(run.started)

    go_on(run, _answers(_from_task(2)), {1: "The shared cache.\n"}, "consumed: 1\n")

    screen, *implementers = run.started[started:]
    assert screen.agent == SCREEN_REVIEWER
    assert _steps(implementers) == list(_from_task(2))
    told = ["\nThe shared cache.\n" in each.prompt for each in implementers]
    assert told == [True, True, False]
    copies = {"app/two.txt": "two in app\n", **_LEFT}
    assert _copies(run) == ({} if go_on is _headless else copies)
    _assert_ended_whole(run, [_TASK_COMMITS[0], _SCREENED, *_COMMITS[1:]])


@_both_ways
def test_a_park_point_is_asked_about_until_its_change_is_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    cause = (
        "workflow park point: state/task_plans/feat_x/task_1_plan.md → ### Workflow change "
        "(applied by hand) is not on the branch tip"
    )
    waits = implements(outcome="blocker", blocker=cause)
    _asked_and_asked_again(run, [waits], cause)
    # Answered with the change not there.
    _asked_and_asked_again(run, [waits], cause, n=2, replies=["It is pushed.\n"])
    assert _steps(run.started) == [_STEPS[0]] * 2

    run.write(_WORKFLOW, "on: push\n")
    commit(run.copy, [run.copy / _WORKFLOW], "ci: Add the job")
    started = len(run.started)
    lands = implements(outcome="park_point_landed", cause="0a1b2c3 ci: Add the job")
    answers = [lands, *_answers(_STEPS[1:])]
    go_on(run, answers, {2: "It is pushed now.\n"}, "consumed: 1 2\n")

    assert _steps(run.started[started:]) == list(_STEPS)
    body = "mark Task 1 done — state/story_plans/feat_x_story_plan.md"
    work = {path: text for path, text in _WORK_FILES.items() if path != "one.txt"}
    _assert_ended_whole(
        run,
        [
            _SCREENED,
            ("ci: Add the job", "", (_WORKFLOW,)),
            _SCREENED,
            ("feat: Task 1 — one", body, (STORY,)),
            *_COMMITS[1:],
        ],
        work={**work, _WORKFLOW: "on: push\n"},
    )


@_both_ways
def test_a_refused_commit_left_unanswered_is_made_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    while_out = {1: run.refuse_commits}
    cause = "this commit is refused"
    _asked_and_asked_again(run, _answers(_STEPS[:1]), cause, while_out=while_out)
    assert _landed(run) == []
    started = len(run.started)

    run.refuse_commits(False)
    # A headless drive names no answer about a failed call as used.
    go_on(run, _answers(_STEPS[1:]), {1: "Try again.\n"}, "")

    # The task's work is committed as it is, so its agent does not go out again.
    assert _steps(run.started[started:]) == list(_STEPS[1:])
    assert _copies(run) == {}
    _assert_ended_whole(run, [_SCREENED, *_COMMITS])


@_both_ways
def test_a_held_push_is_asked_about_until_it_goes_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    while_out = {1: run.hold_pushes}
    _asked_and_asked_again(run, _answers(_STEPS[:1]), _WORKFLOW, while_out=while_out)
    # Answered with nothing pushed.
    _asked_and_asked_again(run, [], _WORKFLOW, n=2, replies=["It is pushed.\n"])
    assert _landed(run) == [_TASK_COMMITS[0], _SCREENED]
    started = len(run.started)

    run.hold_pushes(False)
    go_on(run, _answers(_STEPS[1:]), {2: "It is pushed now.\n"}, "consumed: 2\n")

    assert _steps(run.started[started:]) == list(_STEPS[1:])
    _assert_ended_whole(run, [_TASK_COMMITS[0], _SCREENED, _SCREENED, *_COMMITS[1:]])
