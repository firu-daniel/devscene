## Goal

Rename the `ledger` route key in GraphScene's graph format, and everything in GraphScene named after it, to a neutral name such as `milestone`, so that the package uses no DevScene term in its public format.

A route in a graph can carry a label. When the walk takes that route, the next step it returns lists the label among what the walk passed. GraphScene does nothing else with it: it reads and writes no ledger. The behaviour is useful to any host that wants to know that a walk has reached a named point, but the key, its description ("the flow-progress ledger entry this route records"), the public `LedgerPassage` type and the saved-walk encoding all name DevScene's flow-progress ledger.

## Decided

- The mechanism stays and keeps its behaviour. Only its names and descriptions change.
- The rename lands before GraphScene is published from its own repository, while DevScene's host is its only user.

## Not this branch's work

- DevScene's own flow-progress ledger, and the `ledger: <id>` line that `flow-walker.sh` prints.

## Done when

- GraphScene's graph format, public API, saved-walk and step documents, documentation and tests use the neutral name, and none of them describes the label as a ledger entry.
- A graph that still uses the old key is refused when it is loaded.
- Every shipped graph that carries the label uses the new key, and routes as it did before.
- `flow-walker.sh` prints the same output as before for the same walk.
- A planning run interrupted right after its plan review passed resumes at the same step as before.
