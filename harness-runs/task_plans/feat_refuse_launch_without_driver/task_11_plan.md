### Task 11 — Document the refused launch and its recovery

**Goal:** the project's documentation says that a headless launch whose run driver cannot start fails, what the message names, and how the run is started again.

**Depends on:** Tasks 6, 7 and 9. What they do:

- A launch or resume whose driver cannot start runs no agent session, on each engine, locally and in a GitHub job. The record is `failed`, `watcher.log` has one `not launching '<branch>': <reason>` line, and one `failed` notification reads `not launched: <reason>`. Take the exact reasons, each with its remedy, from `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_ready`.
- A job does not retry it and ends `job: failed stop`, with the reason in the bundle's `detail`.
- Locally the registry field `launch_refused` holds the reason, and `/devscene:branch-resume <branch>` starts the run again where it stood, or from its beginning, with an answer given before the refusal still delivered. Resumed too early it is refused again and stays resumable. A file dropped for that branch meanwhile is rejected, and the cleanup sweep keeps its run copy.
- A task run resumed over a finished ledger with nothing left to do is `completed`, with neither driver nor session, even when the driver could not start.

### Targets

- `docs/watcher.md`
- `docs/flow-graph-walker.md`
- `docs/config.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`
- `docs/sandbox-record.md`
- `README.md`
- `ROADMAP.md`

**Work:**

- [ ] `docs/watcher.md`, §2 → `### Script-driven planning`: rewrite **Where it runs, by execution mode.** and **When a launch takes it.**, with its log line and every reason, to the refused launch and the finished ledger. In both sequences remove the engine session that ran in the driver's place, step 11 of the round's included, and what a docs run's engine session did. Add one short paragraph on recovery, with `/devscene:branch-resume <branch>` in a fenced block of its own.
- [ ] `docs/watcher.md`, elsewhere: step 3's guards and step 6 of §1, the `failed` row of the status table, `run-summary.sh`'s callers in the script table, the sentence in §3 that only parked or paused runs are re-launched, and §4 on what a `RESUME` resumes. Where a sentence is about any engine session, such as the wait ceiling, leave it.
- [ ] `docs/flow-graph-walker.md`: add a dated entry, `**Decision 2026-12-24 (`feat_refuse_launch_without_driver`).**`, under a heading of its own at the end of §5, giving each decision with its reason: no fallback, resumable once fixed, the docs phase and the unreadable ledger as refusals too, the ledger judged before the environment. List what it supersedes, among them **What stays.** in `### Which runs when`. Mark that bullet as superseded the way the document already marks others, and leave every other dated entry as it is.
- [ ] `docs/config.md` (the `endOfRunChecks` row and its section, **A removed setting.**), `docs/instruction-files.md` (the three sentences opening *"Where the driver could not start"*, and the one on who commits a docs run's section) and `docs/sandbox-record.md` (the caller that acts on `in-session`): remove the engine session of a launch without a driver. A flow started from a terminal keeps its place.
- [ ] `docs/remote-execution.md`: the lifecycle step that launches the run, the driver paragraph, and `### API errors`, which gains this refusal among the failures a job does not retry. `README.md`: the sentence on the driver that cannot start. `ROADMAP.md`: the script-driven row, where what is left is removing the engine session's code and text that no launch reaches.

**Verification:**

- For every row of the story index's `## Scope register` this task owns, the file no longer says that a run goes to an engine session when the driver cannot start, and `docs/watcher.md` says how to recover.
- Re-run the register's derivation entries A and C: every file they list is a row of the register.
- Each reason quoted in `docs/watcher.md` matches the watcher's text, and every command an adopter is meant to run stands in a fenced block, one per line.
- No dated entry of `docs/flow-graph-walker.md` lost text.

**Deviations from plan:**

- `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** is renamed **The sequence for a task run.** Dated entries of `docs/flow-graph-walker.md` cite the old name and keep their text; the new dated entry says how to read the citation.
- `docs/watcher.md` changed in two places the plan does not list: the per-run profile's live statuses, which now include a refused launch, and the graph-hash sentence that named an engine session of a launch without a driver.
- `docs/sandbox-record.md`: no terminal session is named in place of the engine session, because `<gate_launcher>` is `none` for a flow started from a terminal, so the run driver is the launcher's only caller.
- **Assumption:** the reasons the task prompt does not record (no fallback, no retry in a job, the ledger judged before the environment) are written in the dated entry from what the code does; reversible, they are prose in one entry.
