### Task 3 — Give a loop row its own park unit name and let `UnitAnswers` keep a commit node's escalation

**Goal:** Let a loop row name its unit in a park differently from its heartbeat, and let `UnitAnswers` deliver an answer to a park raised at a commit node, without changing any existing row.

**Why the unit needs two names.** `UnitAnswers` matches an answered park to a unit by the name in the park's text. Row `G.4`'s heartbeat label is `Item <N>`, which repeats in every gate round, and one drive can walk two rounds. With one name, round 1's answer would reach round 2's `Item 1`. Task 4 sets the second name to one that carries the round.

**Where this task stops.** No existing `LoopRow` sets the new field, and no existing caller passes the new parameters, so the five shipped loop rows behave exactly as before. Row `G.4` itself is Task 4's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`
- `devscene-flow-host/tests/test_loop_answers.py`

**Work:**

- [ ] **`entry_loop.py`.** Add `park_label: str = ""` to `LoopRow`: the `loop_path`-style template, over `{k}` and `{n}`, of the unit's name in a park and in its answer's delivery, `""` meaning `unit_label`. Add `park_unit(row, entry) -> str` beside `unit_label`, which renders it. In `EntryLoopFunctions._commit`, call `on_committed` with `park_unit(row, entry)`. Heartbeats, progress lines and error texts keep `unit_label`.
- [ ] **`loop_prompts.py` and `loop_exits.py`.** `LoopPromptBuilder.__call__` asks `notes` for `park_unit(row, entry)` instead of `unit_label(row, entry)`, and `_Actor._escalate` names the unit by `park_unit`. Nothing else in either file moves.
- [ ] **`loop_answers.py`.** `UnitAnswers.__init__` takes `function_parks: bool = False`. When true, it also keeps a pair whose origin is a `FunctionNode` of the graph, under the same condition that its question matches the escalation template. A failed call's park (`call_failures.function_failure_park`) does not match that template, so it is never kept. `kept()` takes `units: Collection[str] | None = None` and, when given, returns only the pairs whose unit is in it.
- [ ] **Docstrings.** State the new field, the parameter and the filter in the *"The rule:"* section of each module that gains one.
- [ ] **`tests/test_loop_answers.py`.** Extend its header rule and drop `UnitAnswers` from *"Deliberately not covered"* for what is now covered here. Cases, over questions planted under `tmp_path` and the canonical graph of `tests/entry_loop_graph.py`:
  - an escalation raised at `commit` is not kept by default, and is kept with `function_parks=True`;
  - a `function_failure_park` body raised at `commit` is not kept either way;
  - `kept(units=…)` returns only the named units' indexes, and `kept()` all of them;
  - two pairs naming `Finding 1 of gate round 1` and `Finding 1 of gate round 2` each render only for their own name, and `unit_committed` consumes only its own;
  - `park_unit` is `unit_label`'s text on a row with no `park_label`, and the rendered `park_label` otherwise.

**Verification:**

- `tests/test_loop_answers.py` passes.
- `git grep -n "park_label\|function_parks" -- devscene-flow-host/src` shows no use outside the four source targets.
- Every expected value in the new cases is a literal, not the code's own output.
