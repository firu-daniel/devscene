## Goal

Commit the run reports record at the end of every driver row that records an agent's report, as well as at drive end, so that a refused commit, a stall reset or a cancelled job loses at most one row's reports.

Today the driver commits the record only when its drive ends, so a drive that runs from planning through the skeptic review holds every report uncommitted until then.

## Decided

- 2026-12-16: every row that records a report gets the commit, the task plan writing row included, not only the branch review and skeptic review rows.
- 2026-12-16: the driver's run reports record only; the engine session's per-report commit stays as it is.

## Not this branch's work

- The Done summary row on the driver, and its commit of the record before the summary is written (Done summary on the driver).

## Done when

- When the branch review row ends having recorded a report, the commit holding it is on the branch before the skeptic review row starts; the same holds for the skeptic review and task plan writing rows.
- A row that leaves the record unchanged makes no record commit.
- A refused row commit does not stop the drive: the next row runs, and the drive-end commit still commits what the record holds.

