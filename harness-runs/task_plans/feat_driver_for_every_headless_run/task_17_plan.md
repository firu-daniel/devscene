### Task 17 — Describe the driver as standard for GitHub jobs

**Goal:** `docs/remote-execution.md` says that every GitHub Actions job starts its run with the run driver, on the same terms as a local run.

**Depends on:** Task 6, which removed the setting from the watcher, and Task 14, which renamed the section this document links to: `docs/watcher.md` → `### Script-driven planning`, formerly `### Script-driven planning (opt-in pilot)`.

**The facts to write from.** A job launches through the same code as a local run. It takes the driver when it is ready, and otherwise logs one `planning driver off for '<branch>': <reason>` line and starts an engine session. No setting in the branch's configuration changes that. No job of an earlier branch was measured on a real runner, and this branch measures none either.

### Targets

- `docs/remote-execution.md`

**Work:**

- [ ] §3, `### Script-driven planning`: the opening sentence takes the driver *"with `execution.scriptDrivenPlanning` `true` in the job's checkout of the run's branch"*. Drop the condition and correct the link's heading text. Keep the rest of the paragraph.
- [ ] The same paragraph, **Not measured on a real runner:** keep the statement, and say *the driver* instead of *the pilot*.
- [ ] The table of facts not measured, the row on a planning node session in a job: it says no job has run with the setting on, and that turning the key off restores the orchestrated launch. Keep that it is not measured. Replace the fallback with what is left: a failing node parks the run, and there is no setting to turn the driver off.

**Verification:**

- `git grep -n -i "scriptDrivenPlanning\|opt-in pilot\|the pilot" -- docs/remote-execution.md` prints nothing.
- Every link to `docs/watcher.md` in the edited passages names a heading that exists there.
