"""The rule this file exists to enforce: the gates of a user-review round cut at any step go on when
the round is started again, whichever way it ran before and runs next. No committed plan or fix and
no gate round is done again, an interrupted step is done again as a whole, and nothing an
interrupted agent left is in the commit of another step.

Every run starts at a round with every entry up to `R4` resolved. Gate round 1 fails, its test fix
plan fails its first review and has one finding over two layers, each reviewed, and gate round 2
passes. The points the round is cut at:
- each agent, before it wrote and after: a session, taken up both ways, and a headless drive, taken
  up by a session. So is the writer with an answer. The one that is cut also leaves files that no
  second run writes. A session puts them back and keeps a copy, but for a review file, which stays;
- the third attempt at the fix's second layer, whose first two reviews failed, at its implementer
  and at its reviewer, in all four orders of the two routes. The fix starts again from its first
  layer, and the failed reviews are in its commit and count towards the limit of five;
- a gate round, while it runs and once it finished, on either route, also over a file of the user's;
- a process killed at the commit of the plan, of its fix and of `RG`, before the tick, between the
  tick and the commit, and right after the commit landed, in all four orders. The plan's commit has
  no tick, and the host ticks `RG` before it asks for the commit.
A return handed back after a headless drive went on is refused with nothing changed.

The stops, each with its `go_on:` line, then continued both ways:
- STOP, the kill switch and PAUSE while a gate round runs, inside a call and between two: a real
  process listed as the round's worker gets `SIGTERM`, and that round alone is started again;
- STOP and the kill switch while an agent is out: its return is taken, nothing is committed, and the
  step is done again. After the review that passes the plan only the plan's commit is left, and it
  is made as it is. PAUSE does the same to the plan, and waits for the commit of a fix;
- three overloaded returns.
The questions left unanswered when the session ended, asked again with nothing driven, then answered
and continued both ways: those of the four agents, a plan with nothing to fix, a fifth failed review
of the plan and of a layer, a gate script that refuses, a fifth failed round, a refused commit, a
held push and a workflow change.

Every case ends with the plans, fixes, ticks, ledger marks and commits of the uninterrupted round.
These differences are allowed, and each is asserted:
- a commit a question adds;
- the review files an interrupted plan or fix adds to its commit: a review file is kept, and the
  next review takes the next number.
What a headless drive does otherwise than a session, each asserted as it is today:
- a finding file an interrupted plan agent left stays in the plan's folder, and is in that plan's
  commit: such a drive puts nothing of the plan's back;
- once the blocker of a fix's implementer or layer reviewer is answered, the fix is made again over
  the files the blocked attempt left, and they are in its commit;
- what it puts back it keeps no copy of;
- the observations of a killed drive stay uncommitted until the next headless drive, and a session
  leaves them alone while `R5o` is open.

A drive of either route is ended by a `STOP` once `RG` is committed. One that finds it committed is
not: a headless drive is killed at the statistics, and a session finds the statistics and the
observations resolved and ends at `next: R5c`.

The runs are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every
expected value is a literal written from the task plan's rules, the graph and the commit-message
policy, never taken from the output of the code under test, and no case asserts a duration.

Deliberately not covered:
- A change of the user's own, but for a file that stands beside a gate round.
- A headless drive cut at an agent and taken up by a headless one, but for the failed reviews.
- What the gates send each agent and ask in each question:
  `test_terminal_review_gates_agreement.py`.
- The order in which a halt looks for the round's processes: `test_gate_round.py`.
- The planning, fixes and UI-test plan update of a round, each in its own interruptions suite.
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
from fix_plan_drive_run import LEDGER, PAIRS, Cut
from round_fixtures import FAIL_BODY, PASS_BODY, commit, git
from round_planning_run import (
    LAYER_REVIEWER,
    GateCommit,
    RoundPlanningRun,
    gate_key,
    outcome_of,
    reviews_test_fix,
)
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    FIX_PLAN_WRITER,
    IMPLEMENTER,
    OBSERVATIONS,
    STATISTICS_WRITER,
    AgentAnswer,
    Finding,
    answers_in_a_terminal,
    asks,
    blocks,
    checks_fix_plan,
    implements,
    marked,
    set_aside_copies,
    writes_fix_plan,
    writes_no_statistics,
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

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_LANE: Final = "state/test_run_logs/feat_x"
_RETURN_FILES: Final = "state/scratch/flow-walker-feat_x"
_ROUND_1: Final = "review_1_round_1"
_ROUND_5: Final = "review_1_round_5"
_ROUNDS: Final = (_ROUND_1, "review_1_round_2")
_INDEX: Final = "state/test_fix_plans/feat_x_review_1_round_1.md"
_FINDING: Final = "state/test_fix_plans/feat_x_review_1_round_1/finding_{k}.md"
_PLAN_REVIEW: Final = "state/test_fix_plan_reviews/feat_x_review_1_round_1/review_{n}.md"
_FIX_REVIEW: Final = "state/test_fix_point_reviews/feat_x_review_1_round_1/item_1/review_{n}.md"
_WORKFLOW: Final = ".github/workflows/ci.yml"
_KEY: Final = gate_key()
_FIX: Final = Finding(1, "fix", ("app", "general"))
_BOUNDED_WAIT_SECONDS: Final = 30.0

# An agent handed out: `write` is the plan's writer, `answer` that writer with the answer to
# question 1, `check-0` the plan's first review, `revise-0` the writer after that review, `fix-app`
# the implementer of finding 1 for the layer `app`, `again-app` that implementer after a failed
# review, and `review-app-0` the review of that layer that is the fix's number 0.
_Step: TypeAlias = str
_PLAN_STEPS: Final[tuple[_Step, ...]] = ("write", "check-0", "revise-0", "check-1")


def _fix_steps(reviews: int = 0) -> tuple[_Step, ...]:
    """The agents of the whole fix, which has `reviews` review files already."""
    return "fix-app", f"review-app-{reviews}", "fix-general", f"review-general-{reviews + 1}"


_FIX_STEPS: Final = _fix_steps()
# The agents an uninterrupted round hands out, in order.
_STEPS: Final = (*_PLAN_STEPS, *_FIX_STEPS)
# Those once a plan with nothing to fix is answered.
_ANSWERED: Final[tuple[_Step, ...]] = ("answer", *_STEPS[1:])

_WRITES: Final[Mapping[str, Mapping[str, str]]] = {
    "app": {"src/code.txt": "code in app\n"},
    "general": {"code.txt": "code\n"},
}
_BOTH_LAYERS: Final = {**_WRITES["app"], **_WRITES["general"]}
# What an agent leaves that no second run of it writes: one of the plan's a finding, and one of a
# fix's a new file and a change of a committed one.
_PLAN_LEFT: Final = {_FINDING.format(k=2): "### 2. left behind\n"}
_FIX_LEFT: Final = {"left.txt": "left behind\n", "src/a.py": "half done\n"}
_WORK_FILES: Final = {"src/a.py": "a = 1\n", **_BOTH_LAYERS}


# --- the commits, as literals ---------------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked and the one before it does not."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress R0 for feat_x", (LEDGER,))
_NOTHING_TO_FIX: Final = _Landed("chore: add code review for feat_x", (_INDEX,))
_PASSED: Final = _Landed("chore: Flow progress RG for feat_x", (LEDGER,), ("RG",))
_FIX_SUBJECT: Final = "fix: Test fix 1 — fix"


def _planned(checked: int, *left: str) -> _Landed:
    """`checked` is how many reviews the plan has, and `left` the files an agent left in it."""
    reviews = (_PLAN_REVIEW.format(n=n) for n in range(checked))
    files = (_INDEX, _FINDING.format(k=1), *reviews, *left)
    return _Landed("chore: add code review for feat_x", tuple(sorted(files)))


def _fixed(reviews: int, work: Sequence[str]) -> _Landed:
    files = (*work, *(_FIX_REVIEW.format(n=n) for n in range(reviews)), _INDEX)
    return _Landed(_FIX_SUBJECT, tuple(sorted(files)))


# --- the agents -----------------------------------------------------------------------------------


def _step(session: Session) -> _Step:
    """Read from the prompt, so an agent started for another unit is another step."""
    prompt = session.prompt
    if session.agent in (IMPLEMENTER, LAYER_REVIEWER):
        assert _FINDING.format(k=1) in prompt, prompt
        layer = re.search(r"^layer: (\S+)$", prompt, re.M)
        assert layer is not None, prompt
        if session.agent == IMPLEMENTER:
            return f"{'again' if prompt.startswith('Fix 1. fix per ') else 'fix'}-{layer[1]}"
        number = re.search(r"^iteration: (\d+)$", prompt, re.M)
        assert number is not None, prompt
        return f"review-{layer[1]}-{number[1]}"
    if session.agent == ARCHITECTURE_REVIEWER:
        found = re.fullmatch(
            rf"story_path: {re.escape(_INDEX)}\n.*\niteration: (\d+)", prompt, re.S
        )
        assert found is not None, prompt
        return f"check-{found[1]}"
    assert session.agent == FIX_PLAN_WRITER, session
    failed = re.match(
        rf"Revise the test fix plan at {re.escape(_INDEX)} per .*/review_(\d+)\.md\.", prompt
    )
    if failed is not None:
        return f"revise-{failed[1]}"
    assert f" Output: {_INDEX}." in prompt, prompt
    return "answer" if " Park answer: " in prompt else "write"


def _steps(sessions: Sequence[Session]) -> list[_Step]:
    """All but an answer's screen."""
    return [_step(each) for each in sessions if each.agent != SCREEN_REVIEWER]


def _is_of_the_fix(step: _Step) -> bool:
    return step.startswith(("fix-", "again-", "review-"))


def _agent_of(step: _Step) -> str:
    if step.startswith("review-"):
        return LAYER_REVIEWER
    if _is_of_the_fix(step):
        return IMPLEMENTER
    return ARCHITECTURE_REVIEWER if step.startswith("check-") else FIX_PLAN_WRITER


def _number(step: _Step) -> int:
    return int(step.rpartition("-")[2])


def _plan(draft: int, *, answered: bool = False) -> AgentAnswer:
    """With `answered`, one that used the answer to question 1."""
    return writes_fix_plan([_FIX], draft=draft, used=[1] if answered else [], gate_key=_KEY)


def _review(step: _Step, *, passed: bool = True) -> AgentAnswer:
    """A failed review of a fix over two layers names its own in its title."""
    _, layer, n = step.split("-")
    return reviews_test_fix(1, int(n), passed=passed, layer=None if passed else layer)


def _script(
    steps: Sequence[_Step], *, answered: bool = False, failing: Sequence[_Step] = ()
) -> dict[str, list[AgentAnswer]]:
    """The agents' answers for `steps`. The plan's first review fails draft 1 and every later one
    passes draft 2, so a plan written again after a kept review is draft 2 at once. `failing` is the
    layer reviews that fail."""
    rechecked = "check-0" not in steps and any(each.startswith("check-") for each in steps)
    script: dict[str, list[AgentAnswer]] = {}
    for step in steps:
        if step.startswith("review-"):
            answer = _review(step, passed=step not in failing)
        elif _is_of_the_fix(step):
            answer = implements(_WRITES[step.partition("-")[2]])
        elif step.startswith("check-"):
            answer = checks_fix_plan(_number(step), passed=_number(step) > 0, gate_key=_KEY)
        else:
            draft = 2 if rechecked or step == "revise-0" else 1
            answer = _plan(draft, answered=answered)
        script.setdefault(_agent_of(step), []).append(answer)
    return script


def _again_from(step: _Step, *, wrote: bool, steps: Sequence[_Step] = _STEPS) -> tuple[_Step, ...]:
    """The agents still to go out once `step` was cut: its unit's from the first one. A reviewer
    that wrote its file keeps it, so the next one has the next number."""
    done = steps[: steps.index(step) + wrote]
    if _is_of_the_fix(step):
        return _fix_steps(sum(each.startswith("review-") for each in done))
    checked = sum(each.startswith("check-") for each in done)
    return tuple(steps) if checked == 0 else (steps[0], f"check-{checked}", *_FIX_STEPS)


def _landed_before(step: _Step) -> int:
    """How many of the commits there are when `step` goes out."""
    return int(_is_of_the_fix(step))


def _is_a_review(path: str) -> bool:
    return "_reviews/" in path


# --- the planted round ----------------------------------------------------------------------------


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *rounds: LauncherStep,
    work: Mapping[str, str] | None = None,
) -> RoundPlanningRun:
    """With no `rounds`, the first one fails and the second one passes."""
    run = RoundPlanningRun(tmp_path, monkeypatch, layers=True)
    run.restore_at_start()
    for relative, text in (work or {}).items():
        run.write(relative, text)
    if work:
        run.commit(*work)
    run.plant_updated()
    run.gates(*(rounds or (ends("fail"), ends("pass"))))
    return run


def _landed(run: RoundPlanningRun) -> list[_Landed]:
    """The commits after the planted ones. Those of a headless drive's observations are not among
    them."""
    landed, before = [], set[str]()
    for each in outcome_of(run).commits:
        entries = () if each.ledger is None else marked(each.ledger, "x")
        ticked = tuple(entry for entry in entries if entry not in before)
        assert each.ledger is None or before <= set(entries), f"{each.subject} takes a tick back"
        before.update(ticked)
        landed.append(_Landed(each.subject, each.files, ticked))
        assert each.body == "", each.subject
    return [each for each in landed if each.subject != "fixture"]


def _shas(run: RoundPlanningRun) -> list[str]:
    return git(run.copy, "log", "--reverse", "--format=%H").splitlines()


def _files(run: RoundPlanningRun) -> dict[str, bytes]:
    """Every file of the run copy outside `.git`, and `HEAD`."""
    files = {
        path.relative_to(run.copy).as_posix(): path.read_bytes()
        for path in run.copy.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(run.copy).parts
    }
    # `run` clears the terminal record, an aid no answer depends on, and takes its lock.
    record = "state/.flow_walker_state/terminal_runs/feat_x.json"
    for path in (record, f"{record}.lock"):
        files.pop(path, None)
    return {**files, "HEAD": git(run.copy, "rev-parse", "HEAD").encode()}


# --- going on, and the end every case shares ------------------------------------------------------

_Answers: TypeAlias = Mapping[str, Sequence[AgentAnswer]]
# Takes the run, the agents' answers, the line a headless drive prints of the answers it used, and
# how the round this start finds running ends, once it was found.
_GoOn: TypeAlias = Callable[[RoundPlanningRun, _Answers, str, Verdict | None], None]


def _finishes(run: RoundPlanningRun, verdict: Verdict) -> Callable[[], None]:
    return lambda: run.finish_round(verdict)


def _typed_again(
    run: RoundPlanningRun, script: _Answers, _consumed: str, joined: Verdict | None
) -> None:
    waiting = {} if joined is None else {1: _finishes(run, joined)}
    answers = answers_in_a_terminal(script)
    over = _PASSED in _landed(run)
    if over:
        run.resolve_closing_steps()
    with contextlib.nullcontext() if over else run.stops_after("RG"):
        action = drive_session(run, "user_review", answers, while_waiting=waiting)
    asked = [question.read_text(encoding="utf-8") for question, _ in action.questions]
    end = ("done", None, "R5c") if over else ("stopped", "stop", None)
    assert (action.kind, action.reason, action.next_entry) == end, "\n".join(asked)


def _headless(
    run: RoundPlanningRun, script: _Answers, consumed: str, joined: Verdict | None
) -> None:
    if _PASSED in _landed(run):
        _goes_past_the_gates(run)
        return
    run.script(script)
    with contextlib.nullcontext() if joined is None else _once_running(_finishes(run, joined)):
        answered = run.drive_headless(until="RG")
    assert answered == (3, f"stopped: stop\n{consumed}", "")


def _goes_past_the_gates(run: RoundPlanningRun) -> None:
    """Nothing stops a drive that finds `RG` committed before the statistics, so it is killed once
    their writer is out, the first agent it starts. That session is taken out of `started`."""
    at = len(run.started)
    run.script({STATISTICS_WRITER: [writes_no_statistics("the drive is killed")]})
    run.drive_until_killed(Cut(STATISTICS_WRITER.partition(":")[2]))
    after = [each for each in run.started[at:] if each.agent != SCREEN_REVIEWER]
    assert [each.agent for each in after] == [STATISTICS_WRITER]
    run.started.remove(after[0])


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
        _INDEX: (
            f"# Test fixes\n\nDraft 2.\n{used}\n### 1. fix\n"
            "\n## Phase 2 Readiness — Ordered Fix List\n\n"
            "1. [x] **Finding 1** — fix _(layer: app, general)_\n"
        ),
        _FINDING.format(k=1): "### 1. fix\n\nDraft 2.\n",
        **{
            _PLAN_REVIEW.format(n=n): FAIL_BODY if n < failed else PASS_BODY for n in range(checked)
        },
    }


def _goes_on(
    run: RoundPlanningRun,
    go_on: _GoOn,
    left: Sequence[_Step],
    *,
    landed: int = 0,
    more: Sequence[_Landed] = (),
    lost: Sequence[_Step] = (),
    killed_headless: bool = False,
    copies: Mapping[str, str] | None = None,
    uncommitted: Sequence[str] = (),
    first: Sequence[_Landed] = (),
    consumed: str = "",
    writer_answered: bool = False,
    starts: Sequence[str] = _ROUNDS,
    joined: Verdict | None = None,
    script: _Answers | None = None,
    failed: int = 1,
    failed_fix_reviews: Mapping[int, str] | None = None,
    plans_left: Mapping[str, str] | None = None,
    fix_left: Mapping[str, str] | None = None,
    fix_work: Mapping[str, str] = _BOTH_LAYERS,
    work: Mapping[str, str] = _WORK_FILES,
) -> None:
    """Goes on to the tick of `RG`, and holds the end against the uninterrupted round's.

    - `left` is the agents still to go out, and `script` their answers where they are not their own.
    - `landed` is how many of the plan's, the fix's and `RG`'s commits there are, and `more` the
      commits after them.
    - `first` is the commits this start makes before the others, such as an answer's screen.
    - `lost` is the last agents started, whose returns the host never took.
    - `killed_headless` is whether a killed headless drive left its observations uncommitted.
    - `copies` is what a session keeps of the interrupted step, and `uncommitted` what it leaves.
    - `consumed` is the answers a headless drive says it used, and `writer_answered` whether
      question 1 is one the plan names.
    - `starts` is every round started, before and after, and `joined` ends the one still running.
    - `failed` is how many of the plan's reviews failed, `failed_fix_reviews` the layer of each
      failed review of the fix by its number.
    - `plans_left` is what an interrupted agent left in the plan's commit, `fix_left` in the fix's.
    - `fix_work` is the fix's own files, and `work` every committed file outside the state
      directory, the configuration left out."""
    started = _steps(run.started)
    assert started[len(started) - len(lost) :] == list(lost)
    every = [*started, *left]
    checked = 1 + max(_number(each) for each in every if each.startswith("check-"))
    reviewed = 1 + max(_number(each) for each in every if each.startswith("review-"))
    kept, added = dict(plans_left or {}), dict(fix_left or {})
    whole = [_planned(checked, *kept), _fixed(reviewed, (*fix_work, *added)), _PASSED]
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
    assert subjects.count(_FIX_SUBJECT) == 1
    assert subjects.count("chore: Flow progress RG for feat_x") == 1

    outcome = outcome_of(run)
    gates = {path: text for path, text in outcome.files.items() if "/test_fix_" in path}
    of_layers = failed_fix_reviews or {}
    fix_reviews = {
        _FIX_REVIEW.format(n=n): (
            f"# {of_layers[n]} review — finding 1 — iteration {n}\n\n{FAIL_BODY}"
            if n in of_layers
            else PASS_BODY
        )
        for n in range(reviewed)
    }
    assert gates == {
        **_gate_files(checked, failed, answered=writer_answered),
        **fix_reviews,
        **kept,
    }
    closed = ("R5s", "R5o") if session and _PASSED in made else ()
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RG", *closed)
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")
    listed = git(run.copy, "ls-files", "--", ".", ":!state", ":!.gitignore", ":!*.json")
    held = {path: run.read(path) for path in listed.splitlines()}
    assert held == {**work, **added}
    # A killed drive's observations stay uncommitted, and a session leaves them alone. The headless
    # drive that finds `RG` committed is killed here too, and the session that does finds `R5o`
    # resolved, so it commits the observations that are left.
    unobserved = killed_headless and _PASSED not in made if session else _PASSED in made
    observed = [f"?? {OBSERVATIONS}"] if unobserved else []
    assert outcome.uncommitted == (*uncommitted, *observed)


@_both_ways
def test_an_uninterrupted_round_ends_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _goes_on(run, go_on, _STEPS)
    assert _landed(run) == [_planned(2), _fixed(2, tuple(_BOTH_LAYERS)), _PASSED]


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
    def leftover(self) -> Mapping[str, str]:
        return _FIX_LEFT if _is_of_the_fix(self.step) else _PLAN_LEFT

    @property
    def leaves(self) -> AgentAnswer:
        """The agent's answer, with the files no second run of it writes."""
        script = _script([*self.before, self.step], answered=self._answered)
        answer = script[_agent_of(self.step)][-1]
        return replace(answer, writes={**answer.writes, **self.leftover})

    @property
    def copies_before(self) -> dict[str, str]:
        """What the unit's earlier agents wrote. The reviews stay."""
        if _is_of_the_fix(self.step):
            layers = [each.partition("-")[2] for each in self.before if each.startswith("fix-")]
            return {path: text for layer in layers for path, text in _WRITES[layer].items()}
        if self.step == self.steps[0]:
            return {}
        return dict(_plan(2 if self.step == "check-1" else 1, answered=self._answered).writes)

    @property
    def copies(self) -> dict[str, str]:
        written = {**self.copies_before, **(self.leaves.writes if self.wrote else {})}
        return {path: text for path, text in written.items() if not _is_a_review(path)}

    def plans_left(self, go_on: _GoOn) -> Mapping[str, str]:
        """A headless drive leaves the finding where it is, and the plan's commit takes it."""
        stays = go_on is _headless and self.wrote and not _is_of_the_fix(self.step)
        return _PLAN_LEFT if stays else {}

    def cuts_a_session(self, run: RoundPlanningRun, *, screens: int = 0) -> Action:
        """`screens` is the answers screened before the first agent of `steps` goes out."""
        script = _script(self.before, answered=self._answered)
        script.setdefault(_agent_of(self.step), []).append(self.leaves)
        cut = SessionCut(screens + len(self.before) + 1, self.wrote)
        action = drive_session(run, "user_review", answers_in_a_terminal(script), cut=cut)
        (handed,) = action.agents
        assert handed.return_file.exists() == self.wrote
        self._assert_cut(run)
        return action

    def kills_a_headless_drive(self, run: RoundPlanningRun) -> None:
        """A drive whose first agent is the first of `steps`."""
        run.script(_script([*self.before, self.step], answered=self._answered))
        agent = _agent_of(self.step)
        call = 1 + sum(_agent_of(each) == agent for each in self.before)
        leaving = self.leaves.writes if self.wrote else {}
        run.drive_until_killed(Cut(agent.partition(":")[2], call, leaving))
        self._assert_cut(run)

    def _assert_cut(self, run: RoundPlanningRun) -> None:
        assert _steps(run.started)[-len(self.before) - 1 :] == [*self.before, self.step]
        assert run.exists(next(iter(self.leftover))) == self.wrote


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
        killed_headless=True,
        copies=at.copies,
    )


# --- failed reviews made before the cut -----------------------------------------------------------

# The second layer's first two reviews failed, and its third attempt is under way.
_TWICE_FAILED: Final[tuple[_Step, ...]] = (
    *("fix-app", "review-app-0", "fix-general", "review-general-1"),
    *("again-general", "review-general-2", "again-general"),
)
_FAILED_TWICE: Final = ("review-general-1", "review-general-2")


def _cut_after_failed_reviews(
    run: RoundPlanningRun, cut_at: str, *, headless: bool, failing: bool = False
) -> int:
    """Cuts the round at the third attempt's `implementer` or, once that one returned, at its
    `reviewer`, either once it wrote, and returns how many review files there are. With `failing`
    that reviewer's file says that the review failed."""
    third = "review-general-3"
    steps = (*_PLAN_STEPS, *_TWICE_FAILED, *([third] if cut_at == "reviewer" else []))
    failed = (*_FAILED_TWICE, *([third] if failing else []))
    script = _script(steps, failing=failed)
    agent = _agent_of(steps[-1])
    last = script[agent][-1]
    script[agent][-1] = replace(last, writes={**last.writes, **_FIX_LEFT})
    if headless:
        run.script(script)
        cut = Cut(agent.partition(":")[2], len(script[agent]), script[agent][-1].writes)
        run.drive_until_killed(cut)
    else:
        session = SessionCut(len(steps), wrote=True)
        drive_session(run, "user_review", answers_in_a_terminal(script), cut=session)
    assert _steps(run.started) == list(steps)
    return 4 if cut_at == "reviewer" else 3


_at_either_agent: Final = pytest.mark.parametrize("cut_at", ["implementer", "reviewer"])


@_both_ways
@_from_either
@_at_either_agent
def test_a_fix_with_failed_reviews_starts_again_from_its_first_layer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, cut_at: str, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    reviews = _cut_after_failed_reviews(run, cut_at, headless=was_headless)
    started = len(run.started)

    _goes_on(
        run,
        go_on,
        _fix_steps(reviews),
        landed=1,
        killed_headless=was_headless,
        copies={**_BOTH_LAYERS, **_FIX_LEFT},
        failed_fix_reviews={1: "general", 2: "general"},
    )

    told = (
        "\nAn earlier review of this layer failed, and all of this layer's edits have since been "
        f"undone: {_FIX_REVIEW.format(n=2)}."
    )
    again = run.started[started:]
    assert _steps([each for each in again if told in each.prompt]) == ["fix-general"]


@_both_ways
@_from_either
@_at_either_agent
def test_failed_reviews_made_before_the_cut_count_towards_the_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, cut_at: str, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    # The reviewer that is cut adds a third failed review, so one fewer is left.
    n = _cut_after_failed_reviews(run, cut_at, headless=was_headless, failing=cut_at == "reviewer")
    failing = [f"review-general-{n + at}" for at in range(1, 4 if cut_at == "implementer" else 3)]
    left = ["fix-app", f"review-app-{n}", "fix-general", failing[0]]
    for each in failing[1:]:
        left += ["again-general", each]
    script = _script(left, failing=failing)
    started = len(run.started)

    if go_on is _headless:
        run.script(script)
        assert run.drive_headless(until="RG") == (3, "stopped: park\n", "")
    else:
        assert drive_session(run, "user_review", answers_in_a_terminal(script)).kind == "ask"

    assert _steps(run.started[started:]) == left
    # Reviews 1, 2, 4, 5 and 6 failed, or 1, 2, 3, 5 and 6.
    limit = f"\nReview limit: general — {_FIX_REVIEW.format(n=6)}\n"
    assert limit in run.question(1)
    assert _landed(run) == [_planned(2)]
    assert run.starts() == [_ROUND_1]


# --- a kill at a commit ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Kill:
    """At commit `at`, the plan's, the fix's or `RG`'s: `before` the tick, between the tick and the
    commit (`ticked`), or once it `landed`."""

    at: int
    when: str

    @property
    def name(self) -> str:
        return f"{_COMMITS[self.at]}-{self.when}"

    @property
    def up_to(self) -> int:
        """How many agents returned by then."""
        return len(_PLAN_STEPS) if self.at == 0 else len(_STEPS)

    @property
    def fix_is_open(self) -> bool:
        return self.at == 1 and self.when != "landed"

    def plant_and_kill(self, run: RoundPlanningRun, *, headless: bool) -> None:
        landed = self.when == "landed"
        # The host ticks `RG` itself, so its kill before the commit is one after the tick.
        ticked = self.when == "ticked" and self.at == 1
        run.kill_at_commit(_KINDS[self.at], landed=landed, ticked=ticked)
        script = _script(_STEPS[: self.up_to])
        if headless:
            run.script(script)
            run.drive_until_killed()
        else:
            drive_session_until_killed(run, "user_review", answers_in_a_terminal(script))
        assert _steps(run.started) == list(_STEPS[: self.up_to])
        assert self._is_ticked(run) == (self.at > 0 and self.when != "before")

    def _is_ticked(self, run: RoundPlanningRun) -> bool:
        if self.at == 2:
            return "RG" in marked(run.read(LEDGER), "x")
        return "1. [x] **Finding 1**" in run.read(_INDEX)


_COMMITS: Final = ("plan", "fix", "RG")
_KINDS: Final = (GateCommit(1), GateCommit(1, 1), "ledger-flip-RG")
_KILLS: Final = (
    *(_Kill(0, when) for when in ("before", "landed")),
    *(_Kill(1, when) for when in ("before", "ticked", "landed")),
    *(_Kill(2, when) for when in ("ticked", "landed")),
)


@_both_ways
@_from_either
@pytest.mark.parametrize("kill", _KILLS, ids=lambda kill: kill.name)
def test_a_round_killed_at_a_commit_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kill: _Kill, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    kill.plant_and_kill(run, headless=was_headless)
    _goes_on(
        run,
        go_on,
        # The plan's commit is made with no agent out: its walk stands at the commit. The passed
        # reviews of the undone fix stay beside the new ones.
        _fix_steps(2) if kill.fix_is_open else _STEPS[kill.up_to :],
        landed=kill.at + (kill.when == "landed"),
        killed_headless=was_headless,
        copies=_BOTH_LAYERS if kill.fix_is_open else {},
    )


# --- a cut during a gate round --------------------------------------------------------------------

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
    action = drive_session(run, "user_review", {}, cut=WaitCut(2))
    assert action.waiting_for == f"{_ROUND_1} is still running"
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
        run, _typed_again, _STEPS, lost=["write"], copies=at.copies, uncommitted=["?? mine.txt"]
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
    _goes_on(run, go_on, _STEPS, killed_headless=True, joined=None if finished else "fail")


# --- a return handed back too late ----------------------------------------------------------------


def _assert_refused(run: RoundPlanningRun, action: Action) -> None:
    files = _files(run)
    assert hand_back(run, action) == (
        1,
        "",
        "flow-walker: another run went on in between: the saved walk has changed; "
        f"type {_TYPED} again\n",
    )
    assert _files(run) == files


@pytest.mark.parametrize("step", _STEPS)
def test_a_return_typed_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step
) -> None:
    run = _planted(tmp_path, monkeypatch)
    # The agent answered, so nothing but the other route refuses the call.
    at = _At(step, wrote=True)
    action = at.cuts_a_session(run)
    _goes_on(
        run,
        _headless,
        at.left,
        landed=_landed_before(step),
        lost=[step],
        plans_left=at.plans_left(_headless),
    )
    _assert_refused(run, action)


def test_a_wait_typed_after_a_headless_drive_went_on_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch, runs_on(), ends("pass"))
    action = drive_session(run, "user_review", {}, cut=WaitCut(1))
    _goes_on(run, _headless, _STEPS, joined="fail")
    _assert_refused(run, action)


# --- the stops ------------------------------------------------------------------------------------


def _signal(run: RoundPlanningRun, name: str) -> Path:
    path = (run.main_repo if name == "AUTONOMOUS_STOP" else run.copy) / "state" / name
    path.parent.mkdir(exist_ok=True)
    return path


def _assert_stopped(run: RoundPlanningRun, action: Action, placed: Path, reason: str) -> None:
    """Then removes the file `placed`."""
    assert (action.kind, action.reason) == ("stopped", reason), action
    assert action.go_on == f"Delete {placed}, then type {_TYPED} to go on."
    assert [path for path in (run.copy / _RETURN_FILES).rglob("*") if path.is_file()] == []
    placed.unlink()


@contextlib.contextmanager
def _worker_of_round_1(run: RoundPlanningRun, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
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
            action = drive_session(run, "user_review", {}, while_waiting={1: placed.touch})
        else:
            with pytest.MonkeyPatch.context() as patch, _once_running(placed.touch):
                # The call's time is not up while the round runs.
                patch.setenv("PD_TERMINAL_CALL_SECS", "300")
                action = drive_session(run, "user_review", {})
    # The rest of the line depends on how fast the worker went.
    assert any(f"{name} during {_ROUND_1}: " in note for note in action.notes), action.notes
    _assert_stopped(run, action, placed, reason)
    assert run.starts() == [_ROUND_1]
    # A round whose worker was ended no longer runs, and has no verdict.
    (run.copy / _LANE / f"{_ROUND_1}.running").unlink()

    _goes_on(run, go_on, _STEPS, starts=[_ROUND_1, *_ROUNDS])


def _stopped_by(run: RoundPlanningRun, name: str, reason: str, step: _Step) -> None:
    """Stops the round by a file placed while `step` is out, then removes the file."""
    placed = _signal(run, name)
    script = answers_in_a_terminal(_script(_STEPS))
    while_out = {_STEPS.index(step) + 1: placed.touch}
    action = drive_session(run, "user_review", script, while_out=while_out)
    _assert_stopped(run, action, placed, reason)


_ONE_OF_EACH_AGENT: Final = ("write", "check-0", "fix-app", "review-app-0")


def _goes_on_once_stopped(run: RoundPlanningRun, go_on: _GoOn, step: _Step) -> None:
    """`step`'s return was taken and nothing of its unit is committed."""
    done = _STEPS[: _STEPS.index(step) + 1]
    assert _steps(run.started) == list(done)
    if step == "check-1":
        # The plan passed its last review, so the walk stands at the plan's commit.
        _goes_on(run, go_on, _FIX_STEPS)
        return
    at = _At(step, wrote=True)
    written = {**at.copies_before, **_script(done)[_agent_of(step)][-1].writes}
    _goes_on(
        run,
        go_on,
        at.left,
        landed=_landed_before(step),
        copies={path: text for path, text in written.items() if not _is_a_review(path)},
    )


@_both_ways
@pytest.mark.parametrize(
    ("name", "reason", "step"),
    [
        *(("STOP", "stop", step) for step in _STEPS),
        *(("AUTONOMOUS_STOP", "kill-switch", step) for step in _ONE_OF_EACH_AGENT),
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
    _goes_on_once_stopped(run, go_on, step)


@_both_ways
@pytest.mark.parametrize("step", _PLAN_STEPS)
def test_a_pause_placed_while_an_agent_of_the_plan_is_out_commits_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", step)
    _goes_on_once_stopped(run, go_on, step)


@_both_ways
@pytest.mark.parametrize("step", _FIX_STEPS)
def test_a_pause_placed_while_an_agent_of_a_fix_is_out_waits_for_the_fixs_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    _stopped_by(run, "PAUSE", "pause", step)
    assert _steps(run.started) == list(_STEPS)
    assert run.starts() == [_ROUND_1]
    _goes_on(run, go_on, (), landed=2)


@_both_ways
@pytest.mark.parametrize("step", _ONE_OF_EACH_AGENT)
def test_three_overloaded_returns_stop_the_round_and_the_step_is_done_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, step: _Step, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    # No overloaded reviewer wrote its review file.
    at = _At(step, wrote=False)
    script = answers_in_a_terminal(_script(at.before))
    script.setdefault(_agent_of(step), []).extend([overload(at.leftover)] * 3)

    action = drive_session(run, "user_review", script)

    assert (action.kind, action.reason) == ("stopped", "undelivered")
    assert action.go_on == f"Type {_TYPED} to go on."
    _goes_on(
        run,
        go_on,
        at.left,
        landed=_landed_before(step),
        lost=[step] * 3,
        copies={**at.copies_before, **at.leftover},
        plans_left=_At(step, wrote=True).plans_left(go_on),
    )


# --- the questions --------------------------------------------------------------------------------


def _asked_and_asked_again(
    run: RoundPlanningRun, script: Mapping[str, list[ScriptedAnswer]], cause: str, *, n: int = 1
) -> None:
    """The session ends at question `n`, unanswered, and the command typed again asks it once more
    with nothing driven."""
    question, answer = (run.copy / PAIRS / f"{name}_{n}.md" for name in ("question", "answer"))
    action = drive_session(run, "user_review", script)
    assert (action.kind, action.questions) == ("ask", ((question, answer),)), action
    assert cause in run.question(n)

    files, started = _files(run), len(run.started)
    again = drive_session(run, "user_review", {})
    assert (again.kind, again.questions) == ("ask", ((question, answer),))
    assert len(run.started) == started
    assert _files(run) == files


@dataclass(frozen=True)
class _Question:
    """`script` is the answers up to the question. `blocked` is the files of a blocked fix attempt,
    which a headless drive commits with the fix. The other fields are `_goes_on`'s."""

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
    failed_fix_reviews: Mapping[int, str] = field(default_factory=dict)
    blocked: Mapping[str, str] = field(default_factory=dict)


_LIMIT_STEPS: Final[tuple[_Step, ...]] = (
    *("fix-app", "review-app-0", "fix-general", "review-general-1"),
    *(each for n in range(2, 6) for each in ("again-general", f"review-general-{n}")),
)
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
        "the-writers-blocker", "\n> No log.\n", _STEPS, {FIX_PLAN_WRITER: [blocks("No log.")]}
    ),
    _Question(
        "nothing-to-fix",
        "nothing on the test fix plan is the branch's to fix",
        _ANSWERED,
        {FIX_PLAN_WRITER: [writes_fix_plan(gate_key=_KEY)]},
        more=(_NOTHING_TO_FIX,),
        writer_answered=True,
    ),
    _Question(
        "the-plan-reviewers-blocker",
        "\n> No index.\n",
        _STEPS,
        {FIX_PLAN_WRITER: [_plan(1)], ARCHITECTURE_REVIEWER: [blocks("No index.")]},
        copies=_plan(1).writes,
    ),
    _Question(
        "a-fifth-failed-plan-review",
        f"Latest findings file: `{_PLAN_REVIEW.format(n=4)}`",
        ("write", "check-5", *_FIX_STEPS),
        {
            FIX_PLAN_WRITER: [_plan(1)] * 5,
            ARCHITECTURE_REVIEWER: [
                checks_fix_plan(n, passed=False, gate_key=_KEY) for n in range(5)
            ],
        },
        copies=_plan(1).writes,
        failed=5,
    ),
    _Question(
        "the-implementers-blocker",
        "\nWhich log?\n",
        _fix_steps(1),
        {
            **_script((*_PLAN_STEPS, *_FIX_STEPS[:2])),
            IMPLEMENTER: [
                implements(_WRITES["app"]),
                implements(_FIX_LEFT, outcome="blocker", blocker="Which log?"),
            ],
        },
        landed=1,
        copies={**_WRITES["app"], **_FIX_LEFT},
        blocked=_FIX_LEFT,
    ),
    _Question(
        "the-layer-reviewers-blocker",
        "\nWhich log?\n",
        _FIX_STEPS,
        {
            **_script(_PLAN_STEPS),
            IMPLEMENTER: [implements(_FIX_LEFT)],
            LAYER_REVIEWER: [blocks("Which log?")],
        },
        landed=1,
        copies=_FIX_LEFT,
        blocked=_FIX_LEFT,
    ),
    _Question(
        "a-fifth-failed-layer-review",
        f"\nReview limit: general — {_FIX_REVIEW.format(n=5)}\n",
        _fix_steps(6),
        _script(
            (*_PLAN_STEPS, *_LIMIT_STEPS), failing=[f"review-general-{n}" for n in range(1, 6)]
        ),
        landed=1,
        copies=_BOTH_LAYERS,
        failed_fix_reviews=dict.fromkeys(range(1, 6), "general"),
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
        failed_fix_reviews=asked.failed_fix_reviews,
        fix_left=asked.blocked if go_on is _headless else {},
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
def test_a_round_cut_at_the_writer_with_an_answer_is_taken_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: _At, was_headless: bool, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    nothing = {FIX_PLAN_WRITER: [writes_fix_plan(gate_key=_KEY)]}
    assert drive_session(run, "user_review", answers_in_a_terminal(nothing)).kind == "ask"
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
        killed_headless=was_headless,
        copies=at.copies,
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
    plans = {f"state/test_fix_plans/feat_x_review_1_round_{j}.md": closed for j in range(1, 5)}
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


_at_every_commit: Final = pytest.mark.parametrize("at", [0, 1, 2], ids=_COMMITS)


def _asked_at_a_commit(run: RoundPlanningRun, at: int, cause: str) -> int:
    """Returns how many agents went out before commit `at`, which was planted to fail."""
    up_to = len(_PLAN_STEPS) if at == 0 else len(_STEPS)
    _asked_and_asked_again(run, answers_in_a_terminal(_script(_STEPS[:up_to])), cause)
    return up_to


@_both_ways
@_at_every_commit
def test_a_refused_commit_is_made_once_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.refuse_commit_of(_KINDS[at])
    up_to = _asked_at_a_commit(run, at, "this commit is refused")

    run.take_commits()
    run.answer(1, "Try again.\n")
    # What the agents left is committed as it is, so none of them goes out again.
    _goes_on(run, go_on, _STEPS[up_to:], landed=at, first=[_SCREENED], consumed="1")


@_both_ways
@_at_every_commit
def test_a_held_push_is_asked_about_until_it_goes_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, at: int, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    run.hold_push_after(_KINDS[at])
    up_to = _asked_at_a_commit(run, at, _WORKFLOW)
    # Answered with nothing pushed.
    run.answer(1, "It is pushed.\n")
    _asked_and_asked_again(run, answers_in_a_terminal({}), _WORKFLOW, n=2)

    run.take_pushes()
    run.answer(2, "It is pushed now.\n")
    _goes_on(
        run,
        go_on,
        _STEPS[up_to:],
        landed=at + 1,
        more=[_SCREENED],
        first=[_SCREENED],
        # The held push's answer is used at the start, the gates' own one by their row, which does
        # not run once `RG` is committed.
        consumed="2" if at == 2 else "2 1",
    )


@_both_ways
def test_a_workflow_change_is_asked_about_until_it_is_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, go_on: _GoOn
) -> None:
    run = _planted(tmp_path, monkeypatch)
    cause = (
        f"workflow park point: {_FINDING.format(k=1)} → "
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
        # A layer with no work of its own is not reviewed.
        ("fix-app", "fix-general", "review-general-0"),
        landed=1,
        more=[_SCREENED, _Landed("ci: Add the job", (_WORKFLOW,))],
        first=[_SCREENED],
        consumed="1 2",
        script={
            IMPLEMENTER: [lands, implements(_WRITES["general"])],
            LAYER_REVIEWER: [_review("review-general-0")],
        },
        fix_work=_WRITES["general"],
        work={_WORKFLOW: "on: push\n", "src/a.py": "a = 1\n", **_WRITES["general"]},
    )
