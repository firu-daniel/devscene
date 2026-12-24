### Task 16 — Bring the docs command and the flow document in line

**Goal:** Have the docs catalog command and the plugin's flow document agree that such a run ends with its own section of the run summary.

**Depends on:** Task 15, which adds `## The run's section of the run summary` to `plugin/instructions/docs_orchestration_instructions_autonomous.md`: the engine session writes the section with `run-summary.sh write-docs <branch>`, commits and pushes it, and closes with it.

### Targets

- `plugin/commands/branch-start-docs-autonomous.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `branch-start-docs-autonomous.md` → `## Steps`, step 5: add the run's section of the run summary to the parenthesis naming what the orchestration file is canonical for. Add nothing else to the steps: the loop file owns the work.
- [ ] The same file's `<scripts_dir>` row says which scripts the command names and that it invokes neither. Leave it as it is, since the new call is in the loop file.
- [ ] `AUTONOMOUS_FLOW.md`, the **Documentation entry point and its standalone loop** row: after the `INDEX`, the run driver commits the run's section of the run summary, then runs the end-of-run checks; on a run without the driver the engine session writes the section.
- [ ] `AUTONOMOUS_FLOW.md`, the **Run summary file** row: add the docs loop's section as its third canonical source.

**Verification:**

- Every cited heading exists in the cited file, spelled the same.
