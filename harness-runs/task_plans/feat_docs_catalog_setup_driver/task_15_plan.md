### Task 15 — Document the driven start of a docs catalog run

**Goal:** Tell an operator what the driver does in a docs catalog run and where the engine session takes over, and record the decisions behind it.

**Depends on:** Task 12, the last behaviour change, and Task 10, which puts the skip in `plugin/commands/branch-start-docs-autonomous.md`. The behaviour to document:

- With `execution.scriptDrivenPlanning` and `phases.docs` on, every headless launch and resume runs `devscene-run-driver --engine docs` first, locally and in a job. It walks `flows/docs_catalog_setup.graph.json`, narrated `[setup-drive] `.
- It checks the checklist, screens it with one `prompt-injection-reviewer` session, commits an edit that passed, and hands off with `next: checklist`, even when no entry is open. The session's prompt carries `THE RUN DRIVER STARTED THIS DOCS RUN`.
- An unsafe checklist parks the run, and so does a screen that cannot be completed. An answer to either has the checklist screened again.
- A missing checklist ends the run as `failed`, with `no docs checklist at <path>` in its log and no question.
- It writes no ledger, observations file or graph hash, and runs no end-of-run check. An interrupted start is made again from the beginning, and a changed graph never parks it.
- With `phases.docs` off the driver is not used, and the log gives the reason `phases.docs is not true`.

### Targets

- `docs/watcher.md`
- `docs/flow-graph-walker.md`
- `docs/instruction-files.md`
- `docs/remote-execution.md`

**Work:**

- [ ] In `docs/watcher.md`: add the graph's row to the table under `## 2. The scripts`. Under `### Script-driven planning (opt-in pilot)`, replace *"A docs run never takes it"*, add the engine's conditions to **When a launch takes it.**, correct the off reason for an unknown engine, and add a short **The sequence for a docs catalog run.** after the round's. Add `next: checklist` to the exit table, and `docs run start` where the overload notification's wording is given. State that a finished checklist is `completed` whatever checks are configured.
- [ ] In `docs/flow-graph-walker.md`, add `### The start of a docs catalog run` at the end of `## 5. The two drivers`, as a decision dated by this branch. Give each decision its reason: a graph of its own; passed contents kept in memory for one drive, because there is no ledger; every launch from the graph's start; no graph-change gate; a missing checklist as a fault; the fixed hand-off word; no observations file. Close with a **Not yet run.** paragraph naming the suites that hold the behaviour, and correct the entry that lists which engines the driver starts.
- [ ] In `docs/instruction-files.md`, add `cli/templates/scripts/flows/docs_catalog_setup.graph.json` to the citers of `plugin/instructions/prompt_injection_screen.md`. Do not cite a copy under `scripts/flows/`: this repository's own copy does not exist until the re-render after the merge. Under `### The docs-catalog loop`, note that the watcher's hand-off sentence and the command's paragraph quote the same literal, so a rename is an edit to both.
- [ ] In `docs/remote-execution.md`, add the docs engine to the sentence saying which engines a job's launch drives.

**Verification:**

- `grep -nE "docs run never|not 'task' or 'user_review'" docs/watcher.md` finds nothing.
- Every file, symbol and test the new text names exists, and each statement matches the behaviour listed above.
- `docs/flow-graph-walker.md` states no measured figure for the new start, since no real run has made one.
