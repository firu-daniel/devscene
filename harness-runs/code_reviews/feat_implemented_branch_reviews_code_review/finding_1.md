### 1. `docs/watcher.md` still cites the watcher test by the name Task 2 renamed it from

**File:** `docs/watcher.md` (`### Script-driven planning (opt-in pilot)` → **When a launch takes it.**) — "*\"planning done on the ledger and an answered pair the driver raised at a function node waits: the driver is launched\"* pins it"
**Class:** Broken contract
**Failure:** If a maintainer searches `cli/test/watcher-planning-driver.test.mjs` for the quoted test name to find the case that pins the answered-park launch, then the search finds no test, because this branch renamed it.

The paragraph ends its answered-park clause with a citation to the test that pins it: `cli/test/watcher-planning-driver.test.mjs` → *"planning done on the ledger and an answered pair the driver raised at a function node waits: the driver is launched"*. This branch renamed that test. In `cli/test/watcher-planning-driver.test.mjs` the loop over `['an answered pair the driver raised at a function node waits', true]` now builds its name from the template `` `planning, Phase A and the implemented-branch reviews resolved on the ledger and ${name}: the driver is ${withPair ? '' : 'not '}launched` ``. The name it produces is:

```
planning, Phase A and the implemented-branch reviews resolved on the ledger and an answered pair the driver raised at a function node waits: the driver is launched
```

The quoted substring no longer appears anywhere in the test file (`git grep -n "planning done on the ledger"` matches only `docs/watcher.md`). So the citation's anchor does not resolve. Task 18 edited this same paragraph and kept the old name.

Confirmed by reading and by a grep. No test was run.

**Fix:** in `docs/watcher.md`, in the same sentence, replace the quoted test name:

- from: `*"planning done on the ledger and an answered pair the driver raised at a function node waits: the driver is launched"*`
- to: `*"planning, Phase A and the implemented-branch reviews resolved on the ledger and an answered pair the driver raised at a function node waits: the driver is launched"*`

Change nothing else in the paragraph. Leave alone the dated **Changed 2026-12-07 (`feat_phase_a_implementation`).** paragraph in `docs/flow-graph-walker.md`, which quotes the old off reason as a decision record. This fix is prose only and runs no test.
