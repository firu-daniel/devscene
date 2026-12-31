### Task 6 — Remove GraphScene's temporary aliases for the old names

**Goal:** GraphScene's code, public API and tests hold no trace of the old name.

**Depends on:** Tasks 4 and 5, after which nothing in `devscene-flow-host` uses the old names. Tasks 1 and 2 added these aliases only so that the whole-tree type check passed until then.

### Targets

- `graphscene/src/graphscene/model/flow_graph.py`
- `graphscene/src/graphscene/model/walk_actions.py`
- `graphscene/src/graphscene/__init__.py`, `graphscene/src/graphscene/facade/__init__.py`
- `graphscene/tests/test_public_surface.py`

**Work:**

- [ ] Remove the property `RouteEdge.ledger`, the alias `LedgerPassage` and the property `MilestonePassage.entry`, each with its comment. Leave no replacement, deprecation or note that a name changed.
- [ ] Remove `LedgerPassage` from the imports and `__all__` of both `__init__.py` files, and from `_EXPECTED` and `_DEFINED_IN` in `test_public_surface.py`.

**Verification:**

- `test_public_surface.py` passes.
- `git grep -ni 'ledger' -- graphscene` prints nothing.
- The type check passes over the whole tree, which shows that no other package used an alias.
