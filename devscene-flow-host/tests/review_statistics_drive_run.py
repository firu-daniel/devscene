"""The rule this module exists to enforce: the suites that drive a user-review round's branch
statistics end to end share one planted run, `review_gates_drive_run.py`'s whose round's gates pass
at once and whose branch holds the task run's committed statistics.

`ReviewStatisticsRun` is `ReviewGatesRun` with one `pass` gate round, `TASK_STATISTICS` committed at
`STATISTICS`, and its round planted by `plant_round` with `R5d` as `docs_mark` gives it, so the
round's review file is committed beside it. On both planting paths `R5o` is as `observations_mark`
gives it, `R5c` as `digest_mark` gives it and `R5` as `complete_mark` gives it, each `[x]` by
default, so a drive past the statistics hands off `done`.
- `statistics_drive` runs one drive and returns its `StatisticsDrive`. `writer` scripts
  `statistics-plan-writer`, as `fake_planning_agent.py`'s entries, its file given through `writes`;
  every other argument is `ReviewGatesRun.gates_drive`'s. With `refused` the drive's first
  `statistics-update` commit is refused with exit 1 before anything is staged.
- The commit wrapper is `fix_plan_drive_run.py`'s, committing for real in the run copy:
  `--artifact statistics-update` with the `--flip` entry ticked in the same commit, `ledger-flip`
  alone, exit `3` when nothing is staged.
- `StatisticsDrive.calls` is the arguments after `--repo <copy>` of each wrapper call this drive
  made, in order; `StatisticsDrive.log` is the lines this drive added to the run log.
- `tick` commits the ledger with each named entry `[x]`, as a planted commit.
- `written` is a writer's `written` return, after writing `text` at `STATISTICS`.

Deliberately not covered:
- A gate round that fails: `review_gates_drive_run.py`'s cases.
- The drive's interruptions: `tests/test_user_review_statistics_interruptions.py` plants them.
"""

import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest

import fake_launcher
from fix_plan_drive_run import LEDGER, Cut
from review_gates_drive_run import GatesDrive, ReviewGatesRun

STATISTICS_WRITER: Final = "statistics-plan-writer"
STATISTICS: Final = "state/branch_statistics/feat_x/statistics.md"
TASK_STATISTICS: Final = "# Branch statistics\n\nstatus: pre-user-review\n"


@dataclass(frozen=True)
class StatisticsDrive:
    drive: GatesDrive
    calls: tuple[str, ...]
    log: tuple[str, ...]


class ReviewStatisticsRun(ReviewGatesRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *,
        docs_mark: str = "-",
        observations_mark: str = "x",
        digest_mark: str = "x",
        complete_mark: str = "x",
    ) -> None:
        super().__init__(tmp_path, monkeypatch, [fake_launcher.pending("pass")])
        self._statistics_writer: Sequence[Mapping[str, object]] = ()
        self._calls = tmp_path / "records" / "wrapper-calls.log"
        wrapper = self._main / "bin" / "commit-on-branch.sh"
        gates = wrapper.rename(wrapper.with_name("commit-gates.sh"))
        wrapper.write_text(
            "#!/usr/bin/env bash\n"
            f"printf '%s\\n' \"${{*:3}}\" >>{shlex.quote(str(self._calls))}\n"
            # `exec` keeps the driver the parent a kill is sent to.
            f'exec bash {shlex.quote(str(gates))} "$@"\n',
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        self.write(STATISTICS, TASK_STATISTICS)
        self.commit(STATISTICS)
        # `FixItemRun` planted the round with `R5d`, `R5o`, `R5c` and `R5` open, so an open `R5d`
        # leaves only the other three marks to commit.
        if docs_mark != " ":
            self.plant_round(
                docs_mark=docs_mark,
                observations_mark=observations_mark,
                digest_mark=digest_mark,
                complete_mark=complete_mark,
            )
        elif (observations_mark, digest_mark, complete_mark) != (" ", " ", " "):
            text = self.read(LEDGER)
            for entry, mark in (
                ("R5o", observations_mark),
                ("R5c", digest_mark),
                ("R5", complete_mark),
            ):
                open_line = f"- [ ] {entry}."
                assert text.count(open_line) == 1, f"the planted ledger has no open {entry}"
                text = text.replace(open_line, f"- [{mark}] {entry}.")
            self.write(LEDGER, text)
            self.commit(LEDGER)

    def tick(self, *entries: str) -> None:
        text = self.read(LEDGER)
        for entry in entries:
            open_line = f"- [ ] {entry}."
            assert text.count(open_line) == 1, f"the ledger has no open {entry}"
            text = text.replace(open_line, f"- [x] {entry}.")
        self.write(LEDGER, text)
        self.commit(LEDGER)

    def statistics_drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        refused: bool = False,
        test_fix_writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        implementer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
    ) -> StatisticsDrive:
        self._statistics_writer = writer
        if refused:
            self._refuse_at.write_text("statistics-update", encoding="utf-8")
        called, logged = len(self._wrapper_calls()), len(self._log_lines())
        drive = self.gates_drive(
            test_fix_writer=test_fix_writer,
            architecture=architecture,
            implementer=implementer,
            reviewer=reviewer,
        )
        return StatisticsDrive(
            drive=drive,
            calls=tuple(self._wrapper_calls()[called:]),
            log=tuple(self._log_lines()[logged:]),
        )

    def _wrapper_calls(self) -> list[str]:
        if not self._calls.exists():
            return []
        return self._calls.read_text(encoding="utf-8").splitlines()

    def _log_lines(self) -> list[str]:
        if not self._log.exists():
            return []
        return self._log.read_text(encoding="utf-8").splitlines()

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        scripted = {**returns, STATISTICS_WRITER: list(self._statistics_writer)}
        return super()._plant_cli(folder, calls_log, scripted, cut)


def written(text: str | None) -> dict[str, object]:
    """A writer's `written` return; with `text` `None` it writes no file."""
    entry: dict[str, object] = {
        "return": {
            "outcome": "written",
            "statistics_file": STATISTICS,
            "story_points_total": 10,
            "issue_cost_total": 3,
            "story_plan_tasks": 1,
            "user_review_issues": 1,
            "success_rate": "70%",
            "status": "post-user-review",
        }
    }
    if text is not None:
        entry["writes"] = {STATISTICS: text}
    return entry
