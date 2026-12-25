### 2. Keep the review-node sets and the meta-review folder in one module

**Site:** all under `devscene-flow-host/src/devscene_flow_host/host/`:

- `terminal_loop.py` → `_REVIEW_NODES`, `_REVIEW_COMMITS` and the module function `_meta_folder`
- `task_files.py` → `_OPEN_REVIEW_NODES`
- `loop_exits.py` → `GENERATOR_NODES` (there before this branch)
- `entry_loop.py` → `EntryLoopFunctions._meta_folder` (there before this branch), and the constants `GENERATE_NODE`, `ANSWER_NODE`, `REVISE_NODE`, `META_NODE`, `COMMIT_REVIEW` and `COMMIT_QUESTIONS`

**Rule:** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*.

**Problem.** The branch adds second and third copies of facts the package already states:

- *Which nodes run a review's agents.* `terminal_loop.py` → `_REVIEW_NODES` holds the same four nodes as `loop_exits.py` → `GENERATOR_NODES`. `task_files.py` → `_OPEN_REVIEW_NODES` lists the four again, with the two commit functions that `terminal_loop.py` → `_REVIEW_COMMITS` lists as well.
- *Where a review's meta-review files are.* `terminal_loop.py` → `_meta_folder` repeats the body of `EntryLoopFunctions._meta_folder`. The first decides which files a review's commit is judged over, the second which folder that commit takes, so the two must always agree.

A review node added to one copy only would be handled as a review in one module and as a task or finding in another. `terminal_loop.py` cannot import `GENERATOR_NODES` from where it stands: `loop_exits.py` imports `loop_run.py`, which imports `terminal_loop.py`. The owner has to be `entry_loop.py`, which already defines the node and function names and which all three modules import.

This is a Should Fix: the copies agree today, so nothing fails yet.

**Fix.**

- [ ] In `entry_loop.py`, below the node and function constants, add `GENERATOR_NODES: Final = frozenset({GENERATE_NODE, ANSWER_NODE, REVISE_NODE, META_NODE})` and `REVIEW_COMMITS: Final = frozenset({COMMIT_REVIEW, COMMIT_QUESTIONS})`.
- [ ] In `entry_loop.py`, beside `review_findings_dir`, add a module function `meta_folder(generator: ReviewGenerator, *, state_dir: str, branch: str) -> str | None` with the body of today's `_meta_folder`. Have `EntryLoopFunctions` call it, and remove the method.
- [ ] In `loop_exits.py`, remove `GENERATOR_NODES` and import it from `entry_loop.py`. Its one use is a membership test, so a `frozenset` serves. Drop the node imports that are then unused.
- [ ] In `terminal_loop.py`, remove `_REVIEW_NODES`, `_REVIEW_COMMITS` and `_meta_folder`, and use the three names from `entry_loop.py`. Drop the imports that are then unused.
- [ ] In `task_files.py`, define `_OPEN_REVIEW_NODES` as `GENERATOR_NODES | REVIEW_COMMITS`. Keep its comment that the two commit nodes carry their function's name. Drop the imports that are then unused.
- [ ] In `devscene-flow-host/README.md` → `## The layers`, add `GENERATOR_NODES`, `REVIEW_COMMITS` and `meta_folder` to the names listed for `host/entry_loop.py`.

No behaviour changes, so no new test is needed.

**Deviations from plan:**

- **Assumption:** `docs/flow-graph-walker.md` → *"An answered escalation of the review reaches the reviewer."* cites `host/loop_exits.py` → `GENERATOR_NODES`. It is left as it is, because the file is outside this layer's path. The name still occurs in `loop_exits.py`, which now imports it from `host/entry_loop.py`, so the citation still leads to it. Reversible: a one-path edit in the `general` layer.
