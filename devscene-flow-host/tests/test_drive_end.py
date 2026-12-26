"""The rule this file exists to enforce: after a hand-off `end_drive` looks for a held push, then
runs the end-of-run step, then looks for a held push again, and stops at the first of them that
parks; `consumed` holds the drive's indices and the step's, each once; and any other outcome is
returned as it is, with no step run.

The three steps and the held push's question are replaced through `monkeypatch`, each logging
itself. Every expected value is a literal written from the task plan's rules, never taken from the
output of the code under test.

Deliberately not covered:
- The steps' own work: `tests/test_held_push.py` and `tests/test_end_of_run_step.py`.
- The run driver's stdout, statuses and log over the real steps:
  `tests/test_run_driver_held_push.py`.
"""

import asyncio
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

import pytest

from devscene_flow_host.host import drive_end
from devscene_flow_host.host.drive_end import end_drive
from devscene_flow_host.host.end_of_run_step import EndOfRunOutcome, EndOfRunRequest
from devscene_flow_host.host.engine_run import EngineOutcome

_CI: Final = ".github/workflows/ci.yml"
_WORKTREE: Final = Path("/run-copy")
_MAIN: Final = Path("/main")
_PASSED: Final = EndOfRunOutcome("passed", ())


@dataclass
class _Steps:
    """`held` is each held-push check's answer in order, `step` the end-of-run step's."""

    held: list[tuple[str, ...]]
    step: EndOfRunOutcome
    order: list[str] = field(default_factory=list)
    requests: list[EndOfRunRequest] = field(default_factory=list)

    def end(
        self,
        outcome: EngineOutcome,
        *,
        users_checkout: bool = False,
        own_changes: Callable[[], tuple[str, ...]] | None = None,
    ) -> EngineOutcome:
        return asyncio.run(
            end_drive(
                outcome,
                worktree=_WORKTREE,
                main_repo=_MAIN,
                state_dir="state",
                branch="feat_x",
                environ={"HOME": "/home"},
                drive_narrate=lambda line: self.order.append(f"drive: {line}"),
                checks_narrate=lambda line: self.order.append(f"checks: {line}"),
                users_checkout=users_checkout,
                own_changes=own_changes,
            )
        )


def _plant(
    monkeypatch: pytest.MonkeyPatch,
    held: list[tuple[str, ...]],
    step: EndOfRunOutcome = _PASSED,
) -> _Steps:
    steps = _Steps(held, step)

    async def held_push_paths(
        main_repo: Path, worktree: Path, narrate: Callable[[str], None]
    ) -> tuple[str, ...]:
        assert (main_repo, worktree) == (_MAIN, _WORKTREE)
        narrate("looked for a held push")
        return steps.held.pop(0)

    def park_held_push(
        *,
        repo_root: Path,
        state_dir: str,
        branch: str,
        paths: Sequence[str],
        narrate: Callable[[str], None],
    ) -> None:
        assert (repo_root, state_dir, branch) == (_WORKTREE, "state", "feat_x")
        narrate(f"asked for {', '.join(paths)}")

    async def run_end_of_run_step(request: EndOfRunRequest) -> EndOfRunOutcome:
        steps.requests.append(request)
        request.narrate("ran the step")
        return steps.step

    monkeypatch.setattr(drive_end, "held_push_paths", held_push_paths)
    monkeypatch.setattr(drive_end, "park_held_push", park_held_push)
    monkeypatch.setattr(drive_end, "run_end_of_run_step", run_end_of_run_step)
    return steps


def test_a_push_held_before_the_checks_parks_and_runs_no_step(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    steps = _plant(monkeypatch, [(_CI,)])

    outcome = steps.end(EngineOutcome("handed_off", consumed=(2, 1)))

    assert outcome == EngineOutcome("park", consumed=(2, 1))
    assert steps.order == ["drive: looked for a held push", f"drive: asked for {_CI}"]


def test_a_parked_step_is_followed_by_no_second_check(monkeypatch: pytest.MonkeyPatch) -> None:
    steps = _plant(monkeypatch, [()], EndOfRunOutcome("park", (1, 3)))

    outcome = steps.end(EngineOutcome("handed_off", consumed=(2, 1)))

    assert outcome == EngineOutcome("park", consumed=(2, 1, 3))
    assert steps.order == ["drive: looked for a held push", "checks: ran the step"]


def test_a_push_held_after_the_fixes_parks_with_the_steps_consumed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    steps = _plant(monkeypatch, [(), (_CI,)], EndOfRunOutcome("passed", (1, 3)))

    outcome = steps.end(EngineOutcome("handed_off", consumed=(2, 1)))

    assert outcome == EngineOutcome("park", consumed=(2, 1, 3))
    assert steps.order == [
        "drive: looked for a held push",
        "checks: ran the step",
        "drive: looked for a held push",
        f"drive: asked for {_CI}",
    ]


def test_a_clean_end_hands_off_with_each_index_once(monkeypatch: pytest.MonkeyPatch) -> None:
    steps = _plant(monkeypatch, [(), ()], EndOfRunOutcome("passed", (1, 3)))

    outcome = steps.end(EngineOutcome("handed_off", consumed=(2, 1)))

    assert outcome == EngineOutcome("handed_off", consumed=(2, 1, 3))
    assert steps.order == [
        "drive: looked for a held push",
        "checks: ran the step",
        "drive: looked for a held push",
    ]


def test_the_step_is_handed_the_drives_values(monkeypatch: pytest.MonkeyPatch) -> None:
    steps = _plant(monkeypatch, [(), ()])

    def own_changes() -> tuple[str, ...]:
        return ("state/a.md",)

    steps.end(EngineOutcome("handed_off"), users_checkout=True, own_changes=own_changes)

    (request,) = steps.requests
    assert (request.worktree, request.main_repo) == (_WORKTREE, _MAIN)
    assert (request.state_dir, request.branch) == ("state", "feat_x")
    assert request.environ == {"HOME": "/home"}
    assert request.users_checkout is True
    assert request.own_changes is own_changes


def test_a_call_that_leaves_the_optional_values_out_hands_on_their_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    steps = _plant(monkeypatch, [(), ()])

    outcome = asyncio.run(
        end_drive(
            EngineOutcome("handed_off"),
            worktree=_WORKTREE,
            main_repo=_MAIN,
            state_dir="state",
            branch="feat_x",
            environ={},
            drive_narrate=steps.order.append,
            checks_narrate=steps.order.append,
        )
    )

    assert outcome == EngineOutcome("handed_off")
    (request,) = steps.requests
    assert request.users_checkout is False
    assert request.own_changes is None


def test_an_outcome_that_is_no_hand_off_comes_back_with_no_step_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    steps = _plant(monkeypatch, [])
    parked = EngineOutcome("park", consumed=(1,), held=(2,))

    assert steps.end(parked) == parked

    assert steps.order == []
