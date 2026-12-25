### 1. A flow typed in a terminal can never leave an operator pause, because the pause module still gives the cleanup to the watcher

**File:** `plugin/instructions/autonomous_pause_and_ledger.md` (`### 2.1 Files — FLAT under`) — "| `<state_dir>/PAUSE` | **request**: pause this run | the operator | the watcher, on resume |"; and (`### 2.2 Honoring a PAUSE`) — "Never delete `<state_dir>/PAUSE`, and never call `rm`: it is refused, and the watcher removes the file."
**Class:** Wrong action from operative text
**Failure:** If a user who paused a terminal flow with `<state_dir>/PAUSE` types the command again, then the session finds the same `PAUSE` before its first dispatch, writes `PAUSE_ACK` and ends again, every time, without telling the user that the file must go.

**Problem.** After this branch only a session typed in a terminal reads this module. The branch rewrote `### 2.0` and the `PAUSE` row for that reader ("An operator pause reaches the run as `<state_dir>/PAUSE`"; `PAUSE` is now written by "the operator" alone). It left the other half of the protocol as it was for a headless engine session: the watcher removes `PAUSE`, and the watcher acts on `RESUME`.

The watcher does neither for a terminal flow:

- `cli/templates/scripts/autonomous-watcher.sh` removes `PAUSE` only in `begin_pause_resume` and `begin_refused_resume`, for a run it relaunches itself, and in `process_inbox_file`, for a new drop.
- A flow typed in a terminal has no registry record of its own, so no pass looks at its checkout, and a `RESUME` there is read by nobody.
- The same holds when a person takes over a branch whose run driver paused. The watcher left `PAUSE` in the run copy, waiting for a `RESUME`, and the typed command meets it at its first dispatch. The task prompt names this case: *"A flow typed in a terminal still finds every step it needs, also on a branch where the run driver already did part of the work."*

`### 2.2` step 1 checks the file before every dispatch, and the closing sentence forbids the session to delete it. No step tells the session, or the user through it, what to do. The `STOP` halt does: "Delete the file and re-run … to continue".

The `RESUME` row is also text that only a headless engine session's run used, which the task prompt asks to remove.

Confirmed by reading the module and the watcher; no live session was run.

**Fix.** Edit text only. The session still never deletes `PAUSE`.

In `plugin/instructions/autonomous_pause_and_ledger.md`:

1. `### 2.1`, the `PAUSE` row: change the last cell from "the watcher, on resume" to "the user, before typing the command again".
2. `### 2.1`, the `PAUSE_ACK` row: change the last cell from "the watcher, on resume" to "never the fork".
3. `### 2.1`: delete the `RESUME` row. Change "Never commit any of the four" to "Never commit any of the three".
4. `## Resolved values`, the `<state_dir>` row: change "the four pause sentinels" to "the three pause files".
5. `### 2.2`, step c of **Clean-tracked**: after "Emit a one-line `PAUSED: <branch> — <phase>` to the run log (ordinary assistant output — no shell)." add: "Then tell the user to delete `<state_dir>/PAUSE`, naming its resolved path, and to type this flow's command again to continue."
6. `### 2.2`, the last sentence: replace it with "Never delete `<state_dir>/PAUSE`, and never call `rm`: the user deletes the file."

In `docs/instruction-files.md`, the bullet opening "**`touch` and `rm` are not on the profile's allow list**": replace "and the watcher removes the files" with "and the files are removed by the watcher on a headless run and by the user in a flow typed in a terminal".

**Verification:** `git grep -n "the watcher, on resume\|the watcher removes the file\." -- plugin` prints nothing.
