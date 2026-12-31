"""The rule this file exists to enforce: step mode passes every pending `Call` the walk reaches by
recording its function's outcome in `FUNCTIONS`, `committed` for a commit function, without
running it, until the walk returns any other step; the passed calls' `passed` come back in order;
a `Refused` from the walk is returned as it is; and a function the table lacks raises
`LookupError` naming the function and the node.

The graph is planted in this file, a dispatch followed by two chained function nodes named from
`FUNCTIONS` and a terminal, plus one node per refusal and unknown-function case; its walk is a
GraphScene `FileStateStore` under `tmp_path`. Every expected value is a literal written from the
planted graph and `host/calls.py` → *"The rule:"*, never taken from the output of the code under
test.
"""

from pathlib import Path
from typing import Final

import pytest
from graphscene import (
    Call,
    Dispatch,
    End,
    FileStateStore,
    MilestonePassage,
    Refused,
    Walker,
    load_graph,
)

from devscene_flow_host.host.calls import pass_calls, step_mode_outcome


class _NoPredicates:
    def answer(self, predicate: str, node: str) -> bool | None:
        return None


def _edge(to: str, milestone: str | None = None) -> dict[str, str]:
    return {"to": to} if milestone is None else {"to": to, "milestone": milestone}


_GRAPH: Final = {
    "formatVersion": 7,
    "flow": "calls",
    "description": "A writer whose return passes through function nodes.",
    "vocabulary": {
        "outcomes": {
            "returned": {},
            "one": {},
            "unknown": {},
            "refusing": {},
            "committed": {},
            "error": {},
        },
        "bindings": {
            "<halt>": {"primitive": "stop", "reasons": ["error"]},
            "<finish>": {"primitive": "end"},
        },
        "predicates": {},
        "functions": {"commit_task_plan": {}, "flip_ledger": {}, "publish": {}},
    },
    "start": "write",
    "entries": ["write"],
    "counters": {},
    "paths": {},
    "reports": [],
    "nodes": {
        "write": {
            "kind": "dispatch",
            "agent": "writer",
            "heartbeat": "[write · iter {iteration}] → writer",
            "outcomes": {
                "returned": _edge("commit", "P1"),
                "one": _edge("last", "P1"),
                "unknown": _edge("publish"),
                "refusing": _edge("refusing"),
            },
        },
        "commit": {
            "kind": "function",
            "function": "commit_task_plan",
            "outcomes": {"committed": _edge("flip", "P2")},
        },
        "flip": {
            "kind": "function",
            "function": "flip_ledger",
            "args": {"entry": "P3"},
            "outcomes": {"committed": _edge("finish")},
        },
        "last": {
            "kind": "function",
            "function": "commit_task_plan",
            "outcomes": {"committed": _edge("again")},
        },
        "again": {
            "kind": "dispatch",
            "agent": "writer",
            "heartbeat": "[again · iter {iteration}] → writer",
            "outcomes": {"returned": _edge("finish")},
        },
        "publish": {
            "kind": "function",
            "function": "publish",
            "outcomes": {"committed": _edge("finish")},
        },
        "refusing": {
            "kind": "function",
            "function": "commit_task_plan",
            "outcomes": {"error": {"binding": "<halt>", "reason": "error"}},
        },
        "finish": {"kind": "terminal", "binding": "<finish>"},
    },
}


def _walker(tmp_path: Path) -> Walker:
    walker = Walker(load_graph(_GRAPH), FileStateStore(tmp_path / "walk.json"), _NoPredicates())
    assert isinstance(walker.start(), Dispatch)
    return walker


def test_a_step_that_is_not_a_call_is_returned_with_nothing_carried(tmp_path: Path) -> None:
    walker = _walker(tmp_path)
    started = walker.current()
    assert pass_calls(walker, started) == (started, ())


def test_one_call_is_passed_with_its_passages(tmp_path: Path) -> None:
    walker = _walker(tmp_path)
    step, carried = pass_calls(walker, walker.next("one"))
    assert isinstance(step, Dispatch), step
    assert (step.node, step.passed) == ("again", ())
    assert carried == (MilestonePassage("P1"),)


def test_two_chained_calls_are_passed_in_order(tmp_path: Path) -> None:
    walker = _walker(tmp_path)
    step, carried = pass_calls(walker, walker.next("returned"))
    assert isinstance(step, End), step
    assert (step.node, step.passed) == ("finish", ())
    assert carried == (MilestonePassage("P1"), MilestonePassage("P2"))


def test_a_refusal_from_the_walk_is_returned_as_it_is(tmp_path: Path) -> None:
    walker = _walker(tmp_path)
    call = walker.next("refusing")
    assert isinstance(call, Call), call
    assert pass_calls(walker, call) == (
        Refused("outcome 'committed' is not declared by node 'refusing'"),
        (),
    )
    assert walker.current() == call


def test_an_unknown_function_names_the_function_and_the_node(tmp_path: Path) -> None:
    walker = _walker(tmp_path)
    call = walker.next("unknown")
    assert isinstance(call, Call), call
    with pytest.raises(LookupError) as raised:
        pass_calls(walker, call)
    assert raised.value.args == (
        "the walk is at function 'publish' at node 'publish', which the flow host's function "
        "table does not hold",
    )
    with pytest.raises(LookupError):
        step_mode_outcome(call)
    assert walker.current() == call
