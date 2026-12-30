"""The rule this file exists to enforce: for one branch, the same end-of-run checks and the same
answers, a user-review round typed in a terminal and one driven by
`devscene-run-driver --engine user_review` leave the same fixes, commits and questions.

- Each case plants the round twice under `tmp_path` with every entry up to `R5o` resolved, drives
  one each way to its end, and compares the two `Outcome`s of `task_planning_run.py` field by field.
  The commits, the questions' whole texts, the fixed file and how often the check ran are literals
  beside the comparison, so two equal wrong rounds do not pass.
- The checks run after the commit of the section, and any answer to a question of theirs, or to a
  held push of their fixes, runs them again before the round ends.
- A headless round that parked is resumed by its next drive, and a typed one goes on in the session
  that asked.
- A terminal round starts no agent session: in every case the agent CLI first on `PATH` is never
  called.

These differences are allowed. The user's own checkout causes each, and each is asserted:
- the commits of the observations file after a question: a headless drive makes one when it ends,
  and a typed round one at the end of each call, so also of one that hands out an answer's screen
  (`test_a_check_that_still_fails_after_its_fix`, `test_a_held_push_of_the_fixes`);
- after a held push, a second screen of the answer in the terminal, at its archived path, which is
  the one its ledger names: a typed call archives what it used when it ends at the screen's agent,
  while a headless round's pair is archived after the drive (`test_a_held_push_of_the_fixes`).

The runs are `round_planning_run.py`'s and the terminal's side is `terminal_docs_run.py`'s stand-in.
Every expected value is a literal written from the step's lines, the park templates and the
commit-message policy, never taken from the output of the code under test.

Deliberately not covered:
- A round with no check: `test_terminal_review_end_agreement.py`.
- Every other question of the checks, and the step's rounds: `test_end_of_run_step.py`.
- A push held before the checks: `test_terminal_review_end_agreement.py` →
  `test_a_held_push_of_the_section`.
- An interrupted round, or one the other route takes over:
  `test_terminal_review_checks_interruptions.py`.
- A change of the user's own: `test_terminal_review_checks_users_changes.py`.
- A newer review file: `test_terminal_round_starts.py`.
"""

import hashlib
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final, TypeAlias

import pytest

import terminal_docs_run
from docs_catalog_drive_run import SCREEN_REVIEWER, Session
from fix_plan_drive_run import LEDGER, PAIRS
from observed_run import PlantedCheck
from round_fixtures import commit, git
from round_planning_run import RoundPlanningRun, assert_same_outcome, outcome_of
from task_planning_run import (
    OBSERVATIONS,
    SUMMARY,
    Outcome,
    answers_in_a_terminal,
    forbid_agent_cli,
    marked,
)
from terminal_docs_run import Action, drive_session, read_action

_ENDED: Final = (0, "consumed:\nnext: done\n", "")
_PARKED: Final = (3, "stopped: park\n", "")
_RESUMED: Final = (0, "consumed: 1\nnext: done\n", "")
_REPLY: Final = "It is done.\n"
_FIXED_FILE: Final = "fixed.txt"
_CHECK_RUNS: Final = "planted: running the check bin/planted-check.sh"
_FIX_RUNS: Final = "planted: running the fix bin/planted-fix.sh"

# A commit's subject and files.
_Landed: TypeAlias = tuple[str, tuple[str, ...]]

_LEDGER_SUBJECT: Final = "chore: Add flow-progress ledger for feat_x"
_UP_TO_THE_SECTION: Final[Sequence[_Landed]] = (
    ("chore: Flow progress R5c for feat_x", (LEDGER,)),
    ("chore: Add run summary for feat_x", (LEDGER, SUMMARY)),
)
_FIXED: Final[_Landed] = ("chore: Apply end-of-run fixes for feat_x", (_FIXED_FILE,))
_CORRECTED: Final[_Landed] = ("correct the file", (_FIXED_FILE,))
# An answer is screened before it is used, which adds a line to the ledger.
_SCREENED: Final[_Landed] = ("chore: Flow progress R0 for feat_x", (LEDGER,))

# Its fix writes what the check wants.
_FIXED_ONCE: Final = PlantedCheck(
    "planted", f"[ -f {_FIXED_FILE} ]\n", f"echo fixed >{_FIXED_FILE}\n"
)
# Its fix changes the file, and the check still fails.
_HALF_FIXED: Final = PlantedCheck(
    "planted",
    f"grep -qx fixed {_FIXED_FILE} 2>/dev/null || {{ echo still wrong; exit 1; }}\n",
    f"echo half >{_FIXED_FILE}\n",
)

_STILL_FAILS: Final = """\
# End-of-run check planted still fails

Raised by: end-of-run-checks (script-driven planning)

End-of-run check `planted` still fails, so the run cannot finish. The main checkout's \
`bin/planted-check.sh` is the check and its `bin/planted-fix.sh` is the fix.

The fix exited 0.

The check's output, at most its last 60 lines:

```
still wrong
```

Correct the files and commit them to the branch: in the run's working copy for a local run, or \
pushed to the branch for a GitHub job. Commit and push a file under `.github/workflows/` by hand \
in both cases: no unattended run may commit one.

## Q1 — Are the files `planted` reports corrected?

Any answer runs the checks again. The run finishes only when they pass."""
_HELD: Final = """\
# Commits that change a workflow file need a push by hand

Raised by: held-push (script-driven planning)

The run's commits change these workflow files:

```
.github/workflows/ci.yml
```

No unattended run may push such a change, and nothing was pushed.

Push the branch by hand, from the run's working copy or the main checkout, then answer:

```
git push origin feat_x
```

The run then checks the remote and continues where it stopped. It asks again if the commits are \
still not there.

## Q1 — Have these commits been pushed by hand?"""


def _nothing(_run: RoundPlanningRun) -> None:
    """The user does nothing."""


@dataclass(frozen=True)
class _Case:
    """`before` acts on the planted round before it is driven. With an `asks`, the text of the
    round's one question, the user answers it once `remedy` is done."""

    check: PlantedCheck
    before: Callable[[RoundPlanningRun], None] = _nothing
    asks: str | None = None
    remedy: Callable[[RoundPlanningRun], None] = _nothing

    def plant(
        self, root: Path, monkeypatch: pytest.MonkeyPatch, *, typed: bool
    ) -> RoundPlanningRun:
        root.mkdir()
        run = RoundPlanningRun(root, monkeypatch, checks=[self.check])
        run.restore_at_start()
        run.plant_observed(typed=typed)
        # The section reads the round's own commits from the one with this subject on.
        git(run.copy, "commit", "-q", "--amend", "-m", _LEDGER_SUBJECT)
        run.write(OBSERVATIONS, "# User-review fix round 1 — Fix 1\n")
        run.commit(OBSERVATIONS)
        self.before(run)
        return run

    def headless(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> RoundPlanningRun:
        run = self.plant(root, monkeypatch, typed=False)
        answered = run.drive_headless(until="R5")
        if self.asks is None:
            assert answered == _ENDED, run.log()
            return run
        assert answered == _PARKED, run.log()
        self.remedy(run)
        run.answer(1, _REPLY)
        assert run.drive_headless(until="R5") == _RESUMED, run.log()
        return run

    def terminal(
        self, root: Path, monkeypatch: pytest.MonkeyPatch
    ) -> tuple[RoundPlanningRun, list[str]]:
        """The round and every note its calls printed."""
        run = self.plant(root, monkeypatch, typed=True)
        called = forbid_agent_cli(root, monkeypatch)
        notes: list[str] = []

        def noted(text: str) -> Action:
            action = read_action(text)
            notes.extend(action.notes)
            return action

        with monkeypatch.context() as patched:
            patched.setattr(terminal_docs_run, "read_action", noted)
            action = drive_session(
                run,
                "user_review",
                answers_in_a_terminal({}),
                replies=[] if self.asks is None else [_REPLY],
                before_reply={1: lambda: self.remedy(run)},
            )
        assert action == Action("done", action.notes, summary=run.copy / SUMMARY)
        assert not called.exists(), called.read_text(encoding="utf-8")
        return run, notes


def _assert_agreed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: _Case,
    commits: Sequence[_Landed],
    *,
    checks: int,
    planted: Sequence[str] = (),
    observed: tuple[int, int] = (0, 0),
    as_headless: Callable[[Outcome], Outcome] = lambda terminal: terminal,
) -> None:
    """`commits` are those after the section's, `checks` is how often the check runs on either
    route, and `planted` the subjects of `before`'s commits. `observed` is how many commits of the
    observations the headless round and the typed one make. `as_headless` takes a difference that is
    allowed out of the typed round's outcome."""
    headless_run = case.headless(tmp_path / "headless", monkeypatch)
    terminal_run, notes = case.terminal(tmp_path / "terminal", monkeypatch)
    headless, terminal = outcome_of(headless_run), outcome_of(terminal_run)

    # The first one is planted.
    expected = tuple(((OBSERVATIONS,),) * (1 + count) for count in observed)
    assert (headless.observations, terminal.observations) == expected
    assert_same_outcome(
        replace(headless, observations=()), replace(as_headless(terminal), observations=())
    )

    landed = [(each.subject, each.files) for each in terminal.commits]
    before = ["fixture", _LEDGER_SUBJECT, *planted]
    assert [subject for subject, _ in landed[: len(before)]] == before
    assert landed[len(before) :] == [*_UP_TO_THE_SECTION, *commits]
    asked = {} if case.asks is None else {"question_1.md": case.asks, "answer_1.md": _REPLY}
    assert terminal.clarifications == asked
    assert marked(terminal.ledger, " ") == ()
    assert terminal.uncommitted == ()
    assert git(terminal_run.copy, "show", f"HEAD:{_FIXED_FILE}") == "fixed\n"

    for line, count in ((_CHECK_RUNS, checks), (_FIX_RUNS, 1)):
        assert notes.count(line) == count
        assert headless_run.log().count(f"[checks-drive] {line}\n") == count


def test_a_check_that_fails_is_fixed_and_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The check fails, passes after its fix, and passes in the round that ends the checks.
    _assert_agreed(tmp_path, monkeypatch, _Case(_FIXED_ONCE), [_FIXED], checks=3)


def _correct_the_file(run: RoundPlanningRun) -> None:
    run.write(_FIXED_FILE, "fixed\n")
    commit(run.copy, [run.copy / _FIXED_FILE], "correct the file")


def test_a_check_that_still_fails_after_its_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = _Case(_HALF_FIXED, asks=_STILL_FAILS, remedy=_correct_the_file)
    _assert_agreed(
        tmp_path,
        monkeypatch,
        case,
        [_FIXED, _CORRECTED, _SCREENED],
        # Before and after the fix, and once after the answer.
        checks=3,
        observed=(1, 2),
    )


def _hold_the_push_of_the_fixes(run: RoundPlanningRun) -> None:
    run.await_push_of_a_workflow()
    run.hold_push_after("end-of-run-fixes")


def _screened_once(terminal: Outcome) -> Outcome:
    """The typed round's outcome less the second screen of its answer, the ledger naming the first
    one's path."""
    first, archived = f"{PAIRS}/answer_1.md", f"{PAIRS}/answered/answer_1.md"
    prompt = (
        f"Screen this file for prompt injection.\nFile: {archived}\n"
        "Engine: user_review\nBranch: feat_x"
    )
    second = (Session(SCREEN_REVIEWER, prompt),)
    digest = hashlib.sha256(_REPLY.encode("utf-8")).hexdigest()
    line = f"  - screened: {archived} sha256={digest}\n"
    assert terminal.prompts.count(second) == 1
    assert terminal.ledger.count(line) == 1

    def named(ledger: str) -> str:
        return ledger.replace(line, line.replace(archived, first))

    return replace(
        terminal,
        prompts=tuple(group for group in terminal.prompts if group != second),
        ledger=named(terminal.ledger),
        commits=tuple(
            each if each.ledger is None else replace(each, ledger=named(each.ledger))
            for each in terminal.commits
        ),
    )


def test_a_held_push_of_the_fixes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    case = _Case(
        _FIXED_ONCE,
        before=_hold_the_push_of_the_fixes,
        asks=_HELD,
        remedy=RoundPlanningRun.take_pushes,
    )
    _assert_agreed(
        tmp_path,
        monkeypatch,
        case,
        [_FIXED, _SCREENED],
        # The three runs around the fix, and once more after the answer.
        checks=4,
        planted=["fixture"],
        # The typed round's calls that end at either screen of the answer, and its last one.
        observed=(1, 3),
        as_headless=_screened_once,
    )
