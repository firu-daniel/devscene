### 2. `docs/watcher.md` lists what the round's working tree check leaves out, without the run summary

**File:** `docs/watcher.md` → **The sequence for a user-review round.**, item 1, **The driver starts the round.** — "or, with `R5o` ticked and `R5c` open there, the clarification digest."

Item 1 lists every file the check for modified tracked files leaves out after an interrupted drive. This branch adds one more: while `HEAD`'s ledger has `R5c` resolved and `R5` open, the check also leaves out `<state_dir>/run_summaries/<branch>.md` (`devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py` → `unfinished_summary_paths`, called last in `host/engine_run.py` → `_left_by_an_earlier_drive`). The list was not extended.

The reader this misleads is an adopter with an uncommitted edit of their own to the summary at that point. The list tells them the launch parks on it. It does not park, and the round's last commit includes the edit. Item 8 already gives this warning for the clarification digest.

**Fix:** two edits in the same section.

1. In item 1, change the closing words of the last sentence from

   ```
   or, with `R5o` ticked and `R5c` open there, the clarification digest.
   ```

   to

   ```
   or, with `R5o` ticked and `R5c` open there, the clarification digest, or, with `R5c` resolved and `R5` open there, the run summary, so an uncommitted edit of your own to the summary at that point is committed with the round's section.
   ```

2. In the paragraph that opens "The launch and its prompts are held by", add the decision record this branch wrote to the closing list. Change

   ```
   `### A user-review round's closing observations` and `### A user-review round's clarification digest`.
   ```

   to

   ```
   `### A user-review round's closing observations`, `### A user-review round's clarification digest` and `### A user-review round's section of the run summary`.
   ```
