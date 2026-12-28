### 2. The README still says a typed round's closing-files record covers two files

**File:** `devscene-flow-host/README.md` (the list under "Besides the walk, the driver writes:", the entry on the closing files' record) — "or, in a user-review round typed in one, in the statistics and the observations"

**Problem.** This branch puts the guard before the round's digest and completion rows too (`host/review_digest_run.py` and `host/review_complete_run.py` → `closing_functions`). `GuardedClosingFunctions.run` notes the digest of the file after each guarded function, so a typed round's record now holds the clarification digest and the run summary as well. The entry still names only the statistics and the observations. The branch updated the README's section on the typed round but not this list.

A reader who opens the record of a typed round to see why a change in its digest or summary was taken for the run's is told that the record says nothing about those files. No step fails over it. This was confirmed by reading the code, not by a run.

**Fix.** In that entry, replace

```
in a task run typed in a terminal, in the four closing files (**A task run typed in a terminal.** above), or, in a user-review round typed in one, in the statistics and the observations (**A user-review round typed in a terminal.** above).
```

with

```
in a task run or a user-review round typed in a terminal, in the four closing files (**A task run typed in a terminal.** and **A user-review round typed in a terminal.** above).
```

**Verification:** `git grep -n "in the statistics and the observations (" -- devscene-flow-host/README.md` prints nothing.
