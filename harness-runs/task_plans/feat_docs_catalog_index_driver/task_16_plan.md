### Task 16 — Record the decision and update the maintainer documents

**Goal:** `docs/flow-graph-walker.md` records why the driver now ends a docs catalog run, and the maintainer documents name every reader of the text this branch changed.

**Depends on:** Tasks 1 to 13, whose decisions this records.

### Targets

- `docs/flow-graph-walker.md`
- `docs/instruction-files.md`
- `docs/development.md`
- `schemas/README.md`

**Work:**

- [ ] `flow-graph-walker.md`: add `### A docs catalog run's index and end` after `### A docs catalog run's documents`, in the form of its neighbours: the decision with its date and branch, each choice with its reason, what it supersedes, and a **Not yet run.** paragraph naming the suites. The choices to record:
  - The `INDEX` takes the documents graph's own nodes, with prompt blocks of its own. Reason: every route of an entry then holds for it with no second copy.
  - The final entry must be the `INDEX`, recognised by its path under `docs.root`. Reason: a slug alone could tick another document's box.
  - The run ends with the configured end-of-run checks, because it commits documents after which nothing else checks the tree. A check that still fails parks, as in the other two engines.
  - A finished checklist with the checks owed is `paused` / `unfinished`. Reason: the boxes cannot show that the checks are owed.
  - A launch opens no box again while the end-of-run step owes a commit. Reason: an interrupted fix may have rewritten a box line, and the box was committed before the fix began.
  - A docs phase found off with an entry open ends the run as unfinished. Reason: no session is left to hand it to.
- [ ] `flow-graph-walker.md`, the two sections above it: correct what they state as current behaviour. In `### The start of a docs catalog run`: the opening's hand-off, the bullets **The hand-off word is always `checklist`** and **The drive keeps no observations file and runs no end-of-run check**, and **Not yet run.** In `### A docs catalog run's documents`: the opening, **The driver stops at the `INDEX`.**, **The dispatch counter is reset at the hand-off**, **A docs phase found off …** and **Not yet run.** Remove a bullet whose subject is gone, and point the others to the new section.
- [ ] `instruction-files.md` → `### The docs-catalog loop`: the driver does the loop for every entry. A change to a heading or token under `` ## Final entry — `INDEX` `` reaches `host/catalog_dispatch.py` and `tests/test_catalog_dispatch.py`, and no `promptSource` names those headings. Delete the paragraph on the literal `THE RUN DRIVER STARTED THIS DOCS RUN`.
- [ ] `development.md` (gate legs `3g` and `3h`) and `schemas/README.md`: where either says the documents graph leaves the `INDEX` out, drop that. Change nothing else in them.

**Verification:**

- `git grep -nE "THE RUN DRIVER STARTED THIS DOCS RUN|NEXT_CHECKLIST|next: checklist" -- docs schemas ':!docs/*research*'` prints nothing.
- Every `host/…` and `tests/…` name in the new section exists, and each symbol it cites is in that file.
- The new section calls nothing measured that no real run has shown.
