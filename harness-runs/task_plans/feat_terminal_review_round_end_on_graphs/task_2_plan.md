### Task 2 — Run the round's digest row in a typed round

**Goal:** `run_review_digest_row` writes and commits a typed round's clarification digest with `R5c` ticked, asks before it writes or commits a change of the user's, and loses no digest when a question at its commit was answered.

**What is there.**

- `host/review_digest_run.py` runs the row headless. It discards a walk saved as a `Call` at `commit` or `tick` while `R5c` is open in `HEAD`, and starts again at `write`.
- `host/terminal_closing.py` → `closing_functions(request, functions, review_round=<n>)` puts the guard before the functions when the request has a `terminal`, and returns them unchanged without one. The guard asks through the graph: the question stands at the node, and the answer has the file checked again.
- A question the guard asked at `commit` saves the walk as an interrupt there. When the user answered it by restoring the file, the run's blocks are gone from disk. Continued at `commit`, the walk would tick `R5c` with no digest.
- `host/review_observations_run.py` → `_answered_before_the_commit` has the test for such a walk: an `Interrupt` at the commit node, no question of the row open, an answered pair of this node, the entry open in `HEAD`.

**Where this task stops.** The engine does not run the row in a typed round yet: that is Task 4, which passes `round_number`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_digest_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py`
- `devscene-flow-host/tests/test_terminal_review_digest_row.py` (new)
- `devscene-flow-host/tests/test_review_digest_run.py`

**Work:**

- [ ] Move the test for an answered question at a commit out of `review_observations_run.py` into `single_row.py`, beside `uncommitted_call`, as `answered_before_commit(request, node, entry) -> bool`. The observations row uses it and behaves as before. Task 3 uses it too.
- [ ] `run_review_digest_row` takes `round_number: int | None = None`. With a `terminal`, `None` is a `ValueError`, and the functions go through `closing_functions` with that round. Without one it is not read.
- [ ] With a `terminal`, `answered_before_commit(request, "commit", REVIEW_DIGEST_ENTRY)` also discards this flow's walk, narrated with `REWRITE_LINE`, so it starts again at `write`. The answer still counts as used.
- [ ] Without a `terminal` the same holds only while the digest on disk is as `HEAD` has it, both absent included. Only a question a session left can bring a headless drive there, and every other headless drive goes on as before.
- [ ] Update the docstrings of the three modules.

**Verification:**

- `test_terminal_review_digest_row.py`, over the real `user_review_clarification_digest` graph and a planted repository:
  - one commit `chore: Record clarification digest for feat_x` with `R5c` ticked, whose file holds the earlier blocks unchanged and one new block;
  - a change of the user's in the digest: asked at `write` and at `commit`, asked again while it stands; after it is committed or put back the run's block is in the step's commit once;
  - `round_number` missing: `ValueError`, nothing run.
- `test_review_digest_run.py` gains two headless cases: a session's answered question at `commit` with the digest as `HEAD` has it starts again at `write`; with an uncommitted digest it goes on at `commit`.
- What a failed write or a refused commit does is proved by `test_clarification_digest_step.py`; add no case for it.
