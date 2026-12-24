### 2. Gate 13 says a hand timing would settle four open points, and it cannot settle them all

**File:** `docs/development.md` → **Gate 13 — the Python packages.**, the run-in **What could not be established from inside a run.** — "What would settle them is the maintainer's timing by hand, outside any session, on an otherwise idle Mac."

"Them" is the four open points listed just before it. The first is whether a round's conditions changed between three rounds that are already over. The same passage says that the records do not hold what else was running, so a timing taken now cannot show it. The second is how the slowdown divides between new tests and slower existing ones. The passage gives the reason it is open: no record holds a duration per Python test, and nobody ran the older suite under today's conditions. One timing of the suite supplies neither. The sentence therefore promises answers that the planned timing will not give. This was confirmed by reading the passage, not by a timing.

**Fix:** replace that sentence with

```
The maintainer's timing by hand, outside any session, on an otherwise idle Mac, will show how long a round and the suite take there; it cannot show what the conditions of those three rounds were.
```

Edit the text in place, on its existing line, and add no line break: `docs/security-research/05-dependencies-and-supply-chain.md` cites later parts of this file by line number. Leave the four open points as they are.
