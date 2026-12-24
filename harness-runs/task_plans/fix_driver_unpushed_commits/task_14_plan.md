### Task 14 — Document what a run does with a workflow change, locally and in a job

**Goal:** an operator reading `docs/` learns that a local run with a workflow change parks, what to do then, and that the same change ends a run in a GitHub job.

**Depends on:** Tasks 1 to 9. The behaviour to document, to be checked against the code before writing:
- No unattended push sends a commit that changes a file under the repository root's `.github/workflows/`.
- **A local run**, of any of the three engines, parks with a question that names the files. You push the branch by hand, then answer. The run checks the remote and continues where it stopped. If the commits are still not there it asks again and pushes nothing. A run never ends as completed while such commits are unpushed. STOP, the kill switch and PAUSE stop such a run as they stop any other.
- **A run in a GitHub job** ends as `failed`, and its reason names the files. Nobody can push from the job's checkout, and its unpushed commits are gone when it ends.
- A commit carrying a credential, or one that cannot be checked for one, still fails the run at once in both.
- An engine session's own pushes, and an agent's, are still refused and fail the run.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/cli.md`
- `docs/github-issue-trigger.md`
- `docs/github-run-control.md`

**Work:**

- [ ] `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`: add one paragraph, **A change to a workflow file parks a local run.**, the one full description of the local behaviour, with `git push origin <branch>` alone in a fenced block. In `### Script-driven planning`, add the held push to what `stopped: park` can be, and to what the `held:` line can name.
- [ ] `docs/watcher.md` → step 7, **A refused push makes the run `failed`**: a workflow change is refused in a job and from an agent's own push, and held everywhere the driver, or the watcher after a driver stop, pushes in a local run. A driver stop over a finished ledger with such commits unpushed is `paused` / `unfinished`. In `## 2. The scripts`, give the `commit-on-branch.sh` row the `--hold-workflows` flag and the value `held`, and the `push-branch.sh` row its present callers and the refresh of a stale remote ref. Point to the new paragraph for the rest.
- [ ] `docs/remote-execution.md`: `### Upgrading`, **Workflow edits are supervised-only.**, and in `## 11. Security` both **A refused push, and where it shows.** and the bullet opening *"Workflow edits are supervised-only"*. State the job's outcome with the files named in the reason, and link the local one to `docs/watcher.md`. Keep the planned route, a step of its own that carries the exact change, as it is.
- [ ] `docs/cli.md` → **The excluded rule's `:*` accepts any argument**: the sentence saying a workflow change is refused and recorded in every unattended run becomes: no unattended run pushes one; it is held and the run parks locally, and refused and recorded in a job.
- [ ] `docs/github-issue-trigger.md` → **A task that edits `.github/workflows/*` cannot push that edit with the job's own token.** and `docs/github-run-control.md` step 9: correct the words that give a local run the job's outcome. Leave the rest.

**Verification:**

- Re-run the story index's `## Scope register` command: every line it prints lies in a site of the register, and no printed sentence says that a local run fails because the driver's push met a workflow change.
- Each command an adopter runs is alone in a fenced block, one per line.
- The documents describe present behaviour, with no sentence about what a run did before.
