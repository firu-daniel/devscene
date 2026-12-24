### Task 4 — Restate what the harness's push does with a workflow edit in the conventions writer

**Goal:** the rule `conventions-writer` writes into an adopter's conventions document says what a run now does with a workflow change that reaches the push.

**Background for the implementer, not text for the file.** After this branch no unattended push sends a change under the root `.github/workflows/`, as before. A local run now parks and asks the owner to push the commits by hand, then continues once answered. A run in a GitHub job still ends as failed.

### Targets

- `plugin/agents/conventions-writer.md` — `## The document` → the bullet **The workflow-edit rule, in the document that owns `.github/workflows/`.**

**Work:**

- [ ] In that bullet, replace the clause *"the harness's push refuses one in every unattended run, local or in a job, and the run fails."* with one that states three things and no more: the harness's push sends none in any unattended run; a local run parks for the owner to push those commits by hand; in a job the run fails. Leave the rest of the bullet as it is, its label, the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` provenance and the words *parks*, *clarification question* and *branch tip* included.

**Verification:**

- `git diff` shows that one clause changed and nothing else in the file.
- `git grep -n "the harness's push refuses" -- plugin` prints nothing.
