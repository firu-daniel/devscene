# Architecture review — iteration 1

## Should Fix

1. **`finding_1.md`: the promise about a recurrence is wider than the bound** — The finding says "If the block recurs, it shows as one named case failing with a `runBash timed out after … ms` rejection, and the remaining cases still run." That holds only when the block is inside a `runRound` call. Each case first builds its repository through `cli/test/helpers/gate12-round.mjs` → `makeGate12Fixture`, whose `runGit` calls go through `cli/test/helpers/fixture.mjs` → `run`, an `execFile` with no timeout. The log names only the file, so a block in that setup is not ruled out, and it would still end in the file timeout. This was confirmed by reading the helpers, not by running them.
   **Fix:** limit the sentence to a block inside a driver call, and say that a block in the fixture's git setup stays unbounded. The planned edits do not change.
