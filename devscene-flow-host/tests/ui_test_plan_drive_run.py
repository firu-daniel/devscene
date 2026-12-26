"""The rule this module exists to enforce: the suites that drive a user-review round's UI-test plan
update end to end share one planted run, `fix_item_drive_run.py`'s with `phases.qa` on.

`UiTestPlanRun` is `FixItemRun` with `RU` open and `R4` `[-]`, and `plan`, text by path, committed
as the branch's UI-test plan; without it the branch has none.
- `drive` and `killed_drive` also script `ui-tests-plan-writer`, as `fake_planning_agent.py`'s
  entries. A session with no entry left names other paths than the branch's plan, which the driver
  refuses, so a case scripts every one.
- `returned` is the entry of a writer that finished after writing `writes`.
- `done_summary` is the arm the Done summary's UI-test plan bullet takes, by the rule
  `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override L` states.

Deliberately not covered:
- The Done summary's own text: the session of a flow typed in a terminal writes it.
"""

import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, Literal

import pytest

from fix_item_drive_run import Fix, FixItemRun
from fix_plan_drive_run import Cut, Drive
from round_fixtures import git

UI_TESTS_WRITER: Final = "ui-tests-plan-writer"
UI_TEST_INDEX: Final = "state/ui_test_plans/feat_x_ui_test_plan.md"
UI_TEST_FILES: Final = "state/ui_test_plans/feat_x/"
_FIXES_PROGRESS: Final = re.compile(r"chore: Flow progress R[123] for feat_x")


class UiTestPlanRun(FixItemRun):
    def __init__(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        *fixes: Fix,
        plan: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(tmp_path, monkeypatch, *fixes, qa=True)
        self._ui_tests_writer: Sequence[Mapping[str, object]] = ()
        if plan:
            for relative, text in plan.items():
                self.write(relative, text)
            self.commit(*plan)

    def drive(
        self,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        parity: Sequence[Mapping[str, object]] = (),
        refusing: str | None = None,
        implementer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
        ui_tests_writer: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        self._ui_tests_writer = ui_tests_writer
        return super().drive(
            writer=writer,
            architecture=architecture,
            parity=parity,
            refusing=refusing,
            implementer=implementer,
            reviewer=reviewer,
        )

    def killed_drive(
        self,
        at: Cut | str,
        *,
        writer: Sequence[Mapping[str, object]] = (),
        architecture: Sequence[Mapping[str, object]] = (),
        parity: Sequence[Mapping[str, object]] = (),
        implementer: Sequence[Mapping[str, object]] = (),
        reviewer: Sequence[Mapping[str, object]] = (),
        ui_tests_writer: Sequence[Mapping[str, object]] = (),
    ) -> Drive:
        self._ui_tests_writer = ui_tests_writer
        return super().killed_drive(
            at,
            writer=writer,
            architecture=architecture,
            parity=parity,
            implementer=implementer,
            reviewer=reviewer,
        )

    def done_summary(self) -> Literal["updated", "nothing to add", "no UI"]:
        for subject in git(self.copy, "log", "--format=%s").splitlines():
            if _FIXES_PROGRESS.fullmatch(subject):
                break
            if subject == "chore: Add UI-test plan for feat_x":
                return "updated"
        return "nothing to add" if (self.copy / UI_TEST_INDEX).is_file() else "no UI"

    def _plant_cli(
        self,
        folder: Path,
        calls_log: Path,
        returns: Mapping[str, Sequence[Mapping[str, object]]],
        cut: Cut | None,
    ) -> Path:
        scripted = {**returns, UI_TESTS_WRITER: list(self._ui_tests_writer)}
        return super()._plant_cli(folder, calls_log, scripted, cut)


def returned(writes: Mapping[str, str]) -> dict[str, object]:
    return {
        "return": {
            "outcome": "returned",
            "ui_test_index": UI_TEST_INDEX,
            "ui_test_files_dir": UI_TEST_FILES,
            "tests_count": 2,
        },
        "writes": dict(writes),
    }
