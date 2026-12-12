"""The rule this file exists to enforce: the deadline is `HARNESS_JOB_DEADLINE_EPOCH` only when it
is a non-empty run of ASCII decimal digits; `TimeBudget.fits` is `clock() + seconds <= deadline`,
always true with no deadline, and its detail names the seconds needed rounded up and the seconds
left rounded down; a set needs `ceil(dispatches / max_concurrent) * 960` plus 60 when it holds a
call whose function is not exempt; and `EverySet` answers that figure for every set, passing its
exempt set through. `EverySet` satisfies `BoundaryRule`
structurally, which `mypy` `strict` checks on the typed assignment below.

Every expected value is a literal written from the task plan's rules, never taken from the output
of the code under test.
"""

import pytest
from graphscene import Call, Dispatch

from devscene_flow_host.host.time_budget import (
    BoundaryRule,
    EverySet,
    TimeBudget,
    read_deadline,
    set_seconds,
)


def _dispatch(node: str) -> Dispatch:
    return Dispatch(
        node=node,
        agent="task-plan-writer",
        prompt_variant=None,
        counters={},
        round_number=None,
        converging=None,
        closed_round=(),
        passed=(),
    )


def _call(node: str, function: str = "commit") -> Call:
    return Call(node=node, function=function, args={}, counters={}, closed_round=(), passed=())


def _clock() -> float:
    return 1000.0


@pytest.mark.parametrize("value", ["", "12a", " 12", "-5"])
def test_a_value_that_is_not_a_run_of_digits_is_no_deadline(value: str) -> None:
    assert read_deadline({"HARNESS_JOB_DEADLINE_EPOCH": value}) is None


def test_an_unset_variable_is_no_deadline() -> None:
    assert read_deadline({}) is None


def test_a_run_of_digits_is_the_deadline() -> None:
    assert read_deadline({"HARNESS_JOB_DEADLINE_EPOCH": "1790000000"}) == 1790000000


def test_seconds_fit_up_to_the_deadline_and_not_past_it() -> None:
    budget = TimeBudget(2000, clock=_clock)
    assert budget.fits(1000.0) is True
    assert budget.fits(1000.5) is False


def test_everything_fits_with_no_deadline() -> None:
    assert TimeBudget(None).fits(10**9) is True


def test_the_detail_rounds_needed_up_and_left_down() -> None:
    budget = TimeBudget(2000, clock=_clock)
    assert budget.detail(1000.5) == "1001s needed, 1000s left before HARNESS_JOB_DEADLINE_EPOCH"


def test_the_detail_is_never_asked_with_no_deadline() -> None:
    with pytest.raises(ValueError):
        TimeBudget(None).detail(1.0)


def test_one_dispatch_is_one_batch() -> None:
    assert set_seconds([_dispatch("a")], 5) == 960.0


def test_six_dispatches_at_five_concurrent_are_two_batches() -> None:
    assert set_seconds([_dispatch(f"d{i}") for i in range(6)], 5) == 1920.0


def test_a_call_alone_is_the_call_allowance() -> None:
    assert set_seconds([_call("c")], 5) == 60.0


def test_a_dispatch_and_a_call_add_up() -> None:
    assert set_seconds([_dispatch("a"), _call("c")], 5) == 1020.0


def test_an_empty_set_needs_nothing() -> None:
    assert set_seconds([], 5) == 0.0


def test_every_set_answers_the_set_figure() -> None:
    rule: BoundaryRule = EverySet(5)
    pending = [_dispatch(f"d{i}") for i in range(6)] + [_call("c")]
    assert rule.seconds(pending) == set_seconds(pending, 5)
    assert rule.seconds(pending) == 1980.0


def test_a_set_of_one_exempt_call_needs_nothing() -> None:
    assert set_seconds([_call("c", "f")], 5, frozenset({"f"})) == 0.0


def test_an_exempt_and_a_non_exempt_call_need_the_call_allowance() -> None:
    assert set_seconds([_call("c", "f"), _call("d", "g")], 5, frozenset({"f"})) == 60.0


def test_an_exempt_call_beside_two_dispatches_needs_one_batch() -> None:
    pending: list[Dispatch | Call] = [_call("c", "f"), _dispatch("a"), _dispatch("b")]
    assert set_seconds(pending, 5, frozenset({"f"})) == 960.0


def test_the_default_exempt_set_leaves_every_figure_unchanged() -> None:
    assert set_seconds([_call("c")], 5) == 60.0
    assert set_seconds([_dispatch("a"), _call("c")], 5) == 1020.0
    assert set_seconds([_dispatch(f"d{i}") for i in range(6)], 5) == 1920.0


def test_every_set_passes_its_exempt_set_through_and_zero_seconds_fit_at_the_deadline() -> None:
    rule: BoundaryRule = EverySet(5, exempt=frozenset({"f"}))
    assert rule.seconds([_call("c", "f")]) == 0.0
    assert TimeBudget(deadline=100, clock=lambda: 100.0).fits(0.0) is True
