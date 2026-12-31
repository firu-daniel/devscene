"""The rule this module exists to enforce: the suites that drive a user-review round's closing
observations end to end share one planted run, `review_statistics_drive_run.py`'s with `R5o` open,
round 2 active and the task run's and round 1's observations and conditions committed before it.

`ReviewObservationsRun` is `ReviewStatisticsRun` with `observations_mark=" "`, a local `main` at the
branch's first commit, so the round's commits are read over `main..HEAD`, and `HOME` at `home`
under `tmp_path`. Committed in this order before round 2: `TASK_RUN_OBSERVATIONS` at `OBSERVATIONS`
and the task run's `Test fix 1` commit recording a disposition; round 1, planted by
`plant_round(number=1)`, its `User review finding 1` commit recording a disposition, three Must Fix
review files `review_0.md`–`review_2.md` in `ITEM_1` and `PLANTED_OBSERVATIONS` at `OBSERVATIONS`,
which adds round 1's block. Round 2 is planted by `plant_round(*fixes, number=2)` with `R5d` as
`docs_mark` gives it, then `RG` and `R5s` ticked by `tick`, `RG` alone with `r5s_open`. Both rounds
have `R5c` as `digest_mark` gives it and `R5` as `complete_mark` gives it, both `[x]` by default, so
a drive past the observations hands off `done`.
- `plant_condition` commits one of round 2's conditions and returns the short sha of the unit
  commit it made, `""` for none: `ROUNDS` three Must Fix review files `review_3.md`–`review_5.md`
  in `ITEM_1`; `DISPOSITION` a `User review finding 1` commit recording a disposition;
  `INDEX_ONLY` one recording an index-only staged set. Each unit commit changes a file outside the
  state directory.
- `observations_drive` runs one drive through `statistics_drive` and returns its
  `ObservationsDrive`; with `refused` the drive's first `observations` commit is refused with exit
  1 before anything is staged.
- `ObservationsDrive.versions` is every committed version of `OBSERVATIONS` on the branch once the
  drive ended, oldest first; `calls`, `log` and `ledger` are `StatisticsDrive`'s and
  `GatesDrive`'s.
- `lock_observations` leaves the observations directory unwritable.
- `machine_paths` is the run copy's root, the main checkout's root and `home`, each as given and
  resolved.

Deliberately not covered:
- A round label whose fix plan lists more than one entry:
  `tests/test_round_closing_observations.py`.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

import pytest

from fix_item_drive_run import Fix
from fix_plan_drive_run import Commit
from review_statistics_drive_run import ReviewStatisticsRun
from round_fixtures import FAIL_BODY, commit, git, plant_review

OBSERVATIONS: Final = "state/improvement_observations/feat_x.md"
ITEM_1: Final = "state/user_review_fix_plan_point_reviews/feat_x_fix_plan/item_1"
Condition = Literal["rounds", "disposition", "index-only"]
ROUNDS: Final = "rounds"
DISPOSITION: Final = "disposition"
INDEX_ONLY: Final = "index-only"
TASK_RUN_OBSERVATIONS: Final = (
    "# Run driver — 2026-01-02T03:04:05Z\n"
    "\n"
    "## Agent sessions of this drive\n"
    "- **category:** flow-efficiency\n"
    "- **evidence:** seq node agent attempt result duration cost: "
    "1 write task-plan-writer 1 returned 1s $0\n"
    "- **cost this run:** 1 agent session(s)\n"
    "\n"
    "# Task run (Phase D)\n"
    "\n"
    "## A unit was closed without a fix\n"
    "- **category:** agent-contract\n"
    "- **evidence:** Test fix 1 (abc1234): the task run's guard refused\n"
    "- **cost this run:** 1 unit(s) closed without a fix\n"
    "\n"
)
PLANTED_OBSERVATIONS: Final = (
    TASK_RUN_OBSERVATIONS + "# User-review fix round 1 — Centre the button.\n"
    "\n"
    "## A unit needed three or more review rounds\n"
    "- **category:** optimization\n"
    "- **evidence:** Finding 1 of the fix plan: 3 rounds\n"
    "- **cost this run:** 1 unit(s) with three or more rounds\n"
    "\n"
)
_REVIEW_COMMIT: Final = "chore: add code review for feat_x"
_ROUND_1_FIX: Final = (
    "fix: User review finding 1 — Centre the button\n\n"
    "record disposition of Finding 1 — round 1's guard refused"
)
_TASK_FIX: Final = "fix: Test fix 1 — Fix the task\n\nrecord disposition of Finding 1 — refused"
_CONDITIONS: Final[Mapping[str, str]] = {
    DISPOSITION: (
        "fix: User review finding 1 — Centre the button\n\n"
        "record disposition of Finding 1 — round 2's guard refused"
    ),
    INDEX_ONLY: (
        "fix: User review finding 1 — Centre the button\n\n"
        "mark Finding 1 done — state/user_reviews/feat_x_fix_plan_2.md"
    ),
}


@dataclass(frozen=True)
class ObservationsDrive:
    """`answer` is the exit status, stdout and stderr; `commits` is oldest first."""

    answer: tuple[int, str, str]
    commits: tuple[Commit, ...]
    calls: tuple[str, ...]
    log: tuple[str, ...]
    ledger: Mapping[str, str]
    versions: tuple[str, ...]

    def subjects(self) -> list[str]:
        return [landed.subject for landed in self.commits]


class ReviewObservationsRun(ReviewStatisticsRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *fixes: Fix,
        docs_mark: str = "-",
        r5s_open: bool = False,
        digest_mark: str = "x",
        complete_mark: str = "x",
    ) -> None:
        # The planted run's own rounds are left out, so the task run's commits come first.
        # `docs_mark` is left out too: an open `R5d` would edit a ledger not planted yet.
        self._deferred = True
        super().__init__(
            tmp_path,
            monkeypatch,
            observations_mark=" ",
            digest_mark=digest_mark,
            complete_mark=complete_mark,
        )
        self._deferred = False
        self.home = tmp_path / "home"
        self.home.mkdir()
        monkeypatch.setenv("HOME", str(self.home))
        first = git(self.copy, "rev-list", "--max-parents=0", "HEAD").strip()
        git(self.copy, "branch", "main", first)
        self.write(OBSERVATIONS, TASK_RUN_OBSERVATIONS)
        self.commit(OBSERVATIONS)
        self._land("src/task.py", _TASK_FIX)
        self.plant_round(
            number=1, docs_mark=docs_mark, digest_mark=digest_mark, complete_mark=complete_mark
        )
        self._land("src/round_1.py", _ROUND_1_FIX)
        self._land_reviews(0, 1, 2)
        self.write(OBSERVATIONS, PLANTED_OBSERVATIONS)
        self.commit(OBSERVATIONS)
        self.plant_round(
            *fixes,
            number=2,
            docs_mark=docs_mark,
            digest_mark=digest_mark,
            complete_mark=complete_mark,
        )
        self.tick(*(("RG",) if r5s_open else ("RG", "R5s")))

    def plant_round(
        self,
        *fixes: Fix,
        number: int = 1,
        test_fixes: Sequence[str] = (),
        gate_round: int = 1,
        docs_mark: str = " ",
        observations_mark: str = " ",
        digest_mark: str = " ",
        complete_mark: str = " ",
    ) -> None:
        if self._deferred:
            return
        super().plant_round(
            *fixes,
            number=number,
            test_fixes=test_fixes,
            gate_round=gate_round,
            docs_mark=docs_mark,
            observations_mark=observations_mark,
            digest_mark=digest_mark,
            complete_mark=complete_mark,
        )

    def plant_condition(self, condition: Condition) -> str:
        if condition == ROUNDS:
            self._land_reviews(3, 4, 5)
            return ""
        self._land("src/round_2.py", _CONDITIONS[condition])
        return git(self.copy, "rev-parse", "--short", "HEAD").strip()

    def observations_drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        refused: bool = False,
    ) -> ObservationsDrive:
        if refused:
            self._refuse_at.write_text("observations", encoding="utf-8")
        drive = self.statistics_drive(writer=writer)
        return ObservationsDrive(
            answer=drive.drive.answer,
            commits=drive.drive.commits,
            calls=drive.calls,
            log=drive.log,
            ledger=drive.drive.ledger,
            versions=self.versions(),
        )

    def versions(self) -> tuple[str, ...]:
        revisions = git(self.copy, "log", "--reverse", "--format=%H", "--", OBSERVATIONS).split()
        return tuple(git(self.copy, "show", f"{sha}:{OBSERVATIONS}") for sha in revisions)

    def lock_observations(self) -> None:
        (self.copy / OBSERVATIONS).parent.chmod(0o555)

    def machine_paths(self) -> set[str]:
        roots = (self.copy, self._main, self.home)
        return {str(path) for root in roots for path in (root, root.resolve())}

    def _land(self, rel: str, message: str) -> None:
        self.write(rel, f"{message}\n")
        commit(self.copy, [self.copy / rel], message)

    def _land_reviews(self, *numbers: int) -> None:
        paths = [plant_review(self.copy / ITEM_1, n, FAIL_BODY) for n in numbers]
        commit(self.copy, paths, _REVIEW_COMMIT)
