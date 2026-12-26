### Task 14 — Take the docs phase out of the orchestration instructions

**Goal:** `plan_orchestration_instructions_autonomous.md` and the ledger's module no longer give the session of a typed task run any step of the documentation phase, and still give it all it needs for the interactive tests, the closing steps, and the observations about what went wrong in that phase.

**Depends on:** Task 13, by which `plugin/commands/branch-start-plan-autonomous.md` sends the session here at `E`, and again at the first open entry after `Dd`. What the session finds the second time: `G` and `Dd` resolved, every document committed or skipped, no question of the phase open. The flow host printed what went wrong as `note:` lines and wrote no observations file.

**Where this task stops.** `docs_phase_instructions.md` and the user-review files do not change: that flow's session runs the phase from them, and both docs graphs cut their prompts from the first.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] The fork's opening: the gates and the documentation phase are the flow host's, and Phase D starts at the first open entry after `Dd`. `## Override H` goes, with the `<docs_root>` row nothing else uses. The other overrides keep their letters.
- [ ] `## Override G` flips four Phase D entries, `Ds` to `D`, and never `Dd`. `### Override E` loses its exception, since no commit of this fork uses the plain form any more.
- [ ] `## Override I`: the bullet on `note:` lines covers the calls that ran the documentation phase. A new bullet takes what went wrong there from committed files too, so that a session which did not see those calls still records it, one `silent-failure` entry each, outside the module's cap of five:
  - each `[-]` entry under `## Survey — task` in `<state_dir>/docs_catalog/<branch>_doc_targets.md`, with its cause, but for a cause that opens `moved to `;
  - each line of `<state_dir>/docs_catalog/needs_review.md` that names this branch;
  - `Dd` at `[x]` with no `## Survey — task` section in that list: no survey was recorded.
- [ ] `## Autonomous-fork commit points`: in a task run the target list, the documents and the flip of `Dd` are one point, made by the flow host. The user-review flow's list gains the point it has shared until now, with its citation of `docs_phase_instructions.md` → `## Loop`. The closing paragraph's exception on free-form commits speaks of that flow and the docs flow alone.
- [ ] `autonomous_pause_and_ledger.md`: in §1.5 the orchestrator's row is `E` and `Ds` to `D`, and `G` and `Dd` are resolved before the session reads the ledger for Phase D. In §1.6 a fork flips `R5d` alone among the docs entries. Correct any other sentence there that gives a task run's session `Dd`.

**Verification:**

- No line of either file has a typed task run's session survey, dispatch `docs-writer` or `docs-reviewer`, write the target list, commit a document or flip `Dd`.
- `git grep -n "Override H" -- plugin` finds the user-review fork and texts about it, and `plugin/docs/AUTONOMOUS_FLOW.md`, which Task 15 changes.
- Followed literally, `## Override I` records a skipped document in a session started after the phase was over, and does not repeat one a driver section already reports.
- Every heading of the two files that another plugin file or a test under `cli/test/` cites is unchanged.
- The tree guards these files select pass, each run through the single-file command.
