### Task 3 — Keep a stopped driver's run from failing or completing over a held push in the watcher

**Goal:** after the run driver stops cleanly with a held push, the watcher's own analytics push neither fails the run nor leaves a push-refusal record, and no stop lets a run whose commits are held end as `completed`.

**Depends on:** Task 1, which owns `push-branch.sh`. The contract used here: `push-branch.sh --hold-workflows <run copy>`, the flag first, pushes nothing and records nothing when a commit to send changes a workflow file, still refuses and records a credential, and always exits 0.

**Facts this task works from.**
- `planning_driver_run` sets `PLANNING_DRIVER_STOP_KIND` on every driver exit `3` (`park`, `pause`, `stop`, `kill-switch` and the rest) and leaves it empty on a hand-off, so it is empty for every run an engine session finished.
- `record_run_analytics` commits and pushes after the driver stopped and before `classify_run_exit` reads the push-refusal records. That refused push is what fails a parked run today.
- In a job (`JOB_MODE=1`) `record_run_analytics` pushes nothing.
- The driver's parks carry `Raised by: … (script-driven planning)`, and `planning_driver_answered_park` already relaunches the driver on an answered one, even over a finished ledger.

**Where this task stops.** The driver's own parks are Tasks 6 to 9. A push after a hand-off, after a driver fault or after an engine session stays plain, as today. The copies under `scripts/` are Task 13's. `/devscene:branch-status` picks its answer by matching the literal `commits that change a workflow file are not pushed` in the `paused (unfinished)` log line, and Task 4 adds that match to `plugin/commands/branch-status.md`, so write the literal exactly.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-held-push.test.mjs` (new)

**Work:**

- [ ] Library, two changes. `hr_push_landed <push_wrapper> <worktree> <branch> [<push flag>]` passes a non-empty fourth argument to the wrapper before the worktree, and the three-argument call is unchanged. New `hr_push_held <main_top> <branch>`: resolve the remote as `push-branch.sh` does (`branch.<branch>.remote`, else `origin`, a name starting `-` being 1), pin the hooks with `hr_pinned_hooks_path`, call `hr_send_surface_var`, and return 0 when `HR_SEND_WORKFLOW_PATHS` is not empty. Return 1 otherwise, and also when `<main_top>` holds no ref at all under `refs/remotes/<remote>/`, since a repository that never reached its remote owes it nothing. It reads only. Add it to the header's function lists beside `hr_send_surface_var`.
- [ ] `record_run_analytics`: when `PLANNING_DRIVER_STOP_KIND` is not empty, call `hr_push_landed` with `--hold-workflows` as its fourth argument. Its one WARNING line and its return of 0 stay.
- [ ] `classify_run_exit`, the `finished:*` arm: after its existing tests, when the ledger still reads finished and `hr_push_held "$MAIN_REPO" "$branch"` holds, set `ledger_state=unfinished` and `ledger_detail` to `commits that change a workflow file are not pushed: the run driver answered 'stopped: <kind>'`. Give it the comment the closing-steps detail carries, `Matched by /devscene:branch-status: a rename is an edit to both.` The run is then `paused` / `unfinished`. `finished:` and `finished:park` are untouched.
- [ ] `planning_driver_ready`: over a finished task ledger with nothing else pending, `hr_push_held "$MAIN_REPO" "$branch"` also makes the driver ready, so the next resume reaches the driver's own check and not an engine session. Update the header's `READY`, `PUSH REFUSALS` and analytics paragraphs and the comments of the changed functions.
- [ ] `watcher-held-push.test.mjs`, its header stating the rule it enforces. Build the fixture from `./helpers/watcher.mjs` and the driver stub pattern of `cli/test/watcher-planning-driver.test.mjs`, with the real `push-branch.sh`, a bare origin and a branch commit changing `.github/workflows/x.yml`. Cases: a driver `stopped: park` with a question on disk ends `parked`, with no record pending or handled, no `failed` notification, and the remote unmoved; the same for `stopped: pause` ending `paused`; a finished ledger, no end-of-run check, an answered driver park and `stopped: stop` ends `paused` / `unfinished` with the detail above, and its next resume calls the driver again; the same flow with no workflow commit still ends `completed`; a commit carrying a token under `stopped: park` still ends `failed`; a plain hand-off `next: done` over an unpushed workflow commit is still refused and ends `failed`.

**Verification:**

- `npm test --workspace cli -- test/watcher-held-push.test.mjs` passes.
- Each case asserts the registry status, the record directory (pending and `handled/`) and the bare remote's ref.
- Every changed line of the two shell files parses under bash 3.2: no `case` inside `$(…)`, no associative array, and an empty array expanded as `${a[@]+"${a[@]}"}`.
