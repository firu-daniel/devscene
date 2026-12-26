"""The rule this file exists to enforce: a user-review round's branch statistics that a
`devscene-run-driver --engine user_review` drive left unfinished land once, whole, in a later drive,
and once they have landed no drive writes them again. This holds whether the next drive runs in the
same run copy or in a job's fresh checkout of the branch.

- STOP or the kill switch after the writer returned stops the drive before `commit`; the next drive
  does not park on the modified `statistics.md`, narrates the rewrite line, runs the writer again
  and commits once with `R5s` ticked. A checkout holding `HEAD`'s `statistics.md` does the same.
- A PAUSE standing before `write`, a deadline short of a dispatch there, and three undelivered
  writers each stop the drive with no commit of the statistics; the next drive writes and commits
  them. A PAUSE raised while the writer runs does not part `write` from `commit`.
- A drive lost right after the statistics commit leaves `R5s` `[x]` in `HEAD`; the next drive runs
  no writer and makes no second statistics commit. A saved `Call` at `commit` while `HEAD` keeps
  `R5s` open writes again and commits once.

Each case runs `review_statistics_drive_run.py`'s planted run, whose round's gates pass at once.
The writer's sessions are read from the fake agent's call log, and every commit of the statistics
holds the text a writer that returned `written` wrote. A signal is planted by an agent's session as
it ends, or by the push script as it pushes, so it lands at the next stopping point. Every expected
answer, line, subject and file list is a literal written from the task plan,
`host/review_statistics_run.py`, `host/single_row.py`, `host/row_walk.py`, `host/run_exits.py`,
`host/time_budget.py` and the `user_review_branch_statistics` graph, never taken from the output of
the code under test.

Deliberately not covered:
- A real job's checkout and its state-artifact restore: the fresh checkout is the run copy with
  `statistics.md` returned to `HEAD`, the saved walk kept as a restored artifact keeps it.
- A real launcher: the gate round is `fake_launcher.py`'s.
- A real model session: the writer is `fake_planning_agent.py`'s.
- Uninterrupted drives and a failing writer: `tests/test_user_review_statistics_drive.py`.
"""

import shlex
import time
from collections.abc import Callable
from pathlib import Path
from typing import Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.commands import run_driver
from devscene_flow_host.host.walking import open_walker
from fix_plan_drive_run import LEDGER
from review_statistics_drive_run import (
    STATISTICS,
    STATISTICS_WRITER,
    ReviewStatisticsRun,
    StatisticsDrive,
    written,
)
from round_fixtures import git

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_branch_statistics.graph.json"
)
_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_UPDATE: Final = "chore: Update branch statistics for feat_x"
_UPDATE_CALL: Final = "--artifact statistics-update --flip R5s --push"
_FIRST: Final = "# Branch statistics\n\nstatus: post-user-review, first draft\n"
_UPDATED: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_HALF: Final = "half-written"
_PREFIX: Final = "[roundstats-drive] "
_HEARTBEAT: Final = f"{_PREFIX}[D · statistics · iter 0] → statistics-plan-writer"
_REWRITE: Final = (
    f"{_PREFIX}D: the branch statistics written before the drive stopped were not committed; "
    "writing them again"
)
_COMMITTED: Final = f"{_PREFIX}D: branch statistics committed: "
_NOT_COMMITTED: Final = f"{_PREFIX}D: the branch statistics were not committed: "
_STOP_LINE: Final = (
    "Halted by STOP file at state/STOP. Delete the file and re-run "
    "/devscene:branch-start-user-review-fix-autonomous to continue.\n"
)
_OVERLOADED: Final[dict[str, object]] = {
    "is_error": True,
    "return": {"outcome": "blocker", "blocker": "API Error: 529"},
}


def _log(tmp_path: Path) -> str:
    return (tmp_path / "run.log").read_text(encoding="utf-8")


def _sessions(drive: StatisticsDrive) -> int:
    return len(drive.drive.prompts(STATISTICS_WRITER))


def _statistics_calls(drive: StatisticsDrive) -> list[str]:
    return [call for call in drive.calls if "statistics" in call or "R5s" in call]


def _step_lines(drive: StatisticsDrive) -> list[str]:
    return [line for line in drive.log if line.startswith(_PREFIX)]


def _assert_branch(run: ReviewStatisticsRun, *drives: StatisticsDrive) -> None:
    """Exactly one commit of `drives` holds the statistics, as `_UPDATED`, with `R5s` ticked in
    it and open before it; no commit anywhere holds a half-written file."""
    held = [
        commit for drive in drives for commit in drive.drive.commits if STATISTICS in commit.files
    ]
    assert [(commit.subject, commit.files) for commit in held] == [(_UPDATE, (STATISTICS, LEDGER))]
    (update,) = held
    assert git(run.copy, "show", f"{update.sha}:{STATISTICS}") == _UPDATED
    assert run.marks(f"{update.sha}^")["R5s"] == " "
    assert run.marks(update.sha)["R5s"] == "x"
    assert git(run.copy, "log", "--all", "--format=%s", f"-S{_HALF}") == ""


def _assert_resumed(drive: StatisticsDrive, *, rewritten: bool) -> None:
    """The drive after an interruption: one writer, one commit, `done` next, as `R5o`,
    `R5c` and `R5` are planted `[x]`, and no question."""
    assert drive.drive.answer == _NEXT_DONE
    assert _sessions(drive) == 1
    assert _statistics_calls(drive) == [_UPDATE_CALL]
    (update,) = [commit for commit in drive.drive.commits if commit.subject == _UPDATE]
    assert _step_lines(drive) == [
        *([_REWRITE] if rewritten else []),
        _HEARTBEAT,
        f"{_COMMITTED}{update.sha} {_UPDATE}",
    ]
    assert drive.drive.ledger["R5s"] == "x"
    assert drive.drive.pairs == {}


def _assert_no_statistics_commit(run: ReviewStatisticsRun, drive: StatisticsDrive) -> None:
    assert all(STATISTICS not in commit.files for commit in drive.drive.commits)
    assert _statistics_calls(drive) == []
    assert run.marks("HEAD")["R5s"] == " "


# --- A stop after the writer returned ------------------------------------------------------------


def _signal(tmp_path: Path, trigger: str) -> tuple[Path, str]:
    """The signal file and the drive's `stopped:` word."""
    if trigger == "STOP":
        return tmp_path / "copy" / "state" / "STOP", "stop"
    return tmp_path / "main" / "state" / "AUTONOMOUS_STOP", "kill-switch"


def _stopped_after_the_writer(
    run: ReviewStatisticsRun, tmp_path: Path, trigger: str
) -> StatisticsDrive:
    signal, stopped = _signal(tmp_path, trigger)
    entry = written(_FIRST)
    entry["writes"] = {STATISTICS: _FIRST, str(signal): ""}

    drive = run.statistics_drive(writer=[entry])

    assert drive.drive.answer == (3, f"stopped: {stopped}\n", "")
    assert _sessions(drive) == 1
    _assert_no_statistics_commit(run, drive)
    assert run.read(STATISTICS) == _FIRST
    if trigger == "STOP":
        assert _STOP_LINE in _log(tmp_path)
    else:
        assert f"halted: the global kill switch {signal} is present\n" in _log(tmp_path)
    signal.unlink()
    return drive


# `commit` is atomic with `write` against PAUSE and the budget only, so STOP and the kill switch
# halt before it. The saved `Call` at `commit`, with `R5s` open in `HEAD`, is discarded.
@pytest.mark.parametrize("trigger", ["STOP", "AUTONOMOUS_STOP"], ids=["stop", "kill-switch"])
def test_a_stop_after_the_writer_returned_writes_again_and_commits_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, trigger: str
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    stopped = _stopped_after_the_writer(run, tmp_path, trigger)

    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    _assert_resumed(resumed, rewritten=True)
    assert run.questions() == []
    _assert_branch(run, stopped, resumed)


# A job's next checkout holds `HEAD`'s `statistics.md` and its restored saved walk.
def test_a_fresh_checkout_after_a_stop_writes_again_and_commits_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    stopped = _stopped_after_the_writer(run, tmp_path, "STOP")
    git(run.copy, "checkout", "HEAD", "--", STATISTICS)
    assert git(run.copy, "status", "--porcelain", "--", STATISTICS) == ""

    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    _assert_resumed(resumed, rewritten=True)
    assert not any(line.startswith(_NOT_COMMITTED) for line in resumed.log)
    _assert_branch(run, stopped, resumed)


# --- A pause, the budget and an overload ---------------------------------------------------------


def _pause_on_the_push_after_rg(tmp_path: Path) -> None:
    """The first push after the wrapper's `RG` tick creates the copy's PAUSE. A PAUSE planted
    before the drive halts the setup row, and one raised at the tick halts the gates row."""
    push = tmp_path / "main" / "bin" / "push-branch.sh"
    calls = shlex.quote(str(tmp_path / "records" / "wrapper-calls.log"))
    armed = tmp_path / "armed"
    armed.write_text("", encoding="utf-8")
    pause = tmp_path / "copy" / "state" / "PAUSE"
    shebang, _, body = push.read_text(encoding="utf-8").partition("\n")
    quoted = shlex.quote(str(armed))
    tick = shlex.quote("--artifact ledger-flip --entry RG")
    push.write_text(
        f"{shebang}\n"
        f"if [ -f {quoted} ] && grep -qx -e {tick} {calls} 2>/dev/null; then"
        f" rm {quoted}; : >{shlex.quote(str(pause))}; fi\n{body}",
        encoding="utf-8",
    )


def test_a_pause_standing_before_write_dispatches_no_writer_and_the_next_drive_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    _pause_on_the_push_after_rg(tmp_path)

    paused = run.statistics_drive(writer=[written(_UPDATED)])

    assert paused.drive.answer == (3, "stopped: pause\n", "")
    assert _sessions(paused) == 0
    assert run.marks("HEAD")["RG"] == "x"
    _assert_no_statistics_commit(run, paused)
    run.remove("state/PAUSE")

    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    _assert_resumed(resumed, rewritten=False)
    _assert_branch(run, paused, resumed)


# `commit` is `atomicWithPredecessor`, so a PAUSE the writer raised is not taken before it.
def test_a_pause_raised_while_the_writer_runs_still_lands_the_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    entry = written(_UPDATED)
    entry["writes"] = {STATISTICS: _UPDATED, "state/PAUSE": ""}

    drive = run.statistics_drive(writer=[entry])

    assert _sessions(drive) == 1
    assert _statistics_calls(drive) == [_UPDATE_CALL]
    assert drive.drive.ledger["R5s"] == "x"
    assert run.marks("HEAD")["R5s"] == "x"
    _assert_branch(run, drive)


# Once the gates row ran in the drive, `write` is not exempt: 600 seconds hold the gates row's
# calls, never `DISPATCH_SECONDS`.
def test_a_deadline_short_of_a_dispatch_stops_before_write_and_the_next_drive_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", str(int(time.time()) + 600))

    stopped = run.statistics_drive(writer=[written(_UPDATED)])

    assert stopped.drive.answer == (3, "stopped: budget\n", "")
    assert _sessions(stopped) == 0
    assert run.marks("HEAD")["RG"] == "x"
    _assert_no_statistics_commit(run, stopped)

    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")
    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    _assert_resumed(resumed, rewritten=False)
    _assert_branch(run, stopped, resumed)


def test_an_undelivered_writer_on_every_attempt_stops_and_the_next_drive_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)

    overloaded = run.statistics_drive(writer=[_OVERLOADED] * 3)

    assert overloaded.drive.answer == (3, "stopped: undelivered\n", "")
    assert _sessions(overloaded) == 3
    _assert_no_statistics_commit(run, overloaded)

    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    _assert_resumed(resumed, rewritten=False)
    _assert_branch(run, overloaded, resumed)


# --- A lost drive --------------------------------------------------------------------------------


def _dying_narrator(
    real: Callable[[Path], Callable[[str], Callable[[str], None]]],
) -> Callable[[Path], Callable[[str], Callable[[str], None]]]:
    """`real`, but raising once it has logged the statistics commit."""

    def narrator(log: Path) -> Callable[[str], Callable[[str], None]]:
        prefixed = real(log)

        def for_prefix(prefix: str) -> Callable[[str], None]:
            narrate = prefixed(prefix)

            def dying(line: str) -> None:
                narrate(line)
                if line.startswith("D: branch statistics committed: "):
                    raise RuntimeError("the drive died")

            return dying

        return for_prefix

    return narrator


# `run_driver.main` answers any other exception `2`. The saved `Call` at `commit`, with `R5s`
# resolved in `HEAD`, is kept and finds its commit landed.
def test_a_drive_lost_after_the_commit_runs_no_writer_and_commits_nothing_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    real = run_driver._narrator
    monkeypatch.setattr(run_driver, "_narrator", _dying_narrator(real))

    lost = run.statistics_drive(writer=[written(_UPDATED)])

    assert lost.drive.answer == (
        2,
        "",
        "run-driver: internal error: RuntimeError: the drive died\n",
    )
    assert _sessions(lost) == 1
    assert run.marks("HEAD")["R5s"] == "x"
    monkeypatch.setattr(run_driver, "_narrator", real)

    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    assert resumed.drive.answer == _NEXT_DONE
    assert _sessions(resumed) == 0
    # `host/statistics_step.py`: with `R5s` resolved in `HEAD` the wrapper is called again and
    # answers nothing-to-commit.
    assert _statistics_calls(resumed) == [_UPDATE_CALL]
    assert all(STATISTICS not in commit.files for commit in resumed.drive.commits)
    _assert_branch(run, lost, resumed)


def test_a_saved_call_at_commit_with_r5s_open_writes_again_and_commits_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewStatisticsRun(tmp_path, monkeypatch)
    run.tick("RG")
    walker = open_walker(run.copy, "feat_x", load_graph_file(_GRAPH))
    walker.start("write")
    saved = walker.next("written", "write")
    assert getattr(saved, "node", None) == "commit"
    run.write(STATISTICS, f"{_HALF}\n")

    resumed = run.statistics_drive(writer=[written(_UPDATED)])

    _assert_resumed(resumed, rewritten=True)
    assert run.questions() == []
    _assert_branch(run, resumed)
