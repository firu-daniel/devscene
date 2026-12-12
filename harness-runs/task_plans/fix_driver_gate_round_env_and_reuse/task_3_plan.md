### Task 3 — Say in the plugin that a state-directory commit leaves a verdict reusable

**Goal:** Correct the five plugin sentences that say a finished gate run is reused only on the same commit.

**Depends on:** Task 1, which makes `run-test-suite.sh` reuse a label's finished verdict while nothing outside the state directory has changed since that run, commits to the state directory included. The gate launcher answers through the same script. The script's header comment `ONE RUN PER LABEL` owns the rule; these files point at it and do not restate its cases.

**Where this layer stops.** Prose in four instruction files. No step, command, outcome or verdict changes, and no file under `cli/` or `docs/` is edited here.

### Targets

- `plugin/instructions/plan_orchestration_instructions_core.md` — `### G.1 Run the gates`, step 2, twice.
- `plugin/instructions/code_review_instructions.md` — the bullet opening *"The command starts both gates detached"*.
- `plugin/instructions/code_review_fixes_instructions.md` — the same bullet.
- `plugin/instructions/user_review_fixes_instructions.md` — the same bullet.

**Work:**

- [ ] `plan_orchestration_instructions_core.md`, the `pending` bullet: change *"or had already finished on this commit"* to say the round's gates had already finished with nothing outside the state directory changed since.
- [ ] `plan_orchestration_instructions_core.md`, the run-form paragraph: change *"Where a run of this label already finished on the commit this checkout is at, with nothing it reads changed since"* to *"Where a run of this label already finished and nothing outside the state directory has changed since"*. Keep the sentence's pointer to `ONE RUN PER LABEL`.
- [ ] The three other files: change *"when a run of its label already finished on this commit with nothing it reads changed since"* to *"when a run of its label already finished and nothing outside the state directory has changed since"*, in the same words in all three. Keep the pointer.
- [ ] Leave the driver paragraph of `## Phase G — Run gates` and G.0's log-path pointer as they are. Both stay true.

**Verification:**

- `git grep -nE "finished on (this|the) commit" -- plugin` prints nothing.
- `git grep -n "nothing outside the state directory" -- plugin/instructions` lists each of the four target files.
- `git diff --stat` touches only the four target files.
