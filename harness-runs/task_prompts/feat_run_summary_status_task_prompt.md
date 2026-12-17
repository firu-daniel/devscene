## Goal

Show the run summary file where a maintainer looks when a task run ends: name it in the watcher's completed notification, show it in `/devscene:branch-status`, and point to it from a GitHub job's completed comment.

Today the run writes `run_summaries/<branch>.md` at the end of every task run, but nothing reads it: the notification, the status digest and the job's comment are unchanged since before the file existed.

## Decided

- 2026-12-16: the file is written and committed only by the run's run-complete step (the run driver's, or the engine session's when script-driven planning is off); none of the three surfaces writes it.
- 2026-12-17: `/devscene:branch-status` keeps reporting a run's state as it does today for runs that are running, parked, paused, in a park loop or failed. The summary only adds to what it prints, and a missing file is never an error.
- 2026-12-17: a GitHub job's completed comment for a task run carries the summary's outcome line and a link to the file at the pushed commit, not the file's contents.
- 2026-12-15: a corpus-staleness entry repeated once per plan round and per reviewer is accepted, not de-duplicated.
- Only the task engine writes a summary today. A user-review round's own section is later work (the user-review engine's Phase D on the driver).

## Not this branch's work

- Writing a user-review round's or a docs run's section of the summary.
- Changing what the summary file contains.

## Done when

- A task run that completes with the summary file on its branch gets a completed notification naming the file's path; a completed run without the file, and a completed user-review round or docs run, are notified as today.
- `/devscene:branch-status <branch>` for a completed task run shows the summary's outcome and its owed-before-merge and owed-after-merge items, read from the local working copy or from the branch on GitHub.
- `/devscene:branch-status` for a run that is running, parked, paused, in a park loop or failed, with no summary file, prints what it prints today, plus at most one line saying there is no summary yet.
- `/devscene:branch-status` during or after a user-review round labels the summary it shows as the task run's.
- A GitHub job that completes a task run posts a completed comment carrying the summary's outcome line and a link to the file at the pushed commit; a completed user-review round's comment is unchanged.

