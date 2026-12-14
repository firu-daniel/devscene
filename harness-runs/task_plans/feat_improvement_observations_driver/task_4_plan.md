### Task 4 — Give the observations module its driver path

**Goal:** Make `improvement_observations_instructions.md` state once what the run driver does, and what an engine session does on a run the driver started.

**What the driver does**, which the module must describe. These are the behaviours Tasks 8 to 20 build.

- It creates the file at the start of the run and adds each observation when it notices it, in every phase it drives. It commits the file when the drive ends, however it ends. No agent writes or edits the file on this path.
- Its sections are headed `# Run driver — <UTC ISO-8601 time>`. The file ends on the label `# Task run (Phase D)`.
- It owns the ledger entry `Do` when it reaches it: after `Ds` is resolved it writes the closing observations, commits them with `Do` ticked, and hands off at `Dc`.
- Its closing step reports six conditions, one entry each, and only when they occur:
  1. a unit that needed three or more review rounds, the count only;
  2. a phase or reviewer that changed nothing;
  3. work redone after a resume, recorded when the drive resumes;
  4. commits that changed only an index;
  5. units closed without a fix;
  6. the conventions documents the plan writer reported as stale or missing, recorded when its return arrives.
- It leaves out three things that need judgement: two reviewers raising the same finding, the same kind of defect across several units, and whether a later round's findings were new or raised again.
- A failed write or commit is logged and `Do` is still ticked.

**Where this task stops.** The task fork's Override I and the entry command are Task 5's. The user-review engine runs the step as today, and no text about it changes meaning.

### Targets

- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] **A new section, `## The script-driven path — what the run driver writes`,** after `## Where it runs & the non-blocking rule`. It states the behaviours above and one rule for the engine session: **`Do` resolved** — write no observation, skip this whole step and every passage that retains for it; **`Do` open** — run the step as this file states, appending under the closing label. It adds no reason the session does not act on.
- [ ] **`## Where it runs & the non-blocking rule`.** **One write per run** binds the engine session; point to the new section for the driver. In **Skip the whole step**, the reasoning for a tracked file now covers any driver run, not a planning run only, and no sentence says the driver commits only before Phase D.
- [ ] **`## Where it is written`, *"A later round of the same branch appends"*.** Replace the description of the driver's blocks and flushes with the new heading and a pointer to the new section. Keep the label's literal, `# Task run (Phase D)`, and the rule that an entry under a label runs to the next `#` label.
- [ ] **The trip-wire table and `## Dispositioned units`.** Each stays the engine session's. Add one sentence to the trip-wire section saying that the driver's closing step applies the new section's list instead.

**Verification:**

- `git grep -n -i -e "Script-driven planning —" -e "driver flush" -- plugin/instructions/improvement_observations_instructions.md` prints nothing.
- Read as an engine session that enters at `Dc` with `Do` `[x]`: nothing in the file asks it to write, commit or flip anything.
- Read as an engine session that enters at `Dd` with `Do` `[ ]`: every step of today's procedure still applies.
- The headings other files cite are byte-identical: `## What the orchestrator may log — rules`, `## Where it is written`, `## The entry format`, `## Commit mechanics`, and the bullet title **Retained during the run, written at the end.**
