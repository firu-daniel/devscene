### Task 20 — Document the driven docs catalog run

**Goal:** Make the developer documentation say what the driver does in a docs catalog run, where the engine session takes over, and why it was decided so.

**Depends on:** Task 17, the last behaviour change. The finished behaviour:

- Each launch opens again any box ticked on disk but not at `HEAD`, checks and screens the checklist, then walks `docs_catalog_documents` from its start. `[catalog-drive] ` marks its log lines.
- Each open entry but the final one, the `INDEX`, is written, reviewed, revised at most three times and committed as `docs: <title>`, with its ticked box and the registers and review files that changed. A review that still fails, or could not be made, is committed as it is and recorded in `needs_review.md`.
- An entry that cannot be written or committed keeps its box open. The driver answers `stopped: unfinished`, no engine session starts, the run is `paused` with the reason `unfinished`, and the next launch tries the entry again.
- STOP, PAUSE, the kill switch and a job's remaining time are asked before every step. The same run copy goes on at the interrupted step; a fresh checkout starts the entry over; a changed graph never parks.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/instruction-files.md`
- `docs/remote-execution.md`

**Work:**

- [ ] In `docs/flow-graph-walker.md`, add `### A docs catalog run's documents` after `### The start of a docs catalog run`, in that section's form: the decision with this branch's name, each choice with its reason, what holds it by test, and what no real run has shown yet. Include why the row never continues a saved walk, why an uncommitted tick is undone, why a failed entry ends the run, and why the dispatch counter is reset at the hand-off. Correct the older section where this supersedes it.
- [ ] In `docs/watcher.md`, add the graph to the table in `## 2. The scripts`, rewrite the steps of **The sequence for a docs catalog run.**, add `unfinished` to the `3` row of the driver's exit table, update the overload notification's wording to `docs run dispatches`, and add the new commit kind to the `commit-on-branch.sh` row.
- [ ] In `docs/instruction-files.md` → `### The docs-catalog loop`, say what else a change to that loop reaches: the three dispatch blocks and their readers, `host/catalog_dispatch.py` and the graph's `promptSource`; the limit of three revisions and the routes; and the checklist format and its reader, `records/docs_checklist.py`.
- [ ] In `docs/remote-execution.md`, replace the sentence saying that the driver does the start alone: each job screens the checklist again, goes on at the first open entry and stops before a step that does not fit its remaining time.

**Verification:**

- `git grep -nE "does the start alone|still writes, reviews and commits every document" -- docs` has no hit that describes the present behaviour.
- Every file, symbol and test the new text names exists.

**Deviations from plan:**

- Also corrected, because the same change made them wrong or incomplete: in `docs/watcher.md`, the `paused` row, **Where it runs, by execution mode.** and **What parks or pauses the driver, and what it retries.**; in `docs/remote-execution.md`, the progress record in **The walker state.**
- `docs/instruction-files.md` says that `docs_catalog_documents.graph.json` has a copy under `scripts/flows/`. That copy does not exist yet: the story re-renders this repository's own copies in a separate commit after the merge.
