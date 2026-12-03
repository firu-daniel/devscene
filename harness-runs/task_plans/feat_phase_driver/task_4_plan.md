### Task 4 — Let a `RoundResume` carry loop counters into `Walker.start`

**Goal:** A host that rebuilds a lost walk can restore its loop counters, so a resume never resets a cap. This is a generic GraphScene feature that names no DevScene phase: `RoundResume` gains an optional `counters` mapping, and `Walker.start` seeds those counters before it enters the round. Today every `start` sets every counter to 0.

**The contract this task produces, for Task 8 to consume.**
- **The model:** `RoundResume(round: str, number: int, records: tuple[GateRecord, ...] = (), counters: Mapping[str, int] = <empty>)`. `counters` is stored as a `types.MappingProxyType` over a fresh `dict`, which keeps key order and never aliases the caller's mapping: the model-immutability rule of the graphscene conventions document. A default instance carries an empty mapping.
- **What `Walker.start(entry, resume=…)` does with it:**
  - it sets each named counter to its given value, and every other counter to 0, before arriving or entering the round;
  - it refuses a counter the flow does not declare with the exact text `'<name>' is not a counter of flow '<flow>'`;
  - it refuses a negative value with `counter '<name>' cannot start below 0`;
  - both refusals leave the store unwritten, as every `Refused` does.
- **What it accepts:** any value at or above the counter's cap. The next increment then takes `onCap`, exactly as an unbroken walk would.
- **`start_run`** passes `resume` through unchanged, so a run-mode start gets the same seeding with no new parameter.

**What this task does not do.** The round-resume JSON document, `{"round", "number", "records"}`, is not changed: a resume read from that document carries no counters. That stays a stated limit, so `graphscene/src/graphscene/adapters/walk_json.py` is not edited. Which counter a DevScene round's resume seeds, and from which files, is the host's. That is Task 8's `devscene-flow-host/src/devscene_flow_host/host/resume.py`.

### Targets

- `graphscene/src/graphscene/model/walk_state.py` — `RoundResume.counters`, and the module docstring.
- `graphscene/src/graphscene/engine/walker.py` — the seeding and the two refusals in `start` (through `_unplaceable`), and the *"The rule:"* text.
- `graphscene/tests/engine/test_walker.py` — the start cases.
- `graphscene/tests/model/test_walk_state.py` — the immutability case.
- `graphscene/README.md` → `## What it is`: the `walker.py` row (*"every counter at 0"*) and the `walk_state.py` row.

**Work:**

- [ ] `walk_state.py`: add `counters` to `RoundResume`, default an empty read-only mapping. In `__post_init__`, freeze it as `MappingProxyType(dict(counters))`, as the builder freezes its mappings. Update the module docstring's `RoundResume` sentence to say it may carry counters.
- [ ] `walker.py` → `start` / `_unplaceable`: when `resume` is given, refuse with the exact texts above, checking counters in key order after the existing round, number and record checks. Then set `draft.counters[name] = value` for each pair, after `WalkDraft.fresh(graph)` and before `enter_round` or `arrive`. Restate the rule in the module docstring's *"The rule:"*, and add to *"Deliberately not covered"* that the round-resume document carries no counters.
- [ ] `test_walker.py`, on a planted graph through `walk_support.planted`. Expected values are literals written from the graph, never read from the walker:
  - a start resuming a review loop at round 2 with `counters={"iteration": 2}` saves `iteration` 2 and every other counter 0;
  - one further `FAIL` round reaches `onCap` at a cap of 3;
  - the two refusals give their exact text, and the store stays unwritten.
- [ ] `test_walk_state.py`: a `RoundResume` built from a mutable `dict` is unchanged after the caller mutates that `dict`, and its `counters` cannot be assigned.
- [ ] `graphscene/README.md` → `## What it is`: change the `walker.py` row's *"every counter at 0"* to say the counters the resume carries are seeded and every other counter is 0. Name `counters` in the `walk_state.py` row's `RoundResume`.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_walker.py` and `bash scripts/python-service.sh --package graphscene test tests/model/test_walk_state.py` pass.
- `RoundResume` stays in `graphscene.__all__` with no new public name: `graphscene/tests/test_public_surface.py` needs no edit.
- Grep `graphscene/src/graphscene/` for `devscene`, a phase id or `iteration` and find none added: the feature is generic.

**Deviations from plan:**
- The walker cases seed the planted graph's own review-loop counter, `attempt` (cap 3, from `valid_generic.json`), not `iteration`: `walk_support.planted` declares no `iteration` counter. The graph is planted with a second counter, `spare`, so "every other counter 0" has a counter to show it on, and with `onCap` `<halt>`/`limit` on the round's `rejected` edge (a new `on_cap` parameter of `test_walker.py` → `_graph`).
- `.claude/context/graphscene.md` → `## The walk` still says a `RoundResume` carries "no counter"; that file is outside the `graphscene` layer's path and was not edited.
