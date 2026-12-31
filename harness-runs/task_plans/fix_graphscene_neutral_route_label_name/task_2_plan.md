### Task 2 — Rename the passage to `MilestonePassage` and save it in walk-state version 4

**Goal:** The passage a labelled route leaves behind is the public type `MilestonePassage`, encoded with the neutral name in the saved walk and in the step document, and GraphScene's README describes the format as it now is.

**Depends on:** Task 1, which renamed the edge field to `RouteEdge.milestone`, raised the graph format to 7, and left `transitions.py` appending `LedgerPassage(edge.milestone)`.

**The contract this task defines**, which Task 4 consumes:

- `MilestonePassage` is a frozen dataclass with `kind: ClassVar[Literal["milestone"]] = "milestone"` and one field, `name: str`, the route's label.
- Its JSON form, in the saved walk and in the step document alike, is `{"kind": "milestone", "name": <label>}`.
- The walk-state document is version 4. A document of version 3 is refused with `version: unsupported version 3`, never migrated.

### Targets

- `graphscene/src/graphscene/model/walk_actions.py`
- `graphscene/src/graphscene/adapters/walk_json.py`
- `graphscene/src/graphscene/engine/transitions.py`
- `graphscene/src/graphscene/__init__.py`, `graphscene/src/graphscene/facade/__init__.py`
- `graphscene/README.md`
- `graphscene/tests/model/test_walk_actions.py`, `graphscene/tests/adapters/test_walk_json.py`, `graphscene/tests/engine/test_transitions.py`, `graphscene/tests/facade/test_walking.py`, `graphscene/tests/test_public_surface.py`

**Work:**

- [ ] `walk_actions.py`: replace `LedgerPassage` with `MilestonePassage` as defined above, use it in the `Passage` union, and say "a milestone" where the module docstring says "a ledger entry". Add two temporary names so the whole-tree type check passes while `devscene-flow-host` still uses them: the alias `LedgerPassage = MilestonePassage`, and a read-only property `entry` on `MilestonePassage` returning `self.name`. Task 6 removes both; one comment says only that they are temporary.
- [ ] Public surface: add `MilestonePassage` straight after `RoundPassage`, with `LedgerPassage` after it, to the imports and `__all__` of both `__init__.py` files, in the same order. In `test_public_surface.py`, add it to `_EXPECTED` at that place and to `_DEFINED_IN` against `graphscene.model.walk_actions`; `LedgerPassage` keeps its entries until Task 6. `transitions.py` imports and appends `MilestonePassage(edge.milestone)`.
- [ ] `walk_json.py`: set `_VERSION` to 4, encode and decode the passage as defined above, and update the module docstring and the two function docstrings that state version 3.
- [ ] Tests: move `test_walk_json.py` to version 4 and the new encoding. Its refusal table refuses versions 3 and 5, and the float case is `4.0`; the missing-key and extra-key cases use the milestone object, with the missing key at `pending.passed[0].name`. Rename the constant `_LEDGER` in `test_walk_actions.py`, and "version-3" in the docstring of `test_walking.py`. No walk test follows a labelled route today, so add one to `test_transitions.py`: following an edge that carries a milestone gives a next step whose `passed` ends in `MilestonePassage(<label>)`, and following the same edge without one adds no passage.
- [ ] `graphscene/README.md`: "format 6" and "format-6" become 7 in `## What it is`, `LedgerPassage` becomes `MilestonePassage` in the `model/` row, and **The walk-state document is version 3** becomes version 4, stating what that document holds now without saying that a name changed. Add one sentence where `## What it is` describes the walk: a route may carry a `milestone`, and the next step's `passed` lists it as a `MilestonePassage`, so a host can tell that the walk reached a named point.

**Deviations from plan:**

- The plan places `MilestonePassage` straight after `RoundPassage` in the imports and in `__all__`. That order is used in `__all__`; the import blocks stay alphabetical, as the lint's import sorting requires.
- `test_walking.py` also asserted `saved["version"] == 3` in `test_a_round_resumed_with_recorded_gates_dispatches_the_rest_and_joins`; it now asserts 4. The plan named only the docstring.

**Verification:**

- The five edited test files pass.
- `git grep -ni 'ledger' -- graphscene` prints only the temporary names Task 6 removes: the property in `flow_graph.py`, the alias in `walk_actions.py`, and `LedgerPassage` in the two `__init__.py` files and `test_public_surface.py`.
- The type check reports no failure in `devscene-flow-host` caused by `LedgerPassage` or its `entry`.
