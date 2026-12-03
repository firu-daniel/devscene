"""The rule this file exists to enforce: only `start` replaces a saved walk, with every counter at
0 except those a `RoundResume` seeds, and every round number at 0 except a resumed round's, which
takes the `RoundResume`'s number;
`start` refuses, with exact text, an entry it cannot take and a resume it cannot place; `start`
and `next` step under the store's lock and write only a step that is not `Refused`; `next`
refuses, with exact text, a step the saved walk cannot take; a pending `Call` passes its closed
round on to wherever its outcome routes, and an interrupt resuming at the call carries its
passages back to the re-run call; `current` takes no lock, writes nothing and re-returns
the saved pending action (`graphscene.engine.walker`).

Every case drives a `Walker` over a `MemoryStore` and a graph planted through
`graphscene/tests/engine/walk_support.py` → `planted`, answered by an `AnswerTable`, and every
expected value is hand-written from reading the planted graph.

Deliberately not covered:

- The file-backed store and concurrent callers: the adapters' and the facade's suites.
"""

import contextlib
from collections.abc import Iterator
from types import MappingProxyType

from graphscene.engine.walker import Walker
from graphscene.model.flow_graph import FlowGraph
from graphscene.model.walk_actions import (
    Call,
    Dispatch,
    DispatchSet,
    End,
    GateRecord,
    Interrupt,
    Passage,
    Refused,
    RoundPassage,
    Stop,
    Wait,
)
from graphscene.model.walk_state import RoundResume, WalkState

from .walk_support import AnswerTable, planted

_NO_ANSWERS = AnswerTable({})


class MemoryStore:
    """A `StateStore` holding one `WalkState | None`, logging each `enter`, `read`, `write` and
    `exit`, and counting writes."""

    def __init__(self) -> None:
        self.state: WalkState | None = None
        self.writes = 0
        self.events: list[str] = []

    def read(self) -> WalkState | None:
        self.events.append("read")
        return self.state

    def write(self, state: WalkState) -> None:
        self.events.append("write")
        self.writes += 1
        self.state = state

    @contextlib.contextmanager
    def lock(self) -> Iterator[None]:
        self.events.append("enter")
        try:
            yield
        finally:
            self.events.append("exit")


def _gate(skip: bool = False) -> dict[str, object]:
    gate: dict[str, object] = {
        "kind": "dispatch",
        "agent": "worker",
        "heartbeat": "beat",
        "outcomes": {
            "approved": {"to": "review_round"},
            "rejected": {"to": "review_round"},
            "crashed": {"binding": "<halt>", "reason": "crash"},
        },
    }
    if skip:
        gate["skip"] = [{"when": "stage_disabled", "to": "review_round"}]
    return gate


def _graph(
    skip: bool = False, on_cap: dict[str, object] | None = None, **overrides: object
) -> FlowGraph:
    """A writer `draft` (done → the round; crashed → `<pause>` resuming at `draft`) and a round of
    `g1` then `g2`; a fail sends `draft` the `rework` prompt, or takes `on_cap` once `attempt`
    reaches its cap, and a pass reaches `published`."""
    rejected: dict[str, object] = {"to": "draft", "increment": "attempt", "prompt": "rework"}
    if on_cap is not None:
        rejected["onCap"] = on_cap
    return planted(
        {
            "draft": {
                "kind": "dispatch",
                "agent": "article-writer",
                "heartbeat": "beat",
                "outcomes": {
                    "done": {"to": "review_round"},
                    "crashed": {"binding": "<pause>", "resume": "draft"},
                },
            },
            "g1": _gate(skip),
            "g2": _gate(),
            "review_round": {
                "kind": "round",
                "parallel": True,
                "gates": ["g1", "g2"],
                "writer": "draft",
                "counter": "attempt",
                "convergingFrom": 1,
                "outcomes": {
                    "approved": {"to": "published", "reset": "attempt"},
                    "rejected": rejected,
                },
            },
            "published": {"kind": "terminal", "binding": "<finish>"},
        },
        **overrides,
    )


def _walker(store: MemoryStore, graph: FlowGraph | None = None) -> Walker:
    return Walker(graph if graph is not None else _graph(), store, _NO_ANSWERS)


def _writer(
    prompt_variant: str | None,
    attempt: int,
    number: int,
    closed_round: tuple[GateRecord, ...] = (),
    passed: tuple[Passage, ...] = (),
) -> Dispatch:
    return Dispatch(
        node="draft",
        agent="article-writer",
        prompt_variant=prompt_variant,
        counters=MappingProxyType({"attempt": attempt}),
        round_number=number,
        converging=None,
        closed_round=closed_round,
        passed=passed,
    )


def _gate_dispatch(node: str, number: int = 0) -> Dispatch:
    return Dispatch(
        node=node,
        agent="worker",
        prompt_variant=None,
        counters=MappingProxyType({"attempt": 0}),
        round_number=number,
        converging=False,
        closed_round=(),
        passed=(),
    )


_SET = DispatchSet("review_round", 0, (_gate_dispatch("g1"), _gate_dispatch("g2")), ())


def _rejected_once(store: MemoryStore) -> Walker:
    """Walk to the writer's second dispatch: `g1` rejected and `g2` approved in round 0."""
    walker = _walker(store)
    walker.start()
    walker.next("done")
    walker.next("rejected", node="g1")
    walker.next("approved", node="g2")
    return walker


# start


def test_start_dispatches_the_graph_start_and_saves_it() -> None:
    store = MemoryStore()
    assert _walker(store).start() == _writer(None, 0, 0)
    assert store.writes == 1
    assert store.state is not None
    assert (store.state.node, store.state.awaiting) == ("draft", "dispatch")


def test_start_at_a_round_entry_opens_its_set() -> None:
    store = MemoryStore()
    assert _walker(store).start("review_round") == _SET
    assert store.state is not None
    assert (store.state.node, store.state.awaiting, store.state.pending) == (
        "review_round",
        "set",
        _SET,
    )


def test_start_replaces_a_saved_walk_mid_loop_with_every_counter_back_to_zero() -> None:
    store = MemoryStore()
    walker = _rejected_once(store)
    assert store.state is not None
    assert dict(store.state.counters) == {"attempt": 1}
    assert dict(store.state.round_numbers) == {"review_round": 1}
    assert walker.start() == _writer(None, 0, 0)
    assert dict(store.state.counters) == {"attempt": 0}
    assert dict(store.state.round_numbers) == {"review_round": 0}
    assert dict(store.state.prompts) == {}


def test_start_at_a_node_that_is_not_an_entry_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    assert _walker(store).start("published") == Refused(
        "'published' is not an entry of flow 'article_review'"
    )
    assert store.writes == 0


def test_start_at_a_gate_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    graph = _graph(entries=["draft", "review_round", "g1"])
    assert _walker(store, graph).start("g1") == Refused(
        "'g1' is a gate of round 'review_round': enter at the round"
    )
    assert store.writes == 0


def test_a_refused_arrival_at_start_writes_nothing() -> None:
    store = MemoryStore()
    walker = Walker(_graph(skip=True), store, AnswerTable({("stage_disabled", "g1"): None}))
    assert walker.start("review_round") == Refused(
        "the host cannot answer predicate 'stage_disabled' for node 'g1'"
    )
    assert store.writes == 0


# start with a resume


def test_a_partial_resume_dispatches_only_the_unrecorded_gate_at_the_resumed_number() -> None:
    store = MemoryStore()
    walker = _walker(store)
    resume = RoundResume("review_round", 2, (GateRecord("g1", "approved", "f/review_2.md"),))
    pending = DispatchSet("review_round", 2, (_gate_dispatch("g2", 2),), ())
    assert walker.start("review_round", resume=resume) == pending
    assert store.writes == 1
    assert walker.current() == pending
    assert walker.next("approved", node="g2") == End(
        "<finish>", "published", reports=(), passed=(RoundPassage("review_round", 2, "pass"),)
    )


def test_a_resume_with_every_gate_recorded_and_one_rejected_closes_fail_at_once() -> None:
    store = MemoryStore()
    records = (
        GateRecord("g1", "rejected", "f/review_2.md"),
        GateRecord("g2", "approved", "f/review_2b.md"),
    )
    resume = RoundResume("review_round", 2, records)
    assert _walker(store).start("review_round", resume=resume) == _writer(
        "rework",
        1,
        3,
        closed_round=records,
        passed=(RoundPassage("review_round", 2, "fail"),),
    )
    assert store.writes == 1


def test_a_resume_at_the_writer_entry_dispatches_the_writer_at_the_resumed_number() -> None:
    store = MemoryStore()
    assert _walker(store).start(resume=RoundResume("review_round", 4)) == _writer(None, 0, 4)
    assert store.state is not None
    assert dict(store.state.round_numbers) == {"review_round": 4}


def test_a_resume_replacing_a_saved_walk_mid_loop_keeps_every_counter_at_zero() -> None:
    store = MemoryStore()
    walker = _rejected_once(store)
    assert walker.start("review_round", resume=RoundResume("review_round", 5)) == DispatchSet(
        "review_round", 5, (_gate_dispatch("g1", 5), _gate_dispatch("g2", 5)), ()
    )
    assert store.state is not None
    assert dict(store.state.counters) == {"attempt": 0}
    assert dict(store.state.round_numbers) == {"review_round": 5}


_CAPPED = _graph(
    on_cap={"binding": "<halt>", "reason": "limit"},
    counters={"attempt": {"cap": 3}, "spare": {"cap": 2}},
)


def _seeded_gate(node: str) -> Dispatch:
    return Dispatch(
        node=node,
        agent="worker",
        prompt_variant=None,
        counters=MappingProxyType({"attempt": 2, "spare": 0}),
        round_number=2,
        converging=True,
        closed_round=(),
        passed=(),
    )


def test_a_resume_seeds_its_counters_and_every_other_counter_at_zero() -> None:
    store = MemoryStore()
    walker = _walker(store, _CAPPED)
    resume = RoundResume("review_round", 2, counters={"attempt": 2})
    assert walker.start("review_round", resume=resume) == DispatchSet(
        "review_round", 2, (_seeded_gate("g1"), _seeded_gate("g2")), ()
    )
    assert store.state is not None
    assert dict(store.state.counters) == {"attempt": 2, "spare": 0}


def test_one_failed_round_after_a_seeded_counter_reaches_on_cap() -> None:
    store = MemoryStore()
    walker = _walker(store, _CAPPED)
    walker.start("review_round", resume=RoundResume("review_round", 2, counters={"attempt": 2}))
    walker.next("rejected", node="g1")
    closed = (GateRecord("g1", "rejected", None), GateRecord("g2", "approved", None))
    assert walker.next("approved", node="g2") == Stop(
        binding="<halt>",
        node="review_round",
        agent=None,
        reason="limit",
        summary=None,
        evidence=None,
        round_counts=(),
        held=(),
        closed_round=closed,
        passed=(RoundPassage("review_round", 2, "fail"),),
    )


def test_a_resume_seeding_an_undeclared_counter_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    resume = RoundResume("review_round", 1, counters={"rounds": 1})
    step = _refused_start(_walker(store), store, "review_round", resume)
    assert step == Refused("'rounds' is not a counter of flow 'article_review'")


def test_a_resume_seeding_a_counter_below_zero_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    resume = RoundResume("review_round", 1, counters={"attempt": -1})
    step = _refused_start(_walker(store), store, "review_round", resume)
    assert step == Refused("counter 'attempt' cannot start below 0")


def _refused_start(
    walker: Walker, store: MemoryStore, entry: str | None, resume: RoundResume
) -> object:
    """Start once without a resume, then return the resumed `start`'s step, asserting it wrote
    nothing."""
    walker.start()
    writes = store.writes
    step = walker.start(entry, resume=resume)
    assert store.writes == writes
    return step


def test_a_resume_naming_a_node_that_is_not_a_round_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    step = _refused_start(_walker(store), store, "review_round", RoundResume("draft", 0))
    assert step == Refused("'draft' is not a round of flow 'article_review'")


def test_a_resume_below_round_zero_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    step = _refused_start(_walker(store), store, "review_round", RoundResume("review_round", -1))
    assert step == Refused("round number -1 of round 'review_round' is below 0")


def test_records_given_while_the_walk_enters_elsewhere_are_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    resume = RoundResume("review_round", 1, (GateRecord("g1", "approved", None),))
    step = _refused_start(_walker(store), store, "draft", resume)
    assert step == Refused(
        "records of round 'review_round' are given, but the walk enters at 'draft'"
    )


def test_a_record_for_a_gate_outside_the_round_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    resume = RoundResume("review_round", 1, (GateRecord("draft", "done", None),))
    step = _refused_start(_walker(store), store, "review_round", resume)
    assert step == Refused("'draft' is not a gate of round 'review_round'")


def test_a_second_record_for_one_gate_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    records = (GateRecord("g1", "approved", None), GateRecord("g1", "rejected", None))
    resume = RoundResume("review_round", 1, records)
    step = _refused_start(_walker(store), store, "review_round", resume)
    assert step == Refused("a second record for 'g1' in round 'review_round'")


def test_a_record_for_a_skipped_gate_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    walker = Walker(_graph(skip=True), store, AnswerTable({("stage_disabled", "g1"): True}))
    resume = RoundResume("review_round", 2, (GateRecord("g1", "approved", None),))
    step = _refused_start(walker, store, "review_round", resume)
    assert step == Refused("'g1' is skipped in round 2: a skipped gate carries no record")


# next


def test_next_before_any_walk_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    assert _walker(store).next("done") == Refused("no walk has started")
    assert store.writes == 0


def test_next_on_another_flows_walk_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    _walker(store, _graph(flow="other_flow")).start()
    assert _walker(store).next("done") == Refused(
        "the saved walk is of flow 'other_flow', not 'article_review'"
    )
    assert store.writes == 1


def test_next_with_a_set_pending_and_no_gate_named_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start("review_round")
    assert walker.next("approved") == Refused(
        "a round's set is pending at 'review_round': name the gate with node"
    )
    assert store.writes == 1


def test_a_gate_refusal_from_the_round_writes_nothing() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start("review_round")
    assert walker.next("done", node="draft") == Refused("'draft' is not pending in round 0")
    assert store.writes == 1


def test_next_naming_a_node_other_than_the_pending_one_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start()
    assert walker.next("done", node="g1") == Refused("'g1' is not the pending node 'draft'")
    assert store.writes == 1


def test_next_with_a_detail_outside_an_open_round_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start()
    assert walker.next("done", detail="notes.md") == Refused(
        "detail is recorded only for a gate of an open round"
    )
    assert store.writes == 1


def test_an_outcome_the_pending_node_does_not_declare_is_refused_with_the_exact_text() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start()
    assert walker.next("approved") == Refused("outcome 'approved' is not declared by node 'draft'")
    assert store.writes == 1


def test_next_follows_the_declared_edge_and_saves_the_step() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start()
    assert walker.next("done", node="draft") == _SET
    assert store.writes == 2


def test_a_recorded_gate_waits_and_current_returns_only_the_unrecorded_gates_set() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start("review_round")
    assert walker.next("rejected", node="g1", detail="g1.md") == Wait(
        "review_round", recorded=GateRecord("g1", "rejected", "g1.md"), pending=("g2",)
    )
    assert walker.current() == DispatchSet("review_round", 0, (_gate_dispatch("g2"),), ())


def test_a_failed_round_sends_the_writer_its_rework_prompt() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start()
    walker.next("done")
    walker.next("rejected", node="g1")
    closed = (GateRecord("g1", "rejected", None), GateRecord("g2", "approved", None))
    assert walker.next("approved", node="g2") == _writer(
        "rework",
        1,
        1,
        closed_round=closed,
        passed=(RoundPassage("review_round", 0, "fail"),),
    )


def test_an_interrupt_resumes_only_on_its_resume_outcome_with_the_stored_prompt() -> None:
    store = MemoryStore()
    walker = _rejected_once(store)
    closed = (GateRecord("g1", "rejected", None), GateRecord("g2", "approved", None))
    assert walker.next("crashed") == Interrupt(
        "<pause>", "draft", "article-writer", "draft", "resumed", (), closed
    )
    writes = store.writes
    assert walker.next("done") == Refused(
        "the walk is interrupted at 'draft': resume with outcome 'resumed'"
    )
    assert store.writes == writes
    assert walker.next("resumed") == _writer("rework", 1, 1, closed_round=closed)
    assert store.writes == writes + 1


def test_a_stop_is_final_and_current_still_returns_it() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start("review_round")
    walker.next("crashed", node="g1", detail="g1.md")
    stop = Stop(
        binding="<halt>",
        node="g1",
        agent="worker",
        reason="crash",
        summary=None,
        evidence=None,
        round_counts=(),
        held=(GateRecord("g1", "crashed", "g1.md"),),
        closed_round=(),
        passed=(),
    )
    assert walker.next("approved", node="g2") == stop
    writes = store.writes
    assert walker.next("done") == Refused("the walk has finished")
    assert store.writes == writes
    assert walker.current() == stop


def test_an_end_is_final_and_current_still_returns_it() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start("review_round")
    walker.next("approved", node="g1")
    end = End(
        "<finish>", "published", reports=(), passed=(RoundPassage("review_round", 0, "pass"),)
    )
    assert walker.next("approved", node="g2") == end
    writes = store.writes
    assert walker.next("approved", node="g1") == Refused("the walk has finished")
    assert store.writes == writes
    assert walker.current() == end


# a call


_HALT_ON_CRASH: dict[str, object] = {"binding": "<halt>", "reason": "crash"}


def _function(to: str, crashed: dict[str, object] = _HALT_ON_CRASH) -> dict[str, object]:
    return {
        "kind": "function",
        "function": "notify",
        "outcomes": {"done": {"to": to}, "crashed": crashed},
    }


def _call_graph(notify_crashed: dict[str, object] = _HALT_ON_CRASH) -> FlowGraph:
    """`_graph` with the round's `rejected` edge routed to the function node `notify` (`crashed`
    → `notify_crashed`), which routes to the function node `archive`, which routes back to
    `draft`."""
    return planted(
        {
            "draft": {
                "kind": "dispatch",
                "agent": "article-writer",
                "heartbeat": "beat",
                "outcomes": {"done": {"to": "review_round"}},
            },
            "g1": _gate(),
            "g2": _gate(),
            "review_round": {
                "kind": "round",
                "parallel": True,
                "gates": ["g1", "g2"],
                "writer": "draft",
                "counter": "attempt",
                "convergingFrom": 1,
                "outcomes": {
                    "approved": {"to": "published", "reset": "attempt"},
                    "rejected": {"to": "notify", "increment": "attempt"},
                },
            },
            "notify": _function("archive", notify_crashed),
            "archive": _function("draft"),
            "published": {"kind": "terminal", "binding": "<finish>"},
        }
    )


_CLOSED = (GateRecord("g1", "rejected", "g1.md"), GateRecord("g2", "approved", None))


def _call(node: str, passed: tuple[Passage, ...] = ()) -> Call:
    return Call(
        node=node,
        function="notify",
        args=MappingProxyType({}),
        counters=MappingProxyType({"attempt": 1}),
        closed_round=_CLOSED,
        passed=passed,
    )


def _failed_into_a_call(store: MemoryStore, graph: FlowGraph | None = None) -> Walker:
    """Walk `graph`, `_call_graph()` by default, to the pending call at `notify`: `g1` rejected,
    `g2` approved."""
    walker = _walker(store, graph if graph is not None else _call_graph())
    walker.start()
    walker.next("done")
    walker.next("rejected", node="g1", detail="g1.md")
    return walker


def test_a_failed_round_routes_to_a_call_that_current_re_returns() -> None:
    store = MemoryStore()
    walker = _failed_into_a_call(store)
    call = _call("notify", (RoundPassage("review_round", 0, "fail"),))
    assert walker.next("approved", node="g2") == call
    assert store.state is not None
    assert (store.state.node, store.state.awaiting) == ("notify", "call")
    writes = store.writes
    assert walker.current() == call
    assert store.writes == writes


def test_a_rounds_closed_records_reach_the_next_dispatch_through_two_calls() -> None:
    store = MemoryStore()
    walker = _failed_into_a_call(store)
    walker.next("approved", node="g2")
    assert walker.next("done") == _call("archive")
    assert walker.next("done", node="archive") == _writer(None, 1, 1, closed_round=_CLOSED)


def test_a_binding_at_a_call_carries_its_closed_round() -> None:
    store = MemoryStore()
    walker = _failed_into_a_call(store)
    walker.next("approved", node="g2")
    assert walker.next("crashed") == Stop(
        binding="<halt>",
        node="notify",
        agent=None,
        reason="crash",
        summary=None,
        evidence=None,
        round_counts=(),
        held=(),
        closed_round=_CLOSED,
        passed=(),
    )


_FAILED_ROUND: tuple[Passage, ...] = (RoundPassage("review_round", 0, "fail"),)


def _interrupted_at_notify(store: MemoryStore) -> Walker:
    """Walk `_call_graph` with `notify`'s `crashed` → `<pause>` resuming at `notify` to the
    interrupt its crashed call takes."""
    graph = _call_graph({"binding": "<pause>", "resume": "notify"})
    walker = _failed_into_a_call(store, graph)
    walker.next("approved", node="g2")
    walker.next("crashed")
    return walker


def test_an_interrupt_at_a_call_carries_the_calls_passages_and_closed_round() -> None:
    store = MemoryStore()
    walker = _interrupted_at_notify(store)
    assert walker.current() == Interrupt(
        "<pause>", "notify", None, "notify", "resumed", _FAILED_ROUND, _CLOSED
    )


def test_resuming_an_interrupt_at_its_own_call_re_arrives_with_the_failed_calls_passages() -> None:
    store = MemoryStore()
    walker = _interrupted_at_notify(store)
    assert walker.next("resumed") == _call("notify", _FAILED_ROUND)
    assert walker.next("crashed") == Interrupt(
        "<pause>", "notify", None, "notify", "resumed", _FAILED_ROUND, _CLOSED
    )
    assert walker.next("resumed") == _call("notify", _FAILED_ROUND)
    assert walker.next("done") == _call("archive")


def test_an_interrupt_at_a_call_refuses_any_outcome_but_its_resume_outcome() -> None:
    store = MemoryStore()
    walker = _interrupted_at_notify(store)
    writes = store.writes
    assert walker.next("done") == Refused(
        "the walk is interrupted at 'notify': resume with outcome 'resumed'"
    )
    assert store.writes == writes


def test_a_call_refuses_an_undeclared_outcome_another_node_and_a_detail() -> None:
    store = MemoryStore()
    walker = _failed_into_a_call(store)
    walker.next("approved", node="g2")
    writes = store.writes
    assert walker.next("approved") == Refused("outcome 'approved' is not declared by node 'notify'")
    assert walker.next("done", node="archive") == Refused(
        "'archive' is not the pending node 'notify'"
    )
    assert walker.next("done", detail="notes.md") == Refused(
        "detail is recorded only for a gate of an open round"
    )
    assert store.writes == writes


# current


def test_current_before_any_walk_is_refused() -> None:
    assert _walker(MemoryStore()).current() == Refused("no walk has started")


def test_current_on_another_flows_walk_is_refused() -> None:
    store = MemoryStore()
    _walker(store, _graph(flow="other_flow")).start()
    assert _walker(store).current() == Refused(
        "the saved walk is of flow 'other_flow', not 'article_review'"
    )
    assert store.writes == 1


# the lock


def test_start_and_next_hold_the_lock_and_current_takes_none() -> None:
    store = MemoryStore()
    walker = _walker(store)
    walker.start()
    assert store.events == ["enter", "write", "exit"]
    store.events.clear()
    walker.next("done")
    assert store.events == ["enter", "read", "write", "exit"]
    store.events.clear()
    walker.next("approved")
    assert store.events == ["enter", "read", "exit"]
    store.events.clear()
    walker.current()
    assert store.events == ["read"]
