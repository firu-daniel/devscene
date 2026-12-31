### 2. `docs/flow-graph-walker.md` still describes the setup graph by the old route key

**File:** `docs/flow-graph-walker.md` → the bullet "**One setup graph.**" — "its graph routes no ledger edge"; and the bullet "**`P0` stays unowned by any row.**" — "its graph routes no `RouteEdge.ledger`"

Both sentences state a property of the setup graph in terms of GraphScene's route label, which this branch renamed to `milestone`. The second names an attribute that no longer exists. The setup graph's own description already says "No node carries a milestone" (`cli/templates/scripts/flows/task_setup.graph.json`), so the document and the graph now disagree on the name.

**Fix:** make these two replacements and leave the rest of both bullets as it is:

- In "**One setup graph.**": "and its graph routes no ledger edge." becomes "and its graph routes no `milestone`."
- In "**`P0` stays unowned by any row.**": "its graph routes no `RouteEdge.ledger`" becomes "its graph routes no `RouteEdge.milestone`".

"owns no ledger entry" and "owns no ledger id" in the same bullets mean DevScene's flow-progress ledger and stay. Check with `git grep -nE 'RouteEdge\.ledger|ledger edge' -- docs/flow-graph-walker.md`, which must print nothing.
