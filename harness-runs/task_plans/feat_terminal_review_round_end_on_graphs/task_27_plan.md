### Task 27 — Record the decisions and update the watcher reference

**Goal:** `docs/flow-graph-walker.md` records why a typed round's end works as it does and what that supersedes, and `docs/watcher.md` says who reads the two graphs and runs the summary script.

**Depends on:** Tasks 1 to 14 for the behaviour, and Tasks 15 to 24 for the texts the record names.

**The form to follow** is the last section of `docs/flow-graph-walker.md`, `### A user-review round's statistics and observations typed in a terminal`: one dated decision paragraph, bullets each with **Reason** and **Cost**, what it supersedes, that no graph file changed, **Not yet run.**, and the suites that hold it. Older sections keep their text.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] The new section, dated, for `feat_terminal_review_round_end_on_graphs`. Its decisions: the two steps follow in the same call; the round is at work until `R5` is committed and its push and walk are settled, and a newer file waits; the run's section is recognised by its headings; an answered question at a commit starts the step again; the session's report file, and why it is no observation; the digest's module, the ledger document's check and `put-back` are removed, with no fallback.
- [ ] What it supersedes, in every section that gives a typed round's session the digest, the check or the summary, that ends the round's wait at `R5o`, or that says a refused summary is undone by `put-back`. Say what stays: the interactive tests are the session's, and no end-of-run check follows a round.
- [ ] That no graph file changed, because an edit would change the digest every running round has recorded, so the last sentence of both graphs' `description` is out of date and stays so.
- [ ] `docs/watcher.md`: the rows of `flows/user_review_clarification_digest.graph.json`, `flows/user_review_run_complete.graph.json`, `flow-walker.sh` and `run-summary.sh`, and any sentence that has a typed round's session take a closing step.

**Verification:**

- `git grep -nE "read only by the run driver|put-back|first open entry after" -- docs/watcher.md`: no hit about these two graphs, that verb or that hand-over.
- Every suite and function the section names exists.
- **Not yet run.** lists what only a real session can show, the end shown to the user and the report file among it.
