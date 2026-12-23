### Task 16 — Describe the documents row in the flow host README

**Goal:** Make `devscene-flow-host/README.md` say what the driver now does on the `docs` engine.

**Depends on:** Task 12, the behaviour to describe. After the start, the driver walks `docs_catalog_documents` and has each open entry but the final one, the `INDEX`, written, reviewed, revised at most three times and committed as `docs-catalog-document`. It then hands off with `next: checklist`. An entry that cannot be written or committed keeps its box open, and the drive answers `stopped: unfinished`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] Rewrite **A docs catalog run's start.** where it says the driver does the start alone and that the phase table is empty. Add **A docs catalog run's documents.** after it: the row, where the next step is read from, what goes on after an interruption and what starts over, the two ways an entry stays open, why an uncommitted tick is undone before the start, and that the counter is reset at the hand-off.
- [ ] Update the other places that describe the engine: **The run driver.** and **The phase table.**, the modules listed for `host` and `records`, the files the driver writes (the documents, the parity gaps register, the progress record's use here), the narration prefix `[catalog-drive] `, checks 11, 14 and 15, the `--engine` row, and the exit table with `stopped: unfinished`.
- [ ] Each module's docstring owns its rule, so point to it and do not repeat it.

**Verification:**

- `grep -n "start alone\|docs. engine's table is empty" devscene-flow-host/README.md` finds no sentence that is no longer true.
- Every module, constant and test file the new text names exists.
