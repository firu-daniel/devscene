### Task 2 — Remove the watcher's own session launch, and fail a drive that answers a ledger entry

**Goal:** the watcher starts no agent session on any engine, fresh or resumed, locally or in a job, and holds no prompt for one. A driver that answers with a ledger entry instead of `done` ends the run `failed`, and the log says what it answered.

**Depends on:** Task 1. The run driver suite already asserts the vector the driver receives as literals, and those assertions must pass here unchanged. Its remaining engine session cases are this task's to delete or rewrite.

**Where this task stops.** Delete the comments that belong to deleted code. The header, the registry's field list and the comments on code that stays are Task 3's.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`
- `cli/test/watcher-refused-launch.test.mjs`
- `cli/test/helpers/watcher.mjs`

**Work:**

- [ ] `planning_driver_run`: accept only a `consumed:` line followed by `next: done`, on every engine. Status `0` with any other output is a failed drive, as a docs run's `next: checklist` is today: no pair is archived on the driver's word, `driver_stop_kind` stays empty, and the function returns `2`. Keep the log line's opening, `planning driver failed for '<branch>' (devscene-run-driver exit 0)`, and when the second line is `next: <ledger id>` make the same line quote it, for example `answered 'next: A2g', not 'next: done'`. Keep the ledger-id screen (`[A-Za-z0-9.]+`) on what is quoted. End the `done` log line after the archived pairs, without "launching no engine session"; grep for readers of that line first.
- [ ] Delete what only the engine session used: `engine_pipeline`, `session_exec`, `session_flags_lead`; in `spawn_engine` the resume, pause-resume, interactive-test and docs clauses with `launch_prompt` and `handoff_prompt`; the three `ENGINE_COMMAND_*` constants with the measurement comment above them. `session_flags`, `session_env`, `headless_qa_skipped`, the driver's keep-awake hold and the wait-ceiling export stay, because the driver uses them.
- [ ] `spawn_engine` takes `<branch> <worktree> <log_path> [fresh]`: its resume arguments only fed the prompts. Update every caller — `launch_run`, `resume_parked_run`, both launches of `resume_paused_run`, the stall watchdog's restart, `job_auto_resume` and the three arms of `run_job`. Only `launch_run` and a job started with resume `none` pass `fresh`, as today. Keep every registry write around those calls, `resumed_for_index`, `resume_kind` and `pause_note_stale` included: the exit classification, the park-loop guard and the job's pause-note decision read them.
- [ ] `planning_driver_ready` no longer asks a round for `commands/branch-start-user-review-fix-autonomous.md`, which only the engine session read; no module of `devscene-flow-host/src/` opens it. Drop it from the fixture helper's plugin files too, and correct the helper's comments that name the engine session, `session_exec` or the launch prompt.
- [ ] Tests:
  - Replace Task 1's leftover cases with one case per engine for a ledger-entry answer, fresh, resumed and in a job: one driver call, no agent session, `failed`, one `failed` notification locally, and a log line quoting the answer. A job relaunches such a run as it does after any failed drive.
  - Rename the `done` case to `a hand-off of next: done archives the consumed pair, and the watcher starts no session`, which `docs/watcher.md` cites after Task 14.
  - Delete the prompt constants and the literal check against the user-review command.
  - `watcher-refused-launch.test.mjs`: the three argument cases now assert that no resumed refusal passes `fresh`, and still that `resume_kind` is kept.

**Verification:**

- `cli/test/watcher-planning-driver.test.mjs` and `cli/test/watcher-refused-launch.test.mjs` pass, Task 1's vector and environment assertions unchanged.
- `grep -nE 'ENGINE_COMMAND|launch_prompt|handoff_prompt|session_exec|engine_pipeline|session_flags_lead|THE RUN DRIVER STARTED' cli/templates/scripts/autonomous-watcher.sh` finds hits in comments only, each owned by Task 3.
- The one place the agent CLI's name is passed on is the driver's call, after `--`.
- `bash -n cli/templates/scripts/autonomous-watcher.sh` exits 0.

**Deviations from plan:**

- The direct `bash -n cli/templates/scripts/autonomous-watcher.sh` call was refused by the permission mode ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"). The claim rests on `bash scripts/typecheck.sh`, whose `check-shell-parse` step reported 134 files checked with `/bin/bash` 3.2.57 and 0 failed, and on the two suites, which source the written script.
- The comment above `spawn_engine` was changed where it names argument positions, with the signature, so that Task 3 does not start from a false one. The rest of that block stays Task 3's.
