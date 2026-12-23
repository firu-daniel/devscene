### Task 17 — Update the configuration reference and the schema

**Goal:** The two keys an adopter sets, `execution.scriptDrivenPlanning` and `endOfRunChecks`, are described with what they now do for a docs catalog run, in `docs/config.md` and in the schema alike.

**Depends on:** Tasks 1, 2 and 9, whose behaviour this describes, and Task 3, which updated the same keys' comments in `cli/src/config/model.ts`.

**What is true now.** In a docs catalog run with `phases.docs` on, the run driver checks and screens the checklist, has every open entry written, reviewed, revised at most three times and committed with its box ticked, the `INDEX` last, then applies the configured `endOfRunChecks`, and no engine session starts. An entry that cannot be written or committed, and a final entry that is not the `INDEX`, keeps its box open and ends the run; the next launch tries it again. A docs catalog run an engine session runs gets no end-of-run checks.

### Targets

- `docs/config.md`
- `schemas/devscene.config.schema.json` — `description` texts only.

**Work:**

- [ ] `config.md`, the `execution.scriptDrivenPlanning` row: replace the sentences on a docs catalog run, from *"In a docs catalog run, where `phases.docs` is on"* to *"without the `endOfRunChecks`"*, and add such a run to the row's closing sentence on when the checks are applied.
- [ ] `config.md`, the `endOfRunChecks` row and the paragraph **What an `endOfRunChecks` entry's scripts must do.**: the checks apply to a task run, a user-review round or a docs catalog run that the run driver finishes. Take the docs catalog run off the list of runs that get none, and keep there one that an engine session runs.
- [ ] The schema: make the same change in `scriptDrivenPlanning`'s `description`, and in `endOfRunChecks`' where it lists the runs that apply the checks. Change no type, default, pattern or key.

**Verification:**

- `git diff` of the schema touches `description` values only, and the file is still valid JSON.
- The two files and the comments in `cli/src/config/model.ts` say the same about a docs catalog run.
