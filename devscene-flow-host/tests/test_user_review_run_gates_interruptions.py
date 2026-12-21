"""The rule this file exists to enforce: a user-review round's Run gates that a
`devscene-run-driver --engine user_review` drive left interrupted go on in a later drive, with no
committed plan lost, no half-written plan committed and no `RG` tick without a `pass` verdict.

- STOP, the kill switch and PAUSE during the wait on a gate round each try to end the round, halt
  with `RG` open, and the next launch acts on the round's finished verdict with no gate run again.
- Three undelivered writer dispatches self-pause the drive naming `write`; the next launch writes
  the plan with no gate run again.
- A writer killed in answer mode leaves the tracked index modified; the next launch neither parks on
  it nor commits it before the writer and the architecture gate have run again.
- A flip killed after its ledger write leaves `RG` ticked on disk alone; the next launch ticks it in
  its own commit, and no other commit carries the tick.
- A walk the store cannot read restarts at `resolve` and writes no plan already committed.
- A job's time limit halts before the writer once an earlier row ran, never before the gate round,
  and the next drive goes on at the writer.
- An unanswered park of the round runs nothing, and an answer to another round's park or the task
  run's does not release it.

Each case runs `review_gates_drive_run.py`'s planted run and ends by checking the branch's commits:
no commit carries a half-written plan, a committed plan with a readiness entry was gated by
`architecture-reviewer` after its writer in the same drive, and the first commit carrying `RG`'s
tick is its own, made with a `pass` verdict in the round's lane. A signal is planted by the
launcher as it launches, so it lands at the wait's first poll; a drive is cut off at an agent's
session or a commit, never after a time. Every expected value is a literal written from the task
plan, `host/gate_round.py`, `host/review_gates_run.py`, `host/review_gates_exits.py`,
`host/row_walk.py` and `host/run_exits.py`, never taken from the output of the code under test.

Deliberately not covered:
- Uninterrupted drives and what a park says: `tests/test_user_review_run_gates_drive.py`.
- Ending a live round's process group: `tests/test_gate_round.py`. The fake launcher starts no
  supervisor, so the halt line's ending is either of `host/gate_round.py`'s best-effort lines.
- A fresh clone of the pushed branch: the gate lane is untracked, so a clone holds no verdict.
"""

import re
import shlex
import time
from pathlib import Path
from typing import Final

import pytest

import fake_launcher
from fix_plan_drive_run import ARCHITECTURE, LEDGER, PAIRS, Commit, Cut, Drive
from review_gates_drive_run import (
    LOGS,
    PLANS,
    TEST_FIX_WRITER,
    GatesDrive,
    ReviewGatesRun,
    returned,
)
from round_fixtures import git

_INDEX_1: Final = "state/test_fix_plans/feat_x_review_1_round_1.md"
_FINDING_1: Final = "state/test_fix_plans/feat_x_review_1_round_1/finding_1.md"
_LABEL: Final = "review_1_round_1"
_FAIL_1: Final = f"fail {LOGS}/{_LABEL}.log"
_QUESTION_1: Final = f"{PAIRS}/question_1.md"
_ANSWER_1: Final = f"{PAIRS}/answer_1.md"
_WALK: Final = "state/.flow_walker_state/user_review_run_gates/feat_x.json"
_PAUSE_PROGRESS: Final = "state/PAUSE_PROGRESS.md"
_REENTRY: Final = "/devscene:branch-start-user-review-fix-autonomous"

_NEXT_R5: Final = (0, "consumed:\nnext: R5\n", "")
_NEXT_RG: Final = (0, "consumed:\nnext: RG\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_TICK: Final = "chore: Flow progress RG for feat_x"
_FIXES_TICK: Final = "chore: Flow progress R3 for feat_x"
_PLAN_COMMIT: Final = "chore: add code review for feat_x"
_STILL_PARKED: Final = (
    "PARKED: feat_x — the park at unfixable_push is still unanswered; no node ran\n"
)

_LEAD: Final = "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
_OPEN: Final = f"{_LEAD}1. [ ] **Finding 1** — a _(layer: app)_\n\n## Must Fix\n\n### 1. a\n"
_NOT_FIXABLE: Final = (
    "# Index\n\nfixable: 0\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
)
_ANSWERED: Final = f"{_OPEN}\nPark answer consumed: {_QUESTION_1} + {_ANSWER_1}\n"
_HALF: Final = "half-written"
_PLANNED: Final = returned(_INDEX_1, {_INDEX_1: _OPEN, _FINDING_1: "### 1. a\n"}, fixable=1)
_UNFIXABLE: Final = returned(_INDEX_1, {_INDEX_1: _NOT_FIXABLE}, fixable=0)
_OVERLOADED: Final[dict[str, object]] = {
    "is_error": True,
    "return": {"outcome": "blocker", "blocker": "API Error: 529"},
}
_ENTRY_LINE: Final = re.compile(r"^[0-9]+\. \[", re.MULTILINE)


def _launch(run: ReviewGatesRun) -> str:
    return f"{run.copy} {_LABEL}"


def _log(tmp_path: Path) -> str:
    return (tmp_path / "run.log").read_text(encoding="utf-8")


def _signal_on_launch(tmp_path: Path, signal: Path) -> None:
    """The launcher's first invocation creates `signal` before it plays its step."""
    launcher = tmp_path / "main" / "bin" / fake_launcher.launcher_of(tmp_path).name
    armed = tmp_path / "armed"
    armed.write_text("", encoding="utf-8")
    shebang, _, body = launcher.read_text(encoding="utf-8").partition("\n")
    quoted, target = shlex.quote(str(armed)), shlex.quote(str(signal))
    launcher.write_text(
        f"{shebang}\n"
        f"if [ -f {quoted} ]; then rm {quoted}; mkdir -p {shlex.quote(str(signal.parent))};"
        f" : >{target}; fi\n{body}",
        encoding="utf-8",
    )


def _assert_branch(run: ReviewGatesRun, *drives: GatesDrive | Drive) -> None:
    """The branch-wide checks of the header, over every commit `drives` made."""
    assert git(run.copy, "log", "--all", "--format=%s", f"-S{_HALF}") == ""
    ticked: list[Commit] = []
    for drive in drives:
        agents = drive.agents()
        for commit in drive.commits:
            indices = [
                path
                for path in commit.files
                if path.startswith(f"{PLANS}/") and path.count("/") == 2
            ]
            if any(
                _ENTRY_LINE.search(git(run.copy, "show", f"{commit.sha}:{path}"))
                for path in indices
            ):
                assert TEST_FIX_WRITER in agents
                last_writer = len(agents) - 1 - agents[::-1].index(TEST_FIX_WRITER)
                assert ARCHITECTURE in agents[last_writer:]
            if run.marks(commit.sha)["RG"] == "x":
                ticked.append(commit)
    if ticked:
        first = ticked[0]
        assert (first.subject, first.files) == (_TICK, (LEDGER,))
        assert run.marks(f"{first.sha}^")["RG"] == " "
        verdicts = (run.copy / LOGS).glob("review_1_round_*.verdict")
        assert "pass\n" in [path.read_text(encoding="utf-8") for path in verdicts]


# --- Signals during the wait ---------------------------------------------------------------------


# G.1: each signal runs `_end_round`, then the wait returns `interrupted`, so `gates` routes to
# `resolve`, where the walk halts. The launcher's second answer starts nothing and finds the
# verdict the first round left, as `ONE RUN PER LABEL` reuses a finished one.
@pytest.mark.parametrize(
    ("trigger", "where", "stopped"),
    [
        ("STOP", "copy", "stop"),
        ("AUTONOMOUS_STOP", "main", "kill-switch"),
        ("PAUSE", "copy", "pause"),
    ],
    ids=["stop", "kill-switch", "pause"],
)
def test_a_signal_during_the_wait_halts_with_rg_open_and_the_next_launch_uses_the_verdict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, trigger: str, where: str, stopped: str
) -> None:
    run = ReviewGatesRun(
        tmp_path, monkeypatch, [fake_launcher.pending("pass"), fake_launcher.pending_dead()]
    )
    signal = tmp_path / where / "state" / trigger
    _signal_on_launch(tmp_path, signal)

    halted = run.gates_drive()

    assert halted.answer == (3, f"stopped: {stopped}\n", "")
    assert halted.agents() == []
    assert halted.launches == (_launch(run),)
    assert halted.pushes == ()
    assert _TICK not in halted.subjects()
    assert halted.ledger["RG"] == " "
    assert run.marks("HEAD")["RG"] == " "
    log = _log(tmp_path)
    assert f"G: {trigger} during {_LABEL}: " in log
    if stopped == "stop":
        assert (
            f"Halted by STOP file at state/STOP. Delete the file and re-run {_REENTRY} "
            "to continue.\n"
        ) in log
    elif stopped == "kill-switch":
        assert f"halted: the global kill switch {signal} is present\n" in log
    else:
        progress = run.read(_PAUSE_PROGRESS)
        assert "- phase: G\n- next step: call resolve\n" in progress
        assert "PAUSED: feat_x — G\n" in log

    signal.unlink()
    resumed = run.gates_drive()

    assert resumed.answer == _NEXT_R5
    assert resumed.agents() == []
    assert resumed.launches == (_launch(run),)
    assert resumed.ledger["RG"] == "x"
    assert _PLAN_COMMIT not in resumed.subjects()
    _assert_branch(run, halted, resumed)


# --- An API overload -----------------------------------------------------------------------------


# `UNDELIVERED_LIMIT` undelivered dispatches halt `undelivered`; `act_on_halt` writes the pause
# record over the saved dispatch's node. A saved `Dispatch` starts again at `resolve`, whose launch
# finds the `fail` verdict still in the lane and starts no round.
def test_three_undelivered_writers_self_pause_and_the_next_launch_writes_the_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(
        tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1), fake_launcher.pending_dead()]
    )

    overloaded = run.gates_drive(test_fix_writer=[_OVERLOADED] * 3)

    assert overloaded.answer == (3, "stopped: undelivered\n", "")
    assert overloaded.agents() == [TEST_FIX_WRITER] * 3
    assert overloaded.launches == (_launch(run),)
    assert _PLAN_COMMIT not in overloaded.subjects()
    assert "- phase: G\n- next step: call write\n" in run.read(_PAUSE_PROGRESS)
    assert "PAUSED: feat_x — G\n" in _log(tmp_path)

    resumed = run.gates_drive(test_fix_writer=[_PLANNED])

    assert resumed.answer == _NEXT_RG
    assert resumed.agents() == [TEST_FIX_WRITER, ARCHITECTURE]
    assert resumed.launches == (_launch(run),)
    assert _PLAN_COMMIT in resumed.subjects()
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == _OPEN
    assert resumed.ledger["RG"] == " "
    _assert_branch(run, overloaded, resumed)


# --- Lost and killed steps -----------------------------------------------------------------------


# The killed answer-mode writer leaves the committed index modified. `open_review_gates.py` keeps it
# out of the working-tree check while `RG` is open in `HEAD`; G.0 still reads `answer` off `HEAD`'s
# text, so the writer runs again, then `arch`, before `commit_plan` commits the new text.
def test_a_writer_killed_in_answer_mode_is_run_again_and_gated_before_any_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1)])
    parked = run.gates_drive(test_fix_writer=[_UNFIXABLE])
    assert parked.answer == _PARKED
    run.answer(1, "The runner image was fixed.\n")
    killed = run.killed_drive(Cut(TEST_FIX_WRITER, leaving={_INDEX_1: f"{_HALF}\n"}))
    assert killed.agents() == []
    assert run.read(_INDEX_1) == f"{_HALF}\n"
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == _NOT_FIXABLE

    resumed = run.gates_drive(
        test_fix_writer=[
            returned(_INDEX_1, {_INDEX_1: _ANSWERED, _FINDING_1: "### 1. a\n"}, fixable=1)
        ]
    )

    assert resumed.answer == (0, "consumed: 1\nnext: RG\n", "")
    assert resumed.agents() == [TEST_FIX_WRITER, ARCHITECTURE]
    (prompt,) = resumed.prompts(TEST_FIX_WRITER)
    assert prompt.endswith(f" Park answer: {_QUESTION_1} + {_ANSWER_1}.")
    assert resumed.launches == ()
    assert _INDEX_1 in [path for commit in resumed.commits for path in commit.files]
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == _ANSWERED
    assert run.questions() == ["question_1.md"]
    assert resumed.ledger["RG"] == " "
    _assert_branch(run, parked, killed, resumed)


# `flip_run_gates` writes the tick, then the wrapper is killed before it stages anything.
# `reopen_uncommitted_tick` reopens `RG` before the drive's first commit, and the saved `Call` at
# `flip` reads the round's `pass` again.
def test_a_flip_killed_after_its_ledger_write_is_ticked_in_its_own_commit_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending("pass")])
    killed = run.killed_drive("ledger-flip RG")
    assert "\n- [x] RG. " in run.read(LEDGER)
    assert run.marks("HEAD")["RG"] == " "

    resumed = run.gates_drive()

    assert resumed.answer == _NEXT_R5
    assert resumed.agents() == []
    assert resumed.launches == ()
    assert [commit.subject for commit in resumed.commits].count(_TICK) == 1
    assert resumed.ledger["RG"] == "x"
    _assert_branch(run, killed, resumed)


# `run_review_gates_row`: a walk the store cannot read is none, so the walk starts at `resolve`,
# whose `fix` arm reads the committed plan and ends the walk.
def test_an_unreadable_walk_restarts_at_resolve_and_writes_no_committed_plan_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1)])
    planned = run.gates_drive(test_fix_writer=[_PLANNED])
    assert planned.answer == _NEXT_RG
    run.write(_WALK, "not a walk\n")

    resumed = run.gates_drive(test_fix_writer=[_PLANNED])

    assert resumed.answer == _NEXT_RG
    assert resumed.agents() == []
    assert resumed.launches == ()
    assert _PLAN_COMMIT not in resumed.subjects()
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == _OPEN
    _assert_branch(run, planned, resumed)


# --- The time limit ------------------------------------------------------------------------------


# `run_review_gates_row`: `first_exempt` is off once a row ran, and `RUN_GATES_EXEMPT` exempts the
# gate round alone. 600 seconds hold `resolve`'s `CALL_SECONDS` and the fixes' own tick, never a
# writer's `DISPATCH_SECONDS`.
def test_a_job_out_of_time_halts_before_the_writer_and_the_next_drive_writes_the_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(
        tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1), fake_launcher.pending_dead()]
    )
    run.write(LEDGER, run.read(LEDGER).replace("- [x] R3. ", "- [ ] R3. "))
    run.commit(LEDGER)
    monkeypatch.setenv("HARNESS_JOB_DEADLINE_EPOCH", str(int(time.time()) + 600))

    stopped = run.gates_drive(test_fix_writer=[_PLANNED])

    assert stopped.answer == (3, "stopped: budget\n", "")
    assert stopped.agents() == []
    assert _FIXES_TICK in stopped.subjects()
    assert stopped.launches == (_launch(run),)
    assert "- phase: G\n- next step: call write; " in run.read(_PAUSE_PROGRESS)
    assert _PLAN_COMMIT not in stopped.subjects()
    assert stopped.ledger["RG"] == " "

    monkeypatch.delenv("HARNESS_JOB_DEADLINE_EPOCH")
    resumed = run.gates_drive(test_fix_writer=[_PLANNED])

    assert resumed.answer == _NEXT_RG
    assert resumed.agents() == [TEST_FIX_WRITER, ARCHITECTURE]
    assert resumed.launches == (_launch(run),)
    assert _PLAN_COMMIT in resumed.subjects()
    _assert_branch(run, stopped, resumed)


# --- Parks ---------------------------------------------------------------------------------------


def _plant_answered(run: ReviewGatesRun, n: int, raised_by: str, *lines: str) -> None:
    body = "".join(f"{line}\n\n" for line in lines)
    run.write(
        f"{PAIRS}/question_{n}.md", f"# Asked\n\nRaised by: {raised_by}\n\n{body}## Q1 — Why?\n"
    )
    run.answer(n, "Go on.\n")


# `run_review_gates_row`: an open park of this round is `park`, and another round's park and the
# task run's never hold or release it. Both answered pairs are held, not consumed.
def test_an_unanswered_park_runs_nothing_and_no_other_runs_answer_releases_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1)])
    parked = run.gates_drive(test_fix_writer=[_UNFIXABLE])
    assert parked.answer == _PARKED
    question = run.question(1)

    again = run.gates_drive(test_fix_writer=[_PLANNED])

    assert again.answer == _PARKED
    assert again.agents() == []
    assert again.launches == ()
    assert again.pushes == ()
    assert _STILL_PARKED in _log(tmp_path)

    _plant_answered(run, 2, "task_run_gates unfixable_push (script-driven planning)")
    _plant_answered(
        run,
        3,
        "user_review_run_gates unfixable_push (script-driven planning)",
        "Run gates: user-review round 2",
    )

    held = run.gates_drive(test_fix_writer=[_PLANNED])

    assert held.answer == (3, "stopped: park\nheld: 2 3\n", "")
    assert held.agents() == []
    assert held.launches == ()
    assert _PLAN_COMMIT not in held.subjects()
    assert run.questions() == ["question_1.md", "question_2.md", "question_3.md"]
    assert run.question(1) == question
    assert held.ledger["RG"] == " "
    _assert_branch(run, parked, again, held)
