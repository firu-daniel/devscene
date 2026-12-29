"""The rule this file exists to enforce: the end-of-run checks of a user-review round typed in a
terminal neither discard nor commit a change the user made, but for the cases named below, and what
the round itself left uncommitted does not hold a fix up.

Every case has one check, whose fix rewrites one file. There is, when the fix is due:
- a change of the user's in that file and in another one, in a run copy and with the main checkout
  as the worktree. The question names both, and the fix runs once neither is left;
- what a second round's refused commits left: its four closing files, and the run reports record an
  earlier task run left. No question is asked;
- the same with an edit of the round's summary outside the run's sections, which alone is asked
  about;
- the record of a task run's fix that was cut short on the same branch, and a changed source file
  and workflow file. The question names both files.

What cannot be told apart at this point:
- An edit inside an uncommitted section of the summary is taken for the run's and not asked about:
  `test_an_edit_inside_the_rounds_section_is_not_asked_about`.
- While the record of an older run's fix cannot be decoded, a change counts as that fix's, so it is
  committed, or put back in a workflow file:
  `test_a_change_beside_an_older_record_that_cannot_be_decoded_counts_as_the_fixs`.
In `test_terminal_closing_users_changes.py`, through the same step and the same rules:
- An edit made after a fix was cut short is committed with the fixes:
  `test_an_edit_after_a_fix_was_cut_short_is_committed_with_the_fixes`.
- An uncommitted edit of a file under a filter driver that the user had committed is not asked
  about: `test_an_edit_of_a_filtered_file_the_user_committed_is_not_asked_about`.
- An observation in the run's own form that its record holds is the run's:
  `test_an_observation_the_record_holds_is_the_runs`.

Each case compares the bytes, the mode, git's index entry and git's status of what the user changed
with what they were when the user had changed it. The runs are `round_planning_run.py`'s and the
session is `terminal_docs_run.py`'s stand-in. Every other expected value is a literal written from
the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- What `test_terminal_closing_users_changes.py` proves through the same step: a question answered
  with the change still there, a correction left uncommitted after a question, and an edited run
  reports record.
- An entry of the observations in the round's own words:
  `test_terminal_review_closing_users_changes.py`.
- Whose a file is, case by case: `test_closing_files.py`. Which record is an older run's:
  `test_end_of_run_record.py`.
- A round cut short during its own fix: `test_terminal_review_checks_interruptions.py`.
- The real commit wrapper: the `cli` suite's.
"""

import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, tzinfo
from pathlib import Path
from typing import Final, TypeAlias

import pytest

from devscene_flow_host.host.closing_files import ClosingFilesRecord
from devscene_flow_host.host.end_of_run_record import EndOfRunRecord, end_of_run_record_path
from devscene_flow_host.host.phases import PHASE_TABLES, SETUP_TABLES
from docs_catalog_drive_run import FLOWS
from drive_scripts import run_digest
from fix_plan_drive_run import LEDGER, PAIRS, REVIEW
from observed_run import PlantedCheck
from round_fixtures import commit, git
from round_planning_run import ARCHIVED_ANSWER, OLD_DIGEST, RoundPlanningRun, updates_statistics
from task_planning_run import (
    ARCHITECTURE_REVIEWER,
    BRANCH_REVIEWER,
    DIGEST,
    OBSERVATIONS,
    PROMPT,
    REPORTS,
    SKEPTIC_REVIEWER,
    STATISTICS,
    STATISTICS_WRITER,
    SUMMARY,
    Script,
    answers_in_a_terminal,
    marked,
    reviews,
)
from terminal_docs_run import Action, drive_session, drive_session_until_killed

_MY_COMMIT: Final = "my own commit"
# In every text the user writes, and in none of the run's.
_MARK: Final = "MINE"
# A carriage return and no last newline show whether the bytes were rewritten.
_MINE: Final = f"{_MARK}\r\nno newline at the end"
# The run writes no file with this mode.
_PRIVATE: Final = 0o600

_FIXED_FILE: Final = "src/fixed.txt"
_OTHER_FILE: Final = "src/other.txt"
_WORKFLOW: Final = ".github/workflows/ci.yml"
_SOURCES: Final = {_FIXED_FILE: "broken\n", _OTHER_FILE: "other\n", _WORKFLOW: "on: push\n"}
_MENDED: Final = "fixed\n"

# A commit's subject and files.
_Commit: TypeAlias = tuple[str, tuple[str, ...]]

# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final[_Commit] = ("chore: Flow progress R0 for feat_x", (LEDGER,))
_SUMMED: Final[_Commit] = ("chore: Add run summary for feat_x", (LEDGER, SUMMARY))
# What a call had noticed when it ended.
_AT_THE_END: Final[_Commit] = ("chore: Log improvement observations for feat_x", (OBSERVATIONS,))
_FIXED: Final[_Commit] = ("chore: Apply end-of-run fixes for feat_x", (_FIXED_FILE,))


def _flip(entry: str) -> _Commit:
    return f"chore: Flow progress {entry} for feat_x", (LEDGER,)


_UP_TO_THE_SECTION: Final = (_flip("R5c"), _SUMMED)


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


# --- the round ------------------------------------------------------------------------------------


class _Round(RoundPlanningRun):
    """`mark_planted` is called once the round is planted: `commits` are those after it."""

    def __init__(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool = False
    ) -> None:
        # Outside both checkouts, where neither file is a change.
        self._fix_ran = tmp_path / "fix-ran"
        self._dies = tmp_path / "fix-dies"
        ran, dies = shlex.quote(str(self._fix_ran)), shlex.quote(str(self._dies))
        check = PlantedCheck(
            "planted",
            f"grep -qx fixed {_FIXED_FILE}\n",
            f"echo ran >>{ran}\necho fixed >{_FIXED_FILE}\n"
            f'if [ -e {dies} ]; then rm {dies}; kill -9 "$PPID"; exit 1; fi\n',
        )
        super().__init__(tmp_path, monkeypatch, main_checkout=main_checkout, checks=[check])
        assert (self.main_repo == self.copy) == main_checkout
        self.restore_at_start()
        for relative, text in _SOURCES.items():
            self.write(relative, text)
        self.commit(*_SOURCES)

    def plant_last_steps(
        self, prompt: str | None = None, clarifications: Mapping[str, str] | None = None
    ) -> None:
        """Round 1 with every entry up to `R5o` resolved."""
        self.plant_observed(typed=True, prompt=prompt, clarifications=clarifications)
        self.write(OBSERVATIONS, "# User-review fix round 1 — Fix 1\n")
        self.commit(OBSERVATIONS)
        self.mark_planted()

    def mark_planted(self) -> None:
        self._planted_commits = len(self._ids())

    def fix_dies_once(self) -> None:
        self._dies.touch()

    def fixes_run(self) -> int:
        ran = self._fix_ran
        return len(ran.read_text(encoding="utf-8").splitlines()) if ran.exists() else 0

    def _ids(self) -> list[str]:
        return git(self.copy, "log", "--reverse", "--format=%H").splitlines()

    def commits(self) -> list[_Commit]:
        """Oldest first."""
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

    def uncommitted(self) -> list[str]:
        status = git(self.copy, "status", "--porcelain", "--untracked-files=all")
        return sorted(status.splitlines())

    def writes_mine(self, relative: str, text: str = _MINE) -> None:
        self.write(relative, text)
        (self.copy / relative).chmod(_PRIVATE)


@dataclass(frozen=True)
class _Seen:
    """A path as the user has it: its bytes and mode, git's index entry and git's status."""

    data: bytes
    mode: int
    index: str
    status: str


def _seen(run: _Round, *paths: str) -> dict[str, _Seen]:
    return {
        relative: _Seen(
            (run.copy / relative).read_bytes(),
            (run.copy / relative).stat().st_mode & 0o777,
            git(run.copy, "ls-files", "--stage", "--", relative),
            git(run.copy, "status", "--porcelain", "-uall", "--", relative),
        )
        for relative in paths
    }


def _drive(run: _Round, script: Script | None = None, *, replies: Sequence[str] = ()) -> Action:
    planned = answers_in_a_terminal(script or {})
    return drive_session(run, "user_review", planned, replies=replies)


def _assert_done(run: _Round, action: Action) -> None:
    assert (action.kind, action.next_entry) == ("done", None), action
    ledger = git(run.copy, "show", f"HEAD:{LEDGER}")
    assert marked(ledger, " ") == ()
    assert run.read(LEDGER) == ledger
    assert run.read(_FIXED_FILE) == git(run.copy, "show", f"HEAD:{_FIXED_FILE}") == _MENDED


def _assert_asked(run: _Round, action: Action, n: int, *paths: str) -> None:
    """The question names the check, and `paths` as its whole list."""
    assert action.kind == "ask", action
    [(question, _)] = action.questions
    assert question == run.copy / PAIRS / f"question_{n}.md"
    text = question.read_text(encoding="utf-8")
    title = "# End-of-run check planted needs a fix, and you have uncommitted changes\n"
    assert text.startswith(title)
    listed = "".join(f"- `{path}`\n" for path in paths)
    assert f"\nThe changed files:\n\n{listed}\nCommit these changes, or move them out" in text


# --- a change when a fix is due -------------------------------------------------------------------


@pytest.mark.parametrize("main_checkout", [False, True], ids=["run-copy", "main-checkout"])
def test_a_change_when_a_fix_is_due_is_asked_about_before_the_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, main_checkout: bool
) -> None:
    run = _Round(tmp_path, monkeypatch, main_checkout)
    run.plant_last_steps()
    paths = (_FIXED_FILE, _OTHER_FILE)
    for path in paths:
        run.writes_mine(path)
    mine = _seen(run, *paths)

    action = _drive(run)

    _assert_asked(run, action, 1, *paths)
    assert run.fixes_run() == 0
    assert _seen(run, *paths) == mine
    assert run.commits() == [*_UP_TO_THE_SECTION]

    commit(run.copy, [run.copy / _FIXED_FILE], _MY_COMMIT)
    away = run.copy.parent / "mine"
    (run.copy / _OTHER_FILE).rename(away)
    git(run.copy, "checkout", "HEAD", "--", _OTHER_FILE)
    _assert_done(run, _drive(run, replies=["Done.\n"]))

    assert run.fixes_run() == 1
    assert run.commits() == [
        *_UP_TO_THE_SECTION,
        (_MY_COMMIT, (_FIXED_FILE,)),
        *(_AT_THE_END, _SCREENED, _AT_THE_END),
        _FIXED,
    ]
    assert run.commits_adding_my_mark() == [_MY_COMMIT]
    assert (away.read_bytes(), away.stat().st_mode & 0o777) == (_MINE.encode(), _PRIVATE)
    assert run.uncommitted() == []


# --- what the round left uncommitted --------------------------------------------------------------

_REFUSED: Final = (
    *("statistics-update", "observations", "clarification-digest", "run-summary"),
    "run-reports",
)
_LEFTOVERS: Final = (STATISTICS, OBSERVATIONS, DIGEST, SUMMARY, REPORTS)
_WRITES: Final[Script] = {STATISTICS_WRITER: [updates_statistics()]}
# Each step's commit was refused, so its tick is committed alone. The planted answer is screened.
_TICKS: Final = (_SCREENED, *(_flip(entry) for entry in ("R5s", "R5o", "R5c", "R5")))
_SECTION: Final = "## User-review round 2\n"


def _refused_round(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Round:
    """A second round with an answered question to digest. `HEAD` holds none of the files, since a
    refused step puts back one that it does."""
    run = _Round(tmp_path, monkeypatch)
    run.plant_documented(typed=True, number=2, statistics=None)
    run.mark_planted()
    run.write(f"{PAIRS}/answered/question_1.md", "Which cache?\n")
    run.write(f"{PAIRS}/answered/answer_1.md", "The shared cache.\n")
    # No agent of a round reports, so the record is one a task run left.
    run.write(
        REPORTS, '{"reports": {"branch-reviewer": {"corpus_staleness": ["a rule"], "returns": 1}}}'
    )
    ClosingFilesRecord(run.copy, "state", "feat_x").note(REPORTS)
    for kind in _REFUSED:
        run.refuse_commit_of(kind)
    return run


def _assert_left_uncommitted(run: _Round, *paths: str) -> None:
    assert run.uncommitted() == sorted(f"?? {path}" for path in paths)


def test_the_files_of_a_rounds_refused_commits_do_not_hold_a_fix_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _refused_round(tmp_path, monkeypatch)

    _assert_done(run, _drive(run, _WRITES))

    assert run.questions() == []
    assert run.commits() == [*_TICKS, _FIXED]
    _assert_left_uncommitted(run, *_LEFTOVERS)
    assert run.read(SUMMARY).count(_SECTION) == 1


def _edit_the_summary_before_the_checks(run: _Round, was: str, now: str) -> dict[str, _Seen]:
    """The call ends right after the round's last tick landed, and the user then edits the file."""
    run.kill_at_commit("ledger-flip-R5", landed=True)
    drive_session_until_killed(run, "user_review", answers_in_a_terminal(_WRITES))
    assert run.commits() == [*_TICKS]
    # A call that ends by itself drops the block whose commit was refused.
    assert run.read(OBSERVATIONS).count("# User-review fix round 2 — ") == 1
    summary = run.read(SUMMARY)
    assert summary.count(was) == 1, summary
    run.writes_mine(SUMMARY, summary.replace(was, now))
    return _seen(run, SUMMARY)


def test_an_edit_of_the_summary_outside_the_runs_section_is_asked_about_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _refused_round(tmp_path, monkeypatch)
    mine = _edit_the_summary_before_the_checks(run, _SECTION, f"{_MINE}\n\n{_SECTION}")

    action = _drive(run)

    _assert_asked(run, action, 2, SUMMARY)
    assert run.fixes_run() == 0
    assert _seen(run, SUMMARY) == mine
    _assert_left_uncommitted(run, *_LEFTOVERS)

    commit(run.copy, [run.copy / SUMMARY], _MY_COMMIT)
    _assert_done(run, _drive(run, replies=["Done.\n"]))

    assert run.commits() == [*_TICKS, (_MY_COMMIT, (SUMMARY,)), _SCREENED, _FIXED]
    assert (run.copy / SUMMARY).read_bytes() == mine[SUMMARY].data
    _assert_left_uncommitted(run, *(path for path in _LEFTOVERS if path != SUMMARY))


def test_an_edit_inside_the_rounds_section_is_not_asked_about(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = _refused_round(tmp_path, monkeypatch)
    mine = _edit_the_summary_before_the_checks(run, _SECTION, f"{_SECTION}\n{_MARK}\n")

    _assert_done(run, _drive(run))

    assert run.questions() == []
    assert _seen(run, SUMMARY) == mine
    assert run.commits() == [*_TICKS, _FIXED]
    _assert_left_uncommitted(run, *_LEFTOVERS)


# --- what an earlier run left ---------------------------------------------------------------------


def _round_after_a_cut_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mine: Mapping[str, str]
) -> _Round:
    """A task run's fix was cut short and left its record. The user put its file back, a round is
    at its last two steps, and the user has changed `mine`."""
    run = _Round(tmp_path, monkeypatch)
    ledger = run.plant_finished_task(typed=True)[LEDGER]
    flows = [phase.flow for phase in SETUP_TABLES["task"] + PHASE_TABLES["task"]]
    assert ledger.count(OLD_DIGEST) == 1
    # The run is one of these graphs, so typing it again goes straight to its checks.
    finished = {LEDGER: ledger.replace(OLD_DIGEST, run_digest(FLOWS, flows))}
    # Planted uncommitted, it would be the user's change at the task run's own checks.
    finished[REVIEW] = run.read(REVIEW)
    for reviewer in (ARCHITECTURE_REVIEWER, BRANCH_REVIEWER, SKEPTIC_REVIEWER):
        finished |= reviews(reviewer).writes
    for path, text in finished.items():
        run.write(path, text)
    run.commit(*finished)
    run.fix_dies_once()
    drive_session_until_killed(run, "task", answers_in_a_terminal({}))
    assert run.fixes_run() == 1
    assert run.uncommitted() == [f" M {_FIXED_FILE}"]
    assert EndOfRunRecord(run.copy, "state", "feat_x").read() is not None

    git(run.copy, "checkout", "HEAD", "--", _FIXED_FILE)
    # The round has screened the task prompt and the answer the task run archived.
    archived = {"answered/answer_1.md": run.read(ARCHIVED_ANSWER)}
    run.plant_last_steps(run.read(PROMPT), archived)
    for path, text in mine.items():
        run.writes_mine(path, text)
    return run


def test_the_record_of_an_older_runs_fix_claims_no_change_of_the_users(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = (_WORKFLOW, _OTHER_FILE)
    run = _round_after_a_cut_fix(tmp_path, monkeypatch, dict.fromkeys(paths, _MINE))
    mine = _seen(run, *paths)

    action = _drive(run)

    _assert_asked(run, action, 1, *paths)
    # The task run's alone.
    assert run.fixes_run() == 1
    assert _seen(run, *paths) == mine
    assert run.commits() == [*_UP_TO_THE_SECTION]
    assert run.commits_adding_my_mark() == []


def test_a_change_beside_an_older_record_that_cannot_be_decoded_counts_as_the_fixs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = (_WORKFLOW, _OTHER_FILE)
    run = _round_after_a_cut_fix(tmp_path, monkeypatch, dict.fromkeys(paths, _MINE))
    end_of_run_record_path(run.copy, "state", "feat_x").write_text("not json", encoding="utf-8")

    _assert_done(run, _drive(run))

    assert run.commits() == [*_UP_TO_THE_SECTION, (_FIXED[0], (_FIXED_FILE, _OTHER_FILE))]
    assert run.commits_adding_my_mark() == [_FIXED[0]]
    assert run.read(_WORKFLOW) == _SOURCES[_WORKFLOW]
    assert run.uncommitted() == []
