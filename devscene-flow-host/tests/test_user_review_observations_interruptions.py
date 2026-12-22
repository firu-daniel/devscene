"""The rule this file exists to enforce: a user-review round's closing observations that a
`devscene-run-driver --engine user_review` drive left uncommitted are never committed half-written;
the next drive writes the round's block again and commits it once, and once the block is committed
no drive writes it again. This holds whether the next drive runs in the same run copy or in a job's
fresh checkout of the branch.

- STOP or the kill switch raised while `write` runs stops the drive before `commit`; the next drive
  narrates the rewrite line, writes the block once and commits it with `R5o` ticked. A checkout
  holding `HEAD`'s observations file does the same.
- A killed drive's saved `Call` at `commit`, with `R5o` open in `HEAD` and a half-written block in
  the working file: the next drive drops the block, writes it again and commits it once.
- With `R5s` open, a PAUSE raised on the statistics commit's push, a deadline short of a call once
  that commit lands, and an undelivered statistics writer each stop the drive before the step; the
  next drive writes and commits the block once.
- A drive lost right after the observations commit leaves `R5o` `[x]` in `HEAD`; the next drive
  writes nothing and commits no second copy of the block.

Each case runs `review_observations_drive_run.py`'s planted run with one round-2 disposition. A
signal is planted while `write` derives the round's entries, by the push script as it pushes, or by
a narrator that raises. Every expected answer, log line, subject and file text is a literal written
from the task plan, `host/review_observations_run.py`, `host/observations_step.py`,
`host/observations.py`, `host/single_row.py`, `host/time_budget.py` and the
`user_review_improvement_observations` graph, never taken from the output of the code under test;
a short sha is read back from the planted repository.

Deliberately not covered:
- A real job's checkout and its state-artifact restore: the fresh checkout is the run copy with the
  observations file returned to `HEAD`, the saved walk kept as a restored artifact keeps it.
- A real launcher: the gate round is `fake_launcher.py`'s, planted passed.
- A real model session: the statistics writer is `fake_planning_agent.py`'s.
- Uninterrupted drives and failed writes or commits: `tests/test_user_review_observations_drive.py`.
"""

import shlex
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

import pytest
from graphscene import load_graph_file

from devscene_flow_host.commands import run_driver
from devscene_flow_host.host import observations_step
from devscene_flow_host.host.closing_observations import ClosingEntry
from devscene_flow_host.host.round_closing_observations import round_closing_entries
from devscene_flow_host.host.walking import open_walker
from fix_plan_drive_run import LEDGER, Commit
from review_observations_drive_run import (
    DISPOSITION,
    OBSERVATIONS,
    ObservationsDrive,
    ReviewObservationsRun,
)
from review_statistics_drive_run import written
from round_fixtures import git

_GRAPH: Final = (
    Path(__file__).resolve().parents[2]
    / "cli"
    / "templates"
    / "scripts"
    / "flows"
    / "user_review_improvement_observations.graph.json"
)
_NEXT_DONE: Final = (0, "consumed:\nnext: done\n", "")
_LOG: Final = "chore: Log improvement observations for feat_x"
_COMMIT_CALL: Final = "--artifact observations --flip R5o --push"
_FINISH_CALL: Final = "--artifact observations --push"
_UPDATE_CALL: Final = "--artifact statistics-update --flip R5s --push"
_LABEL: Final = "# User-review fix round 2 — Centre the button."
_LABEL_PREFIX: Final = "# User-review fix round 2"
_HEADING: Final = "## A unit was closed without a fix"
_UPDATED: Final = "# Branch statistics\n\nstatus: post-user-review\n"
_PREFIX: Final = "[roundobs-drive] "
_REWRITE: Final = (
    f"{_PREFIX}D: the closing observations written before the drive stopped were not committed; "
    "writing them again"
)
_COMMITTED: Final = f"{_PREFIX}D: improvement observations committed: "
_DROPPED: Final = (
    f"[run-drive] observations: '{OBSERVATIONS}': the uncommitted block '{_LABEL}' was dropped"
)
_STOP_LINE: Final = (
    "Halted by STOP file at state/STOP. Delete the file and re-run "
    "/devscene:branch-start-user-review-fix-autonomous to continue.\n"
)
_OVERLOADED: Final[dict[str, object]] = {
    "is_error": True,
    "return": {"outcome": "blocker", "blocker": "API Error: 529"},
}


def _disposition_entry(sha: str) -> str:
    return (
        f"{_HEADING}\n"
        "- **category:** agent-contract\n"
        f"- **evidence:** User review finding 1 ({sha}): round 2's guard refused\n"
        "- **cost this run:** 1 unit(s) closed without a fix\n\n"
    )


def _log(tmp_path: Path) -> str:
    return (tmp_path / "run.log").read_text(encoding="utf-8")


def _observations_calls(drive: ObservationsDrive) -> list[str]:
    return [call for call in drive.calls if "observations" in call or "R5o" in call]


def _step_lines(drive: ObservationsDrive) -> list[str]:
    return [line for line in drive.log if line.startswith(_PREFIX)]


def _round_headings(text: str) -> list[str]:
    """The `## ` lines after `_LABEL` up to the next line opening `# `."""
    lines = text.split("\n")
    headings: list[str] = []
    for line in lines[lines.index(_LABEL) + 1 :]:
        if line.startswith("# "):
            break
        if line.startswith("## "):
            headings.append(line)
    return headings


def _assert_versions(run: ReviewObservationsRun, sha: str) -> None:
    """Every committed version lacks the round label or holds the whole block, each heading once,
    and one commit on the branch brought the block in."""
    for version in run.versions():
        if _LABEL_PREFIX not in version:
            continue
        assert version.count(f"\n{_LABEL}\n") == 1, version
        assert f"\n{_LABEL}\n\n{_disposition_entry(sha)}" in version, version
        assert _round_headings(version) == [_HEADING], version
    added = git(run.copy, "log", "--format=%s", f"-S{_LABEL}", "--", OBSERVATIONS).splitlines()
    assert added == [_LOG]


def _assert_no_block(run: ReviewObservationsRun, drive: ObservationsDrive) -> None:
    assert _COMMIT_CALL not in drive.calls
    assert all(_LABEL_PREFIX not in version for version in run.versions())
    assert run.marks("HEAD")["R5o"] == " "


def _only(drive: ObservationsDrive, subject: str) -> Commit:
    (landed,) = [landed for landed in drive.commits if landed.subject == subject]
    return landed


def _assert_resumed(
    run: ReviewObservationsRun, drive: ObservationsDrive, sha: str, *, rewritten: bool
) -> None:
    """The drive after an interruption: one observations commit holding the block with `R5o`
    ticked in it and open before it, then `done`, as `R5c` and `R5` are planted `[x]`."""
    assert drive.answer == _NEXT_DONE
    assert _observations_calls(drive) == [_COMMIT_CALL, _FINISH_CALL]
    landed = _only(drive, _LOG)
    assert landed.files == (LEDGER, OBSERVATIONS)
    assert run.marks(f"{landed.sha}^")["R5o"] == " "
    assert run.marks(landed.sha)["R5o"] == "x"
    assert _step_lines(drive) == [
        *([_REWRITE] if rewritten else []),
        f"{_COMMITTED}{landed.sha} {_LOG}",
    ]
    text = git(run.copy, "show", f"{landed.sha}:{OBSERVATIONS}")
    assert text.endswith(f"\n{_LABEL}\n\n{_disposition_entry(sha)}"), text
    assert run.questions() == []
    _assert_versions(run, sha)


# --- A stop between `write` and `commit` ---------------------------------------------------------


def _signal(tmp_path: Path, trigger: str) -> tuple[Path, str]:
    """The signal file and the drive's `stopped:` word."""
    if trigger == "STOP":
        return tmp_path / "copy" / "state" / "STOP", "stop"
    return tmp_path / "main" / "state" / "AUTONOMOUS_STOP", "kill-switch"


def _stopped_while_writing(
    run: ReviewObservationsRun,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    trigger: str,
) -> ObservationsDrive:
    signal, stopped = _signal(tmp_path, trigger)

    def signalling(*args: Any, **kwargs: Any) -> tuple[ClosingEntry, ...]:
        signal.parent.mkdir(parents=True, exist_ok=True)
        signal.write_text("", encoding="utf-8")
        return round_closing_entries(*args, **kwargs)

    monkeypatch.setattr(observations_step, "round_closing_entries", signalling)

    drive = run.observations_drive()

    assert drive.answer == (3, f"stopped: {stopped}\n", "")
    _assert_no_block(run, drive)
    assert _LABEL_PREFIX not in run.read(OBSERVATIONS)
    if trigger == "STOP":
        assert _STOP_LINE in _log(tmp_path)
    else:
        assert f"halted: the global kill switch {signal} is present\n" in _log(tmp_path)
    monkeypatch.setattr(observations_step, "round_closing_entries", round_closing_entries)
    signal.unlink()
    return drive


# `commit` is atomic with `write` against PAUSE and the budget only, so STOP and the kill switch
# halt before it. The saved `Call` at `commit`, with `R5o` open in `HEAD`, is discarded.
@pytest.mark.parametrize("trigger", ["STOP", "AUTONOMOUS_STOP"], ids=["stop", "kill-switch"])
def test_a_stop_while_writing_writes_again_and_commits_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, trigger: str
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(DISPOSITION)
    _stopped_while_writing(run, tmp_path, monkeypatch, trigger)

    resumed = run.observations_drive()

    _assert_resumed(run, resumed, sha, rewritten=True)


# A job's next checkout holds `HEAD`'s observations file and its restored saved walk.
def test_a_fresh_checkout_after_a_stop_writes_again_and_commits_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(DISPOSITION)
    _stopped_while_writing(run, tmp_path, monkeypatch, "STOP")
    git(run.copy, "checkout", "HEAD", "--", OBSERVATIONS)
    assert git(run.copy, "status", "--porcelain", "--", OBSERVATIONS) == ""

    resumed = run.observations_drive()

    _assert_resumed(run, resumed, sha, rewritten=True)


# --- A killed drive's leftovers ------------------------------------------------------------------


def test_a_killed_drives_half_written_block_is_dropped_and_committed_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(DISPOSITION)
    walker = open_walker(run.copy, "feat_x", load_graph_file(_GRAPH))
    walker.start("write")
    saved = walker.next("written", "write")
    assert getattr(saved, "node", None) == "commit"
    head = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    run.write(OBSERVATIONS, f"{head}{_LABEL}\n\n{_HEADING}\n- **category:** agent-contract\n")

    resumed = run.observations_drive()

    assert resumed.log.count(_DROPPED) == 1, resumed.log
    _assert_resumed(run, resumed, sha, rewritten=True)


# --- Stops before the step -----------------------------------------------------------------------


def _pause_on_the_statistics_push(tmp_path: Path) -> None:
    """The commit wrapper's statistics call, which commits and pushes in one, creates the copy's
    PAUSE, once; the fake wrapper pushes with `git push`, never through `push-branch.sh`."""
    wrapper = tmp_path / "main" / "bin" / "commit-on-branch.sh"
    armed = tmp_path / "armed"
    armed.write_text("", encoding="utf-8")
    pause = tmp_path / "copy" / "state" / "PAUSE"
    shebang, _, body = wrapper.read_text(encoding="utf-8").partition("\n")
    quoted = shlex.quote(str(armed))
    update = shlex.quote(_UPDATE_CALL)
    wrapper.write_text(
        f"{shebang}\n"
        f'if [ -f {quoted} ] && [ "${{*:3}}" = {update} ]; then'
        f" rm {quoted}; : >{shlex.quote(str(pause))}; fi\n{body}",
        encoding="utf-8",
    )


def test_a_pause_on_the_statistics_push_stops_before_the_step_and_the_next_drive_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch, r5s_open=True)
    sha = run.plant_condition(DISPOSITION)
    _pause_on_the_statistics_push(tmp_path)

    paused = run.observations_drive(writer=[written(_UPDATED)])

    assert paused.answer == (3, "stopped: pause\n", "")
    assert run.marks("HEAD")["R5s"] == "x"
    _assert_no_block(run, paused)
    assert _LABEL_PREFIX not in run.read(OBSERVATIONS)
    run.remove("state/PAUSE")

    resumed = run.observations_drive()

    _assert_resumed(run, resumed, sha, rewritten=False)


# The statistics row is the drive's first, so its `write` goes out whatever the time left; the
# observations row's `write` is a set of one call, which needs `CALL_SECONDS`, 60.
def test_a_deadline_short_of_a_call_stops_before_the_step_and_the_next_drive_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch, r5s_open=True)
    sha = run.plant_condition(DISPOSITION)
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", str(int(time.time()) + 30))

    stopped = run.observations_drive(writer=[written(_UPDATED)])

    assert stopped.answer == (3, "stopped: budget\n", "")
    assert run.marks("HEAD")["R5s"] == "x"
    _assert_no_block(run, stopped)

    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")
    resumed = run.observations_drive()

    _assert_resumed(run, resumed, sha, rewritten=False)


def test_an_undelivered_statistics_writer_stops_before_the_step_and_the_next_drive_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch, r5s_open=True)
    sha = run.plant_condition(DISPOSITION)

    overloaded = run.observations_drive(writer=[_OVERLOADED] * 3)

    assert overloaded.answer == (3, "stopped: undelivered\n", "")
    assert run.marks("HEAD")["R5s"] == " "
    _assert_no_block(run, overloaded)

    resumed = run.observations_drive(writer=[written(_UPDATED)])

    assert run.marks("HEAD")["R5s"] == "x"
    _assert_resumed(run, resumed, sha, rewritten=False)


# --- A lost drive after the commit ---------------------------------------------------------------


def _dying_narrator(
    real: Callable[[Path], Callable[[str], Callable[[str], None]]],
) -> Callable[[Path], Callable[[str], Callable[[str], None]]]:
    """`real`, but raising once it has logged the observations commit."""

    def narrator(log: Path) -> Callable[[str], Callable[[str], None]]:
        prefixed = real(log)

        def for_prefix(prefix: str) -> Callable[[str], None]:
            narrate = prefixed(prefix)

            def dying(line: str) -> None:
                narrate(line)
                if line.startswith("D: improvement observations committed: "):
                    raise RuntimeError("the drive died")

            return dying

        return for_prefix

    return narrator


# `run_driver.main` answers any other exception `2`. The saved `Call` at `commit`, with `R5o`
# resolved in `HEAD`, is kept, so `write` does not run again.
def test_a_drive_lost_after_the_commit_writes_nothing_and_commits_no_second_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewObservationsRun(tmp_path, monkeypatch)
    sha = run.plant_condition(DISPOSITION)
    real = run_driver._narrator
    monkeypatch.setattr(run_driver, "_narrator", _dying_narrator(real))

    lost = run.observations_drive()

    assert lost.answer == (2, "", "run-driver: internal error: RuntimeError: the drive died\n")
    assert run.marks("HEAD")["R5o"] == "x"
    _assert_versions(run, sha)
    monkeypatch.setattr(run_driver, "_narrator", real)
    derived: list[object] = []

    def counted(*args: Any, **kwargs: Any) -> tuple[ClosingEntry, ...]:
        derived.append(args)
        return round_closing_entries(*args, **kwargs)

    monkeypatch.setattr(observations_step, "round_closing_entries", counted)

    resumed = run.observations_drive()

    assert resumed.answer == _NEXT_DONE
    assert derived == []
    assert _REWRITE not in resumed.log
    head = git(run.copy, "show", f"HEAD:{OBSERVATIONS}")
    assert _round_headings(head) == [_HEADING]
    _assert_versions(run, sha)
