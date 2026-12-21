"""The rule this file exists to enforce: a whole `devscene-run-driver --engine user_review` drive of
a round whose fixes have landed runs the round's Run gates up to its test fixes, hands off where it
should, parks where it should, and keeps every artifact the round's own.

- A `pass` ticks `RG` in its own commit, pushes and hands off at `R5`, with no writer.
- A `fail` writes the round's test fix plan, gates it, commits it with its review folder, pushes
  and hands off at `RG` with the plan's entries open; the next launch runs nothing and hands off at
  `RG` again.
- A `fixable` `0` plan is committed, then parks naming the index and `RG`; its answer reaches the
  answer-mode writer and is consumed only in the drive whose revision's commit landed.
- A `fail` at the round cap parks naming every round's log; `in-session` hands off at `RG` with no
  gate run.
- A task run's lane, index and park, an earlier round's park and an earlier round's test fix plan
  are neither changed nor counted; an engine session's answered pair stays at the top level and
  is held on a park.
- The Done summary's Run gates figures, counted off the tree, give the round's gate round and its
  landed fixes, and a task run's index adds nothing to them.

Each case runs `review_gates_drive_run.py`'s planted run. Every expected subject, prompt, path and
question line is a literal written from the task plan, `host/review_gates_run.py`,
`host/review_gates_exits.py`, `host/run_gates.py` and `plan_orchestration_instructions_core.md` →
`## Phase G — Run gates`, never taken from the output of the code under test, and no case asserts
a duration.

Deliberately not covered:
- Stops, pauses, kills, refused commits, the time limit and fresh clones: Task 12's suite.
- A park's full text: `tests/test_gates_parks.py` and `tests/test_review_gates_exits.py`.
- The round's test fixes: the engine session makes them.
"""

from pathlib import Path
from typing import Final

import pytest

import fake_launcher
from fix_plan_drive_run import ARCHITECTURE, LEDGER, PAIRS, Commit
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
_REVIEW_0: Final = "state/test_fix_plan_reviews/feat_x_review_1_round_1/review_0.md"
_TASK_INDEX: Final = "state/test_fix_plans/feat_x_task_round_1.md"
_LOG_1: Final = "state/test_run_logs/feat_x/review_1_round_1.log"
_FAIL_1: Final = f"fail {_LOG_1}"
_QUESTION_1: Final = f"{PAIRS}/question_1.md"
_ANSWER_1: Final = f"{PAIRS}/answer_1.md"
_QUESTION_2: Final = f"{PAIRS}/question_2.md"

_NEXT_R5: Final = (0, "consumed:\nnext: R5\n", "")
_NEXT_RG: Final = (0, "consumed:\nnext: RG\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_TICK: Final = "chore: Flow progress RG for feat_x"
_PLAN_COMMIT: Final = "chore: add code review for feat_x"
_ROUND_LINE: Final = "\nRun gates: user-review round 1\n"

_LEAD: Final = "# Test fix plan\n\n## Phase 2 Readiness — Ordered Fix List\n\n"
_OPEN: Final = f"{_LEAD}1. [ ] **Finding 1** — a _(layer: app)_\n\n## Must Fix\n\n### 1. a\n"
_DONE: Final = f"{_LEAD}1. [x] **Finding 1** — a _(layer: app)_\n\n## Must Fix\n\n### 1. a\n"
_TASK_DONE: Final = (
    f"{_LEAD}1. [x] **Finding 1** — a _(layer: app)_\n2. [x] **Finding 2** — b _(layer: app)_\n"
)
_NOT_FIXABLE: Final = (
    "# Index\n\nfixable: 0\n\nEach entry opens `[ ]`.\n\n## Not fixable on this branch\n\n- a\n"
)
_WRITE_PROMPT: Final = (
    "Write the test fix plan. Branch: feat_x. Test log: "
    f"{_LOG_1}. Earlier logs: none. Output: {_INDEX_1}."
)
_PLANNED: Final = returned(_INDEX_1, {_INDEX_1: _OPEN, _FINDING_1: "### 1. a\n"}, fixable=1)
_UNFIXABLE: Final = returned(_INDEX_1, {_INDEX_1: _NOT_FIXABLE}, fixable=0)


def _push(run: ReviewGatesRun) -> str:
    return f"push-branch.sh --hold-workflows {run.copy}"


def _launch(run: ReviewGatesRun, label: str) -> str:
    return f"{run.copy} {label}"


def _only(drive: GatesDrive, subject: str) -> Commit:
    (landed,) = [commit for commit in drive.commits if commit.subject == subject]
    return landed


def _raised_by(node: str) -> str:
    return f"Raised by: user_review_run_gates {node} (script-driven planning)\n"


def _plant_question(run: ReviewGatesRun, n: int, raised_by: str, *lines: str) -> None:
    body = "".join(f"{line}\n\n" for line in lines)
    run.write(
        f"{PAIRS}/question_{n}.md", f"# Asked\n\nRaised by: {raised_by}\n\n{body}## Q1 — Why?\n"
    )


# --- Pass and fail ------------------------------------------------------------------------------


# G.1 "`pass` → leave the phase"; `host/run_gates.py` → `flip_run_gates` makes the unpushed
# `ledger-flip` commit, then the graph's `push` node pushes.
def test_a_pass_ticks_rg_in_its_own_commit_pushes_and_hands_off_at_r5(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending("pass")])

    drive = run.gates_drive()

    assert drive.answer == _NEXT_R5
    assert drive.agents() == []
    assert drive.launches == (_launch(run, "review_1_round_1"),)
    tick = _only(drive, _TICK)
    assert tick.files == (LEDGER,)
    assert run.marks(f"{tick.sha}^")["RG"] == " "
    assert run.marks(tick.sha)["RG"] == "x"
    assert drive.pushes == (_push(run),)
    assert (drive.ledger["RG"], drive.ledger["R5"]) == ("x", " ")
    assert _PLAN_COMMIT not in drive.subjects()


# G.1 "`fail <log>` → G.2"; G.2.1 `PASS` → G.3, whose commit carries the review folder; the graph's
# `plan_push`, then `resolve`'s `fix` arm ends the walk with `RG` open.
def test_a_fail_commits_the_gated_plan_pushes_and_hands_off_at_rg_then_runs_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1)])

    drive = run.gates_drive(test_fix_writer=[_PLANNED])

    assert drive.answer == _NEXT_RG
    assert drive.agents() == [TEST_FIX_WRITER, ARCHITECTURE]
    assert drive.prompts(TEST_FIX_WRITER) == [_WRITE_PROMPT]
    assert drive.launches == (_launch(run, "review_1_round_1"),)
    plan = _only(drive, _PLAN_COMMIT)
    assert plan.files == (_REVIEW_0, _INDEX_1, _FINDING_1)
    assert drive.pushes == (_push(run),)
    assert _TICK not in drive.subjects()
    assert drive.ledger["RG"] == " "
    assert run.marks("HEAD")["RG"] == " "
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == _OPEN

    again = run.gates_drive()

    assert again.answer == _NEXT_RG
    assert again.agents() == []
    assert again.launches == ()
    assert again.pushes == ()
    assert _PLAN_COMMIT not in again.subjects()
    assert _TICK not in again.subjects()
    assert again.ledger["RG"] == " "


# --- Parks --------------------------------------------------------------------------------------


# G.2 "`returned` with `fixable` `0`, without the clause → G.3, then `<escalate>`"; G.0 "Pending an
# answer" → G.2 in answer mode; the pair is consumed once G.3's commit lands.
def test_a_not_fixable_plan_parks_naming_the_index_and_rg_and_its_answer_lands_a_revision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(
        tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1), fake_launcher.pending("pass")]
    )

    parked = run.gates_drive(test_fix_writer=[_UNFIXABLE])

    assert parked.answer == _PARKED
    assert parked.agents() == [TEST_FIX_WRITER]
    plan = _only(parked, _PLAN_COMMIT)
    assert (plan.files, plan.questions) == ((_INDEX_1,), 0)
    assert parked.pushes == (_push(run),)
    assert sorted(parked.pairs) == [_QUESTION_1]
    question = parked.pairs[_QUESTION_1]
    assert question.startswith(
        "# Phase G round 1: nothing on the test fix plan is the branch's to fix\n"
    )
    assert _raised_by("unfixable_push") in question
    assert _ROUND_LINE in question
    assert f"\nTest fix plan: {_INDEX_1}\n" in question
    assert "`RG` ticks only on `pass`" in question
    assert parked.ledger["RG"] == " "

    run.answer(1, "The runner image was fixed.\n")
    answered = f"{_NOT_FIXABLE}\nPark answer consumed: {_QUESTION_1} + {_ANSWER_1}\n"
    resumed = run.gates_drive(test_fix_writer=[returned(_INDEX_1, {_INDEX_1: answered}, fixable=0)])

    assert resumed.answer == (0, "consumed: 1\nnext: R5\n", "")
    (prompt,) = resumed.prompts(TEST_FIX_WRITER)
    assert prompt.endswith(f" Park answer: {_QUESTION_1} + {_ANSWER_1}.")
    revision = _only(resumed, _PLAN_COMMIT)
    assert (revision.files, revision.questions) == ((_INDEX_1,), 1)
    assert resumed.subjects().index(_PLAN_COMMIT) < resumed.subjects().index(_TICK)
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == answered
    assert resumed.launches == (_launch(run, "review_1_round_2"),)
    assert sorted(resumed.pairs) == [_ANSWER_1, _QUESTION_1]
    assert resumed.ledger["RG"] == "x"


# The same answer, where the answer-mode writer asks instead: no commit lands, so the pair is held.
def test_an_answered_not_fixable_park_whose_writer_asks_holds_the_pair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1)])
    assert run.gates_drive(test_fix_writer=[_UNFIXABLE]).answer == _PARKED
    run.answer(1, "The runner image was fixed.\n")
    asks = {"return": {"outcome": "questions", "questions": ["Which runner image?"]}}

    parked = run.gates_drive(test_fix_writer=[asks])

    assert parked.answer == (3, "stopped: park\nheld: 1\n", "")
    assert _PLAN_COMMIT not in parked.subjects()
    assert parked.launches == ()
    assert sorted(parked.pairs) == [_ANSWER_1, _QUESTION_1, _QUESTION_2]
    assert _raised_by("write") in parked.pairs[_QUESTION_2]
    assert _ROUND_LINE in parked.pairs[_QUESTION_2]


# G.5 "a `fail` on round 5 escalates without a fifth" fix loop, naming the logs on disk.
def test_a_fail_at_the_round_cap_parks_naming_every_rounds_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    log_5 = f"{LOGS}/review_1_round_5.log"
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(f"fail {log_5}")])
    indices = [f"{PLANS}/feat_x_review_1_round_{j}.md" for j in range(1, 5)]
    for index in indices:
        run.write(index, _DONE)
    run.commit(*indices)
    for j in range(1, 6):
        run.write(f"{LOGS}/review_1_round_{j}.log", "failed\n")

    drive = run.gates_drive()

    assert drive.answer == _PARKED
    assert drive.agents() == []
    assert drive.launches == (_launch(run, "review_1_round_5"),)
    assert _PLAN_COMMIT not in drive.subjects()
    assert sorted(drive.pairs) == [_QUESTION_1]
    question = drive.pairs[_QUESTION_1]
    assert question.startswith("# Phase G round 5: the gates failed at the round cap of 5\n")
    assert _raised_by("gates") in question
    assert _ROUND_LINE in question
    assert (
        f"Logs:\n\n- `{LOGS}/review_1_round_1.log`\n- `{LOGS}/review_1_round_2.log`\n"
        f"- `{LOGS}/review_1_round_3.log`\n- `{LOGS}/review_1_round_4.log`\n"
        f"- `{LOGS}/review_1_round_5.log`\n\n"
    ) in question
    assert f"\nLatest test fix plan: {PLANS}/feat_x_review_1_round_4.md\n" in question
    assert drive.ledger["RG"] == " "


# G.1 step 2 "`in-session`": the walk ends at `gates_end` with `RG` open.
def test_an_in_session_launcher_hands_off_at_rg_with_no_gate_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.in_session()])

    drive = run.gates_drive()

    assert drive.answer == _NEXT_RG
    assert drive.agents() == []
    assert drive.launches == (_launch(run, "review_1_round_1"),)
    assert not (run.copy / LOGS / "review_1_round_1.verdict").exists()
    assert drive.pushes == ()
    assert _TICK not in drive.subjects()
    assert drive.ledger["RG"] == " "


# --- Isolation ----------------------------------------------------------------------------------


def test_a_task_runs_lane_index_and_open_park_are_neither_read_nor_changed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending("pass")])
    run.write(_TASK_INDEX, _OPEN)
    run.commit(_TASK_INDEX)
    run.write(f"{LOGS}/task_round_1.verdict", f"fail {LOGS}/task_round_1.log\n")
    run.write(f"{LOGS}/task_round_1.log", "failed\n")
    _plant_question(run, 1, "task_run_gates gates (script-driven planning)")
    planted = run.files(LOGS, PLANS, PAIRS)

    drive = run.gates_drive()

    assert drive.answer == _NEXT_R5
    assert drive.launches == (_launch(run, "review_1_round_1"),)
    assert drive.agents() == []
    after = run.files(LOGS, PLANS, PAIRS)
    assert {path: text for path, text in after.items() if "task_round" in path} == {
        path: text for path, text in planted.items() if "task_round" in path
    }
    assert sorted(drive.pairs) == [_QUESTION_1]
    assert drive.pairs[_QUESTION_1] == planted[_QUESTION_1].decode("utf-8")
    assert git(run.copy, "show", f"HEAD:{_TASK_INDEX}") == _OPEN
    assert all("task_round" not in path for commit in drive.commits for path in commit.files)
    assert drive.ledger["RG"] == "x"


# A round's park is read by its round line, and a round's gate key is its own: round 2 starts at
# gate round 1 whatever round 1's test fix plans say.
def test_round_two_starts_at_gate_round_one_past_round_ones_open_park_and_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending("pass")])
    run.write(_INDEX_1, _DONE)
    run.commit(_INDEX_1)
    _plant_question(
        run,
        1,
        "user_review_run_gates write (script-driven planning)",
        "Run gates: user-review round 1",
    )
    run.plant_round(number=2)

    drive = run.gates_drive()

    assert drive.answer == _NEXT_R5
    assert drive.launches == (_launch(run, "review_2_round_1"),)
    assert sorted(drive.pairs) == [_QUESTION_1]
    assert run.marks(_only(drive, _TICK).sha)["RG"] == "x"
    assert git(run.copy, "show", f"HEAD:{_INDEX_1}") == _DONE


def test_an_engine_sessions_answered_phase_g_pair_stays_and_is_held_on_a_park(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1)])
    _plant_question(run, 1, "Phase G test-fix-plan-writer")
    run.answer(1, "Fix the flaky suite first.\n")
    pair = run.files(PAIRS)

    parked = run.gates_drive(test_fix_writer=[_UNFIXABLE])

    assert parked.answer == (3, "stopped: park\nheld: 1\n", "")
    (prompt,) = parked.prompts(TEST_FIX_WRITER)
    assert "Park answer:" not in prompt
    assert sorted(parked.pairs) == [_ANSWER_1, _QUESTION_1, _QUESTION_2]
    assert {path: run.files(PAIRS)[path] for path in pair} == pair
    assert _raised_by("unfixable_push") in parked.pairs[_QUESTION_2]


# --- The Done summary ---------------------------------------------------------------------------


# D.2: `N` is 1 + this gate key's complete indices, `X` their `[x]` entries.
def test_the_done_summary_figures_count_this_rounds_indices_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ReviewGatesRun(
        tmp_path, monkeypatch, [fake_launcher.pending(_FAIL_1), fake_launcher.pending("pass")]
    )
    assert run.gates_drive(test_fix_writer=[_PLANNED]).answer == _NEXT_RG
    assert run.done_summary_figures(1) == (1, 0)
    # The engine session's fix, landed; a task run's complete index beside it.
    run.write(_INDEX_1, _DONE)
    run.write(_TASK_INDEX, _TASK_DONE)
    run.commit(_INDEX_1, _TASK_INDEX)

    assert run.done_summary_figures(1) == (2, 1)

    passed = run.gates_drive()

    assert passed.answer == _NEXT_R5
    assert passed.launches == (_launch(run, "review_1_round_2"),)
    assert passed.ledger["RG"] == "x"
    assert run.done_summary_figures(1) == (2, 1)
