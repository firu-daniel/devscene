"""The rule this file exists to enforce: `tick_entry` and `report_push` open their two lines with
`D` unless the caller names another `phase`, which then opens both; `tick_entry` ticks the entry and
makes the pushed `ledger-flip` commit; and a failed push is one `silent-failure` observation, `A
UI-test plan commit could not be pushed` for `RU`, `A docs-phase commit could not be pushed` for
`R5d`, `A clarification-digest commit could not be pushed` for `R5c` and `A run-summary commit could
not be pushed` for `R5`. A held push is narrated, then sets the row's `HeldPushLatch` unless the
commit landed wrong; no other push value sets it, and none raises or changes an outcome.

The commit wrapper is a fake planted under `tmp_path`; every expected value is a literal written
from the task plan's rules, never taken from the output of the code under test.

Deliberately not covered:
- A refused or wrongly landed tick, and the other entries' observations: each step's own suite,
  `tests/test_statistics_step.py` among them.
"""

import asyncio
from dataclasses import replace
from pathlib import Path

import pytest
from graphscene import Completed

from devscene_flow_host.host.commit_points import CommitResult
from devscene_flow_host.host.entry_ticks import report_push, tick_entry
from devscene_flow_host.host.observations import Observations
from devscene_flow_host.host.push_points import HeldPushLatch


class _Observations(Observations):
    def __init__(self) -> None:
        super().__init__()
        self.added: list[tuple[str, str, str, str]] = []

    def add(self, category: str, problem: str, evidence: str, cost: str) -> None:
        super().add(category, problem, evidence, cost)
        self.added.append((category, problem, evidence, cost))


_RU_NOT_PUSHED = (
    "silent-failure",
    "A UI-test plan commit could not be pushed",
    "pushed: failed",
    "the landed commit stays unpushed until the next push",
)


def _plant(tmp_path: Path, pushed: str = "failed") -> tuple[Path, Path, Path]:
    """The run copy, the main checkout and the run copy's ledger."""
    main = tmp_path / "main"
    (main / "tools").mkdir(parents=True)
    (main / "devscene.config.json").write_text(
        '{"defaultBranch": "main", "scriptsDir": "tools"}', encoding="utf-8"
    )
    (main / "tools" / "commit-on-branch.sh").write_text(
        "#!/usr/bin/env bash\n"
        'printf \'%s\\n\' "$*" >>"$(dirname "$0")/calls.log"\n'
        "printf 'commit_sha: 1234567\\nsubject: chore: Flow progress RU for feat_x\\n'\n"
        f"printf 'files_committed: 1\\npushed: {pushed}\\n'\n",
        encoding="utf-8",
    )
    worktree = tmp_path / "worktree"
    ledger = worktree / "state" / "flow_progress" / "feat_x_progress.md"
    ledger.parent.mkdir(parents=True)
    ledger.write_text("- [x] R3. Fixes\n- [ ] RU. UI-test plan\n", encoding="utf-8")
    return worktree, main, ledger


def test_a_tick_opens_its_lines_with_d_by_default(tmp_path: Path) -> None:
    worktree, main, ledger = _plant(tmp_path)
    lines: list[str] = []
    observations = _Observations()
    outcome = asyncio.run(
        tick_entry(
            "RU",
            repo_root=worktree,
            main_repo=main,
            state_dir="state",
            branch="feat_x",
            narrate=lines.append,
            observations=observations,
            latch=HeldPushLatch(),
        )
    )
    assert outcome == Completed("committed")
    assert lines == [
        "D: ledger entry RU ticked: 1234567 chore: Flow progress RU for feat_x",
        "D: the push did not land: failed",
    ]
    assert observations.added == [_RU_NOT_PUSHED]
    assert ledger.read_text(encoding="utf-8") == "- [x] R3. Fixes\n- [x] RU. UI-test plan\n"
    assert (main / "tools" / "calls.log").read_text(encoding="utf-8") == (
        f"--repo {worktree} --artifact ledger-flip --entry RU --push\n"
    )


def test_a_tick_opens_both_lines_with_the_phase_it_is_given(tmp_path: Path) -> None:
    worktree, main, _ = _plant(tmp_path)
    lines: list[str] = []
    asyncio.run(
        tick_entry(
            "RU",
            repo_root=worktree,
            main_repo=main,
            state_dir="state",
            branch="feat_x",
            narrate=lines.append,
            observations=_Observations(),
            latch=HeldPushLatch(),
            phase="QA.0",
        )
    )
    assert lines == [
        "QA.0: ledger entry RU ticked: 1234567 chore: Flow progress RU for feat_x",
        "QA.0: the push did not land: failed",
    ]


def _result(pushed: str | None) -> CommitResult:
    return CommitResult(
        committed=True,
        commit_sha="1234567",
        subject="chore: Add UI-test plan for feat_x",
        files_committed=2,
        plan_flipped=None,
        ledger_flipped=None,
        pushed=pushed,
        staged=None,
        index_sync=None,
    )


@pytest.mark.parametrize(
    ("pushed", "expected_lines", "expected_added"),
    [
        ("failed", ["{phase}: the push did not land: failed"], [_RU_NOT_PUSHED]),
        ("no", ["{phase}: the push did not land: no"], []),
        ("refused", ["{phase}: the push did not land: refused"], []),
        ("gone", ["{phase}: the push did not land: gone"], []),
        ("yes", [], []),
        (None, [], []),
    ],
)
def test_a_push_report_opens_with_d_or_the_given_phase(
    pushed: str | None, expected_lines: list[str], expected_added: list[tuple[str, str, str, str]]
) -> None:
    lines: list[str] = []
    observations = _Observations()
    latch = HeldPushLatch()
    report_push("RU", _result(pushed), lines.append, observations, latch)
    assert lines == [line.replace("{phase}", "D") for line in expected_lines]
    assert observations.added == expected_added

    lines.clear()
    report_push("RU", _result(pushed), lines.append, _Observations(), latch, phase="QA.0")
    assert lines == [line.replace("{phase}", "QA.0") for line in expected_lines]
    assert latch.held is False


@pytest.mark.parametrize(
    "result",
    [
        _result("held"),
        replace(_result("held"), committed=False, commit_sha=None, files_committed=None),
    ],
    ids=["landed", "nothing-to-commit"],
)
def test_a_held_push_is_narrated_and_sets_the_latch(result: CommitResult) -> None:
    lines: list[str] = []
    observations = _Observations()
    latch = HeldPushLatch()
    report_push("RU", result, lines.append, observations, latch)
    assert latch.held is True
    assert lines == ["D: the push did not land: held"]
    assert observations.added == []


def test_a_held_push_of_a_commit_that_landed_wrong_sets_no_latch() -> None:
    lines: list[str] = []
    result = replace(_result("held"), files_committed=0)
    latch = HeldPushLatch()
    report_push("RU", result, lines.append, _Observations(), latch)
    assert latch.held is False
    assert lines == ["D: the push did not land: held"]


def test_a_tick_whose_push_is_held_is_committed_and_sets_the_latch(tmp_path: Path) -> None:
    worktree, main, ledger = _plant(tmp_path, "held")
    lines: list[str] = []
    latch = HeldPushLatch()
    outcome = asyncio.run(
        tick_entry(
            "RU",
            repo_root=worktree,
            main_repo=main,
            state_dir="state",
            branch="feat_x",
            narrate=lines.append,
            observations=_Observations(),
            latch=latch,
        )
    )
    assert outcome == Completed("committed")
    assert latch.held is True
    assert lines == [
        "D: ledger entry RU ticked: 1234567 chore: Flow progress RU for feat_x",
        "D: the push did not land: held",
    ]
    assert ledger.read_text(encoding="utf-8") == "- [x] R3. Fixes\n- [x] RU. UI-test plan\n"


def test_a_failed_push_of_the_round_complete_entry_is_one_observation() -> None:
    observations = _Observations()
    report_push("R5", _result("failed"), lambda _: None, observations, HeldPushLatch())
    assert observations.added == [
        (
            "silent-failure",
            "A run-summary commit could not be pushed",
            "pushed: failed",
            "the landed commit stays unpushed until the next push",
        )
    ]


def test_a_failed_push_of_the_review_docs_entry_is_one_observation() -> None:
    observations = _Observations()
    report_push("R5d", _result("failed"), lambda _: None, observations, HeldPushLatch())
    assert observations.added == [
        (
            "silent-failure",
            "A docs-phase commit could not be pushed",
            "pushed: failed",
            "the landed commit stays unpushed until the next push",
        )
    ]


def test_a_failed_push_of_the_review_digest_entry_is_one_observation() -> None:
    observations = _Observations()
    report_push("R5c", _result("failed"), lambda _: None, observations, HeldPushLatch())
    assert observations.added == [
        (
            "silent-failure",
            "A clarification-digest commit could not be pushed",
            "pushed: failed",
            "the landed commit stays unpushed until the next push",
        )
    ]
