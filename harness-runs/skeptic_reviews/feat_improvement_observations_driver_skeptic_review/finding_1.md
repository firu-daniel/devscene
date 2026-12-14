### 1. A new run on a reused branch name commits the abandoned run's observations

**Site:** `cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file`, the task arm, after "if ! "$CREATE_WORKTREE" "$branch" >>"$log_path" 2>&1; then" under the comment "(2a) Task path: a FRESH sibling working copy off the default branch". The file it has to remove is written by `devscene-flow-host/src/devscene_flow_host/host/observations.py` → `Observations._save_record`.
**Class:** Wrong behaviour
**Failure:** If an operator deletes a failed run's copy and branch and drops the same task prompt again, then the new run's `Observations.start` writes the dead run's entries, and a false "Work was redone after a resume" entry, into the new branch's file, and the drive commits them.

**Problem.** This branch adds a record of the uncommitted observations, `observations.json`. `commands/run_driver.py` → `_drive` places it in `planning_directory(invocation.log)`, which is `<state_dir>/autonomous_logs/<branch>.planning/` in the main checkout. Its path depends on the branch name alone. It sits outside the run copy on purpose, so that it survives the stall watchdog's reset. For the same reason it survives the run itself: deleting the run copy and the branch leaves it in place, and nothing in `cli/templates/scripts/` removes it.

How a record is left behind:

- The watchdog's last give-up (`check_stalled_runs`, "exceeded $STALL_MAX_RESTARTS watchdog restarts") comes after it has killed the process tree. No later drive runs to commit the entries. Any agent session the drive started had already put a session-table entry in the record, and a session still running is named in its `running` list.
- The same holds for any other killed drive that is not resumed, and for a last drive whose observations commit failed.

How the next run meets it: `create-worktree.sh` refuses a fresh drop while the branch exists and names the remedy itself, "or delete it first: git -C $main_repo branch -D $branch". Once the copy and the branch are gone, the same prompt file launches a new run with the same log path. `Observations.start` → `_read_record` then treats the old record as the previous drive of this run.

The result is wrong data in a committed file that a human triages per run: another run's problems are reported for this one, and redone work is reported although nothing was resumed. The task prompt requires that a counted condition "produces its entry when it occurs and none when it does not".

**Proof.** A probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, bound one `Observations` to a run copy, started it, started one session, added one entry and dropped the object without `finish()`. It then bound a second object with the same record path to a different, empty run copy and called only `start()`. The new copy's file held:

```
# Run driver — 2026-12-14T01:00:00Z

## Agent sessions of this drive
...
## Old run problem
...
# Run driver — 2026-12-14T05:00:00Z

## Work was redone after a resume
- **category:** flow-efficiency
- **evidence:** still running when the last drive was killed: implement (layer-implementer)
- **cost this run:** the uncommitted work is done again

# Task run (Phase D)
```

The watcher's half was confirmed by reading, not by running it: a search of `cli/templates/scripts/` for `.planning` finds only `run-analytics.sh`, which reads the directory, and the `rm` calls in `autonomous-watcher.sh` name no file there.

**Fix.** Remove the record where the watcher cuts a fresh task branch. `create-worktree.sh` in its default mode refuses an existing local branch and a live run copy, so its success means a new run. A resume never passes through this arm, so a killed drive's record is still there for the drive that resumes it.

1. In `autonomous-watcher.sh`, in the `engine_kind` `task` arm, directly after the `fi` that closes the `if ! "$CREATE_WORKTREE" "$branch"` block and before `state_rel="$(run_state_dir "$worktree")"`, add:

   ```bash
       # The branch is new, so a record of uncommitted observations under its name
       # is an earlier run's, and the driver would put it in this run's file. The
       # path mirrors the flow host's host/node_sessions.py → planning_directory
       # and host/observations.py → RECORD_FILENAME.
       rm -f "${log_path%.log}.planning/observations.json"
   ```

   Leave the rest of the `.planning/` directory alone: `node-sessions.jsonl` and the numbered streams are read by `run-analytics.sh` and by the driver's numbering. Do not add the line to the docs arm, the review arm or a resume pass.

2. In `cli/test/watcher-remote-dispatch.test.mjs`, extend `with the key absent the same drop launches the agent and sends nothing to gh`, which makes a real local fresh drop. Before `f.drop(…)`, create `<STATE_DIR>/autonomous_logs/feat_x.planning/` under `f.dir` holding `observations.json` with `{"text": "# Run driver — 2026-01-01T00:00:00Z\n\n## Old\n\n"}` and `node-sessions.jsonl` with one line. After `f.tick()`, assert that `observations.json` is gone and that `node-sessions.jsonl` still holds its line. Import what the file does not already import from `node:fs/promises`, and state the new case in the file's header comment if the header lists what it enforces.

3. In `devscene-flow-host/src/devscene_flow_host/host/observations.py`, add one line to the docstring's "Deliberately not covered" list: a record left by an earlier run of the same branch name, which the watcher removes when it cuts the branch (`cli/templates/scripts/autonomous-watcher.sh` → `process_inbox_file`).

The self-adopted copy `scripts/autonomous-watcher.sh` is not edited; it is re-rendered after the merge, as the story index states.

Run the edited test file, `cli/test/watcher-remote-dispatch.test.mjs`, through the single-file test command.
