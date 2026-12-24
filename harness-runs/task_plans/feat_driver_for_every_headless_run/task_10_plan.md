### Task 10 — Describe the driver as standard in the CLI and script READMEs

**Goal:** the two READMEs that describe the shipped scripts say that every headless run starts with the run driver.

**Depends on:** Task 6, which makes every headless launch take the driver when it is ready.

**The facts to write from.** Every headless launch and resume (task run, user-review round, docs catalog run), local or in a GitHub Actions job, starts with `devscene-run-driver`. An engine session runs only where the driver could not start (for example, its environment is not built) or handed the run over. No setting chooses between them. Do not mention the removed setting, and do not call the driver opt-in or a pilot.

### Targets

- `cli/README.md`
- `cli/templates/scripts/README.md`

**Work:**

- [ ] `cli/README.md`: the sentence on the run driver says the watcher launches it *"for the opt-in script-driven planning pilot"*. Say it launches it for every headless run.
- [ ] `cli/templates/scripts/README.md`: the passage opening *"On the opt-in script-driven planning path the watcher launches the run driver"* becomes a statement about every headless run. Keep the rest of the passage where it is still true.

**Verification:**

- `git grep -n -i "opt-in script-driven\|pilot\|scriptDrivenPlanning" -- cli/README.md cli/templates/scripts/README.md` prints nothing.
- `scripts/README.md` and every other file under this repository's own `scripts/` are unchanged.
