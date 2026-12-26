### 1. A typed run on a newly cut branch commits an abandoned run's observations as its own

**File:** `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py` (`_Call._observations_target`) — "record=planning_directory(logs / f"{self.branch}.log") / RECORD_FILENAME"; and `cli/templates/scripts/create-worktree.sh` with its self-adopted copy `scripts/create-worktree.sh`, at "pushed_tip="$cut_tip"", which cuts a new branch and leaves that record in place
**Class:** Wrong behaviour
**Failure:** If a user types `/devscene:branch-start-plan-autonomous` on a newly cut branch whose name an abandoned run used before, then the observations file committed at `Do` holds the abandoned run's entries and a false "Work was redone after a resume" entry.

This branch binds a typed task run's observations to `<stateDir>/autonomous_logs/<branch>.planning/observations.json` in the **main checkout**. The record is keyed by the branch name alone, so it outlives the run copy and the branch. It is emptied only when a commit of the observations lands, so a run given up before `Do` leaves its entries there. The next typed `run` under that name reads them (`host/observations.py` → `Observations.start`, `_read_record`), and the observations step writes and commits them.

The headless route guards against exactly this: `cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file` removes the record right after `create-worktree.sh` cut the branch ("The branch is new, so a record of uncommitted observations under its name"), and `cli/test/watcher-remote-dispatch.test.mjs` holds it ("What an abandoned run of the same branch name leaves once its copy and branch are deleted"). A typed run never passes through the watcher, so nothing removes the record. The docstring of `host/observations.py` still names the watcher as the one that handles the case. The task prompt asks for observations that "hold what a headless run would record of the same events"; here they differ. `docs/cli.md` does not mention the case.

It is reachable by an ordinary restart: a run is given up, its copy and branch are deleted, and the same branch name is cut again. The abandoned run may have been typed or headless.

**Proof.** A probe ran with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_stale_record.py`. It bound `Observations` with `users_checkout=True` over one main checkout and branch `feat_x`: first in a checkout "abandoned", where it added one entry, handed out one agent and called `suspend()`; then in a second, fresh repository, where it called `start()` and `release()`. The fresh checkout's `improvement_observations/feat_x.md` held:

```text
# Run driver — 2026-01-01T00:00:00Z

## Only the abandoned run saw this
...
# Run driver — 2026-01-20T00:00:00Z

## Work was redone after a resume
- **category:** flow-efficiency
- **evidence:** still running when the last drive was killed: plan_writer (task-plan-writer)
- **cost this run:** the uncommitted work is done again
```

That `create-worktree.sh` leaves the record in place was confirmed by reading the script; it was not run.

**Fix:** remove the record where a new branch is cut, and document the one case no script sees.

1. In `cli/templates/scripts/create-worktree.sh`, in the new-branch path at the end of the script, directly after the last `trap - EXIT HUP INT TERM` (the one that follows the mirror sync-out, never the one in the `--existing` block), insert:

   ```bash
   # The branch is new, so a record of uncommitted observations under its name is
   # an earlier run's, and a run of this branch would commit it as its own. The path
   # mirrors the flow host's host/node_sessions.py → planning_directory and
   # host/observations.py → RECORD_FILENAME.
   stale_observations="$regdir/$branch.planning/observations.json"
   if ! rm -f -- "$stale_observations"; then
     echo "create-worktree.sh: could not remove an earlier run's observations at $stale_observations — remove it before you start a run on '$branch'" >&2
   fi
   ```

   In the script's header, at the end of the `default` mode paragraph, add the sentence: "It then removes the observations record an earlier run of the same branch name left beside the run logs." Leave `--existing` untouched: there the record can belong to the run that goes on. Leave the watcher's own `rm -f` as it is.

2. Make the identical edits in `scripts/create-worktree.sh`, so that the two files stay byte-identical.

3. In `cli/test/create-worktree.test.mjs`, add two cases, each planting `autonomous_logs/<branch>.planning/observations.json` and `autonomous_logs/<branch>.planning/node-sessions.jsonl` under the fixture's main state directory before the call:
   - a `--no-bootstrap` cut of a new branch exits 0, the observations record is gone and `node-sessions.jsonl` is unchanged;
   - `--existing --no-bootstrap` on a branch that exists exits 0 and leaves both files unchanged.

   Add the new rule to the suite's header.

4. In `devscene-flow-host/src/devscene_flow_host/host/observations.py`, in the module docstring under *"Deliberately not covered"*, replace

   ```
   - A record left by an earlier run of the same branch name: the watcher removes it when it cuts the
     branch (`cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file`).
   ```

   with

   ```
   - A record left by an earlier run of the same branch name: `cli/templates/scripts/create-worktree.sh`
     removes it when it cuts the branch, and so does the watcher
     (`cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file`). For a branch cut by hand
     the user removes it (`docs/cli.md` §5).
   ```

   Keep every line within the package's 100-character limit.

5. In `docs/cli.md` §5, **A task run typed in a terminal.**, insert this paragraph, with a blank line on each side, directly before the paragraph that opens "A finished run can be typed again too.":

   ````markdown
   To start over under a branch name an unfinished run used before, remove what that run observed first, or the new run commits it as its own. `create-worktree.sh` removes the record in the main checkout when it cuts the branch. When you cut the branch by hand, remove it yourself, from the main checkout:

   ```bash
   rm -f <stateDir>/autonomous_logs/<branch>.planning/observations.json
   ```

   When you use the same checkout again, also remove the notes of the interactive tests there:

   ```bash
   rm -f <stateDir>/scratch/session_observations/<branch>.md
   ```
   ````

**Deviations from plan:**

- Step 4: the replacement text as given has a first line of 101 characters, over the 100-character limit the step sets (`ruff` E501). The same words were re-wrapped in `host/observations.py`.
