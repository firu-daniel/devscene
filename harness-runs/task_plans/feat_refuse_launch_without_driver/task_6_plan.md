### Task 6 — Refuse a launch whose driver cannot start, and complete a finished task run without a session

**Goal:** in the watcher, a launch or resume whose run driver cannot start runs no agent session, is recorded `failed`, and names the cause and its remedy in its one notification and its log line. A task run whose ledger is finished, with nothing left to do, ends `completed` with no session.

**Depends on:** Tasks 1 to 5, which moved every other launching suite to a driver that starts.

**Where this task stops.** It records why a launch was refused in a new registry field, `launch_refused`. Task 7 reads that field to resume the run, adds the resume hint to the notification, and protects the record. Leave these in place for a later branch: `engine_pipeline`, `session_exec`, the prompts `spawn_engine` builds, and the driver's hand-off at a ledger entry with its session.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/watcher-planning-driver.test.mjs`

**Work:**

- [ ] `planning_driver_ready` gets three answers: `0` the driver can start, `1` it cannot, with the reason, `2` nothing is left to do.
  - For a `task` run with a ledger, judge the ledger right after the configuration read, before the environment and the plugin. An unreadable ledger answers `1`. A ledger for which today's test finds nothing pending answers `2`: a run with nothing to do needs no driver. Keep that test's conditions exactly as they are.
  - Each reason ends with its remedy, so that no remedy sends the user to a command that refuses:

    | Cause | Remedy named |
    |---|---|
    | the main checkout's `devscene.config.json` cannot be read | repair that file, by its path |
    | docs engine, the run copy's `devscene.config.json` cannot be read | repair that file, by its path, and commit the change on the run's branch |
    | docs engine, `phases.docs` is not `true` in the main checkout or in the run copy | set it to `true` in each file where it is still off, each by its path; the run copy's change is committed on the run's branch |
    | `hr_flow_host_missing` returns 2 | `npx devscene init --upgrade`, as today |
    | it returns 1 | `bash <watcher dir>/flow-host-provision.sh` outside the sandbox, as today; when `uv` is not on `PATH`, install `uv` first |
    | the plugin's runtime root does not resolve | `claude plugin install` with the library's `HR_PLUGIN_KEY` |
    | a plugin file is not readable | the file's path, and `claude plugin update` with that key |
    | the task ledger is unreadable | the ledger's absolute path in the run copy, and to restore it from the branch's last good commit |
    | the engine is none of the three | the registry file and the branch whose `engine` to correct |
  - A docs launch is ready only when `phases.docs` is `true` in both files. Today's check reads the main checkout alone, but the driver reads the run copy (`devscene-flow-host/src/devscene_flow_host/host/next_catalog_entry.py` → `NextCatalogEntry._next`), a clone of the default branch that an edit in the main checkout does not reach. Read the run copy's file as it is on disk, as the driver does, and in a subshell: `hr_config_load` keeps one root per process, so a bare read would replace the main checkout's configuration for the rest of the pass. In a job the two are one file: name it once, its change committed and pushed to the run's branch.
- [ ] `spawn_engine` asks for readiness as soon as the run copy's state directory and the engine are known: before the main checkout's state directory, the profile and the environment names are read, so that an unreadable configuration is reported as this refusal. On `1` it refuses through `spawn_refuse` and returns 1. On `2` it launches the subshell as usual, but that subshell runs neither the driver nor a session, writes no work interval, scans no log and records no analytics; it calls `classify_run_exit` with `0`, which finds the finished ledger, archives what it archives today and notifies `completed`. One log line says that nothing is left to do.
- [ ] `spawn_refused` writes `launch_refused` in the same write as `status failed`: the reason after a driver refusal, empty after any other refusal. Carry the difference from `spawn_engine` beside `SPAWN_REFUSAL`, reset at the start of every call. `launch_run` and `run_job` clear the field with their other resets. Document it in the registry's field list: who writes it, who clears it, and that it marks a launch refused because the driver could not start.
- [ ] Rewrite the header's READY bullet, which now asks `phases.docs` of both the main checkout and the run copy, the comments on `spawn_engine`, `planning_driver_ready` and `driver_stop_kind`, and the `run driver` REPRO entry, which now ends in a refused launch when `plugin.json` is missing. Extend the JOB MODE statement of what is not retried with this refusal; `run_job` already stops on any `SPAWN_REFUSAL`, so its code needs no change. Keep the header's words `one detached subshell running one headless engine session`, which `ARCHITECTURE.md` quotes.
- [ ] `watcher-planning-driver.test.mjs`: turn every case that expected one engine session and a `planning driver off` line into a refused launch, asserting no `uv` driver call, no session, `failed` with an empty pid, exactly one `failed` notification, and the cause and remedy in both that notification and the one `not launching` line. Cover all three engines, a fresh launch, a pause resume and a park resume, and a job for each engine: `job: failed stop`, no relaunch, the reason in the bundle's `detail`. Cover each row of the table. For `phases.docs`, cover both files off (both named), only the main checkout off, and only the run copy off (each time only the file still off is named), and a job, which names its one file once. The suite's local fixture uses the main checkout as the run copy, so these local cases need a run copy of their own. Cover the finished ledger: `completed`, one notification, neither driver nor session, also with the driver's environment missing. The cases that asserted `the off reason is the watcher's literal` and the manifest of a launch without a driver go, because what they covered is gone.

**Verification:**

- `watcher-planning-driver.test.mjs` passes, its ready, park, pause, stop, budget, held-push and hand-off cases unchanged.
- `grep -n 'planning driver off' cli/templates/scripts/autonomous-watcher.sh` has no hits.
- After a refused park resume, the answered pair is still at the top level of the clarification directory and `resumed_for_index` still names it.
- The kill switch, the cap, the usage hold and the machine lane are still asked before `spawn_engine`, and no code of the stall watchdog or the usage gate changed.

**Deviations from plan:**

- `run_state_dir` already fails when the main checkout's `devscene.config.json` cannot be read, so asking for readiness after it could never report that cause. `spawn_engine` now lets that one failure through to `planning_driver_ready`, which refuses on the configuration first. `launch_run`, `resume_parked_run` and `resume_paused_run` still run `run_state_dir` themselves before `spawn_engine`, so in a whole pass an unreadable main configuration keeps their existing outcome: the record is left as it was. The suite covers this cause by calling `spawn_engine` directly.
- `spawn_engine` clears `stall_killing` before it launches the subshell of a run with nothing left to do. The subshell classifies at once, and `check_stalled_runs` lowers the marker only after the spawn, so the record would otherwise stay `running` with a dead pid and be healed to `failed`. No code of the watchdog changed.
- The header's REPRO list gained one paragraph ahead of `a launch`: every entry that launches now needs a driver that starts.
- The conditions that decide "nothing pending" are kept exactly, and they are wider than "finished". With `E` the one open entry, or with a finished user-review ledger under a `task` run, the launch answers `2` and `classify_run_exit` records `paused` / `unfinished`, where an engine session used to run. Each resume repeats that.
- **Evidence downgrade:** the single-file run of `watcher-planning-driver.test.mjs` passed the tool's 600 s limit and was moved to the background, so it is not reported as a pass. The output it had returned by then held no `not ok` line. The suite runs again in the Run gates phase.
