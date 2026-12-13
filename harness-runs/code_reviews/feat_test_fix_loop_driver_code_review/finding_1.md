### 1. A test fix plan index with no readiness heading faults the drive instead of parking

**File:** `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py` (`open_fix_units`) — "return frozenset(park_unit(row, entry) for entry in read_readiness(index) if entry.open)"

Two readers disagree about the same index. `records/test_fix_plans.py` → `has_open_entry` matches `1. [ ]` anywhere in the file, so `resolve_gate_round` answers the `fix` arm. `records/readiness.py` → `read_readiness` raises a `RecordError` when the `## Phase 2 Readiness — Ordered Fix List` heading is absent. The loop's own `pick_entry` turns that error into a park (`Failed("agent", …)`, then `<ask>`), but `open_fix_units` lets it propagate, and it is called outside the walk in two places:

- `host/run_gates_run.py` → `run_gates_row`, "open_units = await asyncio.to_thread(open_fix_units", before the walk starts. Every drive that begins on such an index raises, so `pick` is never reached and no question is written.
- `host/engine_run.py` → `_held`, "units = open_fix_units(worktree, state_dir, branch, gate_round)". On the drive that commits the index, `pick` writes its park, and `_held` then raises.

**Confirmed by running it:** a probe planted a tracked round-1 index holding `1. [ ] **Finding 1** — a _(layer: general)_` and no readiness heading, then called `run_engine` twice. Both drives raised `RecordError: …feat_x_task_round_1.md: no '## Phase 2 Readiness — Ordered Fix List' section` from `open_fix_units`, and the clarifications folder stayed empty. The second bullet above was confirmed by reading only.

The run ends as a driver fault, with nothing for the user to answer. The story index's `## Context` says the opposite under **Top risks:** an index its two readers disagree about becomes a park. This is a Should Fix and not a Must Fix because no `test-fix-plan-writer` return that produces such an index, and passes the architecture gate, was shown.

**Fix:** let `open_fix_units` say "cannot be read" with `None`. `UnitAnswers.kept(units=None)` already means every kept pair, so an answered park of a finding is then held rather than reported as consumed, and both callers stay as they are.

```python
def open_fix_units(
    repo_root: Path, state_dir: str, branch: str, gate_round: GateRound
) -> frozenset[str] | None:
    if gate_round.arm != FIX_ARM:
        return frozenset()
    row = gate_fix_row(gate_round.number)
    index = repo_root / loop_path(row.index, state_dir=state_dir, branch=branch)
    try:
        entries = read_readiness(index)
    except RecordError:
        return None
    return frozenset(park_unit(row, entry) for entry in entries if entry.open)
```

- [ ] In the module docstring of `host/fix_loop.py`, replace the end of the `open_fix_units` rule, "a kept pair naming no such unit is read by no agent. A `RecordError` propagates.", with: "a kept pair naming no such unit is read by no agent. It is `None` when the index's readiness list cannot be read, so `UnitAnswers.kept` holds every kept pair and `pick_entry` raises the park."
- [ ] In `devscene-flow-host/tests/test_fix_loop.py`, add a case: an index committed with `1. [ ] **Finding 1** — a _(layer: cli)_` and no readiness heading makes `open_fix_units(root, "state", "feat_x", GateRound(1, "fix"))` return `None`.
- [ ] In `devscene-flow-host/tests/test_engine_run.py`, beside `test_a_gates_park_at_a_finding_holds_only_an_open_findings_answer`, add a case that plants the same index with a `general` layer tag through `_plant_gates` and runs the engine. Assert that `outcome.kind` is `park`, `outcome.held` is `()`, no agent was called, and `question_1.md` carries `Raised by: task_run_gates pick (script-driven planning)` and the `no '## Phase 2 Readiness — Ordered Fix List' section` message.
