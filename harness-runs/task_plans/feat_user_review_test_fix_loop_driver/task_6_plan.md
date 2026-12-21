### Task 6 — Start a drive of a round's test fixes as the round's fixes start

**Goal:** Give the round's Run gates row one function that prepares a drive entering the fix loop, by the same rules as the round's fixes (`host/loop_run.py` → `_start_fix_items`). It publishes a landed fix. It restores the run copy and the state directory only after an interrupted fix, or before a fix rerun whole, keeping the fix's untracked review files so its layer's review count holds.

**Depends on:** none. This task reuses `host/drive_start.py` → `prepare_drive`, `publish_landed` and `restore_script_path`, `host/push_points.py` → `push_script_path`, and `host/fix_item_entry.py` → `restore_fix_files`, none of which changes.

**Where this layer stops.** This task decides how a drive starts; whether it enters the fix loop at all, and from which node it runs, is the caller's (Task 9). Whether an earlier drive left a fix unfinished is Task 7's and Task 10's, handed in as `fix_unfinished`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_gate_fixes.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py` (two private names made public; no behaviour change)
- `devscene-flow-host/tests/test_review_gate_fixes.py` (new)

**Work:**

- [ ] `loop_run.py`: rename `_RERUN_WHOLE_NODES` to `RERUN_WHOLE_NODES` and `_pending_nodes` to `pending_nodes`, updating their uses in the module, so the round's Run gates row imports them instead of copying them.
  - **Deviations from plan:** `run_entry_loop`'s local `pending_nodes` would shadow the renamed function (an `UnboundLocalError`), so the local is renamed `pending`; `LoopOutcome.pending_nodes` is unchanged.
- [ ] `review_gate_fixes.py`: `async def start_round_fixes(*, parked_node: str | None, fix_unfinished: bool, worktree: Path, main_repo: Path, state_dir: str, branch: str, environ: Mapping[str, str], narrate: Callable[[str], None], observations: Observations) -> bool`. `parked_node` is the node of the answered park the drive goes on from, `None` when there is none. It returns whether it restored:
  - `parked_node` not `None` and not in `RERUN_WHOLE_NODES`: `publish_landed` alone and `observations.note_restore(None)`; `False`.
  - `fix_unfinished`, or `parked_node` in `RERUN_WHOLE_NODES`: `prepare_drive(push_script=push_script_path(main_repo), restore_script=restore_script_path(main_repo), worktree=worktree, keep_walk=False, narrate=narrate, observations=observations, job_checkout=environ.get(JOB_MODE_ENV) == "1")`, then `restore_fix_files(worktree, state_dir, branch)`, narrating `loop_run.RESTORED_FIX_FILES` when it changed a file; `True`.
  - otherwise: `publish_landed` alone and `note_restore(None)`; `False`.
- [ ] Module docstring: its rule under *"The rule:"* as above, that `True` means the caller starts the walk again rather than continuing a saved step, and under *"Deliberately not covered"* deciding whether a drive enters the fix loop, and the entry node.
- [ ] `test_review_gate_fixes.py`, its module docstring opening with *"The rule this file exists to enforce"*, as every test file here does: drive the function against a `git init` worktree and a main checkout under `tmp_path`, with stub push and restore scripts that record their calls.
  - Each of the three arms: which scripts ran and the return value.
  - A modified tracked index under the state directory is returned to `HEAD` only on the restoring arm.
  - An untracked review file under `test_fix_point_reviews/` survives every arm.
  - `HARNESS_JOB_MODE=1` reaches `prepare_drive` as `job_checkout=True`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_gate_fixes.py` passes.
- `git grep -n "_pending_nodes\|_RERUN_WHOLE_NODES" -- devscene-flow-host` finds nothing.
