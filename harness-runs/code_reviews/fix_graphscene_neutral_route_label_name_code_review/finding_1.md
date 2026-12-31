### 1. The flow host README's check 15 names `RouteEdge.ledger`, which no longer exists

**File:** `devscene-flow-host/README.md` → the paragraph opening "**Check 15.**" — "every `RouteEdge.ledger` of the row's graph is one of the row's entries" and "its graph routes no `RouteEdge.ledger`"

The branch renamed the GraphScene attribute to `RouteEdge.milestone` (`graphscene/src/graphscene/model/flow_graph.py` → `RouteEdge`) and updated the docstring of the check this paragraph describes (`devscene-flow-host/tests/core_agreement.py`, "every `RouteEdge.milestone` of the row's graph"). The README paragraph still names the removed attribute twice, so it describes a check that reads a field GraphScene does not have.

**Fix:** in that one paragraph, replace both occurrences of `RouteEdge.ledger` with `RouteEdge.milestone`:

- "and every `RouteEdge.milestone` of the row's graph is one of the row's entries"
- "and its graph routes no `RouteEdge.milestone`"

Change nothing else in the paragraph: "ledger id" and "ledger entry" there mean DevScene's own flow-progress ledger and stay. Check with `git grep -n 'RouteEdge\.ledger' -- devscene-flow-host`, which must print nothing.
