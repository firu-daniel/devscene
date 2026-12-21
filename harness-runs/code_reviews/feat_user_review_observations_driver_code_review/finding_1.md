### 1. Two documents say a failed write ticks `R5o` alone, but the graph sends it on to `commit`, which lands the tick under the observations subject

**File:** `docs/watcher.md` (the round sequence's step 7, **The driver writes the round's closing observations.**) — "a failed write or commit is logged and `R5o` is ticked alone in a `chore: Flow progress R5o for <branch>` commit of its own"
**File:** `devscene-flow-host/README.md` (**A user-review round's improvement observations.** → **What it does.**) — "A failed write or a refused commit is logged and `R5o` ticked alone by `tick_observations`"

Both sentences put a failed write and a refused commit on the same path, `tick`. The graph does not. In `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`, `write` has one non-error outcome, `written`, and it routes to `commit`. `ObservationsFunctions._write` (`devscene-flow-host/src/devscene_flow_host/host/observations_step.py`) catches every `Exception` as one `NOT_WRITTEN_LINE` and still answers `Completed(WRITTEN_OUTCOME)`. So after a failed write, `commit_observations` runs `Observations.commit(flip=R5o)`. It lands the ledger flip, together with the file as `HEAD` holds it, as `chore: Log improvement observations for <branch>`. `tick` and `chore: Flow progress R5o for <branch>` are reached only through `commit`'s `not_committed`, which is a refused commit.

The branch's own suite asserts this. `devscene-flow-host/tests/test_user_review_observations_drive.py` → `test_a_directory_that_cannot_be_written_is_logged_and_r5o_is_ticked` takes the one `_LOG` commit (`chore: Log improvement observations for feat_x`), holding only the ledger, with `R5o` flipped. The refused-commit case, `test_a_refused_observations_commit_is_logged_and_r5o_is_ticked_alone`, is the one that finds `_R5O_TICK`. The task run's own decision record already describes this correctly: `docs/flow-graph-walker.md` → "`write` always goes on to `commit`; `commit`'s `not_committed` goes to `tick`".

An operator who reads `docs/watcher.md` and looks in the branch's log for the `Flow progress R5o` commit after a failed write finds none, because the tick is in the observations commit.

Confirmed by reading only: the graph, `ObservationsFunctions._write` and the test case above. No suite was run.

**Fix:**

In `docs/watcher.md`, step 7, replace

> a failed write or commit is logged and `R5o` is ticked alone in a `chore: Flow progress R5o for <branch>` commit of its own.

with

> a failed write is logged and the file is committed as `HEAD` holds it, with `R5o` ticked, in the same `chore: Log improvement observations for <branch>` commit; a refused commit is logged and `R5o` is ticked alone in a `chore: Flow progress R5o for <branch>` commit of its own.

In `devscene-flow-host/README.md`, the **What it does.** bullet of **A user-review round's improvement observations.**, replace

> A failed write or a refused commit is logged and `R5o` ticked alone by `tick_observations`; only a refused tick parks.

with

> A failed write is logged and `write` still goes on to `commit`, which lands `R5o` in the observations commit; a refused commit is logged and `R5o` ticked alone by `tick_observations`; only a refused tick parks.

These are prose edits. No test covers either file, so the fix runs no test.
