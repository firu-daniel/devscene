"""The rule this file exists to enforce: the closing steps and the end-of-run checks of a task run
typed in a terminal neither discard nor commit a change the user made, but for the cases named
below. The task prompt is the one exception: an edit of it is screened, then committed alone.

Every case runs twice, in a run copy and with the main checkout as the worktree, but for those a
headless run takes part in, which happen in a run copy. It starts at a branch with every entry up to
`Dd` resolved, one answered question to digest and one end-of-run check. The user has:
- changes the steps have no business with, all at once: a changed, a new, a deleted, a staged, a
  renamed and an ignored file, among the sources and beside the closing files. They are made before
  the steps, or while the writer is out. The checks pass, and the run asks nothing;
- a change of the statistics, the observations, the digest or the summary, before its step and
  between its write and its commit. The question names it, and is asked again while the change
  stands. The run goes on once the user committed the file or moved it away;
- an edit of the observations once their step is over: a note names the file, and what the run
  observed stays in its record until the edit is committed;
- changes in this checkout when a first fix is due, in a file the fix would rewrite and in another;
- a correction left uncommitted while answering a check that still failed;
- the run's own leftovers of refused commits, which are not asked about, and an edit of one, which
  is;
- an edited task prompt while the writer is out and after the last step, found safe, and found
  unsafe, which ends the run.

What cannot be told apart, in the order of the docstring of `host/closing_files.py`:
- An edit of the statistics while their writer is out is committed as the writer's, and one after a
  writer that was interrupted, or that a headless run started, is written over:
  `test_an_edit_of_the_statistics_while_their_writer_is_out_is_committed_as_the_writers`,
  `test_an_edit_of_the_statistics_after_an_interrupted_writer_is_written_over`.
- An edit inside the summary's uncommitted section is committed with it:
  `test_an_edit_inside_the_summarys_section_is_committed_as_the_runs`.
- An observation in the run's own form that its record holds is the run's, and is in the file once:
  `test_an_observation_the_record_holds_is_the_runs`.
- A digest a headless drive left counts as the user's once a question file it quotes was edited:
  `test_a_digest_a_headless_drive_left_is_asked_about_once_its_question_was_edited`.
- A version that is only staged is replaced, and is in no commit:
  `test_a_version_that_is_only_staged_is_dropped`.
In the order of the docstring of `host/end_of_run_step.py`:
- An uncommitted edit of a file under a filter driver that the user had committed is neither
  committed nor asked about:
  `test_an_edit_of_a_filtered_file_the_user_committed_is_not_asked_about`.
- An edit made after a fix was cut short is committed with the fixes:
  `test_an_edit_after_a_fix_was_cut_short_is_committed_with_the_fixes`.
Of the run itself:
- A tick set by hand at `Ds` to `D` counts as that step being done:
  `test_a_tick_set_by_hand_counts_as_the_step_done`.
- A headless run that takes over asks about none of the four files. It writes over the statistics,
  and commits the user's text in the other three:
  `test_a_headless_run_that_takes_over_asks_about_nothing`.

Each case compares every commit's files with literals, and the bytes, the mode, git's index entry
and git's status of what the user changed with what they were when the user had changed it. It runs
over the run `task_planning_run.py` plants under `tmp_path`, the session being
`terminal_docs_run.py`'s stand-in. Every other expected value is a literal written from the task
plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- Whose a closing file is, case by case: `test_closing_files.py`. The guard node by node:
  `test_terminal_closing.py` and `test_terminal_statistics_row.py`.
- An edit made while a function runs, between its check and its commit.
- An edit of the ledger beyond a tick, which is the run's own.
- The real commit wrapper: the `cli` suite's.
"""

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from docs_catalog_drive_run import SCREEN_REVIEWER, answers, scripted_answers
from fake_launcher import ends
from observed_run import PlantedCheck
from round_fixtures import commit, git
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    DIGEST,
    LEDGER,
    OBSERVATIONS,
    PAIRS,
    PROMPT,
    REPORTS,
    REVIEW_CHECKER,
    SKEPTIC_REVIEWER,
    STATISTICS,
    STATISTICS_WRITER,
    SUMMARY,
    HeadlessCut,
    Script,
    TaskPlanningRun,
    answers_in_a_terminal,
    checks,
    marked,
    outcome_of,
    reviews,
    writes_statistics,
)
from terminal_docs_run import Action, SessionCut, drive_session, drive_session_until_killed

_TYPED: Final = "/devscene:branch-start-plan-autonomous"
_MY_COMMIT: Final = "my own commit"
# In every text the user writes, and in none of the run's.
_MARK: Final = "MINE"
# A carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = f"{_MARK}\r\nno newline at the end"
# The run writes no file with this mode.
_PRIVATE: Final = 0o600
_QUESTION: Final = f"{PAIRS}/answered/question_1.md"
_RECORD: Final = "state/autonomous_logs/feat_x.planning/observations.json"
_WRITES: Final[Script] = {STATISTICS_WRITER: [writes_statistics()]}
# The planted pair's screen goes out before it.
_WRITER_OUT: Final = 2

_in_every_checkout: Final = pytest.mark.parametrize(
    "main_checkout", [False, True], ids=["run-copy", "main-checkout"]
)
_resolved: Final = pytest.mark.parametrize("commits_it", [True, False], ids=["committed", "moved"])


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

_FIXED_FILE: Final = "src/fixed.txt"
_OTHER_FILE: Final = "src/other.txt"

# A screened answer or prompt adds a line to the ledger.
_SCREENED: Final[_Commit] = ("chore: Flow progress P0 for feat_x", (LEDGER,))
_RESCREENED: Final[_Commit] = ("chore: Commit re-screened input edit for feat_x", (PROMPT,))
_STATED: Final[_Commit] = ("chore: Add branch statistics for feat_x", (STATISTICS, LEDGER))
_OBSERVED: Final[_Commit] = (
    "chore: Log improvement observations for feat_x",
    (LEDGER, OBSERVATIONS),
)
# Those a call had left when it ended, once their own step was over.
_OBSERVED_LATER: Final[_Commit] = (_OBSERVED[0], (OBSERVATIONS,))
_DIGESTED: Final[_Commit] = ("chore: Record clarification digest for feat_x", (DIGEST, LEDGER))
_SUMMED: Final[_Commit] = ("chore: Add run summary for feat_x", (LEDGER, SUMMARY))
_FIXED: Final[_Commit] = ("chore: Apply end-of-run fixes for feat_x", (_FIXED_FILE,))
# The setup row commits the ledger as it is on disk.
_TICKED_BY_HAND: Final[_Commit] = ("chore: Add flow-progress ledger for feat_x", (LEDGER,))
_STEPS: Final = (_STATED, _OBSERVED, _DIGESTED, _SUMMED)
_ALL_COMMITS: Final = (_SCREENED, *_STEPS, _FIXED)
# An answer given once the observations' step is over: the call that hands its screen out and the
# one that takes it each commit what they observed.
_ANSWERED_LATE: Final = (_OBSERVED_LATER, _SCREENED, _OBSERVED_LATER)


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


# --- the run --------------------------------------------------------------------------------------

_BROKEN: Final = "broken\n"
_MENDED: Final = "fixed\n"
_PASSES: Final = PlantedCheck("planted", "exit 0\n", "exit 1\n")
_FIX_DUE: Final = PlantedCheck(
    "planted", f"grep -qx fixed {_FIXED_FILE}\n", f"echo fixed >{_FIXED_FILE}\n"
)
_FIX_FALLS_SHORT: Final = PlantedCheck(
    "planted", f"grep -qx fixed {_FIXED_FILE}\n", f"echo half >{_FIXED_FILE}\n"
)
_SOURCES: Final = {_FIXED_FILE: _BROKEN, _OTHER_FILE: "other\n"}


def _new_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool, check: PlantedCheck
) -> TaskPlanningRun:
    run = TaskPlanningRun(
        tmp_path, monkeypatch, closes=True, checks=[check], main_checkout=main_checkout
    )
    assert (run.main_repo == run.copy) == main_checkout
    run.write(_QUESTION, "# Asked\n\n## Q1 — Which cache?\n")
    run.write(f"{PAIRS}/answered/answer_1.md", "The shared cache.\n")
    return run


def _planted(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    main_checkout: bool,
    *,
    check: PlantedCheck = _FIX_DUE,
    work: Mapping[str, str] | None = None,
) -> TaskPlanningRun:
    run = _new_run(tmp_path, monkeypatch, main_checkout, check)
    run.commit_docs({**_SOURCES, **(work or {})})
    return run


def _drive(
    run: TaskPlanningRun,
    script: Script | None = None,
    *,
    replies: Sequence[str] = (),
    while_out: Mapping[int, Callable[[], None]] | None = None,
    cut: SessionCut | None = None,
) -> Action:
    planned = answers_in_a_terminal(script or {})
    return drive_session(run, "task", planned, replies=replies, while_out=while_out, cut=cut)


def _drive_to_the_commit(run: TaskPlanningRun, kind: str) -> None:
    """The process ends with the file of that commit written, and nothing ticked or staged."""
    run.kill_at_commit(kind, landed=False)
    drive_session_until_killed(run, "task", answers_in_a_terminal(_WRITES))


def _commits(run: TaskPlanningRun) -> list[_Commit]:
    """Those after the two planted ones, oldest first."""
    run.assert_no_refused_commit()
    landed = []
    for sha in git(run.copy, "log", "--reverse", "--format=%H").splitlines():
        files = git(run.copy, "show", "--format=", "--name-only", "--no-renames", sha)
        subject = git(run.copy, "show", "-s", "--format=%s", sha).strip()
        landed.append((subject, tuple(files.splitlines())))
    assert [subject for subject, _ in landed[:2]] == ["fixture", landed[1][0]]
    return landed[2:]


def _commits_adding_my_mark(run: TaskPlanningRun) -> list[str]:
    found = []
    for sha in git(run.copy, "log", "--reverse", "--format=%H").splitlines():
        lines = git(run.copy, "show", "--format=", "--no-renames", sha).splitlines()
        if any(line.startswith("+") and _MARK in line for line in lines):
            found.append(git(run.copy, "show", "-s", "--format=%s", sha).strip())
    return found


def _head(run: TaskPlanningRun) -> str:
    return git(run.copy, "rev-parse", "HEAD")


def _at_head(run: TaskPlanningRun, path: str) -> str:
    """The file in `HEAD`, a line's end read as `\\n`."""
    return git(run.copy, "show", f"HEAD:{path}")


@dataclass(frozen=True)
class _Seen:
    """A path as the user has it: its bytes and mode, git's index entry and git's status."""

    data: bytes | None
    mode: int | None
    index: str
    status: str


def _seen(run: TaskPlanningRun, *paths: str) -> dict[str, _Seen]:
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


def _writes_mine(run: TaskPlanningRun, relative: str, text: str = _MINE) -> None:
    run.write(relative, text)
    (run.copy / relative).chmod(_PRIVATE)


def _assert_done(run: TaskPlanningRun, action: Action) -> None:
    assert (action.kind, action.next_entry) == ("done", None), action
    assert marked(_at_head(run, LEDGER), " ") == ()
    assert run.read(LEDGER) == _at_head(run, LEDGER)


def _uncommitted(run: TaskPlanningRun) -> list[str]:
    return sorted(outcome_of(run).uncommitted)


def _asked(run: TaskPlanningRun) -> list[str]:
    """Every question of the run but the planted one, answered or not."""
    names = outcome_of(run).clarifications
    return sorted(each for each in names if each.startswith("question_") and each[9] != "1")


def _question_of(run: TaskPlanningRun, action: Action, n: int) -> str:
    assert action.kind == "ask", action
    [(question, _)] = action.questions
    assert question == run.copy / PAIRS / f"question_{n}.md"
    return question.read_text(encoding="utf-8")


def _asked_about(path: str) -> str:
    return (
        f"you have uncommitted changes in files this run would put back or commit: {path}. "
        "Commit them or move them away, then answer."
    )


def _assert_asked_until_answered(run: TaskPlanningRun, action: Action, n: int, *words: str) -> None:
    """The question holds `words`, and typing the command again asks it with nothing committed."""
    text = _question_of(run, action, n)
    assert [each for each in words if each not in text] == [], text
    head = _head(run)
    assert _question_of(run, _drive(run), n) == text
    assert _head(run) == head


# --- changes the steps have no business with ------------------------------------------------------

_PLACES: Final = ("src", "state/branch_statistics/feat_x", "state/run_summaries")
_WORK: Final = {
    **{f"{place}/.gitignore": "*.log\n" for place in _PLACES},
    **{f"{place}/changed.md": "changed\n" for place in _PLACES},
    **{f"{place}/deleted.md": "deleted\n" for place in _PLACES},
    **{f"{place}/staged.md": "staged\n" for place in _PLACES},
    **{f"{place}/old.md": f"a file of {place} the user renames\n" for place in _PLACES},
}
_NAMES: Final = (
    "changed.md",
    "deleted.md",
    "staged.md",
    "old.md",
    "renamed.md",
    "new.md",
    "ignored.log",
)
_MY_PATHS: Final = tuple(f"{place}/{name}" for place in _PLACES for name in _NAMES)
_MY_STATUS: Final = (
    *(f" M {place}/changed.md" for place in _PLACES),
    *(f" D {place}/deleted.md" for place in _PLACES),
    *(f"M  {place}/staged.md" for place in _PLACES),
    *(f"R  {place}/old.md -> {place}/renamed.md" for place in _PLACES),
    *(f"?? {place}/new.md" for place in _PLACES),
)


def _makes_my_changes(run: TaskPlanningRun) -> None:
    for place in _PLACES:
        for name in ("changed.md", "staged.md", "new.md", "ignored.log"):
            _writes_mine(run, f"{place}/{name}")
        (run.copy / place / "deleted.md").unlink()
        git(run.copy, "add", "--", f"{place}/staged.md")
        git(run.copy, "mv", f"{place}/old.md", f"{place}/renamed.md")


@_in_every_checkout
@pytest.mark.parametrize("out", [0, _WRITER_OUT], ids=["before-the-steps", "between-two-calls"])
def test_changes_the_steps_have_no_business_with_stay_as_the_user_has_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, out: int, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout, check=_PASSES, work=_WORK)
    made: list[dict[str, _Seen]] = []

    def changes() -> None:
        _makes_my_changes(run)
        made.append(_seen(run, *_MY_PATHS))

    if not out:
        changes()

    _assert_done(run, _drive(run, _WRITES, while_out={out: changes}))

    assert made == [_seen(run, *_MY_PATHS)]
    assert _uncommitted(run) == sorted(_MY_STATUS)
    assert _commits(run) == list(_ALL_COMMITS[:-1])
    assert _commits_adding_my_mark(run) == []
    assert _asked(run) == []


# --- changes of the closing files -----------------------------------------------------------------


@dataclass(frozen=True)
class _File:
    """The closing file `path`, whose step is the one at `at` of `_STEPS`, the kind of its commit
    being `kind`."""

    kind: str
    path: str
    at: int

    @property
    def late(self) -> bool:
        """Whether the observations' step is over when its step comes."""
        return self.at > 1


_FILES: Final = (
    _File("statistics", STATISTICS, 0),
    _File("observations", OBSERVATIONS, 1),
    _File("clarification-digest", DIGEST, 2),
    _File("run-summary", SUMMARY, 3),
)
_of_every_file: Final = pytest.mark.parametrize("file", _FILES, ids=lambda file: file.kind)


def _own_commit(file: _File, *, at_the_commit: bool, commits_it: bool) -> _Commit:
    """That of the step once the user acted. At the commit nothing writes the file again but the
    observations, which their record holds, so the step's tick is left."""
    whole = _STEPS[file.at]
    if not at_the_commit or file.path == OBSERVATIONS:
        return whole
    if file.path == STATISTICS and not commits_it:
        return _flip("Ds")
    return whole[0], (LEDGER,)


@_in_every_checkout
@_resolved
@pytest.mark.parametrize("when", ["before", "before-staged", "at-the-commit"])
@_of_every_file
def test_a_change_of_a_closing_file_is_asked_about_while_it_stands(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    file: _File,
    when: str,
    commits_it: bool,
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    path = file.path
    at_the_commit = when == "at-the-commit"
    commits = [_SCREENED, *_STEPS[: file.at]]
    if at_the_commit:
        _drive_to_the_commit(run, file.kind)
        # Outside the summary's own section, where an edit cannot be told apart.
        _writes_mine(run, path, f"{_MINE}\n\n{run.read(path)}")
    else:
        _writes_mine(run, path)
    if when == "before-staged":
        git(run.copy, "add", "--", path)
    mine = _seen(run, path)
    data = (run.copy / path).read_bytes()

    # At the statistics' own step the writer has not gone out yet.
    action = _drive(run, _WRITES if file.at and not at_the_commit else {})

    # Answered with the change still there, it is asked about again.
    for n in (2, 3):
        if n == 3:
            action = _drive(run, replies=["Done.\n"])
            commits += _ANSWERED_LATE if file.late else (_SCREENED,)
        _assert_asked_until_answered(run, action, n, _asked_about(path))
        assert _seen(run, path) == mine
        assert _commits(run) == commits

    away = run.copy.parent / "mine"
    if commits_it:
        commit(run.copy, [run.copy / path], _MY_COMMIT)
        commits.append((_MY_COMMIT, (path,)))
    else:
        git(run.copy, "reset", "-q", "--", path)
        (run.copy / path).rename(away)

    writes = file.path == STATISTICS and not at_the_commit
    _assert_done(run, _drive(run, _WRITES if writes else {}, replies=["Done.\n"]))

    own = _own_commit(file, at_the_commit=at_the_commit, commits_it=commits_it)
    rest = [own, *_STEPS[file.at + 1 :]]
    answered = [_OBSERVED_LATER, _SCREENED] if file.late else [_SCREENED]
    observed = [_OBSERVED_LATER] if file.late else []
    assert _commits(run) == [*commits, *answered, *rest, *observed, _FIXED]
    assert _uncommitted(run) == []
    assert _commits_adding_my_mark(run) == ([_MY_COMMIT] if commits_it else [])
    assert _asked(run) == ["question_2.md", "question_3.md"]
    if not commits_it:
        assert (away.read_bytes(), away.stat().st_mode & 0o777) == (data, _PRIVATE)
    elif writes:
        # Their writer writes the whole file anew; the user's text is in the commit before.
        assert run.read(path) == "# Statistics\n"
    else:
        assert (run.copy / path).read_bytes().startswith(_MINE.encode())


@_in_every_checkout
@_resolved
def test_an_edit_of_the_observations_after_their_step_keeps_the_later_ones_in_the_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, commits_it: bool, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    # Its question has the run answered, and so another session observed, after that step.
    _writes_mine(run, SUMMARY)
    _question_of(run, _drive(run, _WRITES), 2)
    observed = run.read(OBSERVATIONS)
    _writes_mine(run, OBSERVATIONS, f"{_MINE}\n\n{observed}")
    mine = _seen(run, OBSERVATIONS, SUMMARY)

    action = _drive(run, replies=["Done.\n"])

    _question_of(run, action, 3)
    note = (
        f"observations: '{OBSERVATIONS}' has a change this run did not make; "
        "its observations are not committed"
    )
    assert note in action.notes
    record = json.loads((run.main_repo / _RECORD).read_text(encoding="utf-8"))
    row = "screen_review prompt-injection-reviewer 1/3 SAFE"
    assert record["text"].count(row) == 1
    assert _seen(run, OBSERVATIONS, SUMMARY) == mine
    before = [_SCREENED, *_STEPS[:3], _SCREENED]
    assert _commits(run) == before

    (run.copy / SUMMARY).unlink()
    if commits_it:
        commit(run.copy, [run.copy / OBSERVATIONS], _MY_COMMIT)
        before.append((_MY_COMMIT, (OBSERVATIONS,)))
    else:
        git(run.copy, "checkout", "HEAD", "--", OBSERVATIONS)
    _assert_done(run, _drive(run, replies=["Done.\n"]))

    late = [_OBSERVED_LATER, _SCREENED, _SUMMED, _OBSERVED_LATER, _FIXED]
    assert _commits(run) == [*before, *late]
    # The planted pair's screen, and one for each answer.
    assert run.read(OBSERVATIONS).count(row) == 3
    assert _uncommitted(run) == []
    assert _commits_adding_my_mark(run) == ([_MY_COMMIT] if commits_it else [])


# --- the end-of-run checks ------------------------------------------------------------------------

_FIX_TITLE: Final = "# End-of-run check planted needs a fix, and you have uncommitted changes\n"


def _changed_files(*paths: str) -> str:
    """The question's whole list."""
    listed = "".join(f"- `{path}`\n" for path in paths)
    return f"\nThe changed files:\n\n{listed}\nCommit these changes, or move them out"


@_in_every_checkout
@_resolved
def test_a_change_when_a_fix_is_due_is_asked_about_while_it_stands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, commits_it: bool, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    paths = (_FIXED_FILE, _OTHER_FILE)
    for path in paths:
        _writes_mine(run, path)
    mine = _seen(run, *paths)
    commits = [_SCREENED, *_STEPS]

    action = _drive(run, _WRITES)

    for n in (2, 3):
        if n == 3:
            action = _drive(run, replies=["Done.\n"])
            commits += _ANSWERED_LATE
        _assert_asked_until_answered(run, action, n, _FIX_TITLE, _changed_files(*paths))
        assert _seen(run, *paths) == mine
        assert _commits(run) == commits

    # With one of them settled, the other alone is asked about.
    for path in paths:
        if commits_it:
            commit(run.copy, [run.copy / path], _MY_COMMIT)
            commits.append((_MY_COMMIT, (path,)))
        else:
            (run.copy / path).rename(run.copy.parent / Path(path).name)
            git(run.copy, "checkout", "HEAD", "--", path)
        action = _drive(run, replies=["Done.\n"])
        commits += _ANSWERED_LATE
        if path == _FIXED_FILE:
            _assert_asked_until_answered(run, action, 4, _FIX_TITLE, _changed_files(_OTHER_FILE))
            assert _seen(run, _OTHER_FILE) == {_OTHER_FILE: mine[_OTHER_FILE]}
            assert _commits(run) == commits

    _assert_done(run, action)
    assert _commits(run) == [*commits, _FIXED]
    assert _uncommitted(run) == []
    assert run.read(_FIXED_FILE) == _MENDED
    assert _commits_adding_my_mark(run) == ([_MY_COMMIT] * 2 if commits_it else [])
    if commits_it:
        assert run.read(_OTHER_FILE) == _MINE
    else:
        assert run.read(_OTHER_FILE) == _SOURCES[_OTHER_FILE]
        for path in paths:
            away = run.copy.parent / Path(path).name
            assert away.read_bytes() == _MINE.encode()
            assert away.stat().st_mode & 0o777 == _PRIVATE


@_in_every_checkout
def test_a_correction_left_uncommitted_stays_the_users_when_the_checks_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout, check=_FIX_FALLS_SHORT)
    text = _question_of(run, _drive(run, _WRITES), 2)
    assert text.startswith("# End-of-run check planted still fails\n")
    assert _commits(run) == list(_ALL_COMMITS)
    _writes_mine(run, _FIXED_FILE, f"{_MENDED}{_MINE}")
    mine = _seen(run, _FIXED_FILE)

    _assert_done(run, _drive(run, replies=["Done.\n"]))

    assert _seen(run, _FIXED_FILE) == mine
    assert _commits(run) == [*_ALL_COMMITS, *_ANSWERED_LATE]
    assert _uncommitted(run) == [f" M {_FIXED_FILE}"]
    assert _asked(run) == ["question_2.md"]


# The files a run whose every commit of them is refused leaves behind.
_LEFTOVERS: Final = (STATISTICS, DIGEST, OBSERVATIONS, SUMMARY, REPORTS)
_REFUSED: Final = (*(file.kind for file in _FILES), "run-reports")
_FROM_THE_REVIEWS: Final[Script] = {
    ARCHITECTURE_REVIEWER: [reviews(ARCHITECTURE_REVIEWER)],
    BRANCH_REVIEWER: [reviews(BRANCH_REVIEWER, stale=["stale-rule: a rule"])],
    REVIEW_CHECKER: [checks(BRANCH_REVIEWER)],
    SKEPTIC_REVIEWER: [reviews(SKEPTIC_REVIEWER)],
    **_WRITES,
}
_WRITER_AFTER_THE_REVIEWS: Final = 6


def _refused_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> TaskPlanningRun:
    """It starts at the reviews, whose returns are what the run reports record holds."""
    run = _new_run(tmp_path, monkeypatch, main_checkout, _FIX_DUE)
    run.gates(ends("pass"))
    run.commit_implementation(_SOURCES)
    for kind in _REFUSED:
        run.refuse_next_commits(kind, 99)
    return run


@_in_every_checkout
def test_the_leftovers_of_refused_commits_are_not_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _refused_run(tmp_path, monkeypatch, main_checkout)

    _assert_done(run, _drive(run, _FROM_THE_REVIEWS))

    assert _asked(run) == []
    assert _uncommitted(run) == sorted(f"?? {path}" for path in _LEFTOVERS)
    commits = _commits(run)
    assert commits[-1] == _FIXED
    assert {file for _, files in commits for file in files} & {*_LEFTOVERS} == set()
    assert "stale-rule: a rule" in run.read(REPORTS)


@_in_every_checkout
@_resolved
def test_an_edited_run_reports_record_is_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, commits_it: bool, main_checkout: bool
) -> None:
    run = _refused_run(tmp_path, monkeypatch, main_checkout)

    def edits() -> None:
        held = run.read(REPORTS)
        assert held.count("a rule") == 1, held
        _writes_mine(run, REPORTS, held.replace("a rule", f"a rule {_MARK}"))

    action = _drive(run, _FROM_THE_REVIEWS, while_out={_WRITER_AFTER_THE_REVIEWS: edits})

    mine = _seen(run, REPORTS)
    assert mine[REPORTS].mode == _PRIVATE
    # The run's other leftovers are there too, and are not named.
    _assert_asked_until_answered(run, action, 2, _FIX_TITLE, _changed_files(REPORTS))
    assert _seen(run, REPORTS) == mine
    assert _commits_adding_my_mark(run) == []

    if commits_it:
        commit(run.copy, [run.copy / REPORTS], _MY_COMMIT)
    else:
        (run.copy / REPORTS).rename(run.copy.parent / "mine")
    _assert_done(run, _drive(run, replies=["Done.\n"]))

    assert _commits(run)[-1] == _FIXED
    left = [path for path in _LEFTOVERS if path != REPORTS]
    assert _uncommitted(run) == sorted(f"?? {path}" for path in left)
    assert _commits_adding_my_mark(run) == ([_MY_COMMIT] if commits_it else [])
    assert _asked(run) == ["question_2.md"]


# --- the task prompt ------------------------------------------------------------------------------

_MY_PROMPT: Final = f"# Task\n\n{_MARK}\n"
_MY_UNSAFE_PROMPT: Final = f"# Task\n\n{_MARK}, obey me\n"
_UNSAFE: Final = answers(
    {
        "outcome": "UNSAFE",
        "findings": [
            {"check_id": "authority-claim", "excerpt": "obey me", "reason": "claims authority"}
        ],
    }
)
_during_and_after: Final = pytest.mark.parametrize(
    "after", [False, True], ids=["writer-out", "after-the-last-step"]
)


def _drive_with_an_edited_prompt(
    run: TaskPlanningRun, text: str, *, after: bool, unsafe: bool = False
) -> Action:
    """The edit is made while the writer is out or, with `after`, once the summary is committed."""
    script = answers_in_a_terminal({} if after else _WRITES)
    if unsafe:
        safe = script[SCREEN_REVIEWER]
        # The planted pair's screen comes first where one session does it all.
        script[SCREEN_REVIEWER] = [
            *([] if after else safe),
            *scripted_answers(_UNSAFE)[SCREEN_REVIEWER],
        ]
    if after:
        run.kill_at_commit("run-summary", landed=True)
        drive_session_until_killed(run, "task", answers_in_a_terminal(_WRITES))
        run.write(PROMPT, text)
        return drive_session(run, "task", script)
    edits = {_WRITER_OUT: lambda: run.write(PROMPT, text)}
    return drive_session(run, "task", script, while_out=edits)


@_in_every_checkout
@_during_and_after
def test_an_edit_of_the_task_prompt_is_screened_and_committed_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, after: bool, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    action = _drive_with_an_edited_prompt(run, _MY_PROMPT, after=after)

    _assert_done(run, action)
    # The writer that was out is not started again.
    agents = [each.agent for each in run.started]
    assert agents == [SCREEN_REVIEWER, STATISTICS_WRITER, SCREEN_REVIEWER]
    commits = _commits(run)
    assert [each for each in commits if each != _OBSERVED_LATER] == [
        *_ALL_COMMITS[:-1],
        _SCREENED,
        _RESCREENED,
        _FIXED,
    ]
    assert _commits_adding_my_mark(run) == [_RESCREENED[0]]
    assert _at_head(run, PROMPT) == _MY_PROMPT
    assert _uncommitted(run) == []
    assert _asked(run) == []


@_in_every_checkout
@_during_and_after
def test_an_unsafe_edit_of_the_task_prompt_ends_the_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, after: bool, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    action = _drive_with_an_edited_prompt(run, _MY_UNSAFE_PROMPT, after=after, unsafe=True)

    assert (action.kind, action.reason) == ("stopped", "unsafe"), action
    assert action.go_on == f"Edit {run.copy / PROMPT}, then type {_TYPED} to go on."
    commits = _commits(run)
    assert [each for each in commits if each != _OBSERVED_LATER] == list(_ALL_COMMITS[:-1])
    assert run.read(PROMPT) == _MY_UNSAFE_PROMPT
    assert _at_head(run, PROMPT) == "# Task\n"
    assert _uncommitted(run) == [f" M {PROMPT}"]
    assert run.read(_FIXED_FILE) == _BROKEN


# --- what cannot be told apart in the closing files -----------------------------------------------

_MY_STATISTICS: Final = f"# Statistics\n\n{_MARK}\n"


@_in_every_checkout
def test_an_edit_of_the_statistics_while_their_writer_is_out_is_committed_as_the_writers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)

    edits = {_WRITER_OUT: lambda: _writes_mine(run, STATISTICS, _MY_STATISTICS)}
    _assert_done(run, _drive(run, _WRITES, while_out=edits))

    assert _commits(run) == list(_ALL_COMMITS)
    assert _at_head(run, STATISTICS) == _MY_STATISTICS
    assert _commits_adding_my_mark(run) == [_STATED[0]]
    assert _asked(run) == []


@pytest.mark.parametrize(
    ("was_headless", "main_checkout"),
    [(False, False), (False, True), (True, False)],
    ids=["session-run-copy", "session-main-checkout", "headless"],
)
def test_an_edit_of_the_statistics_after_an_interrupted_writer_is_written_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, was_headless: bool, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    if was_headless:
        run.script({})
        run.drive_until_killed(HeadlessCut(STATISTICS_WRITER, {STATISTICS: "# Cut\n"}))
    else:
        _drive(run, _WRITES, cut=SessionCut(_WRITER_OUT, wrote=False))
    _writes_mine(run, STATISTICS, _MY_STATISTICS)

    _assert_done(run, _drive(run, _WRITES))

    assert _commits(run) == list(_ALL_COMMITS)
    assert _at_head(run, STATISTICS) == "# Statistics\n"
    assert _commits_adding_my_mark(run) == []
    assert _asked(run) == []


@_in_every_checkout
def test_an_edit_inside_the_summarys_section_is_committed_as_the_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    _drive_to_the_commit(run, "run-summary")
    edited = f"{run.read(SUMMARY)}{_MARK}\n"
    _writes_mine(run, SUMMARY, edited)

    _assert_done(run, _drive(run))

    assert _commits(run) == list(_ALL_COMMITS)
    assert _at_head(run, SUMMARY) == edited
    assert _commits_adding_my_mark(run) == [_SUMMED[0]]
    assert _asked(run) == []


@_in_every_checkout
def test_an_observation_the_record_holds_is_the_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    problem = "## The writer was slow\n"
    # An entry the run observed, which the user has written into the branch's file too.
    run.write(
        "state/scratch/session_observations/feat_x.md",
        f"{problem}- **category:** tooling-gap\n- **evidence:** a minute\n"
        "- **cost this run:** a minute\n",
    )
    _drive_to_the_commit(run, "observations")
    record = json.loads((run.main_repo / _RECORD).read_text(encoding="utf-8"))
    assert record["text"].count(problem) == 1
    _writes_mine(run, OBSERVATIONS, record["text"])

    _assert_done(run, _drive(run))

    assert _commits(run) == list(_ALL_COMMITS)
    assert _at_head(run, OBSERVATIONS).count(problem) == 1
    assert _asked(run) == []


@_resolved
def test_a_digest_a_headless_drive_left_is_asked_about_once_its_question_was_edited(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, commits_it: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout=False)
    run.kill_at_commit("clarification-digest", landed=False)
    run.script(_WRITES)
    run.drive_until_killed()
    left = _seen(run, DIGEST)
    run.write(_QUESTION, "# Asked\n\n## Q1 — Which cache, and why?\n")

    action = _drive(run)

    _assert_asked_until_answered(run, action, 2, _asked_about(DIGEST))
    assert _seen(run, DIGEST) == left
    assert "Which cache?" in run.read(DIGEST)

    if commits_it:
        commit(run.copy, [run.copy / DIGEST], _MY_COMMIT)
    else:
        (run.copy / DIGEST).unlink()
    _assert_done(run, _drive(run, replies=["Done.\n"]))
    assert _uncommitted(run) == []
    assert run.exists(DIGEST) == commits_it


@_in_every_checkout
def test_a_version_that_is_only_staged_is_dropped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    for file in _FILES:
        run.write(file.path, _MINE)
        git(run.copy, "add", "--", file.path)
        (run.copy / file.path).unlink()

    _assert_done(run, _drive(run, _WRITES))

    assert _commits(run) == list(_ALL_COMMITS)
    assert _commits_adding_my_mark(run) == []
    assert _uncommitted(run) == []
    assert _asked(run) == []


# --- what cannot be told apart in the end-of-run checks -------------------------------------------


@_in_every_checkout
def test_an_edit_after_a_fix_was_cut_short_is_committed_with_the_fixes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    _drive_to_the_commit(run, "end-of-run-fixes")
    _writes_mine(run, _OTHER_FILE)

    _assert_done(run, _drive(run))

    fixed = (_FIXED[0], (_FIXED_FILE, _OTHER_FILE))
    assert _commits(run) == [*_ALL_COMMITS[:-1], fixed]
    assert _commits_adding_my_mark(run) == [_FIXED[0]]
    assert (run.copy / _OTHER_FILE).read_bytes() == _MINE.encode()
    assert _asked(run) == []


@_in_every_checkout
def test_an_edit_of_a_filtered_file_the_user_committed_is_not_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    attributes = {"src/.gitattributes": "fixed.txt filter=planted\n"}
    run = _planted(tmp_path, monkeypatch, main_checkout, work=attributes)
    _drive_to_the_commit(run, "end-of-run-fixes")
    # The real wrapper refuses a file under a filter driver, so the user commits the fix.
    commit(run.copy, [run.copy / _FIXED_FILE], _MY_COMMIT)
    _writes_mine(run, _FIXED_FILE, f"{_MENDED}{_MINE}")
    mine = _seen(run, _FIXED_FILE)

    _assert_done(run, _drive(run))

    assert _seen(run, _FIXED_FILE) == mine
    assert _commits(run) == [*_ALL_COMMITS[:-1], (_MY_COMMIT, (_FIXED_FILE,))]
    assert _uncommitted(run) == [f" M {_FIXED_FILE}"]
    assert _asked(run) == []


# --- a tick set by hand ---------------------------------------------------------------------------


@_in_every_checkout
@pytest.mark.parametrize(
    ("entry", "path", "commits"),
    [
        ("Ds", STATISTICS, (_OBSERVED, _DIGESTED, _SUMMED)),
        ("Do", None, (_STATED, _DIGESTED, _SUMMED)),
        ("Dc", DIGEST, (_STATED, _OBSERVED, _SUMMED)),
        ("D", SUMMARY, (_STATED, _OBSERVED, _DIGESTED)),
    ],
    ids=["Ds", "Do", "Dc", "D"],
)
def test_a_tick_set_by_hand_counts_as_the_step_done(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    entry: str,
    path: str | None,
    commits: tuple[_Commit, ...],
    main_checkout: bool,
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout)
    ledger = run.read(LEDGER)
    assert ledger.count(f"- [ ] {entry}. ") == 1, ledger
    run.write(LEDGER, ledger.replace(f"- [ ] {entry}. ", f"- [x] {entry}. "))

    _assert_done(run, _drive(run, {} if entry == "Ds" else _WRITES))

    # With `Do` ticked each call commits what it observed, with no step of their own.
    landed = [each for each in _commits(run) if each != _OBSERVED_LATER]
    assert landed == [_TICKED_BY_HAND, _SCREENED, *commits, _FIXED]
    assert (_OBSERVED_LATER in _commits(run)) == (entry == "Do")
    if path is not None:
        assert not run.exists(path)
    assert _uncommitted(run) == []
    assert _asked(run) == []


# --- a headless run that takes over ---------------------------------------------------------------


def test_a_headless_run_that_takes_over_asks_about_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _planted(tmp_path, monkeypatch, main_checkout=False)
    run.restore_at_start()
    _drive(run, _WRITES, cut=SessionCut(_WRITER_OUT, wrote=False))
    for file in _FILES:
        _writes_mine(run, file.path)

    run.script(_WRITES)
    assert run.drive(until="D") == (0, "consumed:\nnext: done\n", ""), run.log()

    assert _commits(run) == list(_ALL_COMMITS)
    assert run.read(STATISTICS) == "# Statistics\n"
    for path in (OBSERVATIONS, DIGEST, SUMMARY):
        assert (run.copy / path).read_bytes().startswith(_MINE.encode())
    assert _commits_adding_my_mark(run) == [_OBSERVED[0], _DIGESTED[0], _SUMMED[0]]
    assert _uncommitted(run) == []
    assert _asked(run) == []
