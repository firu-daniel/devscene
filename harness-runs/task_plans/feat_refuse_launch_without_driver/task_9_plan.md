### Task 9 — Let the resume, status and user-review commands know a refused launch

**Goal:** `/devscene:branch-resume` resumes a local run whose launch was refused because the driver could not start, `/devscene:branch-status` says so and how to go on, and `/devscene:branch-user-review` does not offer such a run as a target.

**Depends on:** Task 7, whose contract this task restates. A local record is resumable when its `status` is `failed` and its `launch_refused` is not empty; that field holds the reason, remedy included. An empty `<worktree>/<state_dir>/RESUME` starts it: the watcher clears the marker, and the run continues where it stood, or from its beginning when it had not started. Until the cause is fixed, a resume is refused again with the same message and the record stays resumable. The watcher rejects a file dropped for such a branch. A GitHub run never carries the field; a job that was refused is `failed` with a `remote_detail` that opens `not launched: `, and no command starts it again.

### Targets

- `plugin/commands/branch-resume.md`
- `plugin/commands/branch-status.md`
- `plugin/commands/branch-user-review.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `branch-resume.md`: extend the description, the Context sentence that only a paused run can be resumed, step 2's candidate set with its `jq` filter, and step 3's state check, to a `failed` record with a non-empty `launch_refused`. For such a record, step 3 has the agent print the reason and tell the user that the launch is refused again until that is fixed, then go on to step 4 without asking. Any other `failed` run is still reported and stopped on, as today, and the GitHub route does not change. Step 5's report covers both kinds.
- [ ] `branch-status.md`, step 3: for a `failed` record with a non-empty `launch_refused`, print that the run was not launched, and the reason. For a remote record that is `failed` with a `remote_detail` opening `not launched: `, print the same from that field.
- [ ] `branch-status.md`, steps 5 and 6. In step 5's gate, a local `failed` record with a non-empty `launch_refused` does not by itself count as having reached review. In step 6, name the next action: for the local run, clear the cause the reason names, then `/devscene:branch-resume <branch>`, which continues where the run stood; for the GitHub run, clear the cause, and say that no command resumes a failed GitHub run.
- [ ] `branch-user-review.md`, step 2: leave a `failed` record with a non-empty `launch_refused` out of the candidates, in the prose and in the `jq` filter. When the prefix names one, stop and point at `/devscene:branch-resume <branch>`.
- [ ] `AUTONOMOUS_FLOW.md`: rewrite every sentence that has an engine session do a step where the driver could not start or no driver ran. On a headless run the driver does that step, and in a flow started from a terminal the session does. Say once, under `## Pause / resume a run`, that a launch whose driver cannot start fails, and that the resume command starts a local run again once the cause is fixed. Leave the instruction files alone: text only an engine session reads is a later branch's.

**Verification:**

- Run both changed `jq` filters over a registry fixture holding a paused, a plain failed, a refused and a completed record. The resume filter lists the paused and the refused one; the user-review filter lists the plain failed and the completed one.
- `git grep -nE 'driver (could not|cannot) start|no driver ran' -- plugin/docs plugin/commands` shows only sentences saying that the launch fails.
- Each command states the condition once and in the same words: `status` is `failed` and `launch_refused` is not empty.
