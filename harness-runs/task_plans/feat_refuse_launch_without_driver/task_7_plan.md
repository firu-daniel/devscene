### Task 7 — Resume a refused local launch, and protect it until then

**Goal:** a local run whose launch was refused because the driver could not start is started again by a `RESUME` marker in its run copy. It continues as the refused launch would have, and until then no drop or cleanup destroys it.

**Depends on:** Task 6. It writes the registry field `launch_refused`: the reason when the driver could not start, empty after any other refusal, in the same write as `status failed`. Its refused launch archives nothing and leaves `resume_kind`, `resumed_for_index`, `resume_max_question_index` and `pause_note_stale` as the refused launch had them. It refuses a docs launch while `phases.docs` is not `true` in the main checkout's `devscene.config.json` or in the run copy's, and the reason names each file where it is still off. This task also uses Task 1's `createWatcherFixture(t, { driver: true })`: launches go to a stand-in driver, and `launches()` returns `{ engine, argv, topLevel }` per launch, `topLevel` being the clarification directory's top-level names when the driver was called.

**The contract for Task 9.** A record is resumable when `status` is `failed` and `launch_refused` is not empty. `/devscene:branch-resume` then writes an empty `<worktree>/<state_dir>/RESUME`, as for a paused run. Only a local record ever carries a non-empty `launch_refused`.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/templates/scripts/cleanup-merged-worktrees.sh`
- `cli/test/watcher-refused-launch.test.mjs` (new)
- `cli/test/cleanup-run-copies.test.mjs`

**Work:**

- [ ] `autonomous-watcher.sh`, the resume. `resume_paused_runs` also offers a `failed` record with a non-empty `launch_refused`, and `resume_paused_run` carries it through the same checks in the same order: a remote record, a missing copy, the trigger, the kill switch, the cap, the lane. It then removes `PAUSE`, `RESUME` and `PAUSE_ACK`, sets `running`, stamps `resumed_at`, clears `launch_refused` and notifies `resumed`. It does not write `resume_kind`: that field says what was refused, and it chooses `spawn_engine`'s arguments:
  - `answer`: the indexes in `resumed_for_index`, as a park resume passes them;
  - `pause`: the pause argument;
  - empty: neither, as a fresh launch.

  A launch refused again writes the field again through `spawn_refused`, so the run can still be resumed.
- [ ] `autonomous-watcher.sh`, the refusal. When `spawn_refused` records a driver refusal outside job mode, the notification ends by saying to run `/devscene:branch-resume <branch>` once that is done, and a `RESUME` already in the run copy is removed, so that only one written after the refusal starts the run. In a job the notification carries no such hint.
- [ ] `autonomous-watcher.sh`, the inbox. A drop on a branch with such a record is rejected as one on a paused run is: archived with `reject_preserving_status`, the record untouched, the message naming the refusal and `/devscene:branch-resume <branch>`. State the new kind of resumable record in the header where the two resume passes are described, at `reject_preserving_status`, and at the `launch_refused` entry of the field list.
- [ ] `cleanup-merged-worktrees.sh` → `live_runs`: count such a record as live, so the sweep keeps its run copy, branch and profile, and extend the header's list of live statuses. In `cleanup-run-copies.test.mjs`, add a case beside the four live statuses, and one showing that a `failed` record with an empty `launch_refused` is still swept.
- [ ] `watcher-refused-launch.test.mjs`: a suite over whole passes that breaks the driver's environment, launches, repairs it and resumes. Cover:
  - a fresh task drop and a fresh review drop, each refused, then started from its beginning after the fix;
  - a fresh docs drop with `phases.docs` off in the configuration on the default branch, so that the run copy cut from it has it off too: refused, naming both files. After it is set to `true` in the main checkout alone, a resume is refused again, naming only the run copy's file, with no entry in `launches()` and the record still resumable. After it is also set in the run copy and committed on the run's branch, the next resume starts the run from its beginning. The stand-in driver does not read the setting, so the case also asserts that both files hold `true` when the driver is called;
  - an answered park: the pair is still at the top level when the driver starts, is archived after the run, and a new question raised then does not count towards the park loop;
  - a paused run, resumed as a pause resume;
  - a resume before the fix: the same message once more, still resumable;
  - the kill switch: the resume waits and the marker stays;
  - a `failed` record without `launch_refused`, with a `RESUME` in its copy: nothing starts;
  - a drop on a refused run: rejected, record unchanged.

**Verification:**

- Both suites pass. After every successful resume the record holds an empty `launch_refused`, and the refused launch itself added no commit to the branch.
- After a resume of a run whose ledger has finished entries, the ledger is the one it had before the refusal: nothing in the watcher resets it.
- `remote-run.sh` is unchanged, and no pass starts a record with `execution` `github-actions`.

**Deviations from plan:**

- `cli/test/watcher-planning-driver.test.mjs` is changed although it is not a target: its `assertRefused` compared the whole notification, which now ends with the resume hint outside a job. Its job cases assert that the hint is absent.
- The stand-in driver's arguments are the same for all three kinds of resume, so `watcher-refused-launch.test.mjs` has one more case per kind, which replaces `spawn_engine` and records the arguments `resume_paused_runs` gives it.
- **Assumption:** a launch the stall watchdog's restart had refused is resumed by the `resume_kind` its record holds, which that restart does not write. A run first launched fresh is therefore started again without the pause argument. The driver continues from the committed ledger either way, and the choice is one `case` in `resume_paused_run`.
- **Evidence downgrade:** the single-file run of `watcher-planning-driver.test.mjs` passed the tool's 600 s limit and was moved to the background, so it is not reported as a pass. The end of the output it had returned by then, cases 133 to 137, held no `not ok` line; the earlier part was not read. The suite runs again in the Run gates phase.
