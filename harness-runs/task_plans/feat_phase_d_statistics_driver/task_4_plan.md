### Task 4 — State the driver's statistics step in the core's Phase D and the flow document

**Goal:** Make the core's D.1 readable by the run driver, let the Done summary state statistics this session did not write, and describe the new hand-off.

**Depends on:** Task 3, which defines the entries this text names: `Dd` docs, `Ds` statistics, `Do` observations, `Dc` digest, `D` completion check and Done summary. A step's entry is `[x]` once it wrote its artifact, had nothing to write, or failed and logged why.

**Where this task stops.** The core is shared with the semi-autonomous flow, which keeps no ledger, so no unconditional rule here may depend on one. The task fork's flips are Task 5's.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] **D.1's one fenced block.** The run driver cuts its prompt from the fenced blocks under `### D.1 Write the first branch-statistics file (pre-user-review)` and needs exactly one. Turn the heartbeat's fenced block into inline code in the preceding sentence, as G.2 does: `[D · statistics] → statistics-plan-writer  (#<total_dispatches>)`. The heading and the prompt block stay byte for byte.
- [ ] **The driver paragraph.** At the head of `## Phase D — Done`, in the manner of the Phase G paragraph: on the opt-in script-driven planning path the run driver walks `<scripts_dir>/flows/task_branch_statistics.graph.json` once `G` and `Dd` are resolved. It dispatches D.1's prompt, commits and pushes the file with `Ds` ticked in the same commit, and ticks `Ds` alone, with the cause in its log, when the writer reports `not_written`, its return keeps failing the check, or the commit is refused. It parks for none of those. The paragraph then separates the two hand-offs:
  - `Dd` still open, as it is after the gates when `phases.docs` is on: the driver hands off at `Dd` before it writes any statistics. The engine session runs the docs phase, then D.1 itself if `Ds` is still open.
  - `Dd` resolved: the driver runs the statistics step, and the engine session enters at `Do`.

  On this path the session skips D.1 exactly when `Ds` is already resolved. Scope that condition to the script-driven path, so that it does not bind the semi-autonomous flow, which keeps no ledger and always runs D.1.
- [ ] **The Done summary's statistics bullet** (D.2), with three arms:
  - This session ran D.1 and it was written: the rate and path from that return, as today.
  - This session did not run D.1 and `git ls-files` prints `<state_dir>/branch_statistics/<branch>/statistics.md`: that path, and the `success_rate` headline read from the file's `## Summary`.
  - Neither: say that no branch statistics were written, with the cause where this session holds it.

  Extend D.2's opening provenance rule so a figure may also be read from a committed artifact the bullet names. D.1's `not_written` arm then points to this third arm instead of skipping the bullet.
- [ ] **Phase G's paragraph.** In the paragraph opening *"On the opt-in script-driven planning path the run driver, `devscene-run-driver`, walks"*, the clause saying the engine session enters at Phase D after a `pass` now says the driver goes on to Phase D's statistics.
- [ ] **`AUTONOMOUS_FLOW.md`.** The *"Routing of the planning loop"* row gains the statistics graph after the Run gates graph, and `## Phase D — Done` in its citation list. **6. The closing phase (Phase D).** says each step has its own ledger entry in the task engine, so a finished step is never repeated on a resume.

**Verification:**

- Between the D.1 heading and the D.2 heading, `plan_orchestration_instructions_core.md` holds exactly one fenced block, the prompt.
- `grep -n "omit this bullet if D.1" plugin/instructions/plan_orchestration_instructions_core.md` prints nothing.
- Read as an engine session entering at `Dd` with `Ds` open, the driver paragraph has it run the docs phase and then D.1. Read as one entering at `Do` with `Ds` resolved, it has it skip D.1.
- Read as the semi-autonomous flow, which always runs D.1 in the same session and leaves the file uncommitted, D.2's first or third arm applies and nothing asks for a ledger.
