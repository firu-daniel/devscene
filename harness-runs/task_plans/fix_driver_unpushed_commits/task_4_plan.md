### Task 4 — Teach the conventions writer and `/devscene:branch-status` about a held workflow change

**Goal:** the rule `conventions-writer` writes into an adopter's conventions document says what a run now does with a workflow change that reaches the push, and `/devscene:branch-status` says what a run paused over a finished ledger with such commits unpushed is waiting for.

**Depends on:** Task 3. Over a finished ledger whose commits are held, its watcher logs a `paused (unfinished)` line containing `commits that change a workflow file are not pushed: the run driver answered 'stopped: <kind>'`. The command matches the literal `commits that change a workflow file are not pushed`.

**Background for the implementer, not text for the files.** After this branch no unattended push sends a change under the root `.github/workflows/`, as before. A local run now parks and asks the owner to push the commits by hand, then continues once answered. A run in a GitHub job still ends as failed. A STOP, the kill switch or a PAUSE can stop a local run before it parks; over a finished ledger the watcher then records the pause above. Its resume starts the run driver, which checks the remote first: it goes on when the commits are there, and otherwise parks with a question that names the files.

### Targets

- `plugin/agents/conventions-writer.md` — `## The document` → the bullet **The workflow-edit rule, in the document that owns `.github/workflows/`.**
- `plugin/commands/branch-status.md` — the bullet opening *"`pause_reason` `unfinished`: read the log lines below first"*

**Work:**

- [ ] In the `conventions-writer.md` bullet, replace the clause *"the harness's push refuses one in every unattended run, local or in a job, and the run fails."* with one that states three things and no more: the harness's push sends none in any unattended run; a local run parks for the owner to push those commits by hand; in a job the run fails. Leave the rest of the bullet as it is, its label, the `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE` provenance and the words *parks*, *clarification question* and *branch tip* included.
- [ ] In the `branch-status.md` bullet, add an arm right after the one matching `the end-of-run checks are still owed`, in the same form: otherwise, when that same newest line contains `commits that change a workflow file are not pushed`, say every entry is done, so there is no `[ ]` entry to name, that the branch's commits need a push by hand, and that the resume checks the remote and then goes on, or parks with a question naming the files when the commits are still not there. Change *"say one of five things"* to *"say one of six things"*. Leave the other arms and their order as they are.

**Verification:**

- `git diff` shows one clause changed in `conventions-writer.md`, the new arm and the count changed in `branch-status.md`, and nothing else in either file.
- `git grep -n "the harness's push refuses" -- plugin` prints nothing.
- `git grep -n "commits that change a workflow file are not pushed" -- plugin/commands/branch-status.md cli/templates/scripts/autonomous-watcher.sh` prints a line from each of the two files.
