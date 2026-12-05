### Task 9 — Add `commit_unit`, the `--unit` commit call

**Goal:** Give the flow host the unit commit the loop's `commit` node runs: one call to the main checkout's commit wrapper in its `--unit` front-end form. That call lands a unit's work and its readiness tick in one commit, and the wrapper builds the subject, stages the unit's paths and ticks the entry itself. Alongside it, add the check that a unit commit landed as asked.

**Where this layer stops.** This task runs the wrapper and reads its return block. Which outcome a result routes to, and the push after it, are **Task 10's** (`commit_entry`). The wrapper's own subjects, stage set and tick are `commit-on-branch.sh`'s and `unit-commit-lib.sh`'s, unchanged here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `commit_points.py` → `async def commit_unit(wrapper: Path, worktree: Path, unit: str, *, plan: str, unit_id: str, findings: str | None = None) -> CommitResult`. It runs `bash <wrapper> --repo <worktree> --unit <unit> --plan <plan> --id <unit_id>`, with `--findings <findings>` only when given and never `--push`. That is the call `plugin/instructions/unit_loop_core.md` → `## The unit loop` step 5 issues, less the push, which the loop's own `push` node makes.
  - Run it through the same fixed-argument-vector child, return-block read and exit mapping `commit_artifact` uses: `0` committed, `3` nothing to commit, `4` `CommitRefLockError`, anything else `CommitPointError`. Factor the shared part into one private function both call, rather than a second copy.
  - `unit` is `"task"` or `"review_item"`; any other value is a `ValueError` before any child runs.
- [ ] `CommitResult` gains `staged: str | None` and `index_sync: str | None`, read from the wrapper's `staged: ` and `index_sync: ` lines (`commit-on-branch.sh` → **THE RETURN**), both `None` when absent. Add both keys to `_RETURN_KEYS`, so `commit_artifact` reads them too and changes nothing else.
- [ ] `unit_landed_wrong_reason(result: CommitResult, *, word: str, unit_id: str) -> str | None` returns `None` for an exit-`3` result. Otherwise it returns one line opening `commit_sha: <sha or "not reported">`, then the first cause found:
  - a missing `commit_sha:`;
  - a `plan_flipped:` value that neither contains `[x] **<word> <unit_id>** — ` nor opens `already-[x]: `.

  The module docstring's rule gains `commit_unit` and this check beside `commit_artifact` and `landed_wrong_reason`.
- [ ] `tests/test_commit_points.py`, with the suite's planted fake wrapper (`_plant_wrapper`):
  - A `task` call logs exactly `--repo\t<worktree>\t--unit\ttask\t--plan\t<plan>\t--id\t3`, and a `review_item` call with findings ends `--findings\t<dir>`; neither carries `--push`.
  - Exits `3` and `4` map as `commit_artifact`'s do.
  - `staged:` and `index_sync:` lines are read.
  - `unit_landed_wrong_reason` returns `None` for a ticked line and for `already-[x]: …`, and a reason for `plan_flipped: none`.
  - An unknown `unit` raises before the wrapper is called.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes, the existing `commit_artifact` cases included.
- No second copy of the child-process or return-block code exists in `commit_points.py`.
