### Task 9 — Check for a held push before and after the end-of-run checks

**Goal:** `devscene-run-driver` never answers `next: done` while the remote lacks the run's commits because their push was held.

**Depends on:** Task 7, whose `run_engine` answers `handed_off` once every row is through. Task 6 provides `async held_push_paths(main_repo, worktree, narrate) -> tuple[str, ...]`, empty and with no push call when no unpushed commit changes a workflow file, and `park_held_push(*, repo_root, state_dir, branch, paths, narrate)`, which writes the question.

**Facts this task works from.** After the engine returns, `_drive` commits the observations file and the run reports record, each with a push that may be held and says nothing about it. The end-of-run step may then commit fixes, also pushed. No row follows, so nothing else would notice. STOP and PAUSE have no effect this late today, so they do not stop the park here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_run_driver_held_push.py` (new)

**Work:**

- [ ] In `_drive`, once the outcome is `handed_off` and the two drive-end commits are made: a non-empty `held_push_paths(…)` parks through `park_held_push(…)`, narrated under `DRIVE_NARRATION`, and answers `EngineOutcome("park", consumed=outcome.consumed)` with no end-of-run check run.
- [ ] After the end-of-run step passes, check once more and park the same way, keeping the step's `consumed`. When the step itself parked, make no second check: the next drive's start finds the held push.
- [ ] Module docstring: the order of the two checks, that `stopped: park` can also be the held push's, and that a park question is the one file written after the step, under the ignored clarifications directory.
- [ ] `tests/test_run_driver_held_push.py`, planting its runs as `tests/test_run_driver_command.py` plants a finished ledger, a finished round and a finished checklist, each with an `origin` ref. For each engine: a workflow commit still unpushed at the hand-off answers `3` with `stopped: park`, writes one question and runs no check; a commit that becomes held during the step parks after it; with no workflow commit the drive answers `0` and `next: done`, and the push script's call record is what it is today. With `HARNESS_JOB_MODE=1` and a refusing push script the command exits `2`, stdout empty and stderr one `run-driver: ` line, with no question written.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_held_push.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host typecheck` reports nothing in the files this task touches.
