### Task 14 — Describe the driver as standard in the watcher document

**Goal:** `docs/watcher.md` describes the run driver as the first step of every headless run, with no switch.

**Depends on:** Task 6, which removed the switch from `autonomous-watcher.sh` and renamed its header section to `EVERY HEADLESS RUN TAKES THE RUN DRIVER.`

**What other tasks take from here.** Tasks 15, 17 and 18 link to this document's section under its new heading, exactly `### Script-driven planning`. Task 15 also deletes the `execution.scriptDrivenPlanning` row of `docs/config.md` §5, whose long text on what the driver runs must have a home here first.

**The facts to write from.** Every launch and resume of the task, user-review and docs engines, local or in a job, takes the driver when it is ready. The readiness conditions are unchanged except that the setting is gone. A launch that is not ready logs one `planning driver off for '<branch>': <reason>` line and goes to an engine session. The reasons keep their text; the one for a configuration the watcher cannot read is `devscene.config.json could not be read`. A flow started from a terminal never uses the driver.

### Targets

- `docs/watcher.md`

**Work:**

- [ ] Rename the heading `### Script-driven planning (opt-in pilot)` to `### Script-driven planning`, and update both links to it inside this document: the `paused` row of the outcomes table, and the policy-knobs paragraph, which should now say that the driver has no tunable and no switch.
- [ ] The section's opening: address the reader of any headless run, cite the watcher header by its new name, and rewrite **Where it runs, by execution mode.** without the switch. Delete **The switch**, its fenced `config set` command and the paragraph after it.
- [ ] **When a launch takes it.**: drop *"the key is `true`"* and *"A key that is on but fails any of these"*. Keep every other condition, the fenced log line and the list of reasons, and add the reason for an unreadable configuration.
- [ ] The other mentions: the `run-summary.sh` row (*"on a run without the driver"*), **Node sessions, and the run's time.** (*"With script-driven planning on"*) and the `graph-hash` passage (*"wrote with the pilot off"*). In each, the case that remains is a driver that could not start.
- [ ] Read the `execution.scriptDrivenPlanning` row of `docs/config.md` §5. Where it states a rule about what the driver runs, or when an engine session takes over, that is in neither this section nor `docs/flow-graph-walker.md`, add that rule here. Do not edit `docs/config.md`.

**Verification:**

- `git grep -n -i "scriptDrivenPlanning\|pilot\|the switch\|key is .true." -- docs/watcher.md` shows nothing about the driver.
- Each off reason in the section matches a `PLANNING_DRIVER_OFF_REASON` in `cli/templates/scripts/autonomous-watcher.sh`, and none is missing.
- The sequences for a task run, a user-review round and a docs catalog run keep their steps and their order.
