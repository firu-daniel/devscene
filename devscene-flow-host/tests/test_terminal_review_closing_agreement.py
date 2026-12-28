"""The rule this file exists to enforce: for one branch and the same agent answers, the statistics
and the observations of a user-review round typed in a terminal and those driven by
`devscene-run-driver --engine user_review` send the statistics writer the same prompt, and leave the
same statistics, ticks, ledger entries, questions and commits, and the same observations under the
round's label, up to the tick of `R5o`.

- Each case plants the round twice under `tmp_path`, with every entry up to `R5d` resolved, drives
  one each way, and compares the two `Outcome`s of `task_planning_run.py` field by field. The
  writer's prompt, each commit's subject, files and ticks, the statistics and the block under the
  round's label are literals beside the comparison, so two equal wrong rounds do not pass.
- Every case but one is the first round after a task run that left its statistics. The other is a
  second round, over the first one's statistics and observations.
- What goes wrong without stopping the round is named in a `note:` of the typed one, and both rounds
  go on to the tick of `R5o`.
- A headless round that parked is resumed by its next drive, and is stopped by a `STOP` once `R5o`
  is committed. A typed one ends there by itself.
- A terminal round starts no agent session: in every case the agent CLI first on `PATH` is never
  called, and its agents are those an `action: dispatch` printed.
- One byte more in the writer's prompt fails the comparison.

These differences are allowed, and each is asserted:
- the commits of the observations file: a headless drive commits what it noticed whenever it ends,
  at a question and at the `STOP` of these cases too, where a typed round holds its observations
  outside the branch until their own step, and from then on commits at the end of each call that has
  more;
- in that file, the time a drive started, the writer's duration and cost, which a session cannot
  know, and the entry of the `STOP`, which a typed round does not need;
- after a refused tick, which stays in the ledger on disk, the commit it lands in: a headless start
  commits the ledger as it is on disk, before the answer's screen, where a typed start first takes
  back a tick `HEAD` lacks, and the step makes it after the screen, in a commit of its own;
- the answer to a held push is screened a second time in the terminal, at its archived path, which
  is the one its ledger names: a typed call archives what it used when it ends at the screen's
  agent, while a headless round's pair is archived after the drive.

The runs are `round_planning_run.py`'s and the terminal's side is `terminal_docs_run.py`'s stand-in.
Every expected value is a literal written from the graphs, the core's dispatch block, the park
templates and the commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- Every other kind of entry the observations have: `test_terminal_round_observations.py`.
- A round that is interrupted or taken over by the other route, and a change of the user's own.
- A tick that landed wrong at `R5o` and a push that failed after its commit: `tick_entry` and
  `report_push` serve both steps, and the cases here are those of `R5s`.
- The headless observations row's use of the answer to a refused tick: the `STOP` ends that drive
  once the answer's screen is committed, before the row.
- Each park's whole text: `test_call_failures.py` and `test_held_push.py`.
"""

import hashlib
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

import pytest

import terminal_docs_run
from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from fix_plan_drive_run import LEDGER, PAIRS
from round_fixtures import git
from round_planning_run import (
    RoundPlanningRun,
    assert_same_outcome,
    outcome_of,
    updates_statistics,
)
from task_planning_run import (
    OBSERVATIONS,
    STATISTICS,
    STATISTICS_WRITER,
    AgentAnswer,
    Outcome,
    Script,
    answers_in_a_terminal,
    forbid_agent_cli,
    marked,
    writes_no_statistics,
)
from terminal_docs_run import Action, drive_session, read_action

_STOPPED: Final = (3, "stopped: stop\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_STOPPED_ANSWERED: Final = (3, "stopped: stop\nconsumed: 1\n", "")

_REFUSED: Final = "commit-on-branch.sh --artifact {kind} exited 1: this commit is refused"
_PROMPT: Final = Session(
    STATISTICS_WRITER,
    "Update branch statistics. Branch: feat_x. Story index: "
    "state/story_plans/feat_x_story_plan.md. User reviews: all "
    "state/user_reviews/feat_x_review*.md. Output: state/branch_statistics/feat_x/statistics.md.",
)
_BEFORE: Final = "# Statistics\n"
_AFTER: Final = "# Statistics\n\nAfter the review.\n"
_WRITTEN: Final[Script] = {STATISTICS_WRITER: [updates_statistics(_AFTER)]}
_NOT_WRITTEN: Final[Script] = {STATISTICS_WRITER: [writes_no_statistics("no story index")]}


# --- what a round leaves, as literals -------------------------------------------------------------


@dataclass(frozen=True)
class _Landed:
    """A commit; `ticked` is the ledger entries it holds ticked and the one before it does not. The
    commits of the observations are not among them, so the commit after one has the tick of `R5o`
    too."""

    subject: str
    files: tuple[str, ...]
    ticked: tuple[str, ...] = ()


def _flip(entry: str) -> _Landed:
    return _Landed(f"chore: Flow progress {entry} for feat_x", (LEDGER,), (entry,))


_UPDATED: Final = _Landed(
    "chore: Update branch statistics for feat_x", (STATISTICS, LEDGER), ("R5s",)
)
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final = _Landed("chore: Flow progress R0 for feat_x", (LEDGER,))

# The files of each commit of the observations: their own step's, and one a drive or a call makes at
# its end.
_STEP: Final = (LEDGER, OBSERVATIONS)
_AT_THE_END: Final = (OBSERVATIONS,)


def _derived(number: int) -> str:
    """The round's block of the observations file, less its last line break."""
    return (
        f"# User-review fix round {number} — Fix 1\n\n"
        "## A phase or reviewer changed nothing\n"
        "- **category:** optimization\n"
        "- **evidence:** the fix plan's architecture review\n"
        "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n"
    )


# --- both rounds ----------------------------------------------------------------------------------


def _nothing(run: RoundPlanningRun) -> None:
    """The user does nothing."""


@dataclass(frozen=True)
class _Case:
    """`statistics` is the file at `HEAD`, `None` for none, and `before` acts on the planted round
    before it is driven. `reply` is what the user answers the round's one question with, once
    `remedy` is done, and `resumed` what the headless drive after it answers."""

    script: Script = field(default_factory=lambda: _WRITTEN)
    number: int = 1
    statistics: str | None = _BEFORE
    before: Callable[[RoundPlanningRun], None] = _nothing
    reply: str | None = None
    remedy: Callable[[RoundPlanningRun], None] = _nothing
    resumed: tuple[int, str, str] = _STOPPED_ANSWERED

    def plant(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        root.mkdir()
        run = RoundPlanningRun(root, monkeypatch)
        run.restore_at_start()
        run.plant_documented(typed=typed, number=self.number, statistics=self.statistics)
        self.before(run)
        return run

    def headless(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> RoundPlanningRun:
        run = self.plant(root, monkeypatch, typed=False)
        run.script(self.script)
        answered = run.drive_headless(until="R5o")
        if self.reply is None:
            assert answered == _STOPPED, run.log()
            return run
        assert answered == _PARKED, run.log()
        self.remedy(run)
        run.answer(1, self.reply)
        assert run.drive_headless(until="R5o") == self.resumed, run.log()
        return run

    def terminal(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> tuple[RoundPlanningRun, list[str]]:
        """The round and every note its calls printed."""
        run = self.plant(root, monkeypatch, typed=True)
        called = forbid_agent_cli(root, monkeypatch)
        answers = answers_in_a_terminal(self.script)
        notes: list[str] = []
        dispatched: list[Session] = []

        def noted(text: str) -> Action:
            action = read_action(text)
            notes.extend(action.notes)
            if action.kind == "dispatch":
                dispatched.extend(Session(each.agent, each.prompt) for each in action.agents)
            return action

        with monkeypatch.context() as patched:
            patched.setattr(terminal_docs_run, "read_action", noted)
            action = drive_session(
                run,
                "user_review",
                answers,
                replies=[] if self.reply is None else [self.reply],
                before_reply={1: lambda: self.remedy(run)},
            )

        assert (action.kind, action.next_entry) == ("done", "R5c"), action
        assert answers[STATISTICS_WRITER] == [], "the writer went out less often than scripted"
        assert not called.exists(), called.read_text(encoding="utf-8")
        assert run.started == dispatched
        return run, notes


@dataclass(frozen=True)
class _Agreed:
    """What the typed round left, which is what the headless one left but for the differences that
    are allowed, and what it printed."""

    outcome: Outcome
    notes: Sequence[str]
    headless_run: RoundPlanningRun
    terminal_run: RoundPlanningRun


def _observed(run: RoundPlanningRun) -> str:
    """The observations file at `HEAD`, which is the one on disk."""
    text = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    assert run.read(OBSERVATIONS) == text
    return text


def _blocks_of(run: RoundPlanningRun, number: int) -> list[str]:
    """Each block under the round's label, less the blank line at its end."""
    parts = re.split(r"^(?=# )", _observed(run), flags=re.MULTILINE)
    label = f"# User-review fix round {number} "
    return [f"{each.rstrip()}\n" for each in parts if each.startswith(label)]


def _agreed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: _Case,
    *,
    observed: tuple[Sequence[tuple[str, ...]], Sequence[tuple[str, ...]]] = (
        (_STEP, _AT_THE_END),
        (_STEP,),
    ),
    derived: bool = True,
    as_headless: Callable[[Outcome], Outcome] = lambda terminal: terminal,
) -> _Agreed:
    """`observed` is the files of each commit of the observations, the headless round's and the
    typed one's. Without `derived` the step's own commit was refused, and its block is lost.
    `as_headless` takes a difference that is allowed out of the typed round's outcome."""
    headless_run = case.headless(tmp_path / "headless", monkeypatch)
    terminal_run, notes = case.terminal(tmp_path / "terminal", monkeypatch)
    headless, terminal = outcome_of(headless_run), outcome_of(terminal_run)

    assert (headless.observations, terminal.observations) == tuple(map(tuple, observed))
    for run in (headless_run, terminal_run):
        assert _blocks_of(run, case.number) == ([_derived(case.number)] if derived else [])
    assert_same_outcome(
        replace(headless, observations=()), as_headless(replace(terminal, observations=()))
    )
    return _Agreed(terminal, notes, headless_run, terminal_run)


def _landed(outcome: Outcome) -> list[_Landed]:
    landed, before = [], set[str]()
    for each in outcome.commits:
        entries = {*marked(each.ledger or "", "x")}
        assert before <= entries, f"{each.subject} takes a tick back"
        assert each.body == ""
        landed.append(_Landed(each.subject, each.files, tuple(sorted(entries - before))))
        before = entries
    return landed


def _assert_left(
    agreed: _Agreed,
    commits: Sequence[_Landed],
    *,
    planted: int = 2,
    prompts: int = 1,
    statistics: str | None = _AFTER,
    uncommitted: Sequence[str] = (),
) -> None:
    """`commits` are those after the `planted` ones, and `prompts` how often the writer went out."""
    outcome = agreed.outcome
    started = [each for (each,) in outcome.prompts if each.agent != SCREEN_REVIEWER]
    assert started == [_PROMPT] * prompts
    landed = _landed(outcome)
    assert [each.subject for each in landed[:planted]] == ["fixture"] * planted
    assert landed[planted:] == list(commits)
    assert outcome.files.get(STATISTICS) == statistics
    assert marked(outcome.ledger, "x") == ("R0", "R1", "R2", "R3", "RG", "R5s", "R5o")
    assert marked(outcome.ledger, "-") == ("RU", "R4", "R5d")
    assert git(agreed.terminal_run.copy, "show", f"HEAD:{LEDGER}") == outcome.ledger
    assert outcome.uncommitted == tuple(uncommitted)


# --- a round that ends at once --------------------------------------------------------------------


def test_the_first_round_after_a_task_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    agreed = _agreed(tmp_path, monkeypatch, _Case())

    _assert_left(agreed, [_UPDATED])
    assert agreed.outcome.clarifications == {}


def test_a_second_round_over_the_first_ones_statistics_and_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def before(run: RoundPlanningRun) -> None:
        run.write(OBSERVATIONS, f"{_derived(1)}\n")
        run.commit(OBSERVATIONS)

    after = "# Statistics\n\nAfter the second review.\n"
    case = _Case(
        {STATISTICS_WRITER: [updates_statistics(after)]},
        number=2,
        statistics=_AFTER,
        before=before,
    )
    planted = _AT_THE_END
    observed = ((planted, _STEP, _AT_THE_END), (planted, _STEP))
    agreed = _agreed(tmp_path, monkeypatch, case, observed=observed)

    _assert_left(agreed, [_UPDATED], statistics=after)
    for run in (agreed.headless_run, agreed.terminal_run):
        assert _blocks_of(run, 1) == [_derived(1)]
        assert _observed(run).startswith(f"{_derived(1)}\n")


# --- the observations files -----------------------------------------------------------------------

_DRIVE: Final = re.compile(r"^# Run driver — \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$", re.MULTILINE)
_MEASURED: Final = re.compile(r" 1/3 written \d+s \d+\.\d+$", re.MULTILINE)
_STOP_ENTRY: Final = (
    "## A STOP file ended the run\n"
    "- **category:** flow-efficiency\n"
    "- **evidence:** state/STOP present\n"
    "- **cost this run:** no further dispatch\n\n"
)
_TYPED_FILE: Final = (
    "# Run driver — <time>\n\n"
    "## Agent sessions of this drive\n"
    "- **category:** flow-efficiency\n"
    "- **evidence:** seq node agent attempt result duration cost: "
    "1 write statistics-plan-writer 1/3 written - -\n"
    "- **cost this run:** 1 agent session(s)\n\n"
    f"{_derived(1)}\n"
)


def test_the_observations_files_differ_in_what_a_session_cannot_know_and_the_stop_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    agreed = _agreed(tmp_path, monkeypatch, _Case())

    typed, times = _DRIVE.subn("# Run driver — <time>", _observed(agreed.terminal_run))
    assert (typed, times) == (_TYPED_FILE, 1)
    headless, times = _DRIVE.subn("# Run driver — <time>", _observed(agreed.headless_run))
    headless, measured = _MEASURED.subn(" 1/3 written - -", headless)
    assert (times, measured, headless.count(_STOP_ENTRY)) == (1, 1, 1)
    assert headless.replace(_STOP_ENTRY, "") == _TYPED_FILE


# --- what goes wrong without stopping the round ---------------------------------------------------


@dataclass(frozen=True)
class _Fails:
    """`left` is the statistics file afterwards."""

    answers: Sequence[AgentAnswer]
    note: str
    at_head: str | None = _BEFORE
    left: str | None = _BEFORE


@pytest.mark.parametrize(
    "fails",
    [
        _Fails([writes_no_statistics("no story index")], "D: no branch statistics: no story index"),
        _Fails(
            [updates_statistics(_BEFORE)],
            "D: the branch statistics were not committed: the writer returned written and left "
            "state/branch_statistics/feat_x/statistics.md as HEAD holds it",
        ),
        _Fails(
            [updates_statistics(None)],
            "D: the branch statistics were not committed: the writer returned written and wrote no "
            "state/branch_statistics/feat_x/statistics.md",
            at_head=None,
            left=None,
        ),
        _Fails(
            [AgentAnswer({"outcome": "written"})] * 3,
            "D: the statistics writer failed: the return fails its schema: (root): "
            "{'outcome': 'written'} is not valid under any of the given schemas",
        ),
    ],
    ids=["not written", "unchanged", "no file", "fails three times"],
)
def test_a_writer_that_leaves_no_new_statistics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fails: _Fails
) -> None:
    case = _Case({STATISTICS_WRITER: fails.answers}, statistics=fails.at_head)
    agreed = _agreed(tmp_path, monkeypatch, case)

    _assert_left(agreed, [_flip("R5s")], prompts=len(fails.answers), statistics=fails.left)
    assert agreed.notes.count(fails.note) == len(fails.answers)


def test_a_refused_commit_of_the_statistics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = _Case(before=lambda run: run.refuse_commit_of("statistics-update-R5s", times=1))
    agreed = _agreed(tmp_path, monkeypatch, case)

    _assert_left(agreed, [_flip("R5s")], uncommitted=[f" M {STATISTICS}"])
    cause = _REFUSED.format(kind="statistics-update")
    assert agreed.notes.count(f"D: the branch statistics were not committed: {cause}") == 1


def test_a_refused_commit_of_the_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = _Case(before=lambda run: run.refuse_commit_of("observations-R5o", times=1))
    # What the step could not commit, the drive's end and the call's end do.
    observed = ((_AT_THE_END,), (_AT_THE_END,))
    agreed = _agreed(tmp_path, monkeypatch, case, observed=observed, derived=False)

    _assert_left(agreed, [_UPDATED, _flip("R5o")])
    cause = _REFUSED.format(kind="observations")
    assert agreed.notes.count(f"D: the improvement observations were not committed: {cause}") == 1


def test_a_push_that_failed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def before(run: RoundPlanningRun) -> None:
        run.answer_instead("--artifact statistics-update", "pushed: yes", "pushed: failed")

    agreed = _agreed(tmp_path, monkeypatch, _Case(before=before))

    _assert_left(agreed, [_UPDATED])
    assert agreed.notes.count("D: the push did not land: failed") == 1


# --- the questions --------------------------------------------------------------------------------

_REPLY: Final = "It is done.\n"
# A headless drive that parks before the observations' step commits what it noticed as it ends.
_ASKED_BEFORE_THE_STEP: Final = ((_AT_THE_END, _STEP, _AT_THE_END), (_STEP,))


def _assert_asked(agreed: _Agreed, title: str, raiser: str, quoted: str) -> None:
    pairs = agreed.outcome.clarifications
    assert set(pairs) == {"question_1.md", "answer_1.md"}
    assert pairs["answer_1.md"] == _REPLY
    opens = f"# {title}\n\nRaised by: {raiser} (script-driven planning)\n"
    assert pairs["question_1.md"].startswith(opens), pairs["question_1.md"]
    assert quoted in pairs["question_1.md"]


def _screen_line(path: str) -> str:
    """The ledger's line for the answer at `path`."""
    digest = hashlib.sha256(_REPLY.encode("utf-8")).hexdigest()
    return f"  - screened: {path} sha256={digest}\n"


def _refuse_both_commits_of_r5o_over_a_file(run: RoundPlanningRun) -> None:
    # The task run's, which a refused commit puts back.
    run.write(OBSERVATIONS, "# Task run\n")
    run.commit(OBSERVATIONS)
    _refuse_both_commits_of_r5o(run)


def _refuse_both_commits_of_r5o(run: RoundPlanningRun) -> None:
    for kind in ("observations-R5o", "ledger-flip-R5o"):
        run.refuse_commit_of(kind, times=1)


@dataclass(frozen=True)
class _RefusedTick:
    """`case` leaves the step of `entry` nothing to commit but its tick, which is refused once.
    `commits` are the typed round's before the answer."""

    entry: str
    flow: str
    function: str
    case: _Case
    commits: Sequence[_Landed]
    statistics: str
    observed: tuple[Sequence[tuple[str, ...]], Sequence[tuple[str, ...]]]


def _ticked_before_the_screen(terminal: Outcome) -> Outcome:
    """The typed round's outcome with its last two commits, the answer's screen and the tick, in the
    order a headless round makes them."""
    *before, screened, ticked = terminal.commits
    line = _screen_line(f"{PAIRS}/answer_1.md")
    assert ticked.ledger is not None and ticked.ledger.count(line) == 1
    as_on_disk = replace(
        ticked,
        subject="chore: Add flow-progress ledger for feat_x",
        ledger=ticked.ledger.replace(line, ""),
    )
    after = replace(ticked, subject=screened.subject)
    return replace(terminal, commits=(*before, as_on_disk, after))


@pytest.mark.parametrize(
    "tick",
    [
        _RefusedTick(
            "R5s",
            "user_review_branch_statistics",
            "tick_statistics",
            _Case(
                _NOT_WRITTEN,
                before=lambda run: run.refuse_commit_of("ledger-flip-R5s", times=1),
                reply=_REPLY,
            ),
            [],
            _BEFORE,
            _ASKED_BEFORE_THE_STEP,
        ),
        _RefusedTick(
            "R5o",
            "user_review_improvement_observations",
            "tick_observations",
            _Case(
                before=_refuse_both_commits_of_r5o_over_a_file,
                reply=_REPLY,
                # No commit of the headless round ticks `R5o` alone, which would end its drive.
                remedy=RoundPlanningRun.stop_at_the_answer,
                resumed=_STOPPED,
            ),
            [_UPDATED],
            _AFTER,
            # The first one is planted.
            ((_AT_THE_END, *[_AT_THE_END] * 2), (_AT_THE_END, _AT_THE_END)),
        ),
        # With no file at `HEAD`, the refused commit leaves the round's block on disk.
        _RefusedTick(
            "R5o",
            "user_review_improvement_observations",
            "tick_observations",
            _Case(
                before=_refuse_both_commits_of_r5o,
                reply=_REPLY,
                remedy=RoundPlanningRun.stop_at_the_answer,
                resumed=_STOPPED,
            ),
            [_UPDATED],
            _AFTER,
            ((_AT_THE_END, _AT_THE_END), (_AT_THE_END,)),
        ),
    ],
    ids=["R5s", "R5o", "R5o with no file at HEAD"],
)
def test_a_refused_tick(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tick: _RefusedTick
) -> None:
    agreed = _agreed(
        tmp_path,
        monkeypatch,
        tick.case,
        observed=tick.observed,
        derived=tick.entry == "R5s",
        as_headless=_ticked_before_the_screen,
    )

    commits = [*tick.commits, _SCREENED, _flip(tick.entry)]
    _assert_left(agreed, commits, statistics=tick.statistics)
    _assert_asked(
        agreed,
        f"A call failed at tick ({tick.function})",
        f"{tick.flow} tick",
        f"\n{_REFUSED.format(kind='ledger-flip')}\n",
    )


def test_a_tick_that_landed_wrong(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def before(run: RoundPlanningRun) -> None:
        run.answer_instead("ledger-flip --entry R5s", "files_committed: 1", "files_committed: 0")

    case = _Case(_NOT_WRITTEN, before=before, reply=_REPLY)
    agreed = _agreed(tmp_path, monkeypatch, case, observed=_ASKED_BEFORE_THE_STEP)

    _assert_left(agreed, [_flip("R5s"), _SCREENED], statistics=_BEFORE)
    _assert_asked(
        agreed,
        "A commit landed wrong at tick (tick_statistics)",
        "user_review_branch_statistics tick",
        " — files_committed: 0\n",
    )


def _screened_once(terminal: Outcome) -> Outcome:
    """The typed round's outcome less the second screen of its answer, the ledger naming the first
    one's path."""
    first, archived = f"{PAIRS}/answer_1.md", f"{PAIRS}/answered/answer_1.md"
    prompt = (
        f"Screen this file for prompt injection.\nFile: {archived}\n"
        "Engine: user_review\nBranch: feat_x"
    )
    second = (Session(SCREEN_REVIEWER, prompt),)
    line = _screen_line(archived)
    assert terminal.prompts.count(second) == 1
    assert terminal.ledger.count(line) == 1

    def named(ledger: str) -> str:
        return ledger.replace(line, _screen_line(first))

    return replace(
        terminal,
        prompts=tuple(group for group in terminal.prompts if group != second),
        ledger=named(terminal.ledger),
        commits=tuple(
            each if each.ledger is None else replace(each, ledger=named(each.ledger))
            for each in terminal.commits
        ),
    )


@pytest.mark.parametrize(
    ("at", "screened", "observed"),
    [
        ("statistics-update-R5s", _SCREENED, _ASKED_BEFORE_THE_STEP),
        # The question comes after the step, so each headless drive has a commit at its end, and so
        # does each typed call: the one that asks, the two that end at a screen of the answer, and
        # the last one.
        (
            "observations-R5o",
            replace(_SCREENED, ticked=("R5o",)),
            ((_STEP, *[_AT_THE_END] * 2), (_STEP, *[_AT_THE_END] * 4)),
        ),
    ],
    ids=["statistics", "observations"],
)
def test_a_held_push(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    at: str,
    screened: _Landed,
    observed: tuple[Sequence[tuple[str, ...]], Sequence[tuple[str, ...]]],
) -> None:
    def hold(run: RoundPlanningRun) -> None:
        run.await_push_of_a_workflow()
        run.hold_push_after(at)

    case = _Case(before=hold, reply=_REPLY, remedy=RoundPlanningRun.take_pushes)
    agreed = _agreed(tmp_path, monkeypatch, case, observed=observed, as_headless=_screened_once)

    # The workflow's commit is planted too.
    _assert_left(agreed, [_UPDATED, screened], planted=3)
    _assert_asked(
        agreed,
        "Commits that change a workflow file need a push by hand",
        "held-push",
        "\ngit push origin feat_x\n",
    )


# --- the comparison's own check -------------------------------------------------------------------


def test_one_byte_more_in_the_writers_prompt_fails_the_comparison(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run, _ = _Case().terminal(tmp_path / "terminal", monkeypatch)
    outcome = outcome_of(run)
    assert outcome.prompts == ((_PROMPT,),)
    longer = Session(_PROMPT.agent, _PROMPT.prompt + ".")

    assert_same_outcome(outcome, outcome)
    with pytest.raises(AssertionError, match="the two runs differ in their prompts"):
        assert_same_outcome(outcome, replace(outcome, prompts=((longer,),)))
