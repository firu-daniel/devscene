# Architecture review — iteration 0

## Should Fix
1. **`finding_1.md` — the closing condition it states differs from the implementer's row-`G.4` check, so the fix can go unapplied again.**
   The finding says "A passing single-file run does not clear this finding" and "The finding is cleared only when `launchClone` contains the wait below." The implementer's own contract (`plugin/agents/layer-implementer.md` → **The row-`G.4` check, before any edit.**) runs the file the `**Failing test:**` line names and, when the named test passes, edits no code and returns `already_passing`. That is how round 1 closed with the fix unapplied, and the round 2 log shows the file passing alone again (`ok    4 npm test, focused on 1 file(s) (94 s)`).
   This is not a layering violation, and the finding's text is a true statement about the race, so it does not block. The plan alone may not settle it, because the contract takes the single-file result as decisive: whoever runs the loop should check that the unit's commit changes `cli/test/launch-sandboxed-gates.test.mjs`. Confirmed by reading the contract and the round 1 record, not by running the unit.
