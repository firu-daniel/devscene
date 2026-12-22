### 1. `docs/watcher.md` step 1 leaves the statistics file and the clarification digest out of the files the working tree check skips

**File:** `docs/watcher.md` — the user-review round's numbered sequence, step 1, **The driver starts the round.**, the sentence opening "After an interrupted drive, the check leaves out the files fix planning writes"

Step 1 lists what the round's working tree check leaves out after an interrupted drive, and the list ends at the round's test fix plan files. This branch adds one more case: while `R5o` is resolved and `R5c` is open in the ledger `HEAD` holds, the check leaves out the branch's clarification digest (`devscene-flow-host/src/devscene_flow_host/host/review_digest_run.py` → `unfinished_digest_paths`, called last in `host/engine_run.py` → `_left_by_an_earlier_drive`). The list also lacks the case before it, the branch-statistics file while `RG` is resolved and `R5s` is open (`host/review_statistics_run.py` → `unfinished_statistics_paths`).

The new step 8, **The driver writes the round's clarification digest.**, states the digest's exception and points back to step 1 for the rule, so the two steps now disagree: a reader of step 1 alone concludes that a digest or a statistics file left modified by an interrupted drive parks the next launch.

This was confirmed by reading the two functions and the paragraph; `devscene-flow-host/tests/test_user_review_digest_interruptions.py`, which covers the digest case, passes.

**Fix:** in step 1, replace the end of that sentence

```
or, where none of those holds and `RG` is open in `HEAD`, the round's test fix plan, its findings folder and its review folder.
```

with

```
or, where none of those holds and `RG` is open in `HEAD`, the round's test fix plan, its findings folder and its review folder, or, with `RG` ticked and `R5s` open there, the branch-statistics file, or, with `R5o` ticked and `R5c` open there, the clarification digest.
```

Change nothing else in the paragraph.
