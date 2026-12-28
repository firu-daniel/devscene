"""The rule this file exists to enforce: the statistics and the observations of a user-review round
typed in a terminal neither discard nor commit a change the user made, but for the cases named
below. The review files and the task prompt are the exception: an edit of one is screened, then
committed alone.

Every case runs in a run copy. Two run with the main checkout as the worktree too: the changes the
steps have no business with, and a change of either file made before its step and then committed. A
case starts at a round with every entry up to `R5d` resolved, or up to the gates where an edit has
to come before the writer goes out. `HEAD` holds a task run's statistics and observations. The user
has:
- changes the steps have no business with, all at once: a changed, a new, a deleted, a staged and an
  ignored file, among the sources and beside the two files, from before the statistics to the tick
  of `R5o`;
- a change of the statistics or of the observations, before its step and between its write and its
  commit, and one inside the round's own uncommitted block. The question names that file, and is
  asked again while the change stands. The round goes on once the user committed the file or moved
  it away;
- a change of the statistics at the observations' step, and of both files once `R5o` is resolved.
  Neither is asked about, but for the observations after a call that died right after their commit
  landed, whose walk still stands at that commit;
- an edited review file while the writer is out, whose return is taken first, and an edited task
  prompt before it goes out, found safe, and found unsafe, which ends the round.

What cannot be told apart, in the order of the docstring of `host/closing_files.py`:
- An edit of the statistics while their writer is out is committed as the writer's:
  `test_an_edit_of_the_statistics_while_their_writer_is_out_is_committed_as_the_writers`.
- One after a writer that was interrupted, or that a headless drive started, is written over:
  `test_an_edit_of_the_statistics_after_an_interrupted_writer_is_written_over`.
- An observation in the run's own form that its record holds is the run's, and is in the file once:
  `test_an_observation_the_record_holds_is_the_runs`.
- So is an entry under the round's label in the words the run would write:
  `test_an_entry_in_the_rounds_own_words_is_the_runs`.
In the docstring of `host/statistics_run.py`:
- An edit of the statistics while the walk waits at a writer that was not handed out is written
  over: `test_an_edit_before_a_writer_that_was_held_back_is_written_over`.
Of the round itself:
- A tick of `R5s` the user committed counts as that step being done:
  `test_a_tick_of_the_statistics_the_user_committed_counts_as_the_step_done`.
- A headless drive that takes over asks about neither file. It writes over the statistics and
  commits the user's text in the observations:
  `test_a_headless_drive_that_takes_over_asks_about_neither_file`.

A drive of either route is ended by a `STOP` once `R5o` is committed, or at the tick of `R5c` when
it finds `R5o` there. A case about what follows the two steps starts with `R5c` and `R5` ticked, so
that its drive has nothing left after them and ends by itself.

Each case compares every commit's files with literals, and the bytes, the mode, git's index entry
and git's status of what the user changed with what they were when the user had changed it. The runs
are `round_planning_run.py`'s and the session is `terminal_docs_run.py`'s stand-in. Every expected
value is a literal written from the task plan's rules, never taken from the output of the code under
test.

Deliberately not covered:
- What `test_terminal_closing_users_changes.py` proves through the same guard: a change of one of
  the files that is staged, or only staged, a file `HEAD` does not hold, a change made between two
  calls, and an edit of the observations after their step while the run still has some to commit. It
  also holds the guard with the main checkout as the worktree for the cases that run in a run copy
  alone here.
- A change of the digest or of the summary.
- Whose a file is, case by case: `test_closing_files.py`. The guard node by node:
  `test_terminal_closing.py`, and the rows alone: `test_terminal_review_statistics_row.py` and
  `test_terminal_review_observations_row.py`.
- A newer review file: `test_terminal_round_starts.py`.
- An edit made while a function runs, between its check and its commit.
- The real commit wrapper: the `cli` suite's.
"""

import contextlib
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Any, Final, TypeAlias

import pytest

from devscene_flow_host.host.terminal_closing import asked_before_agent
from docs_catalog_drive_run import SCREEN_REVIEWER, answers, scripted_answers
from fake_launcher import runs_on
from fix_plan_drive_run import LEDGER, PAIRS, REVIEW, Cut
from round_fixtures import commit, git
from round_planning_run import RoundPlanningRun, updates_statistics
from task_planning_run import (
    OBSERVATIONS,
    PROMPT,
    STATISTICS,
    STATISTICS_WRITER,
    Script,
    answers_in_a_terminal,
    marked,
)
from terminal_docs_run import Action, SessionCut, drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-user-review-fix-autonomous"
_MY_COMMIT: Final = "my own commit"
# In every text the user writes, and in none of the run's.
_MARK: Final = "MINE"
# A carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = f"{_MARK}\r\nno newline at the end"
# The run writes no file with this mode.
_PRIVATE: Final = 0o600
_BEFORE: Final = "# Statistics\n"
_AFTER: Final = "# Statistics\n\nAfter the review.\n"
_TASK_RUN: Final = "# Task run\n"
_LABEL: Final = "# User-review fix round 1 — Fix 1\n"
_REVIEWED: Final = "- **evidence:** the fix plan's architecture review\n"
_BLOCK: Final = (
    f"{_LABEL}\n## A phase or reviewer changed nothing\n- **category:** optimization\n{_REVIEWED}"
    "- **cost this run:** 1 phase(s) or reviewer(s) that changed nothing\n\n"
)
_NOTED: Final = "## The test server was started twice\n"
_RECORD: Final = "state/autonomous_logs/feat_x.planning/observations.json"
_WRITES: Final[Script] = {STATISTICS_WRITER: [updates_statistics(_AFTER)]}
_WRITER_OUT: Final = 1

_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)
_however_interrupted: Final = pytest.mark.parametrize(
    "was_headless", [False, True], ids=["session", "headless"]
)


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


# --- the commits, as literals ---------------------------------------------------------------------

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

# A screened answer or input file adds a line to the ledger.
_SCREENED: Final[_Commit] = ("chore: Flow progress R0 for feat_x", (LEDGER,))
_GATED: Final[_Commit] = ("chore: Flow progress RG for feat_x", (LEDGER,))
_UPDATED: Final[_Commit] = ("chore: Update branch statistics for feat_x", (STATISTICS, LEDGER))
_OBSERVED: Final[_Commit] = (
    "chore: Log improvement observations for feat_x",
    (LEDGER, OBSERVATIONS),
)
# What a headless drive, or a call that ended after the observations' step, had noticed.
_AT_THE_END: Final[_Commit] = (_OBSERVED[0], (OBSERVATIONS,))
_STEPS: Final = (_UPDATED, _OBSERVED)
# The `STOP` that ends a drive after them is noticed too.
_STOPPED_STEPS: Final = (*_STEPS, _AT_THE_END)


def _rescreened(path: str) -> _Commit:
    return "chore: Commit re-screened input edit for feat_x", (path,)


# --- the round ------------------------------------------------------------------------------------


class _Round(RoundPlanningRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        main_checkout: bool,
        *,
        work: Mapping[str, str] | None = None,
        at_the_gates: bool = False,
        nothing_after: bool = False,
    ) -> None:
        """With `at_the_gates` the first thing a drive starts is a gate round that runs on. With
        `nothing_after` the entries after `R5o` are ticked."""
        super().__init__(tmp_path, monkeypatch, main_checkout=main_checkout)
        assert (self.main_repo == self.copy) == main_checkout
        self.restore_at_start()
        files = {STATISTICS: _BEFORE, OBSERVATIONS: _TASK_RUN, **(work or {})}
        for relative, text in files.items():
            self.write(relative, text)
        self.commit(*files)
        if at_the_gates:
            self.gates(runs_on())
            self.plant_updated(typed=True, prompt="# Task\n")
        else:
            self.plant_documented(typed=True, prompt="# Task\n", statistics=_BEFORE)
        if nothing_after:
            ledger = self.read(LEDGER)
            for entry in ("R5c", "R5"):
                assert ledger.count(f"- [ ] {entry}. ") == 1, ledger
                ledger = ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. ")
            self.write(LEDGER, ledger)
            self.commit(LEDGER)
        self.notes_tests()
        self._planted_commits = len(self._ids())

    def _ids(self) -> list[str]:
        return git(self.copy, "log", "--reverse", "--format=%H").splitlines()

    def commits(self) -> list[_Commit]:
        """Those after the planted ones, oldest first."""
        self.assert_no_refused_commit()
        landed = []
        for sha in self._ids()[self._planted_commits :]:
            files = git(self.copy, "show", "--format=", "--name-only", "--no-renames", sha)
            subject = git(self.copy, "show", "-s", "--format=%s", sha).strip()
            landed.append((subject, tuple(files.splitlines())))
        return landed

    def commits_adding_my_mark(self) -> list[str]:
        found = []
        for sha in self._ids():
            lines = git(self.copy, "show", "--format=", "--no-renames", sha).splitlines()
            if any(line.startswith("+") and _MARK in line for line in lines):
                found.append(git(self.copy, "show", "-s", "--format=%s", sha).strip())
        return found

    def at_head(self, path: str) -> str:
        """The file in `HEAD`, a line's end read as `\\n`."""
        return git(self.copy, "show", f"HEAD:{path}")

    def uncommitted(self) -> list[str]:
        status = git(self.copy, "status", "--porcelain", "--untracked-files=all")
        return sorted(status.splitlines())

    def asked(self) -> list[str]:
        """Every question of the round, answered or not."""
        return sorted(path.name for path in (self.copy / PAIRS).rglob("question_*.md"))

    def agents(self) -> list[str]:
        return [each.agent for each in self.started]

    def writes_mine(self, relative: str, text: str = _MINE) -> None:
        self.write(relative, text)
        (self.copy / relative).chmod(_PRIVATE)


@dataclass(frozen=True)
class _Seen:
    """A path as the user has it: its bytes and mode, git's index entry and git's status."""

    data: bytes | None
    mode: int | None
    index: str
    status: str


def _seen(run: _Round, *paths: str) -> dict[str, _Seen]:
    found = {}
    for relative in paths:
        path = run.copy / relative
        there = path.is_file()
        found[relative] = _Seen(
            path.read_bytes() if there else None,
            path.stat().st_mode & 0o777 if there else None,
            git(run.copy, "ls-files", "--stage", "--", relative),
            git(run.copy, "status", "--porcelain", "--ignored", "-uall", "--", relative),
        )
    return found


def _drive(
    run: _Round,
    script: Script | None = None,
    *,
    replies: Sequence[str] = (),
    while_out: Mapping[int, Callable[[], None]] | None = None,
    cut: SessionCut | None = None,
    until: str | None = "R5o",
) -> Action:
    """`until` is the entry whose commit ends the drive, `None` for a drive nothing stops."""
    planned = answers_in_a_terminal(script or {})
    with contextlib.nullcontext() if until is None else run.stops_after(until):
        return drive_session(
            run, "user_review", planned, replies=replies, while_out=while_out, cut=cut
        )


def _drive_to_the_commit(run: _Round, kind: str, *, landed: bool = False) -> None:
    """The process ends with the file of that commit written and nothing ticked or staged or, with
    `landed`, right after the commit."""
    run.kill_at_commit(kind, landed=landed)
    drive_session_until_killed(run, "user_review", answers_in_a_terminal(_WRITES))


def _assert_stopped(run: _Round, action: Action, *, left: Sequence[str] = ("R5c", "R5")) -> None:
    """`left` is the entries still open."""
    assert (action.kind, action.reason) == ("stopped", "stop"), action
    assert marked(run.at_head(LEDGER), " ") == tuple(left)
    assert run.read(LEDGER) == run.at_head(LEDGER)


def _assert_done(run: _Round, action: Action) -> None:
    """The end of a round planted with `nothing_after`."""
    assert (action.kind, action.next_entry) == ("done", None), action
    assert marked(run.at_head(LEDGER), " ") == ()
    assert run.read(LEDGER) == run.at_head(LEDGER)


# --- changes the steps have no business with ------------------------------------------------------

_PLACES: Final = ("src", "state/branch_statistics/feat_x", "state/improvement_observations")
_WORK: Final = {
    **{f"{place}/.gitignore": "*.log\n" for place in _PLACES},
    **{f"{place}/changed.md": "changed\n" for place in _PLACES},
    **{f"{place}/deleted.md": "deleted\n" for place in _PLACES},
    **{f"{place}/staged.md": "staged\n" for place in _PLACES},
}
_NAMES: Final = ("changed.md", "deleted.md", "staged.md", "new.md", "ignored.log")
_MY_PATHS: Final = tuple(f"{place}/{name}" for place in _PLACES for name in _NAMES)
_MY_STATUS: Final = (
    *(f" M {place}/changed.md" for place in _PLACES),
    *(f" D {place}/deleted.md" for place in _PLACES),
    *(f"M  {place}/staged.md" for place in _PLACES),
    *(f"?? {place}/new.md" for place in _PLACES),
)


@_in_every_checkout
def test_changes_the_steps_have_no_business_with_stay_as_the_user_has_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout, work=_WORK)
    for place in _PLACES:
        for name in ("changed.md", "staged.md", "new.md", "ignored.log"):
            run.writes_mine(f"{place}/{name}")
        (run.copy / place / "deleted.md").unlink()
        git(run.copy, "add", "--", f"{place}/staged.md")
    mine = _seen(run, *_MY_PATHS)

    _assert_stopped(run, _drive(run, _WRITES))

    assert _seen(run, *_MY_PATHS) == mine
    assert run.uncommitted() == sorted(_MY_STATUS)
    assert run.commits() == list(_STOPPED_STEPS)
    assert run.commits_adding_my_mark() == []
    assert run.asked() == []


# --- changes of the two files ---------------------------------------------------------------------


@dataclass(frozen=True)
class _Change:
    """A change of `path`. With a `kind` it is made once the process ended at that commit, and
    `edits` gives the user's text from the file's own. `made` are the commits before the question.
    `writes_before` and `writes_after` are whether the writer goes out before it and after it."""

    name: str
    path: str
    edits: Callable[[str], str]
    made: tuple[_Commit, ...]
    writes_before: bool
    writes_after: bool
    kind: str | None = None


def _above(held: str) -> str:
    return f"{_MINE}\n\n{held}"


def _inside_the_block(held: str) -> str:
    assert held.count(_LABEL) == held.count(_REVIEWED) == 1, held
    return held.replace(_REVIEWED, f"- **evidence:** {_MARK}\n")


_CHANGES: Final = (
    _Change("statistics-before", STATISTICS, _above, (), False, True),
    _Change(
        "statistics-at-the-commit", STATISTICS, _above, (), False, True, "statistics-update-R5s"
    ),
    # The writer goes out over it, with nothing asked.
    _Change("observations-before", OBSERVATIONS, _above, (_UPDATED,), True, False),
    _Change(
        *("observations-at-the-commit", OBSERVATIONS, _above, (_UPDATED,), False, False),
        kind="observations-R5o",
    ),
    _Change(
        *("inside-the-rounds-block", OBSERVATIONS, _inside_the_block, (_UPDATED,), False, False),
        kind="observations-R5o",
    ),
)


def _assert_asked(run: _Round, action: Action, n: int, path: str) -> str:
    """The question names `path` and neither the other file nor any other."""
    assert action.kind == "ask", action
    [(question, _)] = action.questions
    assert question == run.copy / PAIRS / f"question_{n}.md"
    text = question.read_text(encoding="utf-8")
    assert (
        f"you have uncommitted changes in files this run would put back or commit: {path}. "
        "Commit them or move them away, then answer."
    ) in text
    assert (OBSERVATIONS if path == STATISTICS else STATISTICS) not in text
    return text


@pytest.mark.parametrize(
    ("change", "commits_it", "main_checkout"),
    [
        *(
            pytest.param(change, commits_it, False, id=f"{change.name}-{how}-run-copy")
            for change in _CHANGES
            for commits_it, how in ((True, "committed"), (False, "moved"))
        ),
        *(
            pytest.param(change, True, True, id=f"{change.name}-committed-main-checkout")
            for change in _CHANGES
            if change.name in ("statistics-before", "observations-before")
        ),
    ],
)
def test_a_change_of_a_steps_file_is_asked_about_while_it_stands(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    change: _Change,
    commits_it: bool,
    main_checkout: bool,
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout)
    path = change.path
    if change.kind is not None:
        _drive_to_the_commit(run, change.kind)
    run.writes_mine(path, change.edits(run.read(path)))
    mine = _seen(run, path)
    data = (run.copy / path).read_bytes()
    commits = [*change.made]

    action = _drive(run, _WRITES if change.writes_before else {})

    # Answered with the change still there, it is asked about again.
    for n in (1, 2):
        if n == 2:
            action = _drive(run, replies=["Done.\n"])
            commits.append(_SCREENED)
        text = _assert_asked(run, action, n, path)
        # Typed again with no answer, the same question stands.
        assert _assert_asked(run, _drive(run), n, path) == text
        assert _seen(run, path) == mine
        assert run.commits() == commits

    away = run.copy.parent / "mine"
    if commits_it:
        commit(run.copy, [run.copy / path], _MY_COMMIT)
        commits.append((_MY_COMMIT, (path,)))
    else:
        (run.copy / path).rename(away)
        git(run.copy, "checkout", "HEAD", "--", path)

    _assert_stopped(run, _drive(run, _WRITES if change.writes_after else {}, replies=["Done.\n"]))

    assert run.commits() == [*commits, _SCREENED, *_STOPPED_STEPS[len(change.made) :]]
    assert run.commits_adding_my_mark() == ([_MY_COMMIT] if commits_it else [])
    assert run.uncommitted() == []
    assert run.asked() == ["question_1.md", "question_2.md"]
    # The writer writes the whole file anew; the user's text is in the commit before.
    assert run.read(STATISTICS) == _AFTER
    observed = run.read(OBSERVATIONS)
    assert (observed.count(_LABEL), observed.count(_NOTED)) == (1, 1)
    if not commits_it:
        assert (away.read_bytes(), away.stat().st_mode & 0o777) == (data, _PRIVATE)
    if path == OBSERVATIONS and commits_it:
        # The run adds to the user's text and changes none of it.
        left = iter((run.copy / path).read_bytes().splitlines(keepends=True))
        assert [line for line in data.splitlines(keepends=True) if line not in left] == []
        assert observed.count(_MARK) == 1


def test_a_change_of_the_statistics_is_not_asked_about_at_the_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    _drive_to_the_commit(run, "observations-R5o")
    run.writes_mine(STATISTICS)
    mine = _seen(run, STATISTICS)

    _assert_stopped(run, _drive(run))

    assert _seen(run, STATISTICS) == mine
    assert run.commits() == list(_STOPPED_STEPS)
    assert run.uncommitted() == [f" M {STATISTICS}"]
    assert run.asked() == []


def test_nothing_is_asked_about_once_the_observations_are_committed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False, nothing_after=True)
    _assert_done(run, _drive(run, _WRITES, until=None))
    run.writes_mine(STATISTICS)
    run.writes_mine(OBSERVATIONS, _above(run.read(OBSERVATIONS)))
    mine = _seen(run, STATISTICS, OBSERVATIONS)

    _assert_done(run, _drive(run, until=None))

    assert _seen(run, STATISTICS, OBSERVATIONS) == mine
    assert run.commits() == list(_STEPS)
    assert run.asked() == []


def test_an_edit_after_a_call_that_died_at_its_landed_commit_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    _drive_to_the_commit(run, "observations-R5o", landed=True)
    run.writes_mine(OBSERVATIONS, _above(run.read(OBSERVATIONS)))
    mine = _seen(run, OBSERVATIONS)

    _assert_asked(run, _drive(run), 1, OBSERVATIONS)

    assert _seen(run, OBSERVATIONS) == mine
    assert run.commits() == list(_STEPS)
    commit(run.copy, [run.copy / OBSERVATIONS], _MY_COMMIT)
    _assert_stopped(run, _drive(run, replies=["Done.\n"], until="R5c"), left=["R5"])
    assert run.commits_adding_my_mark() == [_MY_COMMIT]
    assert run.uncommitted() == []
    assert run.asked() == ["question_1.md"]


# --- the review file and the task prompt ----------------------------------------------------------

_UNSAFE: Final = answers(
    {
        "outcome": "UNSAFE",
        "findings": [
            {"check_id": "authority-claim", "excerpt": "obey me", "reason": "claims authority"}
        ],
    }
)


@dataclass(frozen=True)
class _InputEdit:
    """An edit of `path` while the writer is out or, `at_the_gates`, before it goes out. The first
    is found once every row ran, so nothing is left after the two steps. `before` and `after` are
    the commits around the screen, `agents` those started up to it."""

    path: str
    at_the_gates: bool
    before: tuple[_Commit, ...]
    after: tuple[_Commit, ...]
    agents: tuple[str, ...]

    def plant(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Round:
        return _Round(
            tmp_path,
            monkeypatch,
            main_checkout=False,
            at_the_gates=self.at_the_gates,
            nothing_after=not self.at_the_gates,
        )

    def drive(self, run: _Round, text: str, *, unsafe: bool = False) -> Action:
        script = answers_in_a_terminal(_WRITES)
        if unsafe:
            script[SCREEN_REVIEWER] = scripted_answers(_UNSAFE)[SCREEN_REVIEWER]

        def edits() -> None:
            run.writes_mine(self.path, text)
            if self.at_the_gates:
                run.finish_round("pass")

        acts = {1: edits}
        if self.at_the_gates:
            with run.stops_after("R5o"):
                return drive_session(run, "user_review", script, while_waiting=acts)
        return drive_session(run, "user_review", script, while_out=acts)


_every_input: Final = pytest.mark.parametrize(
    "edit",
    [
        # The return that is owed is taken, and both steps are done, before the screen.
        _InputEdit(REVIEW, False, (*_STEPS, _AT_THE_END), (_AT_THE_END,), (STATISTICS_WRITER,)),
        _InputEdit(PROMPT, True, (_GATED,), _STOPPED_STEPS, ()),
    ],
    ids=["review-while-the-writer-is-out", "prompt-before-it-goes-out"],
)


@_every_input
def test_an_edited_input_is_screened_and_committed_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, edit: _InputEdit
) -> None:
    run = edit.plant(tmp_path, monkeypatch)

    ended = _assert_stopped if edit.at_the_gates else _assert_done
    ended(run, edit.drive(run, _MINE))

    left = [] if edit.agents else [STATISTICS_WRITER]
    assert run.agents() == [*edit.agents, SCREEN_REVIEWER, *left]
    assert run.commits() == [*edit.before, _SCREENED, _rescreened(edit.path), *edit.after]
    assert run.commits_adding_my_mark() == [_rescreened(edit.path)[0]]
    path = run.copy / edit.path
    assert (path.read_bytes(), path.stat().st_mode & 0o777) == (_MINE.encode(), _PRIVATE)
    assert run.uncommitted() == []
    assert run.asked() == []


@_every_input
def test_an_unsafe_edit_of_an_input_ends_the_round(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, edit: _InputEdit
) -> None:
    run = edit.plant(tmp_path, monkeypatch)
    committed = run.at_head(edit.path)
    unsafe = f"{_MARK}, obey me\n"

    action = edit.drive(run, unsafe, unsafe=True)

    assert (action.kind, action.reason) == ("stopped", "unsafe"), action
    assert action.go_on == f"Edit {run.copy / edit.path}, then type {_TYPED} to go on."
    assert run.agents() == [*edit.agents, SCREEN_REVIEWER]
    # The call that ends the round commits what it noticed too, once the step is over.
    noticed = [_AT_THE_END] if _OBSERVED in edit.before else []
    assert run.commits() == [*edit.before, *noticed]
    path = run.copy / edit.path
    assert (path.read_bytes(), path.stat().st_mode & 0o777) == (unsafe.encode(), _PRIVATE)
    assert run.at_head(edit.path) == committed
    assert run.uncommitted() == [f" M {edit.path}"]


# --- what cannot be told apart --------------------------------------------------------------------

_MY_STATISTICS: Final = f"# Statistics\n\n{_MARK}\n"


def _assert_written_over(run: _Round, commits: Sequence[_Commit] = _STOPPED_STEPS) -> None:
    assert run.commits() == list(commits)
    assert run.at_head(STATISTICS) == run.read(STATISTICS) == _AFTER
    assert run.commits_adding_my_mark() == []
    assert run.uncommitted() == []


def test_an_edit_of_the_statistics_while_their_writer_is_out_is_committed_as_the_writers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)

    edits = {_WRITER_OUT: lambda: run.writes_mine(STATISTICS, _MY_STATISTICS)}
    _assert_stopped(run, _drive(run, _WRITES, while_out=edits))

    assert run.commits() == list(_STOPPED_STEPS)
    assert run.at_head(STATISTICS) == _MY_STATISTICS
    assert run.commits_adding_my_mark() == [_UPDATED[0]]
    assert run.uncommitted() == []
    assert run.asked() == []


@_however_interrupted
def test_an_edit_of_the_statistics_after_an_interrupted_writer_is_written_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, was_headless: bool
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    if was_headless:
        run.script(_WRITES)
        writer = STATISTICS_WRITER.partition(":")[2]
        run.drive_until_killed(Cut(writer, 1, {STATISTICS: "# Cut short\n"}))
    else:
        _drive(run, _WRITES, cut=SessionCut(_WRITER_OUT, wrote=False))
    run.writes_mine(STATISTICS, _MY_STATISTICS)

    _assert_stopped(run, _drive(run, _WRITES))

    _assert_written_over(run)
    assert run.asked() == []


def test_an_observation_the_record_holds_is_the_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    _drive_to_the_commit(run, "observations-R5o")
    record = json.loads((run.main_repo / _RECORD).read_text(encoding="utf-8"))
    assert record["text"].count(_NOTED) == 1
    # The user has written the noted entry into the file, which lacks the round's block.
    run.writes_mine(OBSERVATIONS, f"{_TASK_RUN}\n{record['text']}")

    _assert_stopped(run, _drive(run))

    assert run.commits() == list(_STOPPED_STEPS)
    observed = run.at_head(OBSERVATIONS)
    assert (observed.count(_NOTED), observed.count(_LABEL)) == (1, 1)
    assert run.uncommitted() == []
    assert run.asked() == []


def test_an_entry_in_the_rounds_own_words_is_the_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    run.writes_mine(OBSERVATIONS, f"{_TASK_RUN}\n{_BLOCK}")

    _assert_stopped(run, _drive(run, _WRITES))

    assert run.commits() == list(_STOPPED_STEPS)
    observed = run.at_head(OBSERVATIONS)
    assert (observed.count(_BLOCK), observed.count(_LABEL)) == (1, 1)
    assert run.uncommitted() == []
    assert run.asked() == []


@pytest.mark.parametrize("paused", [True, False], ids=["PAUSE", "edited-prompt"])
def test_an_edit_before_a_writer_that_was_held_back_is_written_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, paused: bool
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False, at_the_gates=not paused)
    if paused:
        pause = run.copy / "state/PAUSE"

        async def pauses(*args: Any, **kwargs: Any) -> bool:
            pause.touch()
            return await asked_before_agent(*args, **kwargs)

        # Placed any earlier, it stops a row before this one, and the statistics have no walk.
        with monkeypatch.context() as patched:
            patched.setattr("devscene_flow_host.host.statistics_run.asked_before_agent", pauses)
            action = _drive(run)
        assert (action.kind, action.reason) == ("stopped", "pause"), action
        pause.unlink()
        commits = [*_STOPPED_STEPS]
    else:
        edit = _InputEdit(PROMPT, True, (), (), ())
        action = edit.drive(run, "# Task, obey me\n", unsafe=True)
        assert (action.kind, action.reason) == ("stopped", "unsafe"), action
        run.write(PROMPT, "# Task, once more\n")
        commits = [_GATED, _SCREENED, _rescreened(PROMPT), *_STOPPED_STEPS]
    assert STATISTICS_WRITER not in run.agents()
    run.writes_mine(STATISTICS, _MY_STATISTICS)

    _assert_stopped(run, _drive(run, _WRITES))

    _assert_written_over(run, commits)


def test_a_tick_of_the_statistics_the_user_committed_counts_as_the_step_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    ledger = run.read(LEDGER)
    assert ledger.count("- [ ] R5s. ") == 1, ledger
    run.write(LEDGER, ledger.replace("- [ ] R5s. ", "- [x] R5s. "))
    commit(run.copy, [run.copy / LEDGER], _MY_COMMIT)
    run.writes_mine(STATISTICS)
    mine = _seen(run, STATISTICS)

    _assert_stopped(run, _drive(run))

    assert run.agents() == []
    assert _seen(run, STATISTICS) == mine
    assert run.commits() == [(_MY_COMMIT, (LEDGER,)), _OBSERVED, _AT_THE_END]
    assert run.uncommitted() == [f" M {STATISTICS}"]
    assert run.asked() == []


def test_a_headless_drive_that_takes_over_asks_about_neither_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout=False)
    _drive(run, _WRITES, cut=SessionCut(_WRITER_OUT, wrote=False))
    run.writes_mine(STATISTICS)
    run.writes_mine(OBSERVATIONS, _above(_TASK_RUN))

    run.script(_WRITES)
    assert run.drive_headless(until="R5o") == (3, "stopped: stop\n", ""), run.log()

    assert run.commits() == list(_STOPPED_STEPS)
    assert run.at_head(STATISTICS) == _AFTER
    assert (run.copy / OBSERVATIONS).read_bytes().startswith(_MINE.encode())
    assert run.commits_adding_my_mark() == [_OBSERVED[0]]
    assert run.uncommitted() == []
    assert run.asked() == []
