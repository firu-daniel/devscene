### Task 7 — Stop the engine at a held push and park, pause or halt

**Goal:** `run_engine` checks for a held push when a drive starts and after each row, and turns a held push from any row into one clean stop on every engine: STOP, the kill switch and PAUSE first, else the park.

**Depends on:** Task 6, which provides `HeldPushError(paths=())` and `HELD_PUSH_RAISER` in `host/push_points.py` and, in `host/held_push.py`: `async held_push_paths(main_repo, worktree, narrate) -> tuple[str, ...]`, empty when nothing is held and raising `PushPointError` on a refusal, which a GitHub job always gets; `park_held_push(*, repo_root, state_dir, branch, paths, narrate)`, which writes no second question while any is open; and `answered_held_push(repo_root, state_dir, branch) -> tuple[int, ...]`. Task 6 also makes the planning row ignore an answered pair raised by `HELD_PUSH_RAISER`, which is still on disk when that row runs in the same drive. Task 5 provides `unpushed_workflow_paths(worktree)`.

**Where this task stops.** Task 8 makes the rows raise `HeldPushError`; until then only the engine's own checks do. The check after the last row, around the end-of-run step, is Task 9's.

**Why every unused answer is held.** A row stopped by the error does not report which answers it used. The watcher archives every answered question the driver's `held:` line does not name. A row waiting at an answered park would then find its answer gone and never continue.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_held_push.py` (new)

**Work:**

- [ ] The start check, in `_drive` right after `Observations.start` and before the gate, the setup rows and any reopened tick, on all three engines. An open question raised by `HELD_PUSH_RAISER` ends the drive at once as `park` through `park_held_push(…)`, which then only narrates, with no push call and no row run. Any other open question skips the check: the row that raised it answers still parked, as today. With none open, add `answered_held_push(…)` to `consumed`, then raise `HeldPushError(paths)` when `held_push_paths(…)` is not empty. A run whose every ledger entry or checklist box is closed meets this check too.
- [ ] The row checks: after a setup row passes, and after each table row ends `handed_off`, the `docs` table included, raise `HeldPushError(paths)` when `held_push_paths(…)` is not empty. A row that stopped for another reason is returned as it is.
- [ ] The stop. `run_engine` owns the drive's `consumed` list, passes it into `_drive`, and catches `HeldPushError` alone. In this order: the kill switch present, then the worktree's STOP, each through `_act_before_rows` as step 1 acts on them; then PAUSE present, `write_pause` with phase `held push` and next step `push the commits that change a workflow file by hand`, `PAUSED_LINE` narrated, kind `pause`; else the park, its paths the error's, or `unpushed_workflow_paths(worktree)` when it carries none, with one `flow-efficiency` observation `A held push parked the run` naming the files, kind `park`.
- [ ] `held` on that park is the index of every answered pair not in `consumed` and not raised by `HELD_PUSH_RAISER`, on every engine, `docs` included, and it does not pass through `_held`. In `_held`'s `user_review` branch, a pair raised by `HELD_PUSH_RAISER` counts as raised by the drive's own start, so an ordinary park never holds it. State the new steps and the `held` rule in the module docstring and `EngineOutcome`'s.
- [ ] `tests/test_engine_held_push.py`, over planted repositories with an `origin` ref and fake row runners in `_ROW_RUNNERS`, as `tests/test_engine_run.py` replaces them. Cases on each engine: held at the start parks before any row; a fake row raising `HeldPushError` parks with its unused answered pair in `held`; held after a row parks before the next one. And: every entry resolved and held at the start parks; an answered held-push pair is in `consumed` once the push is through, and the drive goes on; still held, a second question is written; an unanswered held-push question stays the only one; STOP, the kill switch and PAUSE each win over the park and write no question; `HARNESS_JOB_MODE=1` with a refusing push script raises `PushPointError` and writes no question; a run with no workflow commit makes no push call at these checks.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_held_push.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host typecheck` reports nothing in the files this task touches.
