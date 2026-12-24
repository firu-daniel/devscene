### 1. In a GitHub job, the `phases.docs` remedy changes a branch the next run does not use

**File:** `cli/templates/scripts/autonomous-watcher.sh` (`planning_driver_docs_on`) — "then commit the change and push it to the run's branch"
**Class:** Wrong action from operative text
**Failure:** If an adopter follows a refused docs job's remedy, turns `phases.docs` on in the run's branch and starts a new run as `docs/remote-execution.md` directs, then the new run is refused again for the same cause.

In a job, `planning_driver_docs_on` refuses a docs catalog run with `phases.docs is not true in '<file>': set it to true there, then commit the change and push it to the run's branch '<branch>'`. No command resumes that failed run. `docs/remote-execution.md` → `### API errors` says to fix the cause, then start a new run under a new branch name, because a checklist dropped for an existing branch is refused. The watcher cuts a docs run's working copy fresh from the default branch (`process_inbox_file`, the docs arm: "a FRESH working copy off"). The change pushed to the old run's branch never reaches the new run, so `phases.docs` is still off there.

Confirmed by reading `planning_driver_docs_on`, `process_inbox_file` and `docs/remote-execution.md`; no job was run.

**Fix:** name the default branch in the job arm, the one under `if [ "$worktree" = "$MAIN_REPO" ]; then`:

```bash
    PLANNING_DRIVER_REFUSAL="phases.docs is not true in '$main_file': set it to true on the default branch, which a new run's branch is cut from"
```

Leave the other arms of the function as they are. Then make the same text change in the places that quote it:

- `cli/test/watcher-planning-driver.test.mjs`, the case "a docs job with phases.docs off". Set `reason` to `` `phases.docs is not true in '${f.dir}/devscene.config.json': set it to true on the default branch, which a new run's branch is cut from` `` and rename the case to "a docs job with phases.docs off: refused, naming its one file once and the default branch".
- `docs/watcher.md`, the table row "the same, in a job, where the two are one file". Its second cell becomes `` `phases.docs is not true in '<main>/devscene.config.json': set it to true on the default branch, which a new run's branch is cut from` ``.

This fix edits `cli/test/watcher-planning-driver.test.mjs`, so run that file alone with the single-file command.

**Deviations from plan:**

- Evidence downgrade — "run that file alone": `npm test --workspace cli -- test/watcher-planning-driver.test.mjs` passed the 600 s foreground limit and the tool layer moved it to the background, so it counts as not run, not as a pass. The claim rests on reading: the text `planning_driver_docs_on` sets in its job arm equals the case's `reason`, with `$main_file` the `${f.dir}/devscene.config.json` the case names. The Run gates phase's suite run verifies it.
