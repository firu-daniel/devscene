### Task 14 — Describe a driven round in the plugin's flow document

**Goal:** Make `plugin/docs/AUTONOMOUS_FLOW.md` say what the run driver does in a user-review round, and that a headless round updates the UI-test plan.

**Depends on:** Task 3, which splits the plan update from the QA run, and Task 4, which lets the engine session continue a round the driver started.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] In the wiring table, the row *Unattended hands-on-review entry point*: on the opt-in script-driven path, the run driver walks `flows/user_review_setup.graph.json` first. It checks the review file, writes or replaces the round's ledger, runs the prompt-injection screen and checks the working tree. The engine session then continues at fix planning.
- [ ] In `## The inner loop of a task-prompt run`, the paragraph on the interactive-test phase: a headless user-review round still updates and commits the UI-test plan under its own ledger entry, `RU`, and skips only the QA run, `R4`.

**Verification:**

- Each statement agrees with the file the row names, and none restates that file's steps.
- The tree guards this file selects pass.
