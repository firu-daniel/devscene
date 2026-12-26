"""The rule this file exists to enforce: gates cut at any step go on when the run is started again,
whichever way it ran before and runs next. No committed plan or fix and no gate round is done again,
an interrupted step is done again as a whole, and nothing an interrupted agent left is in the commit
of another step.

Every run starts at a reviewed branch. Round 1 fails, its test fix plan fails its first review and
has one finding over two layers, and round 2 passes. The points the run is cut at:
- each agent, before it wrote and after: a session, taken up both ways, and a headless drive, taken
  up by a session. So is the writer with an answer. The one that is cut also leaves a file that no
  second run writes. A session puts it back and keeps a copy, but for a review file, which stays;
- a round, while it runs and once it finished, on either route, also over a file of the user's;
- a process killed at the commit of the plan, of its fix and of `G`, before the tick, between the
  tick and the commit, and right after the commit landed, in all four orders of the two routes. The
  plan's commit has no tick, and the host ticks `G` before it asks for the commit.
A return handed back after a headless drive went on is refused with nothing changed.

The stops, each with its `go_on:` line, then continued both ways:
- STOP, the kill switch and PAUSE while a round runs, inside a call and between two: a real process
  listed as the round's worker gets `SIGTERM`, and that round alone is started again;
- STOP and the kill switch while an agent is out: its return is taken, nothing is committed, and the
  step is done again. PAUSE does the same to the plan, and waits for the commit of a fix;
- three overloaded returns.
The questions left unanswered when the session ended, asked again with nothing driven, then answered
and continued both ways: those of the agents, a plan with nothing to fix, a fifth failed review, a
gate script that refuses, a fifth failed round, a refused commit, a held push and a workflow change.

Every case ends with the plans, fixes, ticks, ledger marks and commits of the uninterrupted run.
These differences are allowed, and each is asserted:
- a commit a question adds;
- one more review file, where a plan is written again after its last review was saved: that file is
  kept, and the next review takes the next number;
- a finding file an interrupted plan agent left stays in the plan's folder when a headless drive
  goes on, and is in that plan's commit: such a drive puts nothing back under the state directory;
- the tick of `G` that no commit holds is not taken back. The next start commits the ledger as it is
  on disk, so that commit has another subject and none is called `Flow progress G`.

Each case runs over the run `task_planning_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every expected value is a literal written from the task plan's
rules, the graph and the commit-message policy, never taken from the output of the code under test,
and no case asserts a duration.

Deliberately not covered:
- A change of the user's own, but for a file that stands beside a round.
- A user's file when a headless drive goes on, which takes every file as the run's.
- What the gates send each agent and ask in each question: `test_terminal_gates_agreement.py`.
- The order in which a halt looks for the round's processes: `test_gate_round.py`.
- The reviews: `test_terminal_reviews_interruptions.py`.
"""

import contextlib
import re
import shlex
import signal
import subprocess
import threading
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from devscene_flow_host.records.gate_lane import GateLane, read_gate_lane
from docs_catalog_drive_run import SCREEN_REVIEWER, ScriptedAnswer, Session
from fake_launcher import LauncherStep, Verdict, ends, refuse, runs_on
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    AgentAnswer,
    Finding,
    HeadlessCut,
    TaskPlanningRun,
    answers_in_a_terminal,
    asks,
    blocks,
    checks_fix_plan,
    fix_plan,
    fix_plan_finding,
    fix_plan_review,
    implements,
    marked,
    outcome_of,
    set_aside_copies,
    writes_fix_plan,
)
from terminal_docs_run import (
    Action,
    SessionCut,
    WaitCut,
    drive_session,
    drive_session_until_killed,
    hand_back,
    overload,
)

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_LANE: Final = "state/test_run_logs/feat_x"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x"
_ROUND_1: Final = "task_round_1"
_ROUND_5: Final = "task_round_5"
_ROUNDS: Final = (_ROUND_1, "task_round_2")
_WORKFLOW: Final = ".github/workflows/ci.yml"
_STATISTICS_WRITER: Final = "devscene:statistics-plan-writer"
_FIX: Final = Finding(1, "fix", ("app", "general"))
_BOUNDED_WAIT_SECONDS: Final = 30.0

# An agent handed out: `write` is the plan's writer, `answer` that writer with the answer to
# question 1, `check-0` the plan's first review, `revise-0` the writer after that review, and
# `fix-app` the implementer of finding 1 for the layer `app`.
_Step: TypeAlias = str
_PLAN_STEPS: Final[tuple[_Step, ...]] = ("write", "check-0", "revise-0", "check-1")
_FIX_STEPS: Final[tuple[_Step, ...]] = ("fix-app", "fix-general")
# The agents an uninterrupted run hands out, in order.
_STEPS: Final = (*_PLAN_STEPS, *_FIX_STEPS)
# Those once a plan with nothing to fix is answered.
_ANSWERED: Final[tuple[_Step, ...]] = ("answer", *_STEPS[1:])

_WRITES: Final[Mapping[_Step, Mapping[str, str]]] = {
    "fix-app": {"app/code.txt": "code in app\n"},
    "fix-general": {"code.txt": "code\n"},
}
_BOTH_LAYERS: Final = {**_WRITES["fix-app"], **_WRITES["fix-general"]}
# What an agent leaves that no second run of it writes: one of the plan's a finding, and an
# implementer a new file and a change of a committed one.
_PLAN_LEFT: Final = {fix_plan_finding(2): "### 2. left behind\n"}
_FIX_LEFT: Final = {"left.txt": "left behind\n", "base.txt": "half done\n"}
_WORK_FILES: Final = {"base.txt": "base\n", **_BOTH_LAYERS}

# A killed drive never commits its observations, and a session leaves them alone.
_BY_A_KILLED_DRIVE: Final = (f"?? {OBSERVATIONS}",)


# --- the commits, as literals ---------------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked and the one before it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress P0 for feat_x", (LEDGER,))
_NOTHING_TO_FIX: Final = _Landed("chore: add code review for feat_x", (fix_plan(),))
_FIXED: Final = _Landed("fix: Test fix 1 — fix", ("app/code.txt", "code.txt", fix_plan()))
_PASSED: Final = _Landed("chore: Flow progress G for feat_x", (LEDGER,), ("G",))
_PASSED_AT_THE_START: Final = _Landed(
    "chore: Add flow-progress ledger for feat_x", (LEDGER,), ("G",)
)


def _planned(checked: int, *left: str) -> _Landed:
    """`checked` is how many reviews the plan has, and `left` the files an agent left in it."""
    files = (fix_plan(), fix_plan_finding(1), *(fix_plan_review(n) for n in range(checked)), *left)
    return _Landed("chore: add code review for feat_x", tuple(sorted(files)))


# --- the agents -----------------------------------------------------------------------------------


def _step(session: Session) -> _Step:
    """Read from the prompt, so an agent started for another unit is another step."""
    prompt = session.prompt
    if session.agent == IMPLEMENTER:
        found = re.match(
            rf"Implement 1\. fix from {re.escape(fix_plan_finding(1))}\.\nlayer: (\S+)\n", prompt
        )
        assert found is not None, prompt
        return f"fix-{found[1]}"
    if session.agent == ARCHITECTURE_REVIEWER:
        found = re.fullmatch(
            rf"story_path: {re.escape(fix_plan())}\n.*\niteration: (\d+)", prompt, re.S
        )
        assert found is not None, prompt
        return f"check-{found[1]}"
    assert session.agent == FIX_PLAN_WRITER, session
    failed = re.match(
        rf"Revise the test fix plan at {re.escape(fix_plan())} per .*/review_(\d+)\.md\.", prompt
    )
    if failed is not None:
        return f"revise-{failed[1]}"
    assert f" Output: {fix_plan()}." in prompt, prompt
    return "answer" if " Park answer: " in prompt else "write"


def _steps(sessions: Sequence[Session]) -> list[_Step]:
    """All but an answer's screen."""
    return [_step(each) for each in sessions if each.agent != SCREEN_REVIEWER]


def _agent_of(step: _Step) -> str:
    if step in _FIX_STEPS:
        return IMPLEMENTER
    return ARCHITECTURE_REVIEWER if step.startswith("check-") else FIX_PLAN_WRITER


def _plan(draft: int, *, answered: bool = False) -> AgentAnswer:
    """With `answered`, one that used the answer to question 1."""
    return writes_fix_plan([_FIX], draft=draft, used=[1] if answered else [])


def _script(steps: Sequence[_Step], *, answered: bool = False) -> dict[str, list[AgentAnswer]]:
    """The agents' answers for `steps`. The first review fails draft 1 and every later one passes
    draft 2, so a plan written again after a kept review is draft 2 at once."""
    rechecked = "check-0" not in steps and any(each.startswith("check-") for each in steps)
    script: dict[str, list[AgentAnswer]] = {}
    for step in steps:
        if step in _FIX_STEPS:
            answer = implements(_WRITES[step])
        elif step.startswith("check-"):
            n = int(step.removeprefix("check-"))
            answer = checks_fix_plan(n, passed=n > 0)
        else:
            draft = 2 if rechecked or step == "revise-0" else 1
            answer = _plan(draft, answered=answered)
        script.setdefault(_agent_of(step), []).append(answer)
    return script


def _again_from(step: _Step, *, wrote: bool, steps: Sequence[_Step] = _STEPS) -> tuple[_Step, ...]:
    """The agents still to go out once `step` was cut: its unit's from the first one. A reviewer
    that wrote its file keeps it, so the next one has the next number."""
    if step in _FIX_STEPS:
        return _FIX_STEPS
    checked = sum(each.startswith("check-") for each in steps[: steps.index(step) + wrote])
    return tuple(steps) if checked == 0 else (steps[0], f"check-{checked}", *_FIX_STEPS)


def _landed_before(step: _Step) -> int:
    """How many of the commits there are when `step` goes out."""
    return int(step in _FIX_STEPS)


# --- the planted run ------------------------------------------------------------------------------


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *rounds: LauncherStep,
    work: Mapping[str, str] | None = None,
) -> TaskPlanningRun:
    """With no `rounds`, the first one fails and the second one passes."""
    run = TaskPlanningRun(tmp_path, monkeypatch)
    run.restore_at_start()
    run.commit_reviews({"base.txt": "base\n", **(work or {})})
    run.gates(*(rounds or (ends("fail"), ends("pass"))))
    return run


def _landed(run: TaskPlanningRun) -> list[_Landed]:
    """The commits after the reviews'."""
    landed, before = [], set[str]()
    for each in outcome_of(run).commits:
        entries = () if each.ledger is None else marked(each.ledger, "x")
        ticked = tuple(entry for entry in entries if entry not in before)
        assert before <= set(entries), f"{each.subject} takes a tick back"
        before.update(ticked)
        landed.append(_Landed(each.subject, each.files, ticked))
        assert each.body == "", each.subject
    assert [each.subject for each in landed[:2]] == ["fixture", "reviews"]
    return landed[2:]


def _shas(run: TaskPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: TaskPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    # `run` clears the terminal record, an aid no answer depends on.
    files.pop("state/.flow_walker_state/terminal_runs/feat_x.json", None)
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


# --- going on, and the end every case shares ------------------------------------------------------

_Answers: TypeAlias = Mapping[str, Sequence[AgentAnswer]]


# Takes the run, the agents' answers, the line a headless drive prints of the answers it used, or
# nothing, and how the round this start finds running ends, once it was found.
_GoOn: TypeAlias = Callable[[TaskPlanningRun, _Answers, str, Verdict | None], None]


def _finishes(run: TaskPlanningRun, verdict: Verdict) -> Callable[[], None]:
    return lambda: run.finish_round(verdict)


def _typed_again(
    run: TaskPlanningRun, script: _Answers, _consumed: str, joined: Verdict | None
) -> None:
    waiting = {} if joined is None else {1: _finishes(run, joined)}
    action = drive_session(run, "task", answers_in_a_terminal(script), while_waiting=waiting)
    assert (action.kind, action.next_entry) == ("done", "Ds"), action


def _headless(
    run: TaskPlanningRun, script: _Answers, consumed: str, joined: Verdict | None
) -> None:
    run.script(script)
    with contextlib.nullcontext() if joined is None else _once_running(_finishes(run, joined)):
        assert run.drive(until="G") == (3, f"stopped: stop\n{consumed}", "")


def _headless_past_the_gates(
    run: TaskPlanningRun, script: _Answers, _consumed: str, _joined: Verdict | None
) -> None:
    """With `G` committed the next row is the statistics', at whose agent the drive is killed."""
    run.script(script)
    run.drive_until_killed(HeadlessCut(_STATISTICS_WRITER))
    assert run.started.pop().agent == _STATISTICS_WRITER


@contextlib.contextmanager
def _once_running(act: Callable[[], None]) -> Iterator[None]:
    """Calls `act` once, right after a drive of this process first read a round as running."""
    pending = [act]

    def read(root: Path, state_dir: str, branch: str, label: str, *, now: float) -> GateLane:
        lane = read_gate_lane(root, state_dir, branch, label, now=now)
        if lane.kind == "pending" and pending:
            pending.pop()()
        return lane

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("devscene_flow_host.host.gate_round.read_gate_lane", read)
        yield
    assert pending == [], "no round was found running"


_both_ways: Final = pytest.mark.parametrize(
    "go_on",
    [pytest.param(_typed_again, id="typed-again"), pytest.param(_headless, id="headless-next")],
)
_from_either: Final = pytest.mark.parametrize(
    "was_headless", [False, True], ids=["session", "headless"]
)


def _gate_files(checked: int, failed: int, *, answered: bool) -> dict[str, str]:
    pair = f"{PAIRS}/question_1.md + {PAIRS}/answer_1.md"
    used = f"Park answer consumed: {pair}\n" if answered else ""
    return {
        fix_plan(): (
            f"# Test fixes\n\nDraft 2.\n{used}\n### 1. fix\n"
            "\n## Phase 2 Readiness — Ordered Fix List\n\n"
            "1. [x] **Finding 1** — fix _(layer: app, general)_\n"
        ),
        fix_plan_finding(1): "### 1. fix\n\nDraft 2.\n",
        **{fix_plan_review(n): FAIL_BODY if n < failed else PASS_BODY for n in range(checked)},
    }


def _goes_on(
    run: TaskPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    landed: int = 0,
    more: Sequence[_Landed] = (),
    lost: Sequence[_Step] = (),
    copies: Mapping[str, str] | None = None,
    uncommitted: Sequence[str] = (),
    first: Sequence[_Landed] = (),
    consumed: str = "",
    writer_answered: bool = False,
    starts: Sequence[str] = _ROUNDS,
    joined: Verdict | None = None,
    script: _Answers | None = None,
    failed: int = 1,
    plans_left: Mapping[str, str] | None = None,
    fix: _Landed = _FIXED,
    passed: _Landed | None = _PASSED,
    work: Mapping[str, str] = _WORK_FILES,
) -> None:
    """Goes on to the tick of `G`, and holds the end against the uninterrupted run's.

    - `left` is the agents still to go out, and `script` their answers where they are not their own.
    - `landed` is how many of the plan's, the fix's and `G`'s commits there are, and `more` the
      commits after them. `fix` and `passed` are the last two, `None` where another holds the tick.
    - `first` is the commits this start makes before the others, such as an answer's screen.
    - `lost` is the last agents started, whose returns the host never took.
    - `copies` is what a session keeps of the interrupted step, and `uncommitted` what it leaves.
    - `consumed` is the answers a headless drive says it used, and `writer_answered` whether
      question 1 is one the plan names.
    - `starts` is every round started, before and after, and `joined` ends the one still running.
    - `failed` is how many of the plan's reviews failed, and `plans_left` what an interrupted agent
      left in the plan's commit."""
    started = _steps(run.started)
    assert started[len(started) - len(lost) :] == list(lost)
    numbers = [int(each[6:]) for each in (*started, *left) if each.startswith("check-")]
    checked = max(numbers) + 1
    kept = dict(plans_left or {})
    whole = [_planned(checked, *kept), fix, *([] if passed is None else [passed])]
    made = [*whole[:landed], *more]
    assert _landed(run) == made
    before, at = _shas(run), len(run.started)

    go_on(
        run,
        _script(left, answered=writer_answered) if script is None else script,
        f"consumed: {consumed}\n" if consumed else "",
        joined,
    )

    assert _steps(run.started[at:]) == list(left)
    assert run.starts() == list(starts)
    assert _shas(run)[: len(before)] == before
    session = go_on is _typed_again
    # A headless drive's restore keeps no copy.
    assert set_aside_copies(run) == (dict(copies or {}) if session else {})

    found = _landed(run)
    assert found == [*made, *first, *whole[landed:]]
    subjects = [each.subject for each in found]
    assert subjects.count("fix: Test fix 1 — fix") == 1
    assert subjects.count("chore: Flow progress G for feat_x") <= 1
    assert [each.ticked for each in found if each.ticked] == [("G",)]

    outcome = outcome_of(run)
    gates = {path: text for path, text in outcome.files.items() if "/test_fix_plan" in path}
    assert gates == {**_gate_files(checked, failed, answered=writer_answered), **kept}
    assert marked(outcome.ledger, "x") == (
        *("P0", "P1", "P3", "A", "A2g", "A2f", "Bg", "Bm", "C", "C2g", "C2m", "C2f"),
        "G",
    )
    listed = git(run.copy, "ls-files", "--", ".", ":!state", ":!.gitignore", ":!*.json")
    assert {path: run.read(path) for path in listed.splitlines()} == dict(work)
    if go_on is _headless_past_the_gates:
        uncommitted = _BY_A_KILLED_DRIVE
    elif not session:
        uncommitted = ()
    assert outcome.uncommitted == tuple(uncommitted)


@_both_ways
def test_an_uninterrupted_run_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, go_on, _STEPS)
    assert _landed(run) == [_planned(2), _FIXED, _PASSED]


# --- a cut at an agent ----------------------------------------------------------------------------


@dataclass(frozen=True)
class _At:
    """An agent of `steps`, before it wrote or after."""

    step: _Step
    wrote: bool
    steps: tuple[_Step, ...] = _STEPS

    @property
    def name(self) -> str:
        return f"{self.step}-{'wrote' if self.wrote else 'out'}"

    @property
    def before(self) -> tuple[_Step, ...]:
        return self.steps[: self.steps.index(self.step)]

    @property
    def left(self) -> tuple[_Step, ...]:
        return _again_from(self.step, wrote=self.wrote, steps=self.steps)

    @property
    def _answered(self) -> bool:
        return self.steps == _ANSWERED

    @property
    def _leftover(self) -> Mapping[str, str]:
        return _FIX_LEFT if self.step in _FIX_STEPS else _PLAN_LEFT

    @property
    def leaves(self) -> AgentAnswer:
        """The agent's answer, with the files no second run of it writes."""
        script = _script([*self.before, self.step], answered=self._answered)
        answer = script[_agent_of(self.step)][-1]
        return replace(answer, writes={**answer.writes, **self._leftover})

    @property
    def copies(self) -> dict[str, str]:
        """What the unit's earlier agents wrote and what this one left. The reviews stay."""
        written: dict[str, str] = {}
        if self.step == "fix-general":
            written |= _WRITES["fix-app"]
        elif self.step in ("check-0", "revise-0", "check-1"):
            draft = 2 if self.step == "check-1" else 1
            written |= _plan(draft, answered=self._answered).writes
        if self.wrote:
            written |= self.leaves.writes
        reviews = {fix_plan_review(n) for n in range(2)}
        return {path: text for path, text in written.items() if path not in reviews}

    def plans_left(self, go_on: _GoOn) -> Mapping[str, str]:
        """A headless drive leaves the finding where it is, and the plan's commit takes it."""
        stays = go_on is _headless and self.wrote and self.step not in _FIX_STEPS
        return _PLAN_LEFT if stays else {}

    def cuts_a_session(self, run: TaskPlanningRun, *, screens: int = 0) -> Action:
        """`screens` is the answers screened before the first agent of `steps` goes out."""
        script = _script(self.before, answered=self._answered)
        script.setdefault(_agent_of(self.step), []).append(self.leaves)
        cut = SessionCut(screens + len(self.before) + 1, self.wrote)
        action = drive_session(run, "task", answers_in_a_terminal(script), cut=cut)
        (handed,) = action.agents
        assert handed.return_file.exists() == self.wrote
        self._assert_cut(run)
        return action

    def kills_a_headless_drive(self, run: TaskPlanningRun) -> None:
        """A drive whose first agent is the first of `steps`."""
        run.script(_script(self.before, answered=self._answered))
        leaving = self.leaves.writes if self.wrote else {}
        run.drive_until_killed(HeadlessCut(_agent_of(self.step), leaving))
        self._assert_cut(run)

    def _assert_cut(self, run: TaskPlanningRun) -> None:
        assert _steps(run.started)[-len(self.before) - 1 :] == [*self.before, self.step]
        new = next(iter(self._leftover))
        assert run.exists(new) == self.wrote


_AGENTS: Final = tuple(_At(step, wrote) for step in _STEPS for wrote in (False, True))
_at_every_agent: Final = pytest.mark.parametrize("at", _AGENTS, ids=lambda at: at.name)


@_both_ways
@_at_every_agent
def test_a_session_cut_at_an_agent_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.cuts_a_session(run)
    _goes_on(
        run,
        go_on,
        at.left,
        landed=_landed_before(at.step),
        lost=[at.step],
        copies=at.copies,
        plans_left=at.plans_left(go_on),
    )


@_at_every_agent
def test_a_headless_drive_killed_at_an_agent_is_taken_up_by_a_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at.kills_a_headless_drive(run)
    _goes_on(
        run,
        _typed_again,
        at.left,
        landed=_landed_before(at.step),
        lost=[at.step],
        copies=at.copies,
        uncommitted=_BY_A_KILLED_DRIVE,
    )


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At commit `at`, the plan's, the fix's or `G`'s: `before` the tick, between the tick and the
    commit (`ticked`), or once it `landed`."""

    at: int
    when: str

    @property
    def name(self) -> str:
        return f"{('plan', 'fix', 'G')[self.at]}-{self.when}"

    @property
    def up_to(self) -> int:
        """How many agents returned by then."""
        return len(_PLAN_STEPS) if self.at == 0 else len(_STEPS)

    @property
    def fix_is_open(self) -> bool:
        return self.at == 1 and self.when != "landed"

    def plant_and_kill(self, run: TaskPlanningRun, *, headless: bool) -> None:
        landed = self.when == "landed"
        if self.at == 2:
            # The host ticks the entry itself, so its kill before the commit is one after the tick.
            run.kill_at_commit("ledger-flip", "G", landed=landed)
        else:
            number = 1 if self.at == 1 else None
            run.kill_at_commit("test_fix", number, landed=landed, ticked=self.when == "ticked", j=1)
        script = _script(_STEPS[: self.up_to])
        if headless:
            run.script(script)
            run.drive_until_killed()
        else:
            drive_session_until_killed(run, "task", answers_in_a_terminal(script))
        assert _steps(run.started) == list(_STEPS[: self.up_to])
        assert self._is_ticked(run) == (self.at > 0 and self.when != "before")

    def _is_ticked(self, run: TaskPlanningRun) -> bool:
        if self.at == 2:
            return "G" in marked(run.read(LEDGER), "x")
        return "1. [x] **Finding 1**" in run.read(fix_plan())


_KILLS: Final = (
    *(_Kill(0, when) for when in ("before", "landed")),
    *(_Kill(1, when) for when in ("before", "ticked", "landed")),
    *(_Kill(2, when) for when in ("ticked", "landed")),
)


@_both_ways
@_from_either
@pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)
def test_a_run_killed_at_a_commit_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant_and_kill(run, headless=was_headless)
    past = kill == _Kill(2, "landed") and go_on is _headless
    _goes_on(
        run,
        _headless_past_the_gates if past else go_on,
        # The plan's commit is made with no agent out: its walk stands at the commit.
        _FIX_STEPS if kill.fix_is_open else _STEPS[kill.up_to :],
        landed=kill.at + (kill.when == "landed"),
        copies=_BOTH_LAYERS if kill.fix_is_open else {},
        uncommitted=_BY_A_KILLED_DRIVE if was_headless else (),
        passed=_PASSED_AT_THE_START if kill == _Kill(2, "ticked") else _PASSED,
    )


# --- a cut during a round -------------------------------------------------------------------------

_MINE: Final = "MINE\n"
_runs_or_finished: Final = pytest.mark.parametrize(
    "finished", [False, True], ids=["runs-on", "finished"]
)


@_runs_or_finished
@pytest.mark.parametrize(
    ("go_on", "mine"),
    [(_typed_again, False), (_typed_again, True), (_headless, False)],
    ids=["typed-again", "typed-again-over-a-users-file", "headless-next"],
)
def test_a_round_a_session_was_cut_at_is_started_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn, mine: bool, finished: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, runs_on(), ends("pass"))
    if mine:
        run.write("mine.txt", _MINE)
    action = drive_session(run, "task", {}, cut=WaitCut(2))
    assert action.waiting_for == "task_round_1 is still running"
    if finished:
        run.finish_round("fail")
        # Without it the gate script would run the round again.
        assert run.exists(f"{_LANE}/{_ROUND_1}.commit") == (not mine)

    _goes_on(
        run,
        go_on,
        _STEPS,
        joined=None if finished else "fail",
        uncommitted=["?? mine.txt"] if mine else (),
    )
    assert not mine or run.read("mine.txt") == _MINE


def test_a_verdict_over_a_users_file_is_taken_again_after_a_cut_at_the_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.write("mine.txt", _MINE)
    at = _At("write", wrote=True)
    at.cuts_a_session(run)
    assert not run.exists(f"{_LANE}/{_ROUND_1}.commit")
    _goes_on(
        run,
        _typed_again,
        _STEPS,
        lost=["write"],
        copies=at.copies,
        uncommitted=["?? mine.txt"],
    )
    assert run.read("mine.txt") == _MINE


@_both_ways
@_runs_or_finished
def test_a_round_a_killed_headless_drive_left_is_started_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, finished: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, runs_on(kills_driver=True), ends("pass"))
    run.script({})
    run.drive_until_killed()
    if finished:
        run.finish_round("fail")
    _goes_on(
        run,
        go_on,
        _STEPS,
        joined=None if finished else "fail",
        uncommitted=_BY_A_KILLED_DRIVE,
    )


# --- a return handed back too late ----------------------------------------------------------------


@pytest.mark.parametrize("cut_at", ["agent", "round"])
def test_a_return_typed_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, cut_at: str
) -> None:
    if cut_at == "agent":
        run = _planted(tmp_path, monkeypatch)
        # The agent answered, so nothing but the other route refuses the call.
        action = _At("fix-app", wrote=True).cuts_a_session(run)
        _goes_on(run, _headless, _FIX_STEPS, landed=1, lost=["fix-app"])
    else:
        run = _planted(tmp_path, monkeypatch, runs_on(), ends("pass"))
        action = drive_session(run, "task", {}, cut=WaitCut(1))
        _goes_on(run, _headless, _STEPS, joined="fail")
    files = _files(run)

    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )

    assert _files(run) == files


# --- the stops ------------------------------------------------------------------------------------


def _signal(run: TaskPlanningRun, name: str) -> Path:
    path = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    path.parent.mkdir(exist_ok=True)
    return path


def _assert_stopped(run: TaskPlanningRun, action: Action, placed: Path, reason: str) -> None:
    """Then removes the file `placed`."""
    assert (action.kind, action.reason) == ("stopped", reason)
    assert action.go_on == f"Delete {placed}, then type {_TYPED} to go on."
    assert [path for path in (run.copy / _RETURN_FILES).rglob("*") if path.is_file()] == []
    placed.unlink()


@contextlib.contextmanager
def _worker_of_round_1(run: TaskPlanningRun, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A process that leads a group of its own, which the first `ps` on `PATH` lists as the round's
    worker. Something inside must end it with `SIGTERM`."""
    worker = subprocess.Popen(["sleep", "60"], start_new_session=True)
    listed = f"{worker.pid} {worker.pid} bash {run.copy}/bin/run-test-suite.sh {_ROUND_1}"
    ps = run.copy.parent / "ps" / "ps"
    ps.parent.mkdir()
    ps.write_text(f"#!/bin/sh\necho {shlex.quote(listed)}\n", encoding="utf-8")
    ps.chmod(0o755)
    monkeypatch.setenv("PATH", str(ps.parent), prepend=":")
    # A child that ended still counts as a group until it is waited for.
    waits = threading.Thread(target=worker.wait)
    waits.start()
    try:
        yield
        waits.join(_BOUNDED_WAIT_SECONDS)
        assert not waits.is_alive(), "nothing ended the round's worker"
        assert worker.returncode == -signal.SIGTERM
    finally:
        worker.kill()
        waits.join()


@_both_ways
@pytest.mark.parametrize(
    ("name", "reason"), [("STOP", "stop"), ("AUTONOMOUS_STOP", "kill-switch"), ("PAUSE", "pause")]
)
@pytest.mark.parametrize("between", [False, True], ids=["inside-a-call", "between-two-calls"])
def test_a_stop_placed_while_a_round_runs_asks_its_processes_to_end(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    between: bool,
    name: str,
    reason: str,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch, runs_on(), ends("fail"), ends("pass"))
    placed = _signal(run, name)
    with _worker_of_round_1(run, monkeypatch):
        if between:
            action = drive_session(run, "task", {}, while_waiting={1: placed.touch})
        else:
            with pytest.MonkeyPatch.context() as patch, _once_running(placed.touch):
                # The call's time is not up while the round runs.
                patch.setenv("PD_TERMINAL_CALL_SECS", "300")
                action = drive_session(run, "task", {})
    # The rest of the line depends on how fast the worker went.
    assert any(note.startswith(f"G: {name} during task_round_1: ") for note in action.notes)
    _assert_stopped(run, action, placed, reason)
    assert run.starts() == [_ROUND_1]
    # A round whose worker was ended no longer runs, and has no verdict.
    (run.copy / _LANE / f"{_ROUND_1}.running").unlink()

    _goes_on(run, go_on, _STEPS, starts=[_ROUND_1, *_ROUNDS])


def _stopped_by(run: TaskPlanningRun, name: str, reason: str, step: _Step) -> None:
    """Stops the run by a file placed while `step` is out, then removes the file."""
    placed = _signal(run, name)
    script = answers_in_a_terminal(_script(_STEPS))
    while_out = {_STEPS.index(step) + 1: placed.touch}
    action = drive_session(run, "task", script, while_out=while_out)
    _assert_stopped(run, action, placed, reason)


_FIRST_OF_EACH: Final = ("write", "fix-app")


@_both_ways
@pytest.mark.parametrize(
    ("name", "reason", "step"),
    [
        *(("STOP", "stop", step) for step in _FIRST_OF_EACH),
        *(("AUTONOMOUS_STOP", "kill-switch", step) for step in _FIRST_OF_EACH),
        # The plan has no commit to wait for before its review.
        ("PAUSE", "pause", "write"),
    ],
)
def test_a_stop_placed_while_an_agent_is_out_commits_nothing_of_its_step(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    reason: str,
    step: _Step,
    go_on: _GoOn,
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, name, reason, step)
    assert _steps(run.started) == list(_STEPS[: _STEPS.index(step) + 1])
    _goes_on(
        run,
        go_on,
        _again_from(step, wrote=True),
        landed=_landed_before(step),
        copies=_plan(1).writes if step == "write" else _WRITES[step],
    )


@_both_ways
def test_a_pause_placed_while_an_implementer_is_out_waits_for_the_fixs_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", "fix-app")
    assert _steps(run.started) == list(_STEPS)
    assert run.starts() == [_ROUND_1]
    _goes_on(run, go_on, (), landed=2)


@_both_ways
@pytest.mark.parametrize("step", _FIRST_OF_EACH)
def test_three_overloaded_returns_stop_the_run_and_the_step_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    at = _At(step, wrote=False)
    left = _FIX_LEFT if step in _FIX_STEPS else _plan(1).writes
    script = answers_in_a_terminal(_script(at.before))
    script.setdefault(_agent_of(step), []).extend([overload(left)] * 3)

    action = drive_session(run, "task", script)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    _goes_on(run, go_on, at.left, landed=_landed_before(step), lost=[step] * 3, copies=left)


# --- the questions --------------------------------------------------------------------------------


def _asked_and_asked_again(
    run: TaskPlanningRun,
    script: Mapping[str, list[ScriptedAnswer]],
    cause: str,
    *,
    n: int = 1,
    while_out: Mapping[int, Callable[[], None]] | None = None,
    while_waiting: Mapping[int, Callable[[], None]] | None = None,
) -> None:
    """The session ends at question `n`, unanswered, and the command typed again asks it once more
    with nothing driven."""
    question, answer = (run.copy / PAIRS / f"{name}_{n}.md" for name in ("question", "answer"))
    action = drive_session(run, "task", script, while_out=while_out, while_waiting=while_waiting)
    assert (action.kind, action.questions) == ("ask", ((question, answer),))
    assert cause in question.read_text(encoding="utf-8")

    files, started = _files(run), len(run.started)
    again = drive_session(run, "task", {})
    assert (again.kind, again.questions) == ("ask", ((question, answer),))
    assert len(run.started) == started
    assert _files(run) == files


@dataclass(frozen=True)
class _Question:
    """`before` is the agents that return as they should, and `asks` the answer of the one that does
    not. The other fields are `_goes_on`'s."""

    name: str
    cause: str
    left: tuple[_Step, ...]
    script: _Answers = field(default_factory=dict)
    rounds: tuple[LauncherStep, ...] = ()
    landed: int = 0
    more: tuple[_Landed, ...] = ()
    copies: Mapping[str, str] = field(default_factory=dict)
    writer_answered: bool = False
    failed: int = 1


_QUESTIONS: Final = (
    _Question(
        "a-refused-round",
        "run-test-suite.sh: no space left",
        _STEPS,
        rounds=(refuse("no space left"), ends("fail"), ends("pass")),
    ),
    _Question(
        "the-writers",
        "## Q1 — Which suite owns the flake?",
        _STEPS,
        {FIX_PLAN_WRITER: [asks("Which suite owns the flake?")]},
    ),
    _Question(
        "the-writers-blocker",
        "\n> No log.\n",
        _STEPS,
        {FIX_PLAN_WRITER: [blocks("No log.")]},
    ),
    _Question(
        "nothing-to-fix",
        "nothing on the test fix plan is the branch's to fix",
        _ANSWERED,
        {FIX_PLAN_WRITER: [writes_fix_plan()]},
        more=(_NOTHING_TO_FIX,),
        writer_answered=True,
    ),
    _Question(
        "the-reviewers-blocker",
        "\n> No index.\n",
        _STEPS,
        {FIX_PLAN_WRITER: [_plan(1)], ARCHITECTURE_REVIEWER: [blocks("No index.")]},
        copies=_plan(1).writes,
    ),
    _Question(
        "a-fifth-failed-review",
        f"Latest findings file: `{fix_plan_review(4)}`",
        ("write", "check-5", *_FIX_STEPS),
        {
            FIX_PLAN_WRITER: [_plan(1)] * 5,
            ARCHITECTURE_REVIEWER: [checks_fix_plan(n, passed=False) for n in range(5)],
        },
        copies=_plan(1).writes,
        failed=5,
    ),
    _Question(
        "the-implementers-blocker",
        "\nWhich log?\n",
        _FIX_STEPS,
        {
            **_script(_PLAN_STEPS),
            IMPLEMENTER: [
                implements(_WRITES["fix-app"]),
                implements(_FIX_LEFT, outcome="blocker", blocker="Which log?"),
            ],
        },
        landed=1,
        copies={**_WRITES["fix-app"], **_FIX_LEFT},
    ),
)


@_both_ways
@pytest.mark.parametrize("asked", _QUESTIONS, ids=lambda asked: asked.name)
def test_a_question_left_open_is_asked_again_until_it_is_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, asked: _Question, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, *asked.rounds)
    _asked_and_asked_again(run, answers_in_a_terminal(asked.script), asked.cause)

    run.answer(1, "The shared one.\n")
    _goes_on(
        run,
        go_on,
        asked.left,
        landed=asked.landed,
        more=asked.more,
        copies=asked.copies,
        first=[_SCREENED],
        consumed="1",
        writer_answered=asked.writer_answered,
        failed=asked.failed,
    )


@pytest.mark.parametrize(
    ("was_headless", "go_on"),
    [(False, _typed_again), (False, _headless), (True, _typed_again)],
    ids=["session-typed-again", "session-headless-next", "headless-typed-again"],
)
@pytest.mark.parametrize(
    "at",
    [_At("answer", False, _ANSWERED), _At("answer", True, _ANSWERED)],
    ids=lambda at: at.name,
)
def test_a_run_cut_at_the_writer_with_an_answer_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    drive_session(run, "task", answers_in_a_terminal({FIX_PLAN_WRITER: [writes_fix_plan()]}))
    run.answer(1, "Fix the first failure here.\n")
    if was_headless:
        at.kills_a_headless_drive(run)
    else:
        at.cuts_a_session(run, screens=1)

    # The answer is screened once, and the writer gets it again.
    _goes_on(
        run,
        go_on,
        at.left,
        more=[_NOTHING_TO_FIX, _SCREENED],
        lost=["answer"],
        copies=at.copies,
        uncommitted=_BY_A_KILLED_DRIVE if was_headless else (),
        consumed="1",
        writer_answered=True,
        plans_left=at.plans_left(go_on),
    )


@_both_ways
def test_a_fifth_failed_round_is_asked_about_until_it_ran_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    closed = "# Test fixes\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
    closed += "1. [x] **Finding 1** — fix _(layer: general)_\n"
    plans = {fix_plan(j): closed for j in range(1, 5)}
    run = _planted(tmp_path, monkeypatch, work=plans)
    _asked_and_asked_again(run, {}, "the gates failed at the round cap of 5")

    # The verdict is the file the question names, and the other route's is its commit.
    for suffix in ("verdict", "commit"):
        (run.copy / _LANE / f"{_ROUND_5}.{suffix}").unlink()
    run.answer(1, "The machine is back.\n")
    go_on(run, {}, "consumed: 1\n", None)

    assert run.starts() == [_ROUND_5, _ROUND_5]
    assert _landed(run) == [_SCREENED, _PASSED]
    assert _steps(run.started) == []
    assert outcome_of(run).uncommitted == ()


_COMMITS: Final = ("plan", "fix", "G")
_at_every_commit: Final = pytest.mark.parametrize("at", [0, 1, 2], ids=_COMMITS)


def _asked_at_a_commit(run: TaskPlanningRun, at: int, fault: Callable[[], None], cause: str) -> int:
    """Brings `fault` about right before commit `at`, and returns how many agents went out."""
    up_to = len(_PLAN_STEPS) if at == 0 else len(_STEPS)
    script = answers_in_a_terminal(_script(_STEPS[:up_to]))

    def passes_with_the_fault() -> None:
        fault()
        run.finish_round("pass", j=2)

    if at == 2:
        waiting = {1: passes_with_the_fault}
        _asked_and_asked_again(run, script, cause, while_waiting=waiting)
    else:
        _asked_and_asked_again(run, script, cause, while_out={up_to: fault})
    return up_to


def _rounds_up_to(at: int) -> tuple[LauncherStep, ...]:
    return ends("fail"), runs_on() if at == 2 else ends("pass")


def _past(go_on: _GoOn, at: int) -> _GoOn:
    """With `G` ticked, the `STOP` that ends a headless drive would come before the gates' row."""
    return _headless_past_the_gates if at == 2 and go_on is _headless else go_on


@_both_ways
@_at_every_commit
def test_a_refused_commit_is_made_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, *_rounds_up_to(at))
    up_to = _asked_at_a_commit(run, at, run.refuse_commits, "this commit is refused")

    run.refuse_commits(False)
    run.answer(1, "Try again.\n")
    # What the agents left is committed as it is, so none of them goes out again. The tick of `G`,
    # made before the refusal, is in the ledger the start commits.
    _goes_on(
        run,
        _past(go_on, at),
        _STEPS[up_to:],
        landed=at,
        first=[_PASSED_AT_THE_START, _SCREENED] if at == 2 else [_SCREENED],
        consumed="1",
        passed=None if at == 2 else _PASSED,
    )


@_both_ways
@_at_every_commit
def test_a_held_push_is_asked_about_until_it_goes_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch, *_rounds_up_to(at))
    up_to = _asked_at_a_commit(run, at, run.hold_pushes, _WORKFLOW)
    # Answered with nothing pushed.
    run.answer(1, "It is pushed.\n")
    _asked_and_asked_again(run, answers_in_a_terminal({}), _WORKFLOW, n=2)

    run.hold_pushes(False)
    run.answer(2, "It is pushed now.\n")
    _goes_on(
        run,
        _past(go_on, at),
        _STEPS[up_to:],
        landed=at + 1,
        more=[_SCREENED],
        first=[_SCREENED],
        # The held push's answer is used at the start, the gates' own one by their row.
        consumed="2 1",
    )


@_both_ways
def test_a_workflow_change_is_asked_about_until_it_is_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    cause = (
        f"workflow park point: {fix_plan_finding(1)} → "
        "### Workflow change (applied by hand) is not on the branch tip"
    )
    waits = implements(outcome="blocker", blocker=cause)
    script = {**_script(_PLAN_STEPS), IMPLEMENTER: [waits]}
    _asked_and_asked_again(run, answers_in_a_terminal(script), cause)
    # Answered with the change not there.
    run.answer(1, "It is pushed.\n")
    _asked_and_asked_again(run, answers_in_a_terminal({IMPLEMENTER: [waits]}), cause, n=2)

    run.write(_WORKFLOW, "on: push\n")
    commit(run.copy, [run.copy / _WORKFLOW], "ci: Add the job")
    run.answer(2, "It is pushed now.\n")
    lands = implements(outcome="park_point_landed", cause="0a1b2c3 ci: Add the job")
    _goes_on(
        run,
        go_on,
        _FIX_STEPS,
        landed=1,
        more=[_SCREENED, _Landed("ci: Add the job", (_WORKFLOW,))],
        first=[_SCREENED],
        consumed="1 2",
        script={IMPLEMENTER: [lands, implements(_WRITES["fix-general"])]},
        fix=replace(_FIXED, files=("code.txt", fix_plan())),
        work={_WORKFLOW: "on: push\n", "base.txt": "base\n", "code.txt": "code\n"},
    )


# --- a run whose gates have passed ----------------------------------------------------------------


def test_a_passed_run_started_again_leaves_a_later_steps_files_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, _typed_again, _STEPS)
    later = {
        "code.txt": "changed by a later step\n",
        "later.txt": "a new file of it\n",
        "state/branch_statistics/feat_x_statistics.md": "# Statistics, half written\n",
        fix_plan(): run.read(fix_plan()) + "\nA note.\n",
    }
    for relative, text in later.items():
        run.write(relative, text)
    files, started = _files(run), len(run.started)

    action = drive_session(run, "task", {})

    assert (action.kind, action.next_entry) == ("done", "Ds")
    assert _files(run) == files
    assert len(run.started) == started
    assert run.starts() == list(_ROUNDS)
