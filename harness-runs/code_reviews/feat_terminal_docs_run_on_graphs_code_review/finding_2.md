### 2. On `action: ask` the session shows only the `## Q<k>` sections, which leave out what the user has to act on

**File:** `plugin/instructions/terminal_walk.md` (`## The actions`, the `action: ask` bullet) — "show the user the `## Q<k>` sections of each `question:` file and wait"
**Class:** Wrong action from operative text
**Failure:** If the session follows the `action: ask` bullet for a park over uncommitted changes, then the user sees "Re-run `next`?" with neither the names of the changed files nor the instruction to commit them or move them away.

The question files of a docs catalog run put the cause and the remedy above the first `## Q1` heading, and the section itself holds only a short yes-or-no question:

- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py` → `FAILURE_BODY`: the reason is in a `text` fence above "## Q1 — Re-run `{node}`?". The reason of `USERS_CHANGES_CAUSE`, which names the files and says what to do, is therefore never shown.
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/users_changes.md`: the changed files and "Commit these changes, or move them out of this checkout." are above "## Q1".
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_templates/still_failing.md`, `not_run.md` and `not_committed.md`: the check's output, the cause and the remedy are above "## Q1".
- `devscene-flow-host/src/devscene_flow_host/host/held_push_templates/held_push.md`: the held files and the `git push origin <branch>` command are above "## Q1".

The question file a probe run printed for an uncommitted register has this shape: the file is named only in the fence above the question.

**Fix:** in the `action: ask` bullet, replace

```
show the user the `## Q<k>` sections of each `question:` file and wait.
```

with

```
show the user the whole text of each `question:` file and wait.
```

Leave the rest of the bullet as it is.
